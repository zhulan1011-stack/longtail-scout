# Due-diligence memo — Wrapped SOL (SOL)

`So11111111111111111111111111111111111111112` · Solana · generated 2026-12-11 04:50 UTC

## Verdict: RESEARCH — no structural red flag found  (risk score 10/100, lower is safer)

Risk points are itemised below and re-add by hand to the total. This memo is research tooling, not investment advice.

## Facts (every figure traceable)
- **Price:** $58.07  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112 .data.attributes.price_usd`</sub>
- **FDV:** $815.11M  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112 .data.attributes.fdv_usd`</sub>
- **Market cap:** $817.22M  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112 .data.attributes.market_cap_usd`</sub>
- **24h volume:** $2.08B  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112 .data.attributes.volume_usd.h24`</sub>
- **24h price change:** -4.8%  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112?include=top_pools .included[deepest].attributes.price_change_percentage.h24`</sub>
- **Deepest pool liquidity:** $1.85B  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112?include=top_pools .included[].attributes.reserve_in_usd (max)`</sub>
- **Total pool reserves (all pools):** $15.66B  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112 .data.attributes.total_reserve_in_usd`</sub>
- **GT Score:** 90/100  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112/info .data.attributes.gt_score`</sub>
- **Honeypot flag:** unknown — not verified  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112/info .data.attributes.is_honeypot`</sub>
- **Holder count:** 3,918,645  
  <sub>source: `GET /onchain/networks/solana/tokens/So11111111111111111111111111111111111111112/info .data.attributes.holders.count`</sub>

## Structural checks
| Check | Verdict | Risk pts | Detail |
|---|---|---|---|
| Mint authority | PASS | +0 | revoked / not set (API reports "no") |
| Freeze authority | PASS | +0 | revoked / not set (API reports "no") |
| Liquidity vs FDV | PASS | +0 | onchain pool reserves hold 1921.8% of FDV — DEX exit depth is adequate relative to valuation |
| Volume / liquidity (24h) | PASS | +0 | 1.1x turnover — within normal range |
| GT Score band | PASS | +0 | 90/100 |
| Top-10 holder concentration | WARN | +10 | top 10 wallets hold 59.7% of supply (2 of the top 10 are labelled pool/exchange wallets); capped at WARN for 100k+ holders (treasury/vesting likely in top 10) |

## Calibrated comparables
Peer set: 20 tokens behind trending Solana pools. The market currently pays a median **13.7x** FDV/liquidity (p25 5.62x – p75 26.73x).
At this token's deepest-pool liquidity, that band implies FDV **$10.42B – $49.51B** (median $25.38B), vs actual FDV $815.11M. Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy tokens this band understates fair FDV and is shown for scale only.
<sub>source: `GET /onchain/networks/solana/trending_pools .data[].attributes.{fdv_usd,reserve_in_usd}`</sub>

## Could not verify
- Honeypot flag (CoinGecko did not report yes/no for this token).

## Endpoints used
- `/onchain/networks/solana/tokens/So11111111111111111111111111111111111111112?include=top_pools`
- `/onchain/networks/solana/tokens/So11111111111111111111111111111111111111112/info`
- `/onchain/networks/solana/tokens/So11111111111111111111111111111111111111112/top_holders`
- `/onchain/networks/solana/trending_pools`

Data: CoinGecko API (https://www.coingecko.com/en/api). Attribution per CoinGecko brand guidelines.
