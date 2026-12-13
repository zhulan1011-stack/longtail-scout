# Due-diligence memo — Sample Healthy (SHEALTH)

`Samp1eHea1thyToken1111111111111111111111111` · Solana · generated 2026-12-12 04:28 UTC · [Solana Explorer](https://explorer.solana.com/address/Samp1eHea1thyToken1111111111111111111111111) · **SAMPLE DATA (demo fixtures, not live market data)**

## Verdict: RESEARCH — no structural red flag found  (risk score 0/100, lower is safer)

| Risk | Checks | UNKNOWN |
|---|---|---|
| 0/100 | 8 itemised | 1 |

Risk points are itemised below and re-add by hand to the total. This memo is research tooling, not investment advice.

## Facts (every figure traceable)
- **Price:** $0.42  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111 .data.attributes.price_usd`</sub>
- **FDV:** $42.00M  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111 .data.attributes.fdv_usd`</sub>
- **Market cap:** $38.00M  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111 .data.attributes.market_cap_usd`</sub>
- **24h volume:** $3.10M  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111 .data.attributes.volume_usd.h24`</sub>
- **24h price change:** +4.2%  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111?include=top_pools .included[deepest].attributes.price_change_percentage.h24`</sub>
- **Deepest pool liquidity:** $2.60M  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111?include=top_pools .included[].attributes.reserve_in_usd (max)`</sub>
- **Total pool reserves (all pools):** $2.60M  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111 .data.attributes.total_reserve_in_usd`</sub>
- **GT Score:** 82/100  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111/info .data.attributes.gt_score`</sub>
- **Honeypot flag:** not reported (unknown)  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111/info .data.attributes.is_honeypot`</sub>
- **Holder count:** 250,000  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111/info .data.attributes.holders.count`</sub>

## Structural checks
| Check | Verdict | Risk pts | Detail |
|---|---|---|---|
| Mint authority | PASS | +0 | revoked / not set — CoinGecko confirms no live authority |
| Freeze authority | PASS | +0 | revoked / not set — CoinGecko confirms no live authority |
| Honeypot flag | UNKNOWN | +0 | CoinGecko did not report yes/no for this token — not scored and not assumed safe; verify sellability yourself |
| Developer holding | PASS | +0 | developer wallet holds 0.00% of supply |
| Liquidity vs FDV | PASS | +0 | onchain pool reserves hold 6.2% of FDV — DEX exit depth is adequate relative to valuation |
| Volume / liquidity (24h) | PASS | +0 | 1.2x turnover — within normal range |
| GT Score band | PASS | +0 | 82/100 |
| Top-10 holder concentration | PASS | +0 | top 10 wallets hold 29.7% of supply |

## Calibrated comparables
Peer set: 8 tokens behind trending Solana pools. The market currently pays a median **13.75x** FDV/liquidity (p25 9.32x – p75 17.67x).
At this token's deepest-pool liquidity, that band implies FDV **$24.23M – $45.93M** (median $35.75M), vs actual FDV $42.00M. Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy tokens this band understates fair FDV and is shown for scale only.
<sub>source: `GET /onchain/networks/solana/trending_pools .data[].attributes.{fdv_usd,reserve_in_usd}`</sub>

## Could not verify
- Honeypot flag (CoinGecko did not report yes/no for this token).

## Endpoints used
- `/onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111?include=top_pools`
- `/onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111/info`
- `/onchain/networks/solana/tokens/Samp1eHea1thyToken1111111111111111111111111/top_holders`
- `/onchain/networks/solana/trending_pools`

Data: CoinGecko API (https://www.coingecko.com/en/api). Attribution per CoinGecko brand guidelines.

# Due-diligence memo — Sample Risky (SRISKY)

`Samp1eRiskyToken111111111111111111111111111` · Solana · generated 2026-12-12 04:28 UTC · [Solana Explorer](https://explorer.solana.com/address/Samp1eRiskyToken111111111111111111111111111) · **SAMPLE DATA (demo fixtures, not live market data)**

## Verdict: AVOID  (risk score 100/100, lower is safer)

| Risk | Checks | UNKNOWN |
|---|---|---|
| 100/100 | 8 itemised | 1 |

Risk points are itemised below and re-add by hand to the total. This memo is research tooling, not investment advice.

## Facts (every figure traceable)
- **Price:** $0.0031  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111 .data.attributes.price_usd`</sub>
- **FDV:** $31.00M  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111 .data.attributes.fdv_usd`</sub>
- **Market cap:** not reported by CoinGecko  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111 .data.attributes.market_cap_usd`</sub>
- **24h volume:** $4.80M  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111 .data.attributes.volume_usd.h24`</sub>
- **24h price change:** +182.0%  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111?include=top_pools .included[deepest].attributes.price_change_percentage.h24`</sub>
- **Deepest pool liquidity:** $180.0K  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111?include=top_pools .included[].attributes.reserve_in_usd (max)`</sub>
- **Total pool reserves (all pools):** $180.0K  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111 .data.attributes.total_reserve_in_usd`</sub>
- **GT Score:** 31/100  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111/info .data.attributes.gt_score`</sub>
- **Honeypot flag:** not reported (unknown)  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111/info .data.attributes.is_honeypot`</sub>
- **Holder count:** 420  
  <sub>source: `GET /onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111/info .data.attributes.holders.count`</sub>

## Structural checks
| Check | Verdict | Risk pts | Detail |
|---|---|---|---|
| Mint authority | FAIL | +25 | still live — supply can be inflated by its holder |
| Freeze authority | FAIL | +25 | still live — supply can be frozen by its holder |
| Honeypot flag | UNKNOWN | +0 | CoinGecko did not report yes/no for this token — not scored and not assumed safe; verify sellability yourself |
| Developer holding | WARN | +15 | developer wallet holds 12.50% of supply |
| Liquidity vs FDV | FAIL | +25 | onchain pool reserves hold 0.6% of FDV — DEX exit depth is thin relative to valuation |
| Volume / liquidity (24h) | WARN | +15 | 26.7x turnover — wash-trade-like churn |
| GT Score band | WARN | +15 | 31/100 |
| Top-10 holder concentration | FAIL | +20 | top 10 wallets hold 71.0% of supply |

## Calibrated comparables
Peer set: 8 tokens behind trending Solana pools. The market currently pays a median **13.75x** FDV/liquidity (p25 9.32x – p75 17.67x).
At this token's deepest-pool liquidity, that band implies FDV **$1.68M – $3.18M** (median $2.48M), vs actual FDV $31.00M. Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy tokens this band understates fair FDV and is shown for scale only.
<sub>source: `GET /onchain/networks/solana/trending_pools .data[].attributes.{fdv_usd,reserve_in_usd}`</sub>

## Could not verify
- Honeypot flag (CoinGecko did not report yes/no for this token).

## Endpoints used
- `/onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111?include=top_pools`
- `/onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111/info`
- `/onchain/networks/solana/tokens/Samp1eRiskyToken111111111111111111111111111/top_holders`

Data: CoinGecko API (https://www.coingecko.com/en/api). Attribution per CoinGecko brand guidelines.

========================================================================
SCAN (sample new pools, liquidity gate $25K):
  SHEALTH  risk   0  RESEARCH — no structural red flag found
  SRISKY   risk 100  AVOID
========================================================================
# Wallet exposure — `SampleWa11et1111111111111111111111111111` (Solana, read-only)
**SAMPLE DATA**

| Token | Balance | Value | 24h |
|---|---|---|---|
| SRISKY | 900000 | $2.8K | n/a |
| SOL | 12.4 | $2.5K | n/a |
| SHEALTH | 5000 | $2.1K | n/a |
| SOL-lookalike | 50 | unvalued (look-alike?) | n/a |

**Total valued: $7.4K** · 1 unvalued holding(s) flagged above
<sub>source: `GET /onchain/wallets/{address}/balances?networks=solana` .data.attributes.{balances,total_value_usd}</sub>

Data: CoinGecko API. Read-only — this tool never signs transactions.

