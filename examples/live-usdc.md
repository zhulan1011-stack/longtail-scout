# Due-diligence memo — USD Coin (USDC)

`EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` · Solana · generated 2026-12-11 04:50 UTC

## Verdict: WATCH — research further  (risk score 32/100, lower is safer)

Risk points are itemised below and re-add by hand to the total. This memo is research tooling, not investment advice.

## Facts (every figure traceable)
- **Price:** $1.00  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v .data.attributes.price_usd`</sub>
- **FDV:** $8.38B  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v .data.attributes.fdv_usd`</sub>
- **Market cap:** $69.74B  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v .data.attributes.market_cap_usd`</sub>
- **24h volume:** $525.02M  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v .data.attributes.volume_usd.h24`</sub>
- **24h price change:** -0.1%  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v?include=top_pools .included[deepest].attributes.price_change_percentage.h24`</sub>
- **Deepest pool liquidity:** $5.92B  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v?include=top_pools .included[].attributes.reserve_in_usd (max)`</sub>
- **Total pool reserves (all pools):** $288.08M  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v .data.attributes.total_reserve_in_usd`</sub>
- **GT Score:** 79/100  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info .data.attributes.gt_score`</sub>
- **Honeypot flag:** unknown — not verified  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info .data.attributes.is_honeypot`</sub>
- **Holder count:** 9,643,061  
  <sub>source: `GET /onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info .data.attributes.holders.count`</sub>

## Structural checks
| Check | Verdict | Risk pts | Detail |
|---|---|---|---|
| Mint authority | WARN | +5 | issuer-controlled by design (regulated stablecoin) — you trust the issuer, not the contract |
| Freeze authority | WARN | +5 | issuer-controlled by design (regulated stablecoin) — you trust the issuer, not the contract |
| Liquidity vs FDV | WARN | +12 | onchain pool reserves hold 3.4% of FDV — DEX exit depth is thin relative to valuation |
| Volume / liquidity (24h) | PASS | +0 | 0.1x turnover — within normal range |
| GT Score band | PASS | +0 | 79/100 |
| Top-10 holder concentration | WARN | +10 | top 10 wallets hold 41.3% of supply |

## Calibrated comparables
Peer set: 20 tokens behind trending Solana pools. The market currently pays a median **13.7x** FDV/liquidity (p25 5.62x – p75 26.73x).
At this token's deepest-pool liquidity, that band implies FDV **$33.29B – $158.21B** (median $81.10B), vs actual FDV $8.38B. Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy tokens this band understates fair FDV and is shown for scale only.
<sub>source: `GET /onchain/networks/solana/trending_pools .data[].attributes.{fdv_usd,reserve_in_usd}`</sub>

## Could not verify
- Honeypot flag (CoinGecko did not report yes/no for this token).

## Endpoints used
- `/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v?include=top_pools`
- `/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info`
- `/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/top_holders`
- `/onchain/networks/solana/trending_pools`

Data: CoinGecko API (https://www.coingecko.com/en/api). Attribution per CoinGecko brand guidelines.
