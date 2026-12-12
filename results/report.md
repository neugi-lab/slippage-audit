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
