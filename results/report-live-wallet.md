# Slippage Audit (CoinGecko Onchain live wallet FHpcNSe6...)

- Trades audited: **50**  Notional: **$1,105.64**
- Hidden cost (slippage + fees): **$-1.76** (-15.9 bps of notional)
- Slippage $-1.76 + fees $0.00; median 0.0 bps, p90 193.2 bps, 11 trades over 100 bps
- Outliers over 1000 bps (either direction): 5 (on illiquid pools these usually mean the 1-minute reference lagged a fast market move, not proven slippage; negative hidden cost = fills beat the reference)

## By DEX / route

| DEX | Trades | Hidden cost | Hidden bps |
|---|---|---|---|
| meteora | 11 | $0.36 | 11.4 |
| meteora-dlmm-pro | 2 | $0.01 | 6.2 |
| orca | 1 | $0.11 | 21.0 |
| pancakeswap-v3-solana | 4 | $0.00 | 0.0 |
| pump-fun | 14 | $-8.14 | -241.0 |
| pumpswap | 14 | $5.90 | 180.5 |
| raydium | 1 | $0.00 | 0.0 |
| raydium-clmm | 3 | $0.00 | 0.0 |

## Worst 5 trades

| Time | DEX | Side | Qty | Fill | Market | Slip bps | Hidden $ |
|---|---|---|---|---|---|---|---|
| 2026-12-12T16:15:08Z | pumpswap | buy | 6714126.448224 | 1.1737525834387532e-05 | 1.115733964644432e-05 | 520.0 | 3.9 |
| 2026-12-12T16:14:59Z | pump-fun | buy | 1335522.796407 | 1.5099395264364981e-05 | 1.2714770452168171e-05 | 1875.5 | 3.18 |
| 2026-12-12T16:15:04Z | pumpswap | sell | 858760.818499 | 5.518049790906038e-05 | 5.7827545908498935e-05 | 457.7 | 2.27 |
| 2026-12-12T16:15:00Z | pumpswap | sell | 3875127.334394 | 1.0866603541906303e-05 | 1.115733964644432e-05 | 260.6 | 1.13 |
| 2026-12-12T16:15:01Z | pumpswap | buy | 2996943.924265 | 2.5002795048381218e-05 | 2.4647817930351443e-05 | 144.0 | 1.06 |

Method: adverse slippage = fill vs market reference at trade time (buy: fill-market, sell: market-fill), plus reported fees. Reference-price choice moves the numbers; treat as audit evidence, not accounting.
