# LongTail Scout: Design (Design Team + Hallmark + frontend-design + design-taste, v2 12 Dec 2026)

Sumo rejected the previous UI/logo as AI slop. Diagnosis: it was a generic
marketing landing page (radial glows, gradient headline, floating cards,
64px hero) wrapped around a data tool. Enterprise token terminals do the
opposite: tool first, dense rows, flat surfaces, semantic colour only.

## Reference anatomy (public sources)

- **Jupiter token page** (docs.jup.ag): header = identity + key metrics
  (MC, liquidity, 24h vol, safety x/7); safety card separate from market
  data; single column on phone. Adopted: status bar, metric strip,
  safety checks as their own block, mobile single column.
- **Dexscreener pair page**: summary metrics in a header row, dense
  tables, small radii, tabular numbers, no decoration. Adopted: sample
  verdicts as a data table (token / verdict / risk / price / FDV),
  hairline dividers, right-aligned numerics.
- **Birdeye token page**: holders + security summary as first-class
  panels. Adopted: holder concentration bar + checks list beside facts.
- **CoinGecko**: restrained green accent on neutral dark, data density
  over branding. Adopted: one accent, semantic amber/red only for
  WATCH/AVOID states.
- Deliberately not copied: charts/trade forms (we are read-only due
  diligence, not a trading terminal), token logos/socials, boost UI.

## Tokens (single source, web + dashboard + logo)

| Token | Value | Use |
|---|---|---|
| bg | `#0a0b0d` | page |
| panel / panel2 / inset | `#101216` / `#14171c` / `#0d0f12` | surfaces |
| line / line2 | `#22262e` / `#30363f` | hairlines, borders |
| text / muted / faint | `#e6e8eb` / `#9aa3ad` / `#6b7480` | type hierarchy |
| accent | `#2ee6a8` | brand + RESEARCH/PASS only |
| amber / red / unknown | `#e8b93e` / `#f4536a` / `#a78bfa` | WATCH / AVOID / UNKNOWN only |
| radius | 8px panels, 7px controls, 5–6px badges | no pill sprawl |
| type | system sans; mono for mints/sources; tabular-nums for figures | |

Zero gradients, zero glows, zero shadows-as-decoration (verified by grep).

## Logo

Clean SVG vector (`assets/logo.svg`, also inline + favicon): three
descending distribution bars (the long tail), tail curve ending in a
scout reticle. Flat mint on panel black, legible at 16px, no AI imagery,
no chart-arrow cliché, no gold dot.

## Structure changes

- Analyzer is the first screen (workbench: analyzer + sample table),
  no hero. Page head is one line + product facts.
- Sample verdicts: card gallery → data table rows, keyboard accessible.
- Memo: flat stat strip (hairline grid), checks/facts columns,
  comparables band with explicit **large-cap — scale only** labelling
  when actual FDV > $100M (web, Markdown, dashboard).
- Sample BONK price corrected in the data itself to the captured
  $0.000001871; the old `<$0.0001` display patch is deleted.
- Terminal memo gains a summary strip (risk / checks / UNKNOWN count).
- States kept: empty, skeleton, error, sample/live banners, UNKNOWN.

## Design QA slop checklist

1. Invented values — pass: token table above, grep 0 gradients/old colours.
2. Inconsistent system — pass: one radius scale, one button system.
3. Fake content — pass: samples are real captured data, labelled.
4. Unstyled text — pass: panels/tables throughout.
5. Internal jargon — pass: player/judge copy, methodology kept honest.
6. Structure — pass: tool-first, no subtab sprawl, mobile single column.
7. State blindness — pass: empty/loading/error/UNKNOWN/sample/live.
8. AI-image mockups — pass: real HTML/CSS, SVG logo drawn as vectors.
9. Reference-free — pass: anatomy above.
10. Unopenable deliverable — pass: single-file preview, mobile-openable.

## Honest gaps

- Screenshots/GIF in `assets/` still show the old UI — regenerate after
  sumo approves this design, before submission (video too).
- No headless Chromium in the VM: visual check is sumo's phone preview,
  not a rendered screenshot from here.
- Engine, scoring, API-key handling unchanged; 55/55 tests pass.
- Not pushed. Sumo approval gates the public repo push.


## v2 identity: research ledger (sumo: distinct from 777DICE, not AI slop)

Skills used: hallmark (Floor + sloplint), frontend-design (distinct
identity, avoid generated defaults), design-taste-frontend (one system,
real product UI, checker gate), design_team protocol (reference, tokens,
slop checklist, approval before push).

Diagnosis of v1: near-black background with a single acid-mint accent is
itself a generated default (frontend-design cluster 2) and read as
casino-adjacent next to 777DICE amber/cyan on black. Correction: light
research-ledger identity. Sage paper `#e9ede4`, panel `#f6f7f1`, pine ink
`#1d2b23`, pine accent `#17663f`, ochre `#8a5d0e` watch, brick `#a8322a`
avoid, slate `#565b8f` unknown. Serif display (Charter/Georgia) for memo
heads, system sans body, mono for mints/sources, tabular figures. Sharp
3px ledger rules, double rule under nav, verdict rendered as a rotated
field-report stamp. Logo recolored to pine on paper, same vector geometry.
Dashboard (`src/dashboard.py`) shares the palette. Zero gradients/glows,
no casino amber/cyan/black-gold anywhere (grep verified).

Hallmark sweep: sloplint --scope app. Fixed all FAIL: tint literals lifted
into :root tokens, eyebrow step labels cut, middle-dot meta strings
rewritten, tracked-caps labels removed, dash copy rewritten, :active
states added, overflow-x clip. Remaining REFLEX are mostly pre-existing
off-4px-scale paddings in dense data tables (waived: data density, judge
readability) and WARN band-marker colour notes (markers carry no text).
Engine, scoring, API-key handling unchanged; 55/55 tests pass.

## Result/memo view (v3, 12 Dec 2026, sumo feedback)

Sumo judged the result presentation unprofessional: raw endpoint URLs
crowded every figure and the hierarchy was flat. Result view rebuilt as a
field-report ledger page in both web (`web/index.html` renderMemo) and CLI
dashboard (`src/dashboard.py`), same tokens:

- Pine-ink report header: token identity, mint + Solana Explorer link,
  rotated verdict stamp, PASS/WARN/FAIL/UNKNOWN count chips, risk score.
- "Where the N risk points come from": stacked breakdown bar + named
  drivers with points, headroom explained — the verdict is auditable at a
  glance before reading any check.
- Key figures and facts are clean label/value rows; traceability moved to
  numbered citations [n] with the full endpoint+field list in a collapsed
  Sources & endpoints section (nothing uncited, no URL clutter).
- Checks carry a verdict-coloured rule and a points bar; section heads are
  numbered-ledger style serif with a double rule.
- Verified with a live CoinGecko scan (BONK, 12 Dec 2026 04:15 UTC:
  WATCH 29/100) rendered in both surfaces; 55/55 tests pass.

## Dashboard + verdict legend (v4, 12 Dec 2026, sumo feedback)

Sumo asked whether the live analyzer was one coin per scan, and for the
Verdicts legend to be tidied. Web analyzer is now a dashboard, mirroring
CLI `compare`/`scan`: paste up to 20 mints (one per line) or press
"Scan new pools" (fresh pools over $25K liquidity, pages 1-2, quote
tokens skipped); coins scan sequentially live with progress, land in one
table ranked safest-first, failures listed in-table never guessed.
Table columns per sumo: token icon (CoinGecko `image_url`, letter-disc
fallback) + ticker/name, verdict, price, risk, open chevron. Tapping a
row opens that coin's full detail memo below; safest coin opens first.
Sample verdicts table uses the identical columns. Trending comparables
are fetched once per dashboard run and shared across coins.
Verdicts legend rebuilt as one 0-100 risk scale bar (bands sized to the
25/50 thresholds, ticks labelled) with aligned pill / range / meaning
rows. Live-verified 12 Dec 2026: dashboard scan SOL 10, JUP 22,
BONK 29, USDC 32; new-pool scan pages 1-2 found ignite 25, DOF 30
(page 1 alone had nothing over the $25K gate). 55/55 tests pass.

## QA pass 12 Dec 2026 (mobile/desktop, UNKNOWN, full flows)

- Responsive: no headless Chromium in the VM, so widths were audited
  statically (CSS breakpoints + Node render checks), not screenshot-claimed.
  390px fixes: dashboard/sample table compacts (icon 26px, token name
  hidden, pill/score smaller) so icon+ticker/verdict/price/risk fit
  without sideways scroll; nav CTA yields to the brand; touch targets
  raised to 44px (tabs, chips, small buttons); methodology table wraps;
  verdict legend columns narrow; memo double-padding removed. Desktop:
  workbench stacks below 1100px so the sample table is never squeezed.
- Structural checks wording: PASS authority detail read
  `revoked / not set (API reports "no")`, which reads as "no API".
  It now says CoinGecko confirms no live authority. Honeypot
  `is_honeypot: "unknown"` (all live samples) is an explicit UNKNOWN
  check at 0 points + Could not verify — the endpoint answered with no
  yes/no verdict; live data cannot fill it and it is never a PASS.
- Bugs found and fixed: CLI `compare` crashed with a traceback
  (variable used before assignment); web authority parser treated
  empty/"unknown" as PASS/FAIL instead of UNKNOWN (parity with
  agent.py restored); top-10 fallback cited the wrong endpoint;
  dashboard failure row spanned 6 columns in a 5-column table; token
  icon fallback could break out of its onerror attribute via symbol;
  sample-row tap scrolled past the memo; stale dashboard survived a
  failed scan; web fetch had no timeout; scan missed quote-side tokens;
  compare duplicated mints and died on the first failure.
- 70/70 tests pass (9 new: CLI compare, dedupe/failures, honeypot
  UNKNOWN, wording, fallback citation, quote-side scan, dashboard,
  web JS parity under Node, responsive CSS guards). verify.sh OK.
  Live CLI compare re-run against the real API succeeded. No push.


## Risk-score separation study (2026-12-12)

Labelled study, not a predictive backtest: 13 confirmed rugs (Rug Pull
Radar) vs 18 established survivors (megafilter: pool age ≥90d, reserves
≥$1M). Pre-fix AUC 0.75 (median 55 vs 31); the liquidity check was absent
for 12/13 rugs. Fix: missing FDV/reserves = UNKNOWN +12, missing
developer holding = UNKNOWN +5 (Python + web parity, tests added).
Same-set re-run AUC 0.84, median 52 vs 33.5, 13/13 rugs AVOID, 4/18
survivors AVOID. Limits stated in README: post-outcome features,
survivor selection on liquidity (leakage), in-sample tuning, shared
deployers, holder-data and survivor-set drift between runs. Script:
`scripts/backtest.py`; data: `examples/backtest-2026-12-12.{md,json}`.
