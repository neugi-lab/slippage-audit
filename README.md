# Slippage Audit: Execution-Quality Report for Solana DEX Trades

**Your fills leak money you never see. This tool measures it.**

Every DEX trade is compared with the market reference price at trade time.
Adverse slippage plus fees is totalled per trade, per DEX/route, and for the
whole wallet, with the worst trades named. No profit claims, no trade
execution, just audit evidence.

Built for the CoinGecko x Superteam Long Tail hackathon (Trading &
Financial Markets track) during the hackathon window, December 2026.

**[Watch the 89-second demo video](https://github.com/neugi-lab/slippage-audit/releases/download/v1.0.0/demo.mp4)** (English narration, also in the repo as `demo.mp4`)

## Run it (one command, offline)

```bash
python3 slippage_audit.py demo
```

Audits the bundled sample wallet (60 trades, synthetic and labelled as such):
$301,455.97 notional, **$2,357.13 hidden cost, 78.2 bps of notional**,
median slippage 39.5 bps, 6 trades over 100 bps. Report lands in
`results/report.md`. Python 3.10+, standard library only.

## Live mode (CoinGecko Onchain, Analyst plan)

```bash
export COINGECKO_API_KEY=<your Analyst key>   # never commit it
python3 slippage_audit.py live --wallet <solana wallet address>
# or audit one pool's trades:
python3 slippage_audit.py live --pool <solana pool address>
```

CoinGecko data drives the product:

- `GET /onchain/networks/solana/wallets/{address}/trades` (Analyst+):
  the wallet's real DEX trades across pools, with DEX, side, amounts, tx hash.
- `GET /onchain/networks/solana/pools/{pool}/trades`: pool-level trades.
- `GET /onchain/networks/solana/pools/{pool}`: base/quote token and DEX,
  so every trade is normalised into base-token terms.
- `GET /onchain/networks/solana/pools/{pool}/ohlcv/minute`: the market
  reference price, the close of the last completed 1-minute candle before
  each trade (no lookahead).

Effective fill is `volume_in_usd / base_token_amount`. We verified against
live Analyst responses that `price_from_in_usd` / `price_to_in_usd` are
reference snapshots, not the fill, so the tool never uses them as fills.

**Live-verified 12 Dec 2026** with the hackathon Analyst key
(`results/report-live-pool.md`): 300 real trades on the Orca SOL/USDC pool
(`Czfq3xZZ...`), $84,502.91 notional, hidden cost $8.15 (1.0 bps of
notional), median slippage 1.5 bps, zero trades over 100 bps. Wallet mode
also verified live across multiple DEXes (`results/report-live-wallet.md`); there
the median was 0.0 bps but illiquid memecoin pools produced >1000 bps
outliers where the 1-minute reference lagged a fast move, which the report
flags instead of claiming as slippage.

Base `https://pro-api.coingecko.com/api/v3`, header `x-cg-pro-api-key`.
Data credit: CoinGecko.

Solana integration is the product itself: real Solana DEX fills (Raydium,
Orca, Meteora, Jupiter routes), identified by transaction signature, audited
against onchain pool prices. Read-only; no signing, no custody.

## Optional SubQ Savant verdict

```bash
export SUBQ_API_KEY=<your key>
python3 slippage_audit.py demo --subq
```

The whole audit corpus goes to SubQ Savant in one request for a skeptical
second opinion that must quote the numbers. In our recorded run it
reconciled the totals exactly, caught that fees are 32% of the hidden cost,
and named Meteora the most consistent leaker. See `results/report-subq.md`.

## Method and honest limits

- Adverse slippage: buy = fill minus market, sell = market minus fill.
- Reference price choice moves the numbers. OHLCV close is an audit
  reference, not a fair-value oracle; treat results as evidence, not accounting.
- The bundled sample wallet is synthetic so judges can run offline with no
  key. Live numbers above are a dated snapshot of the latest 300 pool
  trades; rerunning gives a newer window, not the same figures.
- Fees in live mode are reported as 0 until fee fields are verified against
  a live Analyst response; slippage is still measured.

## Tests

```bash
python3 -m unittest discover tests
```

## License

MIT, NeuGI contributors. Data by CoinGecko.
