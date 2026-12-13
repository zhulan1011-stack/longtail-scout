# Due-diligence memo — Bonk (Bonk)

`DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` · Solana · generated 2026-12-12 06:15 UTC · [Solana Explorer](https://explorer.solana.com/address/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263)

## Verdict: WATCH — research further  (risk score 29/100, lower is safer)

| Risk | Checks | UNKNOWN |
|---|---|---|
| 29/100 | 9 itemised | 1 |

Risk points are itemised below and re-add by hand to the total. This memo is research tooling, not investment advice.

## Facts (every figure traceable)
- **Price:** $0.000001911  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 .data.attributes.price_usd`</sub>
- **FDV:** $168.18M  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 .data.attributes.fdv_usd`</sub>
- **Market cap:** $168.18M  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 .data.attributes.market_cap_usd`</sub>
- **24h volume:** $250.2K  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 .data.attributes.volume_usd.h24`</sub>
- **24h price change:** +3.3%  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263?include=top_pools .included[deepest].attributes.price_change_percentage.h24`</sub>
- **Deepest pool liquidity:** $192.4K  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263?include=top_pools .included[].attributes.reserve_in_usd (max)`</sub>
- **Total pool reserves (all pools):** $1.30M  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 .data.attributes.total_reserve_in_usd`</sub>
- **GT Score:** 55/100  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info .data.attributes.gt_score`</sub>
- **Honeypot flag:** not reported (unknown)  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info .data.attributes.is_honeypot`</sub>
- **Holder count:** 1,015,288  
  <sub>source: `GET /onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info .data.attributes.holders.count`</sub>

## Structural checks
| Check | Verdict | Risk pts | Detail |
|---|---|---|---|
| Mint authority | PASS | +0 | revoked / not set — CoinGecko confirms no live authority |
| Freeze authority | PASS | +0 | revoked / not set — CoinGecko confirms no live authority |
| On-chain authority verification | PASS | +0 | AGREE — Solana RPC confirms CoinGecko (mint authority: CoinGecko revoked vs on-chain revoked; freeze authority: CoinGecko revoked vs on-chain revoked); SPL Token, slot 480500936 |
| Honeypot flag | UNKNOWN | +0 | CoinGecko did not report yes/no for this token — not scored and not assumed safe; verify sellability yourself |
| Developer holding | PASS | +0 | developer wallet holds 0.00% of supply |
| Liquidity vs FDV | WARN | +12 | onchain pool reserves hold 0.8% of FDV — DEX exit depth is thin relative to valuation; capped at WARN because market cap > $100M and CEX liquidity is not in onchain reserves |
| Volume / liquidity (24h) | PASS | +0 | 1.3x turnover — within normal range |
| GT Score band | WARN | +7 | 55/100 |
| Top-10 holder concentration | WARN | +10 | top 10 wallets hold 40.4% of supply (1 of the top 10 are labelled pool/exchange wallets) |

## Verified on-chain (Solana RPC, second source)
Outcome: **AGREE** · SPL Token · slot 480500936
- mint authority: on-chain revoked — AGREE
- freeze authority: on-chain revoked — AGREE
<sub>source: `Solana RPC getAccountInfo (jsonParsed) .result.value.data.parsed.info.{mintAuthority,freezeAuthority}` via https://api.mainnet-beta.solana.com</sub>

## Calibrated comparables (large-cap — scale only)
Peer set: 20 tokens behind trending Solana pools. The market currently pays a median **6.73x** FDV/liquidity (p25 4.16x – p75 14.33x).
At this token's deepest-pool liquidity, that band implies FDV **$799.7K – $2.76M** (median $1.29M), vs actual FDV $168.18M. Caveat: peers are trending long-tail pools — for large-cap or CEX-heavy tokens this band understates fair FDV and is shown for scale only.
<sub>source: `GET /onchain/networks/solana/trending_pools .data[].attributes.{fdv_usd,reserve_in_usd}`</sub>

## Could not verify
- Honeypot flag (CoinGecko did not report yes/no for this token).

## Endpoints used
- `/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263?include=top_pools`
- `/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info`
- `/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/top_holders`
- `/onchain/networks/solana/trending_pools`

Data: CoinGecko API (https://www.coingecko.com/en/api). Attribution per CoinGecko brand guidelines.
