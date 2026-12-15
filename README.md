<div align="center">

<img src="assets/logo.svg" alt="LongTail Scout logo" width="84" height="84">

# LongTail Scout

### A Solana token due-diligence agent that cannot invent its numbers.

Paste a Solana mint. Get a short due-diligence memo where **every figure cites
the exact CoinGecko endpoint and field it came from** — and anything that
could not be fetched is listed under **“Could not verify”**, never guessed.

[![CI](https://github.com/zhulan1011-stack/longtail-scout/actions/workflows/ci.yml/badge.svg)](https://github.com/zhulan1011-stack/longtail-scout/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-17663f.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-1d2b23.svg)](https://www.python.org/)
[![Dependencies: none](https://img.shields.io/badge/dependencies-stdlib%20only-8a5d0e.svg)](pyproject.toml)
[![Tests: 88](https://img.shields.io/badge/tests-88%20passing-17663f.svg)](tests/test_agent.py)

**[Live demo](https://zhulan1011-stack.github.io/longtail-scout/web/)** ·
[Quickstart](#quickstart) · [Scoring methodology](#scoring-methodology) ·
[How CoinGecko API is used](#how-coingecko-api-is-used) ·
[How Solana is used](#how-solana-is-used)

> The live demo is deployed from this repo by the Pages workflow
> ([`.github/workflows/pages.yml`](.github/workflows/pages.yml)). You can also
> open [`web/index.html`](web/index.html) locally — it is a single
> self-contained file with bundled sample verdicts (no key needed) and a live
> analyzer that uses **your own** CoinGecko key, in your browser only.

Built from scratch during the **CoinGecko API × Superteam “Long Tail”
hackathon** window (1–15 Dec 2026) for the **AI Agents track only** — one
project, one track; no pre-existing project was entered.
Read-only by design: **it never signs, never trades, never moves funds.**

</div>

![LongTail Scout live demo: token analyzer and sample verdicts SOL 10, JUP 22, BONK 29, USDC 32](assets/demo-analyzer-samples.png)

<sub>Real browser screenshot of the [live demo](https://zhulan1011-stack.github.io/longtail-scout/web/)
(`web/index.html`), Demo samples tab. Sample verdicts are real CoinGecko data
captured 11 Dec 2026 — a dated snapshot, not current prices. See
[Screenshot provenance](#screenshot-provenance).</sub>

## The 10-second pitch

Hundreds of new Solana tokens launch every day, and most “analysis” of them
is vibes with invented numbers. LongTail Scout is the opposite: a small,
deterministic agent whose every claim is grounded in a named CoinGecko field.

- **Grounded by construction** — each fact in the memo carries its endpoint +
  field citation; the memo ends with the full list of endpoints used.
- **Transparent risk score** — structural checks add itemised risk points
  (0–100, lower is safer) that re-add by hand to the total. No black box.
- **Calibrated comparables** — the token is priced against what the market
  itself pays for trending Solana peers (FDV/liquidity multiples, median and
  p25–p75 band), not against our opinion.
- **Honest about gaps** — missing data becomes `UNKNOWN` + uncertainty points
  + a “Could not verify” entry. It never silently passes what it did not see.
- **Shortlist mode** — `compare` memos up to 20 mints with one client
  (trending peers cached) and ranks them safest-first in one table.
- **Autonomous mode** — `scan` screens brand-new Solana pools behind a
  liquidity gate and memos the survivors, ranked safest-first, with no input.
- **Zero install** — Python 3.11+ standard library only; the labelled SAMPLE
  demo runs with no key and no network. The web dashboard is one HTML file.

## Real verdicts (live, 11 Dec 2026)

Captured against the real CoinGecko API with an Analyst key; full memos in
[`examples/`](examples/). A snapshot for judging — re-run live for today’s
numbers.

| Token | Price | FDV | GT Score | Risk | Verdict | Why (itemised points) |
|---|---:|---:|---:|---:|---|---|
| SOL (Wrapped SOL) | $58.07 | $815.11M | 90/100 | **10/100** | RESEARCH | Top-10 concentration +10; everything else PASS |
| JUP (Jupiter) | $0.1942 | $1.33B | 90/100 | **22/100** | RESEARCH | Liquidity vs FDV +12, top-10 +10 |
| BONK (Bonk) | $0.000001871 | $164.62M | 59/100 | **29/100** | WATCH | Thin DEX reserves vs FDV +12, GT band +7, top-10 +10 |
| USDC (USD Coin) | $1.00 | $8.38B | 79/100 | **32/100** | WATCH | Issuer mint/freeze flagged as trust assumption +5/+5, liquidity ratio +12, top-10 +10 |

Also live-verified that day: an autonomous `scan` that found and memoed
brand-new pools (risk 5/100 each), and a read-only `wallet` exposure report.
See [`examples/live-scan.md`](examples/live-scan.md) and
[`examples/live-wallet.md`](examples/live-wallet.md).

![LongTail Scout demo showing the BONK memo: WATCH 29/100 with itemised risk checks](assets/demo-bonk-memo.png)

<sub>Real browser screenshot of the live demo with the BONK sample memo open
(real CoinGecko data captured 11 Dec 2026). The 12 Dec capture with Solana RPC
authority verification is in
[`examples/live-bonk-rpc-2026-12-12.md`](examples/live-bonk-rpc-2026-12-12.md).</sub>

## Judges: 60-second verification

```bash
sh scripts/verify.sh     # 88 tests + full no-key demo pipeline, no network
python3 src/agent.py demo
```

Then open [`web/index.html`](web/index.html) and tap a sample verdict.
Live paths below use your own CoinGecko key.

## Quickstart

### 1. Demo — no key, no network (judges: start here)

```bash
python3 src/agent.py demo
```

Runs the full pipeline on clearly-labelled SAMPLE fixtures: a healthy token
scoring **0/100 RESEARCH** and a risky one scoring **100/100 AVOID**, so both
ends of the scale are visible in one run. Output:
[`examples/demo-output.md`](examples/demo-output.md).

![LongTail Scout demo methodology and limits section](assets/demo-methodology.png)

<sub>Real browser screenshot of the live demo's Methodology & limits section,
including the separation-study AUC before/after the missing-data fix
(0.75 → 0.84, post-outcome and in-sample — not a predictive backtest).</sub>

### 2. Live CLI — with your CoinGecko key

```bash
cp .env.example .env        # put YOUR key in .env (never commit it)
python3 src/agent.py memo DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263   # BONK
python3 src/agent.py scan --min-liquidity 10000 --pages 2 --limit 5       # autonomous
python3 src/agent.py compare <MINT> <MINT> <MINT>                       # shortlist, safest first
python3 src/agent.py wallet <SOLANA_WALLET_ADDRESS>                       # read-only
python3 src/agent.py memo <MINT> --out out/memo   # also writes .md + .json
```

- Analyst/hackathon keys: `COINGECKO_API_TYPE=pro` (default).
  Free Demo keys: `COINGECKO_API_TYPE=demo`. See [`.env.example`](.env.example).
- A memo takes ~2 s and 4 API calls (trending peers are cached per process,
  so `scan` reuses them). HTTP 429/5xx and network errors are retried with
  backoff; every failure surfaces as a human-readable message + exit 1 —
  never a traceback, never a guessed number.
- Mint/wallet inputs are validated as base58 Solana addresses (32–44 chars)
  before any API call.

### 3. Web dashboard — interactive, single file

Open [`web/index.html`](web/index.html) in any browser (or the
[live demo](https://zhulan1011-stack.github.io/longtail-scout/web/), deployed
by the Pages workflow on push):

- **Demo samples tab** — full memos for SOL / JUP / BONK / USDC from real
  CoinGecko data captured 11 Dec 2026, labelled SAMPLE. No key needed.
- **Live analysis tab** — paste up to 20 Solana mints (one per line) plus
  **your own** CoinGecko key, or press **Scan new pools** to screen fresh
  pools automatically. Coins scan live into one dashboard table (token
  icon + ticker, verdict, price, risk), ranked safest-first; tap a row
  for that coin's full detail memo. The key is kept only in that tab’s
  `sessionStorage` (cleared when the tab closes) and sent only to
  CoinGecko as the auth header. There is no backend and no analytics;
  nothing is sent to us.
- Risk gauge, itemised checks, comparables band, copy-as-Markdown and
  download-JSON included.

A static HTML rendering of CLI memos is also available:

```bash
python3 src/dashboard.py > examples/dashboard.html                    # SAMPLE
python3 src/dashboard.py --live <MINT> <MINT> > examples/dashboard-live.html
```

## How CoinGecko API is used

CoinGecko onchain data drives every market/token check and number in the
memo. Six endpoints, all Solana-scoped. The one non-CoinGecko input is Solana
RPC, used only to independently verify mint/freeze authority against the
mint account itself (see [How Solana is used](#how-solana-is-used)) — it never
supplies market figures:

| Need | Endpoint | Fields that drive the memo |
|---|---|---|
| Price, FDV, market cap, volume, pool liquidity | `GET /onchain/networks/solana/tokens/{mint}?include=top_pools` | `price_usd`, `fdv_usd`, `market_cap_usd`, `volume_usd.h24`, `total_reserve_in_usd`, top pools’ `reserve_in_usd`, `price_change_percentage.h24` |
| GT Score, authorities, honeypot, dev holding, holders | `GET /onchain/networks/solana/tokens/{mint}/info` | `gt_score`, `mint_authority`, `freeze_authority`, `is_honeypot`, `developer_holding_percentage`, `holders.count`, `holders.distribution_percentage.top_10` |
| Holder concentration | `GET /onchain/networks/solana/tokens/{mint}/top_holders` | top-10 `percentage` sum, wallet `label`s (pool/exchange) |
| Comparables peer set | `GET /onchain/networks/solana/trending_pools` | peers’ `fdv_usd` ÷ `reserve_in_usd` multiples |
| Autonomous new-pool screening | `GET /onchain/networks/solana/new_pools?page={n}` | `reserve_in_usd` gate, base-token mint |
| Wallet exposure | `GET /onchain/wallets/{address}/balances?networks=solana` | `balances[]` (`symbol`, `balance`, `value_usd`, `h24_price_change_percentage`), `total_value_usd` |

Auth: `x-cg-pro-api-key` against `pro-api.coingecko.com` (Analyst/hackathon
key), or `x-cg-demo-api-key` against `api.coingecko.com` for a free Demo key.
The same client logic runs in the CLI (`src/agent.py`) and in the browser
(`web/index.html`, visitor’s own key).

**Live-API findings baked into the parsers** (verified 11 Dec 2026):
authority fields are the strings `"yes"`/`"no"` — both truthy in Python, the
exact bug a tri-state parser now prevents; 24h price change lives on pools,
not the token object; wallet rows use `h24_price_change_percentage`;
`total_reserve_in_usd`, `is_honeypot`, `developer_holding_percentage` and
holder distribution are available on token info. The API is treated as
untrusted input: wrong types, string numbers, missing fields and non-finite
values degrade to `UNKNOWN`, never to a crash or a guessed PASS.

Data is attributed to CoinGecko wherever it is shown (memo footer, dashboard,
this README).

## How Solana is used

Solana is the chain under analysis end to end:

- Every endpoint is scoped to `network=solana`; inputs are validated as
  base58 Solana mints/addresses.
- Checks are Solana-native: **mint authority** (can supply be inflated?),
  **freeze authority** (can balances be frozen?), SPL top-10 holder
  concentration, and DEX pool reserves vs FDV (exit depth).
- `scan` watches **new Solana pools** autonomously; `wallet` reads Solana
  wallet balances (native SOL included) and flags unvalued look-alike tokens.
- Regulated-stablecoin mints (USDC/USDT) get issuer-authority treatment:
  flagged as a trust assumption (+5 each), not scored like a memecoin.
- **Independent on-chain verification:** every live memo cross-checks
  CoinGecko's mint/freeze authority flags against the mint account itself
  via Solana RPC `getAccountInfo` (jsonParsed; SPL Token and Token-2022
  detected, slot cited). Outcomes are only **AGREE / MISMATCH / UNKNOWN** —
  a contradiction adds +15 risk points and is flagged loudly; an
  unreachable RPC is UNKNOWN at 0 points, never a silent PASS. Set
  `SOLANA_RPC_URL` to use your own endpoint; `--no-rpc` skips it.
- Read-only by design: no signing, no trading, no fund movement, no wallet
  connection — in the CLI, MCP server and web dashboard alike.

## MCP server (call it from your agent)

LongTail Scout is also an MCP server (stdio, stdlib only), so Claude,
Cursor or any MCP client can call the same cited memos:

```json
{
  "mcpServers": {
    "longtail-scout": {
      "command": "python3",
      "args": ["/path/to/longtail-scout/src/mcp_server.py"],
      "env": { "COINGECKO_API_KEY": "your-key-here" }
    }
  }
}
```

Tools: `analyze_token(mint)`, `compare_tokens(mints[])` (≤20,
safest-first), `scan_new_pools(min_liquidity, pages, limit)`,
`wallet_report(wallet)`. The key comes from the environment / `.env`
only — never a tool argument, never in tool output.

## Architecture

```mermaid
flowchart LR
    subgraph Inputs
        CLI["CLI<br/>demo, memo, compare, scan, wallet"]
        WEB["web/index.html<br/>samples + visitor-key analyzer"]
    end
    subgraph Agent["src/agent.py (stdlib only)"]
        CLIENT["CoinGecko client<br/>auth · retry/backoff · call audit trail"]
        PARSE["Defensive parsers<br/>tri-state flags · UNKNOWN, never guessed"]
        CHECKS["Structural checks<br/>itemised risk points"]
        COMPS["Calibrated comparables<br/>trending-peer FDV/liquidity band"]
        MEMO["Memo model<br/>facts + citations · verdict · could-not-verify"]
    end
    FIX["fixtures/<br/>SAMPLE API-shaped responses"]
    CG["CoinGecko API<br/>6 Solana onchain endpoints"]
    OUT["Markdown memo · JSON · HTML dashboard"]

    CLI --> CLIENT
    WEB -->|"visitor's own key,<br/>browser → CoinGecko only"| CG
    CLIENT --> CG
    CLIENT -.->|"demo mode"| FIX
    CLIENT --> PARSE --> CHECKS --> MEMO
    PARSE --> COMPS --> MEMO
    MEMO --> OUT
```

| Module | Role |
|---|---|
| [`src/agent.py`](src/agent.py) | The agent: CoinGecko client, defensive parsers, checks, comparables, memo rendering (Markdown/JSON), `scan`, `wallet`, CLI with human-readable errors |
| [`src/dashboard.py`](src/dashboard.py) | Self-contained static HTML rendering of memos (SAMPLE by default, `--live` for real mints) |
| [`web/index.html`](web/index.html) | Interactive single-file dashboard: bundled 11 Dec sample memos + live analyzer using the visitor’s own key (`sessionStorage` only) |
| [`fixtures/`](fixtures/) | SAMPLE API-shaped responses powering demo mode (fictional tokens, labelled SAMPLE everywhere) |
| [`tests/`](tests/) | 88 stdlib `unittest` tests: parsers, scoring, UNKNOWN degradation, comparables, RPC verification, MCP wrapper, web parity, error paths |
| [`src/mcp_server.py`](src/mcp_server.py) | Thin MCP stdio wrapper: `analyze_token`, `compare_tokens`, `scan_new_pools`, `wallet_report` — same cited memos, key from env only |
| [`examples/`](examples/) | Captured real outputs from 11 Dec 2026 (live memos, scan, wallet, dashboards) + demo output |
| [`assets/`](assets/) | Logo and real browser screenshots of the live demo (see provenance note below) |
| [`docs/`](docs/) | Submission package, audit, spec/design notes |

## Scoring methodology

Risk score = sum of itemised check points, capped at 100. **Lower is safer.**
Every check, threshold and point value below is exactly what the code does —
audit it in `build_memo()` in [`src/agent.py`](src/agent.py).

| Check | Source field | Rule → points |
|---|---|---|
| Mint authority | `info.mint_authority` | live → **FAIL +25** · revoked → PASS +0 · unknown/missing → **UNKNOWN +10** · issuer-controlled stablecoin (USDC/USDT) → WARN +5 |
| Freeze authority | `info.freeze_authority` | same as mint authority |
| On-chain authority verification | Solana RPC `getAccountInfo` mint account vs CoinGecko flags | AGREE → PASS +0 · MISMATCH → **FAIL +15** · RPC unreachable / CoinGecko silent → **UNKNOWN +0**, listed under Could not verify |
| Honeypot flag | `info.is_honeypot` | `yes` → **FAIL +30** · `no` → fact, +0 · not reported → “unknown — not verified” + Could-not-verify entry, +0 |
| Developer holding | `info.developer_holding_percentage` | >10% → WARN +15 · >5% → WARN +7 · ≤5% → PASS +0 · not reported → **UNKNOWN +5** |
| Liquidity vs FDV | `total_reserve_in_usd` (fallback: deepest pool) ÷ `fdv_usd` | reserves <2% of FDV → **FAIL +25** · <5% → WARN +12 · ≥5% → PASS +0 · capped to +12 when market cap > $100M (CEX depth is not in onchain reserves) · FDV/reserves not reported → **UNKNOWN +12** |
| Volume / liquidity (24h) | `volume_usd.h24` ÷ deepest-pool `reserve_in_usd` | turnover >5× → WARN +15 (wash-trade-like churn) · otherwise PASS +0 |
| GT Score band | `info.gt_score` | <40 → WARN +15 · <60 → WARN +7 · ≥60 → PASS +0 |
| Top-10 holder concentration | `top_holders` % sum (fallback: `holders.distribution_percentage.top_10`) | >50% → **FAIL +20** · >35% → WARN +10 · ≤35% → PASS +0 · capped to +10 when holder count >100k (treasury/vesting/exchange wallets likely in top 10; labelled pool/exchange wallets are counted and disclosed) · not fetched → **UNKNOWN +5** |

**Verdict bands:** `0–24` **RESEARCH** (no structural red flag found) ·
`25–49` **WATCH — research further** · `50–100` **AVOID**.

**Calibrated comparables** (shown, not scored): peers are the tokens behind
trending Solana pools with >$10k reserves; each peer’s multiple is
FDV ÷ pool liquidity. With ≥4 peers, the memo publishes the peer count,
median multiple and p25–p75 band, and the FDV band those multiples imply at
this token’s deepest-pool liquidity — e.g. the SAMPLE risky token’s $31M FDV
vs a $1.68M–$3.18M implied band. Peers are trending long-tail pools, so for
large-cap or CEX-heavy tokens the band understates fair FDV and is shown for
scale only; the memo says so inline.

**UNKNOWN honesty:** a missing/unparseable authority, holder, developer-
holding or liquidity figure adds uncertainty points and a “Could not
verify” entry — the score never benefits from missing data on those
checks. (The liquidity/developer-holding points were added after the
labelled study below showed dead tokens escaping those checks.) Other
missing inputs (e.g. no GT Score) skip their check and are disclosed in
the facts / Could-not-verify list rather than silently zeroed.

### Limitations — read before trusting a score

- **Heuristic, with a labelled separation study — not a predictive
  backtest.** On 2026-12-12 we scored 13 confirmed rug pulls (liquidity
  pulls documented by Rug Pull Radar) against 18 established survivors
  (base tokens of Solana pools ≥90 days old with ≥$1M reserves, taken
  deterministically from CoinGecko's megafilter): median score 55 vs 31,
  AUC 0.75. The study exposed a real hole — the liquidity check was
  absent for 12/13 rugs because FDV/reserves vanish after a pull — so
  missing liquidity/developer-holding data now scores UNKNOWN points
  instead of escaping; re-running the same set gives median 52 vs 33.5,
  AUC 0.84, all 13 rugs in AVOID vs 4/18 survivors. Read that honestly:
  features are post-outcome (the API serves current state, not launch-time
  features), the survivor rule selects on liquidity the score also
  measures, the tuning was chosen on this same small set (in-sample, no
  held-out validation), several rugs share a deployer, and holder data and the megafilter
  survivor set itself shifted between runs. It shows the score separates labelled extremes;
  it does not show it predicts a rug before it happens, and the score is
  still not a probability. Reproduce with `python3 scripts/backtest.py`
  (needs a key); full data in
  [`examples/backtest-2026-12-12.md`](examples/backtest-2026-12-12.md).
- **CEX liquidity is excluded.** Reserves are onchain DEX pools only; the
  >$100M market-cap cap softens, but does not remove, this bias (BONK/USDC
  both carry +12 for it).
- **Correlated signals double-count.** GT Score already reflects some of the
  same structure the other checks measure.
- **Top-10 includes pools/exchanges/treasuries.** Labelled wallets are
  disclosed but not excluded; the 100k-holder cap is a blunt correction.
- **Stablecoin treatment is a hardcoded list** (USDC, USDT). Other
  issuer-controlled tokens are scored like memecoins.
- **Honeypot is often unreported** by the API (all four live samples
  returned `is_honeypot: "unknown"`). It then shows as an explicit
  UNKNOWN structural check at 0 points plus a “Could not verify” entry —
  the endpoint answered, it simply has no yes/no verdict, and live data
  cannot fill that gap. A clean score is not a honeypot clearance.
- **Comparables inherit trending-pool bias** (survivorship, momentum,
  long-tail mix) and say nothing about fundamentals, team, code quality or
  socials — none of which this tool audits.
- **Point-in-time snapshot.** Liquidity and holders can change minutes after
  the memo; re-run before acting.
- **Not financial advice.** Research tooling only. A RESEARCH verdict means
  “no structural red flag found in these checks”, not “safe” or “good buy”.

## Testing & CI

```bash
python3 -m unittest discover -v     # 88 tests, no key, no network
python3 src/agent.py demo           # smoke: SAMPLE 0/100 vs 100/100
ruff check src tests                # lint (config in pyproject.toml)
```

GitHub Actions ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs
the test suite, demo and dashboard smoke tests, and ruff on Python 3.11 and
3.12 for every push and pull request. Tests need no API key and no network:
fixtures and stubbed clients cover authority parsing (`"yes"`/`"no"`),
micro-price formatting (BONK’s $0.000001871, never $0.0000), UNKNOWN
degradation, comparables maths, scan/wallet rendering and CLI error paths.

## Screenshot provenance

The three images above are **real browser screenshots of the live demo**
([`web/index.html`](web/index.html), the same file GitHub Pages serves),
captured headlessly at 1280px wide on 15 Dec 2026: the analyzer with the Demo
samples tab, the BONK sample memo (WATCH 29/100), and the Methodology & limits
section. The verdicts inside them are the bundled sample memos — real
CoinGecko data captured 11 Dec 2026, labelled SAMPLE in the UI, not current
prices. No API key appears in any screenshot (the key field is empty).
Earlier ledger-style SVG recreations of the captured outputs are kept in
[`assets/`](assets/) as provenance; details in
[`assets/README.md`](assets/README.md).

## Repo layout

```text
longtail-scout/
├── README.md                  # this file
├── LICENSE                    # MIT
├── .env.example               # key setup template (no real keys, ever)
├── pyproject.toml             # ruff config (stdlib-only; nothing to install)
├── src/
│   ├── agent.py               # agent: client, checks, comparables, CLI
│   ├── dashboard.py           # static HTML memo rendering
│   └── mcp_server.py          # MCP stdio wrapper (4 tools)
├── web/index.html             # interactive dashboard (single file)
├── fixtures/                  # SAMPLE API-shaped responses for demo mode
├── examples/                  # captured live outputs (11 Dec 2026) + demo
├── tests/                     # 88 unit tests (agent + web analyzer + MCP)
├── index.html                 # redirect to web/ (GitHub Pages root)
├── assets/                    # logo.svg + real demo screenshots (PNG)
├── docs/                      # SUBMISSION.md, audit, spec/design
└── .github/workflows/        # ci.yml (tests + smoke + lint) · pages.yml (Pages deploy)
```

## Roadmap

Post-hackathon, in rough priority order (the MCP server above already ships
in this build; the items below are future work, not in the submission):

1. **Calibration study** — label historical Solana launches (rugged / illiquid
   / survived) and fit thresholds/points against outcomes; publish the
   confusion matrix instead of asserting weights.
2. **More structure checks** — LP lock/burn status, holder-distribution curve
   (not just top-10), deployer history, transfer-fee / Token-2022 extensions.
3. **Watch mode** — re-memo a watchlist on a schedule and diff verdicts
   (authority changes, liquidity drains) with alerts.
4. **More agent surfaces** — Agent Skill wrapper and a Telegram bot for
   paste-a-mint memos (the MCP server already ships; see above).
5. **Multi-chain** — same grounded-memo contract on other CoinGecko onchain
   networks, with chain-native authority equivalents.

## License & attribution

- Code: [MIT](LICENSE).
- Market data: **CoinGecko API** — https://www.coingecko.com/en/api —
  attributed in every memo, dashboard and this README per CoinGecko brand
  guidelines. LongTail Scout is an independent hackathon project, not
  affiliated with or endorsed by CoinGecko or Superteam.
- Built from scratch during the CoinGecko API × Superteam “Long Tail”
  hackathon window (1–15 Dec 2026; first live captures 11 Dec) for the AI
  Agents track only — no pre-existing project. Sample fixtures are fictional
  tokens, and the 11 Dec verdicts are dated snapshots, not live prices.
