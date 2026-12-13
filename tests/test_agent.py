"""LongTail Scout test suite — stdlib unittest only, no network, no API key.

Run from the repo root:  python3 -m unittest discover
"""
import copy
import io
import json
import sys
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import agent  # noqa: E402
import dashboard  # noqa: E402

MINT = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"  # BONK (shape only)
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"


def market_payload(**attr_over):
    attrs = {
        "name": "Test Token", "symbol": "TEST",
        "price_usd": "0.0000123", "fdv_usd": 100_000_000,
        "market_cap_usd": 90_000_000, "volume_usd": {"h24": 1_000_000},
        "total_reserve_in_usd": 5_000_000,
    }
    attrs.update(attr_over)
    return {"data": {"attributes": attrs},
            "included": [{"type": "pool", "attributes": {
                "reserve_in_usd": 2_000_000,
                "price_change_percentage": {"h24": -2.0}}}]}


def info_payload(**attr_over):
    attrs = {
        "gt_score": 80, "mint_authority": "no", "freeze_authority": "no",
        "is_honeypot": "no", "developer_holding_percentage": 0.0,
        "holders": {"count": 50_000,
                    "distribution_percentage": {"top_10": "20.0"}},
    }
    attrs.update(attr_over)
    return {"data": {"attributes": attrs}}


def holders_payload(pcts=(2.0,) * 10):
    return {"data": {"attributes": {"holders": [
        {"percentage": p, "label": None} for p in pcts]}}}


def trending_payload(multiples=(2, 3, 4, 5, 6)):
    return {"data": [{"attributes": {"reserve_in_usd": 100_000,
                                     "fdv_usd": 100_000 * m}}
                     for m in multiples]}


class FakeCG(agent.CoinGecko):
    """In-memory client: canned payloads or injected errors per method."""

    def __init__(self, market=None, info=None, holders=None, trending=None,
                 pools=None, wallet=None, errors=None):
        self.calls = []
        self.api_key = "fake"
        self._trending_cache = None
        self.payloads = {
            "token_market": market_payload() if market is None else market,
            "token_info": info_payload() if info is None else info,
            "top_holders": holders_payload() if holders is None else holders,
            "trending_pools": trending_payload() if trending is None else trending,
            "new_pools": {"data": []} if pools is None else pools,
            "wallet_balances": {"data": {"attributes": {"balances": []}}}
            if wallet is None else wallet,
        }
        self.errors = errors or {}

    def _ret(self, name):
        self.calls.append(name)
        if name in self.errors:
            raise self.errors[name]
        return copy.deepcopy(self.payloads[name])

    def token_market(self, mint):
        return self._ret("token_market")

    def token_info(self, mint):
        return self._ret("token_info")

    def top_holders(self, mint):
        return self._ret("top_holders")

    def trending_pools(self):
        return self._ret("trending_pools")

    def new_pools(self, page=1):
        return self._ret("new_pools")

    def wallet_balances(self, address):
        return self._ret("wallet_balances")


def check_named(memo, name):
    return next(c for c in memo.checks if c.name == name)


class TestUsd(unittest.TestCase):
    def test_micro_prices_keep_significant_digits(self):
        cases = {
            0.0000123: "$0.0000123",      # BONK-like: never $0.0000
            0.000000123: "$0.000000123",
            0.0031: "$0.0031",
            0.42: "$0.42",
            0.5: "$0.50",
            0.00001: "$0.00001",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(agent.usd(value), expected)

    def test_magnitudes(self):
        cases = {
            0: "$0.00", 1: "$1.00", 58.07: "$58.07", 999.99: "$999.99",
            1000: "$1.0K", 417_000: "$417.0K", 999_999: "$1.00M",
            1_500_000: "$1.50M", 1_850_000_000: "$1.85B",
            1_200_000_000_000: "$1.20T", 1e-12: "$1.00e-12",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(agent.usd(value), expected)

    def test_negative_none_and_garbage(self):
        self.assertEqual(agent.usd(-1.5), "-$1.50")
        self.assertEqual(agent.usd(-0.0000123), "-$0.0000123")
        for bad in (None, float("nan"), float("inf"), "abc", "", [], True):
            with self.subTest(bad=bad):
                self.assertEqual(agent.usd(bad), "n/a")


class TestParsers(unittest.TestCase):
    def test_f(self):
        self.assertEqual(agent._f("1,234.5"), 1234.5)
        self.assertEqual(agent._f(7), 7.0)
        for bad in (None, True, False, "1e999", float("nan"), float("inf"),
                    "", "x", [], {}):
            with self.subTest(bad=bad):
                self.assertIsNone(agent._f(bad))

    def test_authority_live_tri_state(self):
        self.assertIs(agent.authority_live("yes"), True)
        self.assertIs(agent.authority_live("no"), False)   # truthy string trap
        self.assertIs(agent.authority_live(" YES "), True)
        self.assertIs(agent.authority_live(True), True)
        self.assertIs(agent.authority_live(False), False)
        self.assertIs(agent.authority_live("SomeAuthorityAddress111"), True)
        # Missing/unknown must be UNKNOWN, never revoked/PASS:
        for unknown in (None, "", "unknown", "null", "n/a", [], {}, float("nan")):
            with self.subTest(unknown=unknown):
                self.assertIsNone(agent.authority_live(unknown))

    def test_validate_address(self):
        self.assertEqual(agent.validate_address(f"  {MINT} "), MINT)
        for bad in ("short", "0" * 40, "O" * 40, "l" * 40, "", None, 42,
                    MINT + "x" * 20):
            with self.subTest(bad=bad):
                with self.assertRaises(agent.ScoutError):
                    agent.validate_address(bad)


class TestScoringFixtures(unittest.TestCase):
    def test_demo_fixtures_score_0_and_100(self):
        cg = agent.FixtureCoinGecko()
        mints = list(json.loads((agent.FIXTURES / "token_market.json").read_text()))
        memos = [agent.build_memo(cg, m, sample=True) for m in mints]
        self.assertEqual([m.risk_score for m in memos], [0, 100])
        self.assertTrue(memos[0].verdict.startswith("RESEARCH"))
        self.assertEqual(memos[1].verdict, "AVOID")
        md = agent.render_markdown(memos[0])
        self.assertIn("SAMPLE DATA", md)
        self.assertIn("$0.42", md)

    def test_baseline_fake_scores_zero(self):
        memo = agent.build_memo(FakeCG(), MINT)
        self.assertEqual(memo.risk_score, 0)
        self.assertEqual(check_named(memo, "Mint authority").verdict, "PASS")
        price = next(f for f in memo.facts if f.label == "Price")
        self.assertEqual(price.value, "$0.0000123")

    def test_verdict_thresholds(self):
        def verdict(points):
            memo = agent.Memo(mint=MINT, name="T", symbol="T", sample=False,
                              checks=[agent.Check("x", "WARN", points, "", "")])
            return memo.risk_score, memo.verdict
        self.assertTrue(verdict(0)[1].startswith("RESEARCH"))
        self.assertTrue(verdict(24)[1].startswith("RESEARCH"))
        self.assertTrue(verdict(25)[1].startswith("WATCH"))
        self.assertTrue(verdict(49)[1].startswith("WATCH"))
        self.assertEqual(verdict(50)[1], "AVOID")
        self.assertEqual(verdict(150)[0], 100)  # capped


class TestUnknownDegradation(unittest.TestCase):
    def test_missing_authority_fields_are_unknown_not_pass(self):
        memo = agent.build_memo(FakeCG(info={"data": {"attributes": {}}}), MINT)
        for label in ("Mint authority", "Freeze authority"):
            check = check_named(memo, label)
            self.assertEqual(check.verdict, "UNKNOWN")
            self.assertEqual(check.points, 10)
            self.assertIn("could not verify", check.detail)
        self.assertTrue(any("could not verify" in u for u in memo.unverified))
        self.assertEqual(memo.risk_score, 25)  # +10/authority, +5 missing dev holding

    def test_missing_liquidity_data_is_unknown_not_escaped(self):
        # Labelled study 2026-12-12: this check was absent for 12/13
        # confirmed rugs (FDV/reserves gone) vs 0/18 survivors.
        memo = agent.build_memo(FakeCG(market=market_payload(fdv_usd=None)), MINT)
        check = check_named(memo, "Liquidity vs FDV")
        self.assertEqual((check.verdict, check.points), ("UNKNOWN", 12))

    def test_missing_developer_holding_is_unknown(self):
        info = info_payload()
        del info["data"]["attributes"]["developer_holding_percentage"]
        memo = agent.build_memo(FakeCG(info=info), MINT)
        check = check_named(memo, "Developer holding")
        self.assertEqual((check.verdict, check.points), ("UNKNOWN", 5))

    def test_null_authority_is_unknown(self):
        info = info_payload(mint_authority=None, freeze_authority=None)
        memo = agent.build_memo(FakeCG(info=info), MINT)
        self.assertEqual(check_named(memo, "Mint authority").verdict, "UNKNOWN")

    def test_info_fetch_failure_degrades(self):
        cg = FakeCG(errors={"token_info": agent.ScoutError("CoinGecko 500")})
        memo = agent.build_memo(cg, MINT)
        self.assertEqual(check_named(memo, "Mint authority").verdict, "UNKNOWN")
        self.assertTrue(any("Token info" in u for u in memo.unverified))

    def test_holders_failure_degrades_to_unknown(self):
        info = info_payload(holders={"count": 10})
        cg = FakeCG(info=info, errors={"top_holders": RuntimeError("403")})
        memo = agent.build_memo(cg, MINT)
        check = check_named(memo, "Top-10 holder concentration")
        self.assertEqual((check.verdict, check.points), ("UNKNOWN", 5))

    def test_comparables_failure_is_unverified_not_invented(self):
        cg = FakeCG(errors={"trending_pools": RuntimeError("down")})
        memo = agent.build_memo(cg, MINT)
        self.assertIsNone(memo.comparables)
        self.assertTrue(any("Comparables" in u for u in memo.unverified))

    def test_honeypot_tri_state(self):
        yes = agent.build_memo(FakeCG(info=info_payload(is_honeypot="yes")), MINT)
        self.assertEqual(check_named(yes, "Honeypot flag").points, 30)
        unknown = agent.build_memo(
            FakeCG(info=info_payload(is_honeypot="unknown")), MINT)
        self.assertEqual(unknown.risk_score, 0)
        self.assertTrue(any("Honeypot" in u for u in unknown.unverified))
        no = agent.build_memo(FakeCG(), MINT)
        self.assertFalse(any("Honeypot" in u for u in no.unverified))

    def test_stablecoin_authority_is_warn_not_fail(self):
        info = info_payload(mint_authority="yes", freeze_authority="yes")
        memo = agent.build_memo(FakeCG(info=info), USDC)
        check = check_named(memo, "Mint authority")
        self.assertEqual((check.verdict, check.points), ("WARN", 5))

    def test_live_authority_fails(self):
        info = info_payload(mint_authority="yes")
        memo = agent.build_memo(FakeCG(info=info), MINT)
        check = check_named(memo, "Mint authority")
        self.assertEqual((check.verdict, check.points), ("FAIL", 25))


class TestComparables(unittest.TestCase):
    def test_band_math(self):
        memo = agent.build_memo(FakeCG(), MINT)
        comp = memo.comparables
        self.assertEqual(comp["peers"], 5)
        self.assertEqual(comp["median_multiple"], 4)
        self.assertEqual(comp["p25_multiple"], 2.5)
        self.assertEqual(comp["p75_multiple"], 5.5)
        # deepest liquidity 2,000,000 x multiples:
        self.assertEqual(comp["implied_fdv_band_usd"], [5_000_000, 11_000_000])
        self.assertEqual(comp["implied_fdv_median_usd"], 8_000_000)

    def test_too_few_peers(self):
        memo = agent.build_memo(FakeCG(trending=trending_payload((2, 3))), MINT)
        self.assertIsNone(memo.comparables)
        self.assertTrue(any("Comparables" in u for u in memo.unverified))

    def test_overflow_multiples_do_not_crash(self):
        trending = {"data": [{"attributes": {"reserve_in_usd": 20_000,
                                             "fdv_usd": 1e308}}] * 4}
        memo = agent.build_memo(FakeCG(trending=trending), MINT)
        self.assertIsNone(memo.comparables)


class TestMalformedPayloads(unittest.TestCase):
    def test_wrong_types_everywhere(self):
        market = market_payload(name={"x": 1}, symbol="A|B\nC", price_usd="abc",
                                fdv_usd=None, volume_usd="junk",
                                total_reserve_in_usd=-5)
        market["included"] = [None, "junk",
                              {"type": "pool", "attributes": "nope"},
                              {"type": "pool", "attributes": {
                                  "reserve_in_usd": "2,000,000",
                                  "price_change_percentage": {"h24": "-3.5"}}}]
        memo = agent.build_memo(FakeCG(market=market), MINT)
        self.assertEqual(memo.name, "?")
        self.assertNotIn("|", memo.symbol)
        self.assertNotIn("\n", memo.symbol)
        facts = {f.label: f.value for f in memo.facts}
        self.assertEqual(facts["Price"], "n/a")
        self.assertEqual(facts["Deepest pool liquidity"], "$2.00M")
        self.assertEqual(facts["24h price change"], "-3.5%")
        self.assertTrue(any("Liquidity-vs-FDV" in u for u in memo.unverified))

    def test_malformed_info_values(self):
        info = info_payload(gt_score=999, developer_holding_percentage="abc",
                            is_honeypot="maybe",
                            holders={"count": "many",
                                     "distribution_percentage": "x"})
        memo = agent.build_memo(FakeCG(info=info, holders={"data": {}}), MINT)
        joined = " ".join(memo.unverified)
        self.assertIn("GT Score", joined)
        self.assertIn("Developer holding", joined)
        self.assertIn("Honeypot", joined)

    def test_top10_over_100_is_bad_data(self):
        memo = agent.build_memo(FakeCG(holders=holders_payload((20.0,) * 10)), MINT)
        check = check_named(memo, "Top-10 holder concentration")
        self.assertEqual(check.verdict, "UNKNOWN")
        self.assertTrue(any("exceeds" in u for u in memo.unverified))

    def test_empty_market_payload(self):
        memo = agent.build_memo(FakeCG(market={}), MINT)
        self.assertEqual(memo.name, "?")
        self.assertTrue(any("Pool liquidity" in u for u in memo.unverified))

    def test_string_numbers_parse(self):
        market = market_payload(price_usd="1,234.5", fdv_usd="100000000")
        memo = agent.build_memo(FakeCG(market=market), MINT)
        facts = {f.label: f.value for f in memo.facts}
        self.assertEqual(facts["Price"], "$1.2K")
        self.assertEqual(facts["FDV"], "$100.00M")


def http_error(code, headers=None):
    return urllib.error.HTTPError("https://example.invalid", code, "err",
                                  headers or {}, None)


def ok_response(body=b'{"ok": true}'):
    resp = mock.MagicMock()
    resp.read.return_value = body
    ctx = mock.MagicMock()
    ctx.__enter__.return_value = resp
    ctx.__exit__.return_value = False
    return ctx


class TestClientErrors(unittest.TestCase):
    def client(self):
        return agent.CoinGecko(api_key="test-key", api_type="pro")

    def test_missing_key(self):
        cg = agent.CoinGecko(api_key="", api_type="pro")
        with self.assertRaises(agent.ScoutError) as ctx:
            cg.get("/anything")
        self.assertIn("COINGECKO_API_KEY", str(ctx.exception))

    def test_bad_api_type(self):
        with self.assertRaises(agent.ScoutError):
            agent.CoinGecko(api_key="k", api_type="enterprise")

    def test_404_human_message_no_retry(self):
        with mock.patch("urllib.request.urlopen",
                        side_effect=http_error(404)) as urlopen:
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().token_market(MINT)
        self.assertEqual(urlopen.call_count, 1)
        self.assertIn("404", str(ctx.exception))
        self.assertNotIn("test-key", str(ctx.exception))

    def test_401_key_message_never_leaks_key(self):
        with mock.patch("urllib.request.urlopen", side_effect=http_error(401)):
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().get("/x")
        self.assertIn("rejected the API key", str(ctx.exception))
        self.assertNotIn("test-key", str(ctx.exception))

    def test_429_retries_then_rate_limit_message(self):
        with mock.patch("urllib.request.urlopen",
                        side_effect=[http_error(429)] * 3) as urlopen, \
                mock.patch("time.sleep") as sleep:
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().get("/x")
        self.assertEqual(urlopen.call_count, 3)
        self.assertEqual(sleep.call_count, 2)
        self.assertIn("rate limit", str(ctx.exception))

    def test_500_retries_then_recovers(self):
        with mock.patch("urllib.request.urlopen",
                        side_effect=[http_error(503), ok_response()]), \
                mock.patch("time.sleep"):
            self.assertEqual(self.client().get("/x"), {"ok": True})

    def test_500_exhausted(self):
        with mock.patch("urllib.request.urlopen",
                        side_effect=[http_error(500)] * 3), \
                mock.patch("time.sleep"):
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().get("/x")
        self.assertIn("unavailable", str(ctx.exception))

    def test_timeout_message(self):
        err = urllib.error.URLError(TimeoutError("timed out"))
        with mock.patch("urllib.request.urlopen", side_effect=[err] * 3), \
                mock.patch("time.sleep"):
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().get("/x")
        self.assertIn("timed out", str(ctx.exception))

    def test_network_down_message(self):
        err = urllib.error.URLError(ConnectionRefusedError("refused"))
        with mock.patch("urllib.request.urlopen", side_effect=[err] * 3), \
                mock.patch("time.sleep"):
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().get("/x")
        self.assertIn("Could not reach CoinGecko", str(ctx.exception))

    def test_non_json_and_wrong_shape(self):
        with mock.patch("urllib.request.urlopen",
                        return_value=ok_response(b"not json")):
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().get("/x")
        self.assertIn("unreadable", str(ctx.exception))
        with mock.patch("urllib.request.urlopen",
                        return_value=ok_response(b"[1, 2]")):
            with self.assertRaises(agent.ScoutError) as ctx:
                self.client().get("/x")
        self.assertIn("unexpected response shape", str(ctx.exception))


class TestCliErrors(unittest.TestCase):
    def run_main(self, argv, fake=None):
        out, err = io.StringIO(), io.StringIO()
        patcher = mock.patch.object(agent, "CoinGecko", lambda: fake) \
            if fake is not None else mock.patch.object(agent, "CoinGecko",
                                                       agent.CoinGecko)
        with patcher, redirect_stdout(out), redirect_stderr(err):
            code = agent.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_invalid_mint_clean_exit_1(self):
        code, _, err = self.run_main(["memo", "not-a-mint"])
        self.assertEqual(code, 1)
        self.assertIn("invalid Solana mint", err)
        self.assertNotIn("Traceback", err)

    def test_missing_key_clean_exit_1(self):
        real = agent.CoinGecko
        fake = real(api_key="", api_type="pro")
        code, _, err = self.run_main(["memo", MINT], fake=fake)
        self.assertEqual(code, 1)
        self.assertIn("COINGECKO_API_KEY is not set", err)
        self.assertNotIn("Traceback", err)

    def test_api_404_clean_exit_1(self):
        fake = FakeCG(errors={"token_market": agent.ScoutError(
            "CoinGecko has no data for /x (HTTP 404).")})
        code, _, err = self.run_main(["memo", MINT], fake=fake)
        self.assertEqual(code, 1)
        self.assertIn("404", err)
        self.assertNotIn("Traceback", err)

    def test_bad_scan_args_exit_2_no_traceback(self):
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as ctx:
            agent.main(["scan", "--pages", "0"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertNotIn("Traceback", err.getvalue())

    def test_demo_runs_clean(self):
        code, out, _ = self.run_main(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("SAMPLE DATA", out)
        self.assertIn("risk score 0/100", out)
        self.assertIn("risk score 100/100", out)

    def test_dashboard_live_without_mint(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(dashboard.main(["--live"]), 2)
        self.assertIn("--live needs at least one mint", err.getvalue())

    def test_dashboard_invalid_mint(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(dashboard.main(["--live", "junk"]), 1)
        self.assertNotIn("Traceback", err.getvalue())


def pool(mint, reserve):
    return {"attributes": {"reserve_in_usd": reserve},
            "relationships": {"base_token": {"data": {"id": f"solana_{mint}"}}}}


class TestScanAndWallet(unittest.TestCase):
    def test_scan_empty_explains_itself(self):
        stats = {}
        memos = agent.scan(FakeCG(), stats=stats)
        self.assertEqual(memos, [])
        self.assertEqual(stats["pools_seen"], 0)
        self.assertIn("no new Solana pools", agent.explain_empty_scan(stats))

    def test_scan_below_gate_explains_itself(self):
        pools = {"data": [pool(MINT, 100), pool(USDC, 10_000_000), None, {}]}
        stats = {}
        memos = agent.scan(FakeCG(pools=pools), stats=stats)
        self.assertEqual(memos, [])
        self.assertEqual(stats["pools_seen"], 4)
        self.assertEqual(stats["candidates"], 0)
        self.assertIn("none passed", agent.explain_empty_scan(stats))

    def test_scan_dedupes_and_skips_quote(self):
        pools = {"data": [pool(MINT, 100_000), pool(MINT, 100_000),
                          pool(USDC, 100_000)]}
        stats = {}
        memos = agent.scan(FakeCG(pools=pools), stats=stats)
        self.assertEqual(len(memos), 1)
        self.assertEqual(stats["candidates"], 1)

    def test_scan_all_memos_fail_explains(self):
        pools = {"data": [pool(MINT, 100_000)]}
        fake = FakeCG(pools=pools,
                      errors={"token_market": agent.ScoutError("404")})
        stats = {}
        with redirect_stderr(io.StringIO()):
            memos = agent.scan(fake, stats=stats)
        self.assertEqual(memos, [])
        self.assertEqual(stats["skipped_errors"], 1)
        self.assertIn("every memo failed", agent.explain_empty_scan(stats))

    def test_safe_filename_blocks_path_traversal(self):
        self.assertEqual(agent._safe_filename("../../etc/passwd", "x"),
                         "etc_passwd")
        self.assertEqual(agent._safe_filename("BONK", "x"), "BONK")
        self.assertEqual(agent._safe_filename("///", "fallback"), "fallback")

    def test_scan_invalid_params(self):
        with self.assertRaises(agent.ScoutError):
            agent.scan(FakeCG(), pages=0)

    def test_cli_scan_empty_prints_explanation(self):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(agent, "CoinGecko", lambda: FakeCG()), \
                redirect_stdout(out), redirect_stderr(err):
            code = agent.main(["scan"])
        self.assertEqual(code, 0)
        self.assertIn("Scan complete", out.getvalue())

    def test_wallet_empty_explains(self):
        report = agent.wallet_report(FakeCG(), MINT)
        self.assertIn("No Solana token holdings", report)

    def test_wallet_malformed_rows_and_fallback_change(self):
        wallet = {"data": {"attributes": {"balances": [
            None,
            {"symbol": "A|B", "balance": 5, "value_usd": "1000",
             "h24_price_change_percentage": None,
             "price_change_percentage_24h": 2.5},
            {"symbol": "XYZ", "balance": "3", "value_usd": None},
        ]}}}
        report = agent.wallet_report(FakeCG(wallet=wallet), MINT)
        self.assertIn("A/B", report)
        self.assertIn("+2.5%", report)
        self.assertIn("1 unvalued", report)
        self.assertIn("Total valued: $1.0K", report)

    def test_wallet_truncation_total_covers_all_rows(self):
        rows = [{"symbol": f"T{i}", "balance": "1", "value_usd": 100}
                for i in range(25)]
        wallet = {"data": {"attributes": {"balances": rows}}}
        report = agent.wallet_report(FakeCG(wallet=wallet), MINT)
        self.assertIn("5 more holdings not shown", report)
        self.assertIn("Total valued: $2.5K", report)


if __name__ == "__main__":
    unittest.main()


class Compare(unittest.TestCase):
    def test_compare_ranks_safest_first(self):
        fixtures = json.loads((agent.FIXTURES / "token_market.json").read_text())
        memos = agent.compare(agent.FixtureCoinGecko(), list(fixtures), sample=True)
        scores = [m.risk_score for m in memos]
        self.assertEqual(scores, sorted(scores))
        self.assertIn("Shortlist comparison", agent.render_compare(memos))

    def test_compare_rejects_bad_mint_and_overflow(self):
        with self.assertRaises(agent.ScoutError):
            agent.compare(agent.FixtureCoinGecko(), ["not base58!!"], sample=True)
        with self.assertRaises(agent.ScoutError):
            agent.compare(agent.FixtureCoinGecko(), ["A" * 32] * 21, sample=True)

    def test_memo_carries_solana_explorer_link(self):
        fixtures = json.loads((agent.FIXTURES / "token_market.json").read_text())
        mint = next(iter(fixtures))
        memo = agent.build_memo(agent.FixtureCoinGecko(), mint, sample=True)
        self.assertIn("explorer.solana.com/address/" + mint,
                      agent.render_markdown(memo))
        self.assertTrue(agent.memo_dict(memo)["solana_explorer"].endswith(mint))


class TestQaRegressions(unittest.TestCase):
    """2026-12-12 QA: bugs found by exercising every flow, not just units."""

    def test_cli_compare_runs_clean(self):
        # Regression: main() referenced `cg` before assignment on compare,
        # so the documented CLI compare crashed with a traceback.
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(agent, "CoinGecko", lambda: FakeCG()), \
                redirect_stdout(out), redirect_stderr(err):
            code = agent.main(["compare", MINT, USDC])
        self.assertEqual(code, 0)
        self.assertIn("Shortlist comparison", out.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_compare_dedupes_and_records_failures(self):
        failures = []
        fake = FakeCG(errors={"token_market": agent.ScoutError("404")})
        memos = agent.compare(fake, [MINT, MINT], failures=failures)
        self.assertEqual(memos, [])
        self.assertEqual(len(failures), 1)  # scanned once, not twice
        ok_failures = []
        memos = agent.compare(FakeCG(), [MINT, MINT], failures=ok_failures)
        self.assertEqual(len(memos), 1)
        self.assertEqual(ok_failures, [])

    def test_honeypot_unknown_is_explicit_unknown_check(self):
        memo = agent.build_memo(
            FakeCG(info=info_payload(is_honeypot="unknown")), MINT)
        check = check_named(memo, "Honeypot flag")
        self.assertEqual((check.verdict, check.points), ("UNKNOWN", 0))
        self.assertIn("not assumed safe", check.detail)
        self.assertEqual(memo.risk_score, 0)  # unscored, but never PASS
        no = agent.build_memo(FakeCG(), MINT)
        self.assertEqual(check_named(no, "Honeypot flag").verdict, "PASS")

    def test_authority_pass_wording_is_not_no_api(self):
        memo = agent.build_memo(FakeCG(), MINT)
        detail = check_named(memo, "Mint authority").detail
        self.assertIn("no live authority", detail)
        self.assertNotIn('API reports "no"', detail)

    def test_top10_fallback_cites_info_distribution(self):
        info = info_payload(holders={"count": 10,
                                     "distribution_percentage": {"top_10": "40.0"}})
        cg = FakeCG(info=info, errors={"top_holders": RuntimeError("403")})
        memo = agent.build_memo(cg, MINT)
        check = check_named(memo, "Top-10 holder concentration")
        self.assertIn("distribution_percentage.top_10", check.source)

    def test_scan_memos_quote_side_token(self):
        pools = {"data": [{
            "attributes": {"reserve_in_usd": 100_000},
            "relationships": {
                "base_token": {"data": {"id": f"solana_{USDC}"}},
                "quote_token": {"data": {"id": f"solana_{MINT}"}}}}]}
        memos = agent.scan(FakeCG(pools=pools))
        self.assertEqual([m.mint for m in memos], [MINT])

    def test_dashboard_wrap_and_unknown_flag(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(dashboard.main([]), 0)
        html_text = out.getvalue()
        self.assertIn("<div class=wrap>", html_text)
        self.assertIn("Honeypot flag", html_text)
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(dashboard.main(["--bogus"]), 2)
        self.assertNotIn("Traceback", err.getvalue())
