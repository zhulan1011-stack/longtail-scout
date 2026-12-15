# Assets — provenance (honest labelling)

The `demo-*.png` images are **real browser screenshots of the live demo**
(`../web/index.html`, the same file GitHub Pages serves), captured headlessly
in Chromium at 1280px wide on 15 Dec 2026. The verdicts inside them are the
bundled sample memos — real CoinGecko data captured 11 Dec 2026, labelled
SAMPLE in the UI, not current prices. No API key appears in any screenshot.

The older `screenshot-*.svg` ledger images are vector recreations rendered
from the same captured outputs, kept as provenance; the PIL-rendered
PNG/GIF versions are likewise kept in-repo as captured-data provenance.
Each image's source is listed below.

| File | What it shows | Source of every number |
|---|---|---|
| `logo.svg` | LongTail Scout logo | Extracted verbatim from the inline SVG in `web/index.html` (`xmlns` added for standalone use) |
| `demo-analyzer-samples.png` | **Real browser screenshot:** live demo analyzer, Demo samples tab, sample verdicts SOL 10 / JUP 22 / BONK 29 / USDC 32 | Chromium capture of `../web/index.html` 15 Dec 2026; sample data captured 11 Dec 2026 |
| `demo-bonk-memo.png` | **Real browser screenshot:** BONK sample memo open, WATCH 29/100, itemised checks | Chromium capture of `../web/index.html` 15 Dec 2026; sample data captured 11 Dec 2026 |
| `demo-methodology.png` | **Real browser screenshot:** Methodology & limits, AUC 0.75 → 0.84 with post-outcome/in-sample caveat | Chromium capture of `../web/index.html` 15 Dec 2026 (cropped from full-page capture) |
| `screenshot-verdict-ledger.svg` | **Repo version:** research-ledger verdict sheet SOL 10 / JUP 22 / BONK 29 / USDC 32 | Vector recreation from `examples/live-{sol,jup,bonk,usdc}.json` (real data, 11 Dec 2026 snapshot — not current prices) |
| `screenshot-live-bonk-memo.svg` | **Repo version:** live BONK memo WATCH 29/100, itemised checks, Verified on-chain AGREE | Vector recreation from `examples/live-bonk-rpc-2026-12-12.md` (real CoinGecko + Solana RPC data, 12 Dec 2026) |
| `screenshot-demo-terminal.svg` | **Repo version:** terminal excerpt, SAMPLE healthy 0/100 RESEARCH, risky 100/100 AVOID | Vector recreation of `python3 src/agent.py demo` excerpt lines (SAMPLE fixtures, not live data); full output in `examples/demo-output.md` |
| `screenshot-demo-terminal.png` (provenance) | Terminal excerpt: SAMPLE healthy 0/100 RESEARCH, risky 100/100 AVOID | Verbatim lines of a fresh `python3 src/agent.py demo` run (SAMPLE fixtures, not live data); full output in `examples/demo-output.md` |
| `screenshot-live-bonk-memo.png` (provenance) | Live BONK memo: WATCH 29/100, itemised checks incl. on-chain authority verification | Verbatim lines of `examples/live-bonk-rpc-2026-12-12.md` (real CoinGecko + Solana RPC data captured 12 Dec 2026, incl. Verified on-chain AGREE line) |
| `screenshot-verdict-ledger.png` (provenance) | Research-ledger verdict sheet SOL 10 / JUP 22 / BONK 29 / USDC 32 (current identity) | Generated from `examples/live-{sol,jup,bonk,usdc}.json` (real data, 11 Dec 2026 snapshot — not current prices) |
| `screenshot-verdict-cards.png` (provenance) | Verdict cards SOL 10 / JUP 22 / BONK 29 / USDC 32 | Generated from `examples/live-{sol,jup,bonk,usdc}.json` (real data, 11 Dec 2026 snapshot — not current prices) |
| `demo-verdicts.gif` (provenance) | 4-frame cycle of the same verdict cards (1.4 s/frame) | Same captured JSON as above |

Current identity is the research ledger (sage paper `#e9ede4`, panel
`#f6f7f1`, pine ink `#1d2b23`, pine accent `#17663f`), which the SVG repo
versions follow; the older verdict-cards PNG/GIF predate it and are kept as captured-data provenance. Data: CoinGecko API. Research tooling, not
investment advice.
