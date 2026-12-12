# Slippage Audit (offline demo, synthetic sample wallet)

- Trades audited: **60**  Notional: **$301,455.97**
- Hidden cost (slippage + fees): **$2,357.13** (78.2 bps of notional)
- Slippage $1,603.54 + fees $753.59; median 39.5 bps, p90 98.7 bps, 6 trades over 100 bps

## By DEX / route

| DEX | Trades | Hidden cost | Hidden bps |
|---|---|---|---|
| Jupiter route | 15 | $557.19 | 69.2 |
| Meteora | 15 | $733.70 | 87.5 |
| Orca | 15 | $656.06 | 89.9 |
| Raydium | 15 | $410.18 | 64.0 |

## Worst 5 trades

| Time | DEX | Side | Qty | Fill | Market | Slip bps | Hidden $ |
|---|---|---|---|---|---|---|---|
| 2026-12-07T15:19:00Z | Orca | buy | 144.505 | 60.8234 | 59.1655 | 280.2 | 261.54 |
| 2026-12-08T14:22:00Z | Meteora | buy | 153.539 | 60.5009 | 59.1308 | 231.7 | 233.58 |
| 2026-12-09T09:57:00Z | Jupiter route | buy | 102.213 | 60.5251 | 59.0106 | 256.6 | 170.27 |
| 2026-12-04T10:34:00Z | Meteora | buy | 157.902 | 60.034 | 59.7059 | 55.0 | 75.51 |
| 2026-12-03T12:38:00Z | Meteora | sell | 102.958 | 58.6781 | 59.2628 | 98.7 | 75.3 |

Method: adverse slippage = fill vs market reference at trade time (buy: fill-market, sell: market-fill), plus reported fees. Reference-price choice moves the numbers; treat as audit evidence, not accounting.

## SubQ Savant skeptical verdict (one request, usage {'prompt_tokens': 8866, 'completion_tokens': 2311, 'total_tokens': 11177, 'prompt_tokens_details': {'cached_tokens': 0}, 'completion_tokens_details': {'reasoning_tokens': 1892}})

**(1) Credible in aggregate, but it's an upper bound on "hidden cost."** The totals reconcile exactly: 1,603.54 + 753.59 = 2,357.13, and 557.19+733.70+656.06+410.18 = 2,357.13 = 78.2 bps of $301,455.97. But $753.59 (32%) is fees, running a flat ~25 bps (sample-001: 3.88 on 1,553.28), so only ~53 bps is slippage. Seven trades report exactly 1.0 bps (016, 020, 025, 031, 037, 045, 055) across four venues — a floor/rounding artifact, not measurement. The method's reference-price caveat stands.

**(2)** By mean bps, Orca (89.9) edges Meteora (87.5); by dollars, Meteora ($733.70) leads. Orca's mean is one trade: sample-038 at 280.2 bps / $261.54 is 40% of Orca's $656.06; excluding it Orca is $394.52, while Meteora is still $500.12 without its worst. So Meteora leaks most consistently (231.7, 130.4, 98.7, 85.3 bps). The >100 bps tail spans all four venues — Raydium's 275.7 bps (sample-033) doesn't even appear in the worst-5 table, which ranks by dollars. Four of the worst five are buys.

**(3) Fix:** enforce limit orders with a 50 bps max-slippage guard and slice the large buys (144.505, 153.539, 102.213 SOL) across routes; that alone would have capped $665.39 across the worst three trades.
