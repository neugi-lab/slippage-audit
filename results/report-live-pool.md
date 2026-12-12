# Slippage Audit (CoinGecko Onchain live, pool Czfq3xZZ...)

- Trades audited: **300**  Notional: **$84,502.91**
- Hidden cost (slippage + fees): **$8.15** (1.0 bps of notional)
- Slippage $8.15 + fees $0.00; median 1.5 bps, p90 1.5 bps, 0 trades over 100 bps
- Outliers over 1000 bps (either direction): 0 (on illiquid pools these usually mean the 1-minute reference lagged a fast market move, not proven slippage; negative hidden cost = fills beat the reference)

## By DEX / route

| DEX | Trades | Hidden cost | Hidden bps |
|---|---|---|---|
| orca | 300 | $8.15 | 1.0 |

## Worst 5 trades

| Time | DEX | Side | Qty | Fill | Market | Slip bps | Hidden $ |
|---|---|---|---|---|---|---|---|
| 2026-12-12T16:09:43Z | orca | buy | 77.140810457 | 58.006696188236056 | 57.98689452944345 | 3.4 | 1.53 |
| 2026-12-12T16:09:58Z | orca | buy | 60.216666947 | 58.00386705390849 | 57.98689452944345 | 2.9 | 1.02 |
| 2026-12-12T16:11:45Z | orca | sell | 81.23714482 | 57.995229211365974 | 58.00379376893037 | 1.5 | 0.7 |
| 2026-12-12T16:09:41Z | orca | buy | 27.1585764 | 58.00669618823604 | 57.98689452944345 | 3.4 | 0.54 |
| 2026-12-12T16:11:49Z | orca | sell | 57.685885581 | 57.99588985942179 | 58.00379376893037 | 1.4 | 0.46 |

Method: adverse slippage = fill vs market reference at trade time (buy: fill-market, sell: market-fill), plus reported fees. Reference-price choice moves the numbers; treat as audit evidence, not accounting.
