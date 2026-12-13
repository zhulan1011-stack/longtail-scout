# Assets — provenance (honest labelling)

The build VM has no browser (no Chromium/Playwright), so these images are
**rendered from real outputs**, not browser screenshots. Each image states
its source in its footer. The **SVG files are the published-repo versions**
(pure vector shapes/text, no embedded raster, no external references); the
original PIL-rendered **PNG/GIF files are kept locally only** as provenance
and are not pushed. A true browser capture of
[`../web/index.html`](../web/index.html) should join/replace them once the
GitHub Pages demo is live (see `docs/SUBMISSION.md` checklist, 13 Dec).

| File | What it shows | Source of every number |
|---|---|---|
| `logo.svg` | LongTail Scout logo | Extracted verbatim from the inline SVG in `web/index.html` (`xmlns` added for standalone use) |
| `screenshot-verdict-ledger.svg` | **Repo version:** research-ledger verdict sheet SOL 10 / JUP 22 / BONK 29 / USDC 32 | Vector recreation from `examples/live-{sol,jup,bonk,usdc}.json` (real data, 11 Dec 2026 snapshot — not current prices) |
| `screenshot-live-bonk-memo.svg` | **Repo version:** live BONK memo WATCH 29/100, itemised checks, Verified on-chain AGREE | Vector recreation from `examples/live-bonk-rpc-2026-12-12.md` (real CoinGecko + Solana RPC data, 12 Dec 2026) |
| `screenshot-demo-terminal.svg` | **Repo version:** terminal excerpt, SAMPLE healthy 0/100 RESEARCH, risky 100/100 AVOID | Vector recreation of `python3 src/agent.py demo` excerpt lines (SAMPLE fixtures, not live data); full output in `examples/demo-output.md` |
| `screenshot-demo-terminal.png` (local only) | Terminal excerpt: SAMPLE healthy 0/100 RESEARCH, risky 100/100 AVOID | Verbatim lines of a fresh `python3 src/agent.py demo` run (SAMPLE fixtures, not live data); full output in `examples/demo-output.md` |
| `screenshot-live-bonk-memo.png` (local only) | Live BONK memo: WATCH 29/100, itemised checks incl. on-chain authority verification | Verbatim lines of `examples/live-bonk-rpc-2026-12-12.md` (real CoinGecko + Solana RPC data captured 12 Dec 2026, incl. Verified on-chain AGREE line) |
| `screenshot-verdict-ledger.png` (local only) | Research-ledger verdict sheet SOL 10 / JUP 22 / BONK 29 / USDC 32 (current identity) | Generated from `examples/live-{sol,jup,bonk,usdc}.json` (real data, 11 Dec 2026 snapshot — not current prices) |
| `screenshot-verdict-cards.png` (local only) | Verdict cards SOL 10 / JUP 22 / BONK 29 / USDC 32 | Generated from `examples/live-{sol,jup,bonk,usdc}.json` (real data, 11 Dec 2026 snapshot — not current prices) |
| `demo-verdicts.gif` (local only) | 4-frame cycle of the same verdict cards (1.4 s/frame) | Same captured JSON as above |

Current identity is the research ledger (sage paper `#e9ede4`, panel
`#f6f7f1`, pine ink `#1d2b23`, pine accent `#17663f`), which the SVG repo
versions follow; the older verdict-cards PNG/GIF predate it and are kept
locally only as captured-data provenance. Data: CoinGecko API. Research tooling, not
investment advice.
