#!/usr/bin/env python3
"""Render memos as one self-contained HTML page (no server, no network).
Usage: python3 src/dashboard.py [--live MINT ...] > examples/dashboard.html
Default renders the SAMPLE demo memos.

Prices come from agent.usd(), so micro-prices show significant digits
here exactly as in the markdown memos. Failures are human messages on
stderr with exit 1 — never a traceback."""
import html
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import agent  # noqa: E402

CSS = """
*{box-sizing:border-box} body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
background:#e9ede4;color:#1d2b23;margin:0;padding:28px 16px;line-height:1.5}
.wrap{max-width:1180px;margin:0 auto}
h1{font-family:Charter,Georgia,serif;font-size:28px;margin:0 0 6px;letter-spacing:-.01em}
.sub{color:#4d5d52;margin:0 0 24px;max-width:62em}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(560px,100%),1fr));gap:20px;
align-items:start}
.card{background:#f6f7f1;border:1px solid #c3cdbb;border-radius:3px;overflow:hidden}
.card-top{background:#1d2b23;color:#f6f7f1;padding:20px 22px 18px;border-bottom:3px double #9fb09a}
.card-top h2{font-family:Charter,Georgia,serif;margin:0;font-size:28px;line-height:1.15}
.mint{font-family:ui-monospace,monospace;font-size:11px;color:#b9c6b4;word-break:break-all;
margin-top:5px}
.mint a{color:#9fe3bd}
.stamp{display:inline-block;font-size:16px;font-weight:850;letter-spacing:.04em;
text-transform:uppercase;
border:2.5px solid currentColor;border-radius:3px;padding:5px 13px;transform:rotate(-1.2deg);
margin:13px 0 9px}
.stamp.ok{color:#9fe3bd}.stamp.warn{color:#f2cf8b}.stamp.bad{color:#f3a49c}
.head{display:grid;grid-template-columns:1fr auto;gap:24px;align-items:center}
.score{text-align:center;border-left:1px solid rgba(246,247,241,.22);padding-left:22px}
.score .n{font-size:46px;font-weight:850;line-height:1;font-variant-numeric:tabular-nums}
.score .n small{font-size:15px;color:#b9c6b4}
.score .l{font-size:11px;font-weight:700;color:#b9c6b4;margin-top:5px}
.counts{display:flex;gap:7px;flex-wrap:wrap;margin-top:12px}
.count{font-size:11px;font-weight:800;padding:4px 9px;border:1px solid rgba(246,247,241,.35);
border-radius:2px;color:#e6ecdf}
.body{padding:20px 22px 22px}
.drivers{border:1px solid #c3cdbb;background:#eef1e8;border-radius:3px;padding:14px 16px;
margin-bottom:18px}
.drivers h3{margin:0 0 9px}
.breakdown{display:flex;height:14px;border:1px solid #9fb09a;border-radius:2px;overflow:hidden;
background:#e2e7da}
.breakdown span{display:block;height:100%}
.seg-WARN{background:#8a5d0e}.seg-FAIL{background:#a8322a}.seg-UNKNOWN{background:#565b8f}
.drivers p{margin:9px 0 0;color:#4d5d52;font-size:13.5px}
h3{font-family:Charter,Georgia,serif;font-size:17px;margin:22px 0 6px;padding-bottom:7px;
border-bottom:2px solid #1d2b23}
.drivers h3{font-family:system-ui,sans-serif;font-size:12px;border:0;padding:0;color:#4d5d52}
table{width:100%;border-collapse:collapse;font-size:13.5px}
td,th{padding:9px 8px;border-bottom:1px solid #c3cdbb;text-align:left;vertical-align:top}
td.v{text-align:right;font-weight:750;white-space:nowrap;font-variant-numeric:tabular-nums}
sup.ref{font-size:10px;color:#17663f;font-weight:800}
.badge{display:inline-block;font-size:10.5px;font-weight:850;padding:4px 8px;border-radius:2px;
min-width:64px;text-align:center}
.badge.PASS{background:rgba(23,102,63,.09);color:#17663f}
.badge.WARN{background:rgba(138,93,14,.09);color:#8a5d0e}
.badge.FAIL{background:rgba(168,50,42,.09);color:#a8322a}
.badge.UNKNOWN{background:rgba(86,91,143,.10);color:#565b8f}
small{color:#4d5d52} code{color:#17663f;font-family:ui-monospace,monospace;font-size:11px;
word-break:break-all}
.unv{border:1px solid rgba(86,91,143,.42);background:rgba(86,91,143,.10);border-radius:3px;
padding:14px 16px;margin-top:20px}
.unv h3{border:0;padding:0;margin:0 0 8px;color:#565b8f}
details{margin-top:18px;border:1px solid #c3cdbb;border-radius:3px;padding:12px 15px;
background:#e2e7da}
summary{cursor:pointer;font-weight:700}
details li{margin:6px 0;color:#4d5d52;font-size:12px}
footer{color:#4d5d52;font-size:12.5px;margin-top:24px}
@media(max-width:640px){.head{grid-template-columns:1fr}
.score{border-left:0;border-top:1px solid rgba(246,247,241,.22);padding:14px 0 0;text-align:left}
.body,.card-top{padding-left:16px;padding-right:16px}
body{padding:20px 12px} td,th{padding:8px 5px} .badge{min-width:0;padding:3px 6px}
td.v{white-space:normal;word-break:break-word} h1{font-size:24px}}
"""


def card(m: agent.Memo) -> str:
    cls = "bad" if m.risk_score >= 50 else "warn" if m.risk_score >= 25 else "ok"
    label = "AVOID" if m.risk_score >= 50 else "WATCH" if m.risk_score >= 25 else "RESEARCH"
    sources: list[str] = []

    def ref(src: str) -> str:
        if not src:
            return ""
        if src not in sources:
            sources.append(src)
        return f"<sup class=ref>[{sources.index(src) + 1}]</sup>"

    facts = "".join(
        f"<tr><td>{html.escape(f.label)}</td>"
        f"<td class=v>{html.escape(f.value)}{ref(f.source)}</td></tr>"
        for f in m.facts)
    checks = "".join(
        f"<tr><td><span class='badge {html.escape(c.verdict)}'>{html.escape(c.verdict)}</span></td>"
        f"<td><b>{html.escape(c.name)}</b>{ref(c.source)}<br>"
        f"<small>{html.escape(c.detail)}</small></td>"
        f"<td class=v>+{c.points} pts</td></tr>" for c in m.checks)
    counts = {v: sum(1 for c in m.checks if c.verdict == v)
              for v in ("PASS", "WARN", "FAIL", "UNKNOWN")}
    count_chips = "".join(
        f"<span class=count>{n} {v}</span>" for v, n in counts.items() if n)
    drivers = sorted((c for c in m.checks if c.points > 0),
                     key=lambda c: -c.points)
    if drivers:
        segs = "".join(
            f"<span class='seg-{html.escape(c.verdict)}' "
            f"style='width:{c.points}%'></span>" for c in drivers)
        names = " &nbsp;·&nbsp; ".join(
            f"<b>{html.escape(c.name)}</b> +{c.points}" for c in drivers)
        breakdown = (
            f"<div class=drivers><h3>Where the {m.risk_score} risk points "
            f"come from</h3><div class=breakdown>{segs}</div>"
            f"<p>{names} &nbsp;—&nbsp; the remaining {100 - m.risk_score} "
            "points are headroom: checks that passed add nothing.</p></div>")
    else:
        breakdown = ("<div class=drivers><h3>Where the risk points come "
                     "from</h3><p><b>None.</b> Every structural check "
                     "passed; the score is 0.</p></div>")
    if m.comparables:
        ref(m.comparables.get("source", ""))
    unv_items = "".join(f"<li>{html.escape(u)}</li>" for u in m.unverified)
    unv = (f"<div class=unv><h3>Could not verify</h3><ul>{unv_items}</ul>"
           "<p><small>Uncertainty is scored, not hidden: UNKNOWN checks "
           "add points above.</small></p></div>" if m.unverified else
           "<div class=unv><h3>Could not verify</h3><p><small>Nothing — "
           "every planned source returned data for this memo.</small></p></div>")
    comp = ""
    if m.comparables:
        c = m.comparables
        large = (c.get("actual_fdv_usd") or 0) > 100_000_000
        tag = " — large-cap, scale only" if large else ""
        comp = (f"<h3>Calibrated comparables{tag}</h3><p>{c['peers']} tokens "
                f"behind trending Solana pools; median "
                f"<b>{c['median_multiple']}x</b> FDV/liquidity "
                f"(p25 {c['p25_multiple']}x – p75 {c['p75_multiple']}x) "
                f"implies FDV <b>{agent.usd(c['implied_fdv_band_usd'][0])} – "
                f"{agent.usd(c['implied_fdv_band_usd'][1])}</b> "
                f"(median {agent.usd(c['implied_fdv_median_usd'])}) vs actual "
                f"<b>{agent.usd(c['actual_fdv_usd'])}</b>. Comparables are "
                "shown for scale and are not scored.</p>")
    src_list = "".join(f"<li><code>{html.escape(x)}</code></li>" for x in sources)
    eps = "".join(f"<li><code>GET {html.escape(e)}</code></li>" for e in m.endpoints)
    explorer = f"https://explorer.solana.com/address/{html.escape(m.mint)}"
    return (
        f"<article class=card><div class=card-top><div class=head><div>"
        f"<h2>{html.escape(m.name)} <span style='color:#b9c6b4'>"
        f"({html.escape(m.symbol)})</span></h2>"
        f"<div class=mint>{html.escape(m.mint)} · Solana · "
        f"<a href='{explorer}' rel=noopener>Solana Explorer</a></div>"
        f"<div class='stamp {cls}'>{label}</div>"
        f"<p style='color:#cdd8c8;margin:0'>{html.escape(m.verdict)}. "
        "Risk points are itemised below and re-add by hand to the total. "
        "Research tooling, not investment advice.</p>"
        f"<div class=counts>{count_chips}"
        f"<span class=count>{len(m.checks)} checks</span></div></div>"
        f"<div class=score><div class=n>{m.risk_score}<small>/100</small></div>"
        "<div class=l>Risk score · lower is safer</div></div></div></div>"
        f"<div class=body>{breakdown}"
        f"<h3>Structural checks</h3><table>{checks}</table>"
        f"<h3>Facts</h3><table>{facts}</table>"
        "<p><small>Bracketed numbers cite the exact CoinGecko endpoint and "
        "field — full list under Sources.</small></p>"
        f"{comp}{unv}"
        f"<details><summary>Sources &amp; endpoints ({len(sources)} citations, "
        f"{len(m.endpoints)} endpoints)</summary><ol>{src_list}</ol>"
        f"<p><b>Endpoints called</b></p><ul>{eps}</ul></details>"
        "<p><small>Data: CoinGecko API (coingecko.com/en/api), attributed "
        "per CoinGecko brand guidelines.</small></p></div></article>")


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if argv:
            if argv[0] != "--live":
                print("Error: usage: python3 src/dashboard.py [--live MINT ...]",
                      file=sys.stderr)
                return 2
            mints = list(dict.fromkeys(
                agent.validate_address(a, "mint") for a in argv[1:]))
            if len(mints) > 20:
                print("Error: --live accepts at most 20 mints.", file=sys.stderr)
                return 2
            if not mints:
                print("Error: --live needs at least one mint, e.g. "
                      "python3 src/dashboard.py --live <MINT> [...]", file=sys.stderr)
                return 2
            cg, sample = agent.CoinGecko(), False
            cg.require_key()
        else:
            cg, sample = agent.FixtureCoinGecko(), True
            try:
                fixtures = json.loads((agent.FIXTURES / "token_market.json").read_text())
            except (OSError, ValueError) as e:
                raise agent.ScoutError(
                    f"demo fixtures are missing or unreadable ({e}). "
                    "Restore the fixtures/ directory from the repo.") from None
            mints = list(fixtures) if isinstance(fixtures, dict) else []
            if not mints:
                raise agent.ScoutError("demo fixtures are empty. "
                                       "Restore fixtures/ from the repo.")
        memos = [agent.build_memo(cg, m, sample=sample) for m in mints]
    except agent.ScoutError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except BrokenPipeError:
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    banner = ("SAMPLE DATA — demo fixtures, not live market data"
              if sample else "Live CoinGecko data")
    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    print("<!doctype html><meta charset=utf-8>"
          "<meta name=viewport content='width=device-width,initial-scale=1'>"
          f"<title>LongTail Scout</title><style>{CSS}</style><div class=wrap>"
          "<h1>LongTail Scout — Solana token due-diligence agent</h1>"
          f"<p class=sub>{banner} · generated {stamp}. Grounded memos: every number "
          "cites its CoinGecko endpoint and field; anything unfetchable is listed, "
          "never guessed.</p>"
          f"<div class=grid>{''.join(card(m) for m in memos)}</div></div>"
          "<footer>Read-only research tooling — never signs, never trades. "
          "Data: CoinGecko API (https://www.coingecko.com/en/api).</footer>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
