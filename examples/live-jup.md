# Due-diligence memo — Jupiter (JUP)

`JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN` · Solana · generated 2026-12-11 04:50 UTC

## Verdict: RESEARCH — no structural red flag found  (risk score 22/100, lower is safer)

Risk points are itemised below and re-add by hand to the total. This memo is research tooling, not investment advice.

## Facts (every figure traceable)
- **Price:** $0.1942  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN .data.attributes.price_usd`</sub>
- **FDV:** $1.33B  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN .data.attributes.fdv_usd`</sub>
- **Market cap:** $644.51M  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN .data.attributes.market_cap_usd`</sub>
- **24h volume:** $2.63M  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN .data.attributes.volume_usd.h24`</sub>
- **24h price change:** -5.9%  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN?include=top_pools .included[deepest].attributes.price_change_percentage.h24`</sub>
- **Deepest pool liquidity:** $1.34M  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN?include=top_pools .included[].attributes.reserve_in_usd (max)`</sub>
- **Total pool reserves (all pools):** $3.15M  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN .data.attributes.total_reserve_in_usd`</sub>
- **GT Score:** 90/100  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info .data.attributes.gt_score`</sub>
- **Honeypot flag:** unknown — not verified  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info .data.attributes.is_honeypot`</sub>
- **Holder count:** 824,519  
  <sub>source: `GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info .data.attributes.holders.count`</sub>

## Structural checks
| Check | Verdict | Risk pts | Detail |
|---|---|---|---|
| Mint authority | PASS | +0 | revoked / not set (API reports "no") |
| Freeze authority | PASS | +0 | revoked / not set (API reports "no") |
| Developer holding | PASS | +0 | developer wallet holds 0.00% of supply |
| Liquidity vs FDV | WARN | +12 | onchain pool reserves hold 0.2% of FDV — DEX exit depth is thin relative to valuation; capped at WARN because market cap > $100M and CEX liquidity is not in onchain reserves |
| Volume / liquidity (24h) | PASS | +0 | 2.0x turnover — within normal range |
| GT Score band | PASS | +0 | 90/100 |
| Top-10 holder concentration | WARN | +10 | top 10 wallets hold 64.7% of supply; capped at WARN for 100k+ holders (treasury/vesting likely in top 10) |

## Calibrated comparables
Peer set: 20 tokens behind trending Solana pools. The market currently pays a median **13.7x** FDV/liquidity (p25 5.62x – p75 26.73x).
At this token's deepest-pool liquidity, that band implies FDV **$7.53M – $35.81M** (median $18.36M), vs actual FDV $1.33B. Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy tokens this band understates fair FDV and is shown for scale only.
<sub>source: `GET /onchain/networks/solana/trending_pools .data[].attributes.{fdv_usd,reserve_in_usd}`</sub>

## Could not verify
- Honeypot flag (CoinGecko did not report yes/no for this token).

## Endpoints used
- `/onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN?include=top_pools`
- `/onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info`
- `/onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/top_holders`
- `/onchain/networks/solana/trending_pools`

Data: CoinGecko API (https://www.coingecko.com/en/api). Attribution per CoinGecko brand guidelines.
