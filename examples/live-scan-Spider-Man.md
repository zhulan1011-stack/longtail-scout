# Due-diligence memo — Spider-Man: Beyond the Spider-Verse (Spider-Man)

`FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL` · Solana · generated 2026-12-11 04:50 UTC

## Verdict: RESEARCH — no structural red flag found  (risk score 5/100, lower is safer)

Risk points are itemised below and re-add by hand to the total. This memo is research tooling, not investment advice.

## Facts (every figure traceable)
- **Price:** $0.00001283  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL .data.attributes.price_usd`</sub>
- **FDV:** $12.8K  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL .data.attributes.fdv_usd`</sub>
- **Market cap:** not reported by CoinGecko  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL .data.attributes.market_cap_usd`</sub>
- **24h volume:** n/a  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL .data.attributes.volume_usd.h24`</sub>
- **24h price change:** +1.0%  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL?include=top_pools .included[deepest].attributes.price_change_percentage.h24`</sub>
- **Deepest pool liquidity:** $12.4K  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL?include=top_pools .included[].attributes.reserve_in_usd (max)`</sub>
- **GT Score:** not reported  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL/info .data.attributes.gt_score`</sub>
- **Honeypot flag:** unknown — not verified  
  <sub>source: `GET /onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL/info .data.attributes.is_honeypot`</sub>

## Structural checks
| Check | Verdict | Risk pts | Detail |
|---|---|---|---|
| Mint authority | PASS | +0 | revoked / not set (API reports "no") |
| Freeze authority | PASS | +0 | revoked / not set (API reports "no") |
| Developer holding | PASS | +0 | developer wallet holds 0.00% of supply |
| Liquidity vs FDV | PASS | +0 | onchain pool reserves hold 96.7% of FDV — DEX exit depth is adequate relative to valuation |
| Top-10 holder concentration | UNKNOWN | +5 | not fetched — score includes +5 uncertainty points |

## Calibrated comparables
Peer set: 20 tokens behind trending Solana pools. The market currently pays a median **13.7x** FDV/liquidity (p25 5.62x – p75 26.73x).
At this token's deepest-pool liquidity, that band implies FDV **$69.7K – $331.5K** (median $169.9K), vs actual FDV $12.8K. Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy tokens this band understates fair FDV and is shown for scale only.
<sub>source: `GET /onchain/networks/solana/trending_pools .data[].attributes.{fdv_usd,reserve_in_usd}`</sub>

## Could not verify
- Honeypot flag (CoinGecko did not report yes/no for this token).
- Holder concentration (no percentages returned).

## Endpoints used
- `/onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL?include=top_pools`
- `/onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL/info`
- `/onchain/networks/solana/tokens/FaKgxpx1MA2agPzqnqPXWP3SThBPChZ28yCrficJyBoL/top_holders`
- `/onchain/networks/solana/trending_pools`

Data: CoinGecko API (https://www.coingecko.com/en/api). Attribution per CoinGecko brand guidelines.
