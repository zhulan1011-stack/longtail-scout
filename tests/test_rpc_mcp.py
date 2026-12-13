"""RPC verification + MCP wrapper tests — offline, no key, no network."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent  # noqa: E402
import mcp_server  # noqa: E402
from test_agent import FakeCG, MINT, info_payload  # noqa: E402


def rpc_info(mint_auth=None, freeze_auth=None, program="SPL Token"):
    return {"mint_authority": mint_auth, "freeze_authority": freeze_auth,
            "supply": "1000", "decimals": 6, "program": program,
            "slot": 123, "rpc_url": "https://example.invalid"}


class FakeRpc:
    def __init__(self, info=None, error=None):
        self.info = rpc_info() if info is None else info
        self.error = error
        self.calls = []

    def mint_account(self, mint):
        self.calls.append(mint)
        if self.error:
            raise agent.ScoutError(self.error)
        return self.info


class VerifyAuthoritiesTests(unittest.TestCase):
    def test_agree_both_revoked(self):
        out = agent.verify_authorities(False, False, rpc_info())
        self.assertEqual(out["outcome"], "AGREE")

    def test_agree_both_live(self):
        out = agent.verify_authorities(True, True, rpc_info("A" * 32, "B" * 32))
        self.assertEqual(out["outcome"], "AGREE")

    def test_mismatch_chain_live_cg_revoked(self):
        out = agent.verify_authorities(False, False, rpc_info("A" * 32))
        self.assertEqual(out["outcome"], "MISMATCH")
        self.assertEqual(out["authorities"]["mint_authority"]["outcome"],
                         "MISMATCH")

    def test_unknown_when_cg_missing(self):
        out = agent.verify_authorities(None, False, rpc_info())
        self.assertEqual(out["outcome"], "UNKNOWN")


class MemoRpcTests(unittest.TestCase):
    def _check(self, memo):
        return [c for c in memo.checks
                if c.name == "On-chain authority verification"][0]

    def test_agree_pass_zero_points(self):
        memo = agent.build_memo(FakeCG(), MINT, rpc=FakeRpc())
        check = self._check(memo)
        self.assertEqual((check.verdict, check.points), ("PASS", 0))
        self.assertIn("AGREE", check.detail)
        self.assertEqual(memo.onchain["outcome"], "AGREE")
        md = agent.render_markdown(memo)
        self.assertIn("Verified on-chain", md)
        self.assertEqual(agent.memo_dict(memo)["onchain_verification"]
                         ["outcome"], "AGREE")

    def test_mismatch_fail_adds_points(self):
        base = agent.build_memo(FakeCG(), MINT)
        memo = agent.build_memo(FakeCG(), MINT,
                                rpc=FakeRpc(rpc_info("A" * 32)))
        check = self._check(memo)
        self.assertEqual((check.verdict, check.points), ("FAIL", 15))
        self.assertEqual(memo.risk_score, min(100, base.risk_score + 15))

    def test_rpc_failure_unknown_never_pass(self):
        memo = agent.build_memo(FakeCG(), MINT,
                                rpc=FakeRpc(error="Solana RPC unreachable"))
        check = self._check(memo)
        self.assertEqual((check.verdict, check.points), ("UNKNOWN", 0))
        self.assertTrue(any("On-chain authority" in u
                            for u in memo.unverified))

    def test_no_rpc_no_check(self):
        memo = agent.build_memo(FakeCG(), MINT)
        self.assertIsNone(memo.onchain)
        self.assertFalse(any(c.name == "On-chain authority verification"
                             for c in memo.checks))

    def test_token_2022_program_named(self):
        payload = {"jsonrpc": "2.0", "result": {
            "context": {"slot": 42},
            "value": {"owner": agent.TOKEN_2022_PROGRAM,
                      "data": {"parsed": {"type": "mint", "info": {
                          "mintAuthority": None, "freezeAuthority": None,
                          "supply": "5", "decimals": 9}}}}}}
        rpc = agent.SolanaRpc(url="https://example.invalid")
        fake_resp = mock.MagicMock()
        fake_resp.read.return_value = json.dumps(payload).encode()
        fake_resp.__enter__ = lambda s: fake_resp
        fake_resp.__exit__ = lambda s, *a: False
        with mock.patch("urllib.request.urlopen", return_value=fake_resp):
            info = rpc.mint_account(MINT)
        self.assertEqual(info["program"], "Token-2022")
        self.assertEqual(info["slot"], 42)
        self.assertIsNone(info["mint_authority"])

    def test_rpc_null_account_raises(self):
        payload = {"jsonrpc": "2.0",
                   "result": {"context": {"slot": 1}, "value": None}}
        rpc = agent.SolanaRpc(url="https://example.invalid")
        fake_resp = mock.MagicMock()
        fake_resp.read.return_value = json.dumps(payload).encode()
        fake_resp.__enter__ = lambda s: fake_resp
        fake_resp.__exit__ = lambda s, *a: False
        with mock.patch("urllib.request.urlopen", return_value=fake_resp):
            with self.assertRaises(agent.ScoutError):
                rpc.mint_account(MINT)

    def test_demo_fixture_rpc_agrees(self):
        cg = agent.FixtureCoinGecko()
        for mint in ("Samp1eHea1thyToken1111111111111111111111111",
                     "Samp1eRiskyToken111111111111111111111111111"):
            memo = agent.build_memo(cg, mint, sample=True,
                                    rpc=agent.FixtureSolanaRpc())
            self.assertEqual(memo.onchain["outcome"], "AGREE", mint)


class McpTests(unittest.TestCase):
    def test_initialize_and_tools_list(self):
        init = mcp_server.handle({"jsonrpc": "2.0", "id": 1,
                                  "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"],
                         "longtail-scout")
        listed = mcp_server.handle({"jsonrpc": "2.0", "id": 2,
                                    "method": "tools/list"})
        names = [t["name"] for t in listed["result"]["tools"]]
        self.assertEqual(names, ["analyze_token", "compare_tokens",
                                 "scan_new_pools", "wallet_report"])
        for tool in listed["result"]["tools"]:
            self.assertEqual(tool["inputSchema"]["type"], "object")

    def test_notification_no_response(self):
        self.assertIsNone(mcp_server.handle(
            {"method": "notifications/initialized"}))

    def test_unknown_method_error(self):
        out = mcp_server.handle({"jsonrpc": "2.0", "id": 9,
                                 "method": "nope"})
        self.assertEqual(out["error"]["code"], -32601)

    def test_analyze_token_bad_mint_is_error_result(self):
        out = mcp_server.handle({"jsonrpc": "2.0", "id": 3,
                                 "method": "tools/call",
                                 "params": {"name": "analyze_token",
                                            "arguments": {"mint": "bad!"}}})
        self.assertTrue(out["result"]["isError"])
        self.assertIn("invalid Solana mint",
                      out["result"]["content"][0]["text"])

    def test_analyze_token_with_fakes(self):
        with mock.patch.object(mcp_server, "_client",
                               return_value=FakeCG()), \
             mock.patch.object(agent, "SolanaRpc",
                               return_value=FakeRpc()):
            text = mcp_server.call_tool("analyze_token", {"mint": MINT})
        self.assertIn("Verdict:", text)
        self.assertIn("Verified on-chain", text)
        self.assertIn("AGREE", text)

    def test_compare_and_wallet_and_scan_validation(self):
        with self.assertRaises(agent.ScoutError):
            mcp_server.call_tool("compare_tokens", {"mints": []})
        with self.assertRaises(agent.ScoutError):
            mcp_server.call_tool("scan_new_pools", {"pages": 0})
        with self.assertRaises(agent.ScoutError):
            mcp_server.call_tool("wallet_report", {"wallet": "x"})
        with self.assertRaises(agent.ScoutError):
            mcp_server.call_tool("no_such_tool", {})

    def test_key_never_a_tool_argument(self):
        for tool in mcp_server.TOOLS:
            props = tool["inputSchema"].get("properties", {})
            self.assertFalse(any("key" in p.lower() for p in props))


if __name__ == "__main__":
    unittest.main()
