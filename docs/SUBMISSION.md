# LongTail Scout — submission package (sumo submits from his own account)

- **Track:** AI Agents only — one project, one track. Built from scratch during the 1–15 Dec 2026 hackathon window; no pre-existing project.
- **Deadline:** 15 Dec 2026, 23:59 UTC (= 16 Dec 06:59 WIB).
  **Internal target: submit 15 Dec by 18:00 WIB** — do not ride the deadline.
- **Repo:** https://github.com/zhulan1011-stack/longtail-scout (public; push approved by sumo).
- **Live demo:** https://zhulan1011-stack.github.io/longtail-scout/web/ (GitHub Pages, deployed by `.github/workflows/pages.yml` on push).
- **Video:** 2:04 with voiceover, real demo UI: https://x.com/Hendra_zhu93/status/2132729472747278635 **Payout:** sumo's own Solana wallet (see reminder below).

---

## What judges should click first (in this order)

1. **Live demo** (https://zhulan1011-stack.github.io/longtail-scout/web/) → *Demo samples* tab: full SOL / JUP /
   BONK / USDC memos, no key, 10 seconds to the first verdict.
2. **README verdict table + screenshots** — real 11 Dec scores, methodology.
3. **`python3 src/agent.py demo`** — full pipeline, no key, no network
   (SAMPLE healthy 0/100 vs risky 100/100).
4. **Live analyzer with their own key** (web) or
   `python3 src/agent.py memo <MINT>` (CLI) — any Solana mint they choose.
5. **`scan`** — the autonomous mode: it finds new pools itself.
6. **Labelled separation study** (`examples/backtest-2026-12-12.md`) — 13
   confirmed rugs vs 18 established survivors, AUC 0.84 after the fix it
   exposed, limits stated in the same breath.
7. **Scoring methodology + limitations** in the README — every threshold and
   point value, and what the score does *not* claim.

---

## Submission title + description (paste into the Superteam form)

**Title:**
LongTail Scout — Solana token due-diligence agent where every number cites its CoinGecko endpoint

**Description:**

Paste a Solana mint and LongTail Scout writes a due-diligence memo it cannot
fake: every figure cites the exact CoinGecko endpoint and field it came from,
and anything it could not fetch is listed under "Could not verify" — never
guessed.

What it does:

- **Memo mode** — price, FDV, market cap, volume, pool liquidity, GT Score,
  mint/freeze authority, honeypot flag, developer holding and top-10 holder
  concentration, scored as transparent, itemised risk points (0–100, lower
  is safer) that re-add by hand to the total. Verdict: AVOID / WATCH /
  RESEARCH. Missing data becomes UNKNOWN + uncertainty points, never a
  silent PASS.
- **Calibrated comparables** — peers are the tokens behind trending Solana
  pools; the memo publishes the market's own FDV/liquidity multiples (median,
  p25–p75) and the FDV band they imply for this token, with an explicit
  caveat for large-cap / CEX-heavy tokens.
- **Autonomous scan** — screens new Solana pools behind a liquidity gate,
  memos the survivors, ranks safest-first. No input needed.
- **Wallet exposure** — read-only balance report flagging unvalued
  look-alike tokens.
- **Interactive web dashboard** — scan many coins into one table (token icon,
  ticker, verdict, price, risk, safest-first), tap a row for the full memo.
  Bundled real sample memos need no key; the live analyzer runs in the
  visitor's browser with their own CoinGecko key (sessionStorage only, sent
  only to CoinGecko, no backend). CLI `compare` does the same for up to 20
  mints, and every memo links out to Solana Explorer.

- **Verified on-chain** — CoinGecko's mint/freeze authority flags are
  cross-checked against the mint account itself via Solana RPC
  (`getAccountInfo`, slot cited): AGREE / MISMATCH (+15, flagged loudly) /
  UNKNOWN (RPC unreachable, never a silent PASS).
- **MCP server** — other agents can call it: `analyze_token`,
  `compare_tokens`, `scan_new_pools`, `wallet_report` over stdio, same
  cited memos, key from environment only.

CoinGecko API drives every market/token check: token market + top pools,
token info, top holders, trending pools, new pools and wallet balances (full
table in the README). Solana RPC is used only to independently verify
mint/freeze authority against the mint account itself; it supplies no market
figures. Solana-native checks throughout
(mint/freeze authority, SPL holder concentration, DEX reserves).
Read-only by design: it never signs, never trades, never moves funds.
Python 3.11+ standard library only — judges can run the labelled SAMPLE demo
with no key and no network, then live mode with their own key in `.env`.
88 unit tests + CI (Python 3.11/3.12, ruff).

Live-verified 11 Dec 2026 on real tokens: SOL 10/100 RESEARCH, JUP 22
RESEARCH, BONK 29 WATCH (thin DEX reserves vs FDV), USDC 32 WATCH (issuer
authority flagged as a trust assumption, not scored like a memecoin), plus
autonomous memos for brand-new pools. We also ran a labelled separation
study on 12 Dec: 13 confirmed rug pulls vs 18 established survivors. It
exposed a real hole (missing liquidity data let dead tokens pass), we fixed
it, and the same set then separated at AUC 0.84 with all 13 rugs in AVOID.
That is a post-outcome, in-sample study, not a predictive backtest — the
score is a transparent heuristic screen, not calibrated probabilities and
not financial advice. Methodology, the study, and the limitations are all
documented in the README.

Links to paste: repo https://github.com/zhulan1011-stack/longtail-scout ·
live demo https://zhulan1011-stack.github.io/longtail-scout/web/ · video https://x.com/Hendra_zhu93/status/2132729472747278635

---

## Track fit

- **AI Agents (the only track entered):** an autonomous agent loop — gather (6 CoinGecko
  endpoints) → check (structural rules) → compare (peer multiples) → write a
  grounded memo; `scan` mode runs it with no human input at all. Grounded-by-
  construction output (per-figure citations, explicit unknowns) is the
  differentiator vs. LLM-vibes token summaries.
This project is entered in the AI Agents track only.

---

## Video script (≤3:00, shot by shot)

Prep before recording: terminal font ≥16pt, dark theme, repo folder open,
`.env` already filled but **never shown on screen**, browser tab with the
live demo (or local `web/index.html`) open, notifications off. Record 1080p.
Voiceover or burned-in captions — captions alone are acceptable.

| Time | Screen (exact) | Say / caption |
|---|---|---|
| 0:00–0:15 | Live demo dashboard table (icon, ticker, verdict, price, risk; SOL 10 / BONK 29 visible) | "Hundreds of new Solana tokens launch daily. Most analysis invents its numbers. LongTail Scout can't — every figure cites its CoinGecko endpoint." |
| 0:15–0:35 | Tap the BONK row → full memo opens; scroll facts → checks → sources | "One dashboard, safest-first. Tap a coin for its memo. Real CoinGecko data: BONK, WATCH, 29 out of 100 — and here is exactly which checks added those points." |
| 0:35–0:55 | Terminal: `python3 src/agent.py demo` | "No key, no network: the full pipeline on labelled sample fixtures. Healthy token, 0. Risky token, 100 — live mint and freeze authority, thin liquidity, concentrated holders." |
| 0:55–1:35 | Terminal: `python3 src/agent.py memo DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` (BONK, live) | "Live, with my CoinGecko key. Price, FDV, liquidity, GT Score — each with its source field. Comparables: trending Solana peers trade at a median 13.7× FDV-to-liquidity; BONK's band implies far less than its FDV, with the large-cap caveat stated. Honeypot: not reported — so it says 'could not verify', not 'safe'." |
| 1:35–1:55 | Terminal: `python3 src/agent.py scan --min-liquidity 10000 --pages 2 --limit 5` | "Autonomous mode: it screens brand-new Solana pools itself, memos the survivors, ranks safest-first. No input from me." |
| 1:55–2:05 | Memo "Verified on-chain" line + MCP tools/list in a client | "Authority flags are verified against the chain itself via Solana RPC — AGREE, MISMATCH or UNKNOWN, never a silent pass. And other agents can call it over MCP." |
| 2:05–2:25 | Web live analyzer: paste 2–3 mints + key (key field masked/blurred), run, rows land in the dashboard table | "Same engine in the browser, many coins at once, with the visitor's own key — kept in the tab, sent only to CoinGecko. Read-only: it never signs, never trades." |
| 2:25–2:50 | README separation study, then limitations | "We tested the score against 13 confirmed rugs and 18 survivors. It found a hole, we fixed it, AUC 0.84 — and we say plainly: post-outcome study, heuristic score, not a probability, not financial advice." |
| 2:50–3:00 | Repo page + live-demo link on screen | "LongTail Scout — built for the CoinGecko × Superteam Long Tail hackathon. Links in the submission. Data: CoinGecko API." |

Timing discipline: rehearse once with a timer; if over, shorten the
0:55–1:35 live-memo scrolling and the scan beat, never the hook, the
dashboard tap-through, or the separation-study honesty beat. Export ≤3:00
exactly; check the file duration before upload. The 12 Dec video draft
predates the dashboard and the study — do not submit it as-is.

**Fallback screen-record plan** (if live API / network / recording fails):
1. *Plan B — phone only:* screen-record the live demo on the phone (samples
   tab + one live analysis), narrate or caption over it; terminal shots
   replaced by the README ledger images (`assets/screenshot-*.svg`; the
   local PNG originals also work for upload).
2. *Plan C — no live calls:* slideshow of `assets/screenshot-verdict-ledger.svg`,
   `screenshot-live-bonk-memo.svg` and `screenshot-demo-terminal.svg`
   (local PNG/GIF originals are kept as provenance if a raster is needed)
   with voiceover; say on camera that live memos
   are captured examples dated 11 Dec (they are labelled that way in-repo).
   Never present a captured memo as a live run.

---

## X posts (sumo posts from his account; ≤280 chars each, no hype lies)

**Progress post (post now, attach the local
`assets/screenshot-verdict-ledger.png`; 278/280 characters,
literal count — X shortens URLs further):**

> Building LongTail Scout for @coingecko_api × @superteam Long Tail 🦎 Solana mint in → memo citing each CoinGecko endpoint. SOL 10 RESEARCH, BONK 29 WATCH (11 Dec). Demo https://zhulan1011-stack.github.io/longtail-scout/web/ Repo https://github.com/zhulan1011-stack/longtail-scout

**Launch post (at submission, attach the video; 279/280 characters,
literal count — if a video URL is added to the text, recount and trim):**

> LongTail Scout is live for @coingecko_api × @superteam Long Tail 🦎 Paste a Solana mint → grounded memo, every figure cites its endpoint — or let it scan new pools. Demo https://zhulan1011-stack.github.io/longtail-scout/web/ Repo https://github.com/zhulan1011-stack/longtail-scout

Rules: scores quoted are the dated 11 Dec captures — if re-run live numbers
differ on posting day, update the numbers or keep the date in the post.
Never claim returns, safety, or "AI predicts". Tag only
`@coingecko_api` and `@superteam` as the organisers requested.

---

## Pre-submit checklist (with dates)

**13 Dec — repo goes public (push approved by sumo)**
- [ ] Push public repo https://github.com/zhulan1011-stack/longtail-scout
- [ ] Verify no secrets: `git check-ignore .env` passes, `git status` shows
      no `.env`, grep the tree for the key pattern — must be clean
- [ ] GitHub Pages deploys automatically via `.github/workflows/pages.yml`
      (`configure-pages` with `enablement: true`); open https://zhulan1011-stack.github.io/longtail-scout/web/ in a fresh
      browser/phone; confirm samples load and live analysis works with a key
- [x] Take true browser screenshots of `web/index.html`; added to README /
      submission gallery alongside the rendered assets
- [ ] Confirm CI is green on the pushed repo (badge resolves)

**14 Dec — video + posts**
- [ ] Record video per script above (≤3:00), upload, paste link here + form
- [ ] Post the X progress post (or launch post if submission is ready)
- [ ] Final read of submission text; paste `[VIDEO URL]` (repo + demo links already filled above)

**15 Dec — submit**
- [ ] **Payout wallet:** sumo's own Solana wallet address set in the
      Superteam profile — re-read it character by character before saving;
      it must be a wallet sumo controls (prizes are paid there)
- [ ] Superteam profile complete; submission form filled from the text above
- [ ] **Submit by 18:00 WIB internal target** (hard deadline 23:59 UTC =
      16 Dec 06:59 WIB); screenshot the confirmation
- [ ] Post the X launch post with repo + video links
- [ ] Do not push breaking changes after submitting; bugfixes only, and
      re-verify the demo link after any push

**Never:** commit `.env` or any API key · show the key on video/screens ·
present SAMPLE/captured data as live · promise returns or safety.
