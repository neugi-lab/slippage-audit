# Slippage Audit

**Your Solana DEX fills leak money you never see. This tool measures it, trade by trade.**

[![CI](https://github.com/neugi-lab/slippage-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/neugi-lab/slippage-audit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-a3ff00.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-111310.svg)](https://www.python.org/)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-a3ff00.svg)](#run-it-one-command-offline)

Every fill is compared with the market reference price at trade time.
Adverse slippage plus fees is totalled per trade, per DEX/route, and for the
whole wallet, with the worst trades named. No profit claims, no trade
execution, no signing, no custody. Audit evidence only.

Built for the CoinGecko x Superteam Long Tail hackathon, Trading &
Financial Markets track, December 2026. Data by CoinGecko.

[![Watch the 89-second demo](assets/demo-poster.png)](https://github.com/neugi-lab/slippage-audit/releases/download/v1.0.0/demo.mp4)

[Watch the 89-second demo video](https://github.com/neugi-lab/slippage-audit/releases/download/v1.0.0/demo.mp4)
(English narration, captions in [`demo.srt`](demo.srt), also in the repo as
`demo.mp4`). Chapters: 0:00 the leak, 0:15 fill vs market, 0:30 median and
tail, 0:45 which route leaks most, 0:59 skeptical second opinion, 1:14 run it.

## The numbers

Live first, because that is the point. Both runs are dated snapshots with
full reports in [`results/`](results/).

| Run | Trades | Notional | Hidden cost | Hidden bps | Median slip | Over 100 bps |
|---|---|---|---|---|---|---|
| **Live, Orca SOL/USDC pool** (12 Dec 2026) | 300 | $84,502.91 | **$8.15** | **1.0** | 1.5 bps | 0 |
| Live, wallet across DEXes (12 Dec 2026) | 50 | $1,105.64 | -$1.76 | -15.9 | 0.0 bps | 11 |
| Offline demo, synthetic wallet | 60 | $301,455.97 | **$2,357.13** | **78.2** | 39.5 bps | 6 |

Read that table honestly:

- On a liquid pool (Orca SOL/USDC, `Czfq3xZZ...`), execution was tight:
  1.0 bps total hidden cost across 300 real trades. The tool says so instead
  of inventing a leak. Full report: [`results/report-live-pool.md`](results/report-live-pool.md).
- On a wallet trading illiquid memecoin pools, the median was 0.0 bps but
  11 of 50 trades printed over 100 bps and 5 over 1000 bps. Those outliers
  are flagged in the report, not claimed as slippage: on illiquid pools a
  1-minute reference usually lags a fast move. Negative hidden cost means
  fills beat the reference. Full report: [`results/report-live-wallet.md`](results/report-live-wallet.md).
- The offline demo wallet is synthetic and labelled as such, so anyone can
  run the audit with no API key. Its 78.2 bps is what a leaky wallet looks
  like: slippage $1,603.54 plus fees $753.59, worst fill 280.2 bps.
  Full report: [`results/report.md`](results/report.md).

![Demo evidence: slippage distribution and hidden cost by DEX](assets/demo-evidence.png)

Chart generated from the bundled sample wallet by
[`tools/make_assets.py`](tools/make_assets.py), which asserts every total
against `results/report.md` before drawing, so the picture cannot drift
from the audited numbers. By route in the demo: Orca 89.9 bps ($656.06),
Meteora 87.5 bps ($733.70), Jupiter route 69.2 bps ($557.19),
Raydium 64.0 bps ($410.18), 15 trades each.

## Run it (one command, offline)

```bash
git clone https://github.com/neugi-lab/slippage-audit.git
cd slippage-audit
python3 slippage_audit.py demo
```

Python 3.10+, standard library only, no install step. Audits the bundled
sample wallet and writes `results/report.md`:
$301,455.97 notional, **$2,357.13 hidden cost, 78.2 bps of notional**,
median slippage 39.5 bps, 6 trades over 100 bps.

## Live mode (CoinGecko Onchain)

```bash
export COINGECKO_API_KEY=<your key>   # Analyst plan for wallet trades
python3 slippage_audit.py live --wallet <solana wallet address>
# or audit one pool's trades:
python3 slippage_audit.py live --pool <solana pool address>
```

CoinGecko data drives the product. Base
`https://pro-api.coingecko.com/api/v3`, header `x-cg-pro-api-key`:

| Endpoint | What it feeds |
|---|---|
| `GET /onchain/networks/solana/wallets/{address}/trades` (Analyst+) | The wallet's real DEX trades across pools: DEX, side, amounts, tx hash |
| `GET /onchain/networks/solana/pools/{pool}/trades` | Pool-level trades |
| `GET /onchain/networks/solana/pools/{pool}` | Base/quote token and DEX, so every trade normalises into base-token terms |
| `GET /onchain/networks/solana/pools/{pool}/ohlcv/minute` | Market reference: close of the last completed 1-minute candle before each trade |

Solana integration is the product itself: real Solana DEX fills (Raydium,
Orca, Meteora, Jupiter routes and more), identified by transaction
signature, audited against onchain pool prices. Read-only.

## How it works

```mermaid
flowchart LR
    A[CoinGecko Onchain<br/>wallet / pool trades] --> B[Normalise to<br/>base-token terms]
    C[CoinGecko OHLCV<br/>1-minute candles] --> D[Reference price<br/>prior completed candle]
    B --> E[Fill = volume_in_usd /<br/>base_token_amount]
    D --> F{Adverse slippage<br/>buy: fill - market<br/>sell: market - fill}
    E --> F
    F --> G[Hidden cost = slippage + fees<br/>per trade, per DEX, wallet total]
    G --> H[Report: totals, median, p90,<br/>worst 5 trades named]
```

Two mapping decisions were verified against live Analyst responses, and
getting either wrong silently corrupts every number:

1. **The fill is `volume_in_usd / base_token_amount`.**
   `price_from_in_usd` / `price_to_in_usd` look like fills but are reference
   snapshots. The tool never uses them as fills.
2. **The reference has no lookahead.** It is the close of the last
   *completed* 1-minute candle before the trade, never the containing
   candle's close, which would peek at prices after the fill.

Anomalous trades and trades that do not involve the pool's base token are
skipped, not guessed at. Both decisions are locked in by tests.

## Optional: skeptical second opinion

```bash
export SUBQ_API_KEY=<your key>
python3 slippage_audit.py demo --subq
```

The whole audit corpus goes to SubQ Savant in one request for a skeptical
verdict that must quote the numbers. In the recorded run (8,866 prompt
tokens, one request) it reconciled the totals exactly, caught that fees are
32% of the hidden cost, and named Meteora the most consistent leaker:
Orca's mean is one 280.2 bps trade, Meteora leaks across four trades.
Full verdict: [`results/report-subq.md`](results/report-subq.md).

## Method and honest limits

- Adverse slippage: buy = fill minus market, sell = market minus fill.
  Fills that beat the reference count negative; nothing is floored at zero.
- Reference-price choice moves the numbers. The OHLCV close is an audit
  reference, not a fair-value oracle. Treat results as evidence, not
  accounting.
- Illiquid pools produce extreme prints when the 1-minute reference lags a
  fast move. Trades over 1000 bps are counted and flagged as outliers in
  the report instead of being claimed as proven slippage.
- Fees in live mode are reported as 0 until fee fields are verified against
  a live Analyst response; slippage is still measured. In the demo, fees
  are part of the sample data.
- Live numbers are dated snapshots of the latest trades at run time.
  Rerunning gives a newer window, not the same figures.
- The demo wallet is synthetic. It exists so the audit runs offline with
  no key; it is not evidence about any real wallet or DEX.

## Tests

```bash
python3 -m unittest discover tests
```

7 tests, run in CI on Python 3.10 and 3.12: buy/sell slippage sign, empty
input, fill mapping (volume over base quantity) for buys and sells,
anomalous/foreign trade skipping, and the no-lookahead reference.

## Repository layout

```
slippage_audit.py        the audit tool (demo, live, --subq), stdlib only
examples/sample_wallet.json   synthetic 60-trade wallet for the offline demo
results/                 dated audit reports (live pool, live wallet, demo, SubQ)
assets/                  demo poster + evidence chart (generated, asserted)
demo.mp4 / demo.srt      89-second demo video + captions
tests/test_audit.py      7 unit tests
tools/make_assets.py     regenerate assets/ from the sample wallet
tools/make_video.py      demo scene frames
```

## Contributing

Issues and pull requests welcome. Keep the two verified mapping decisions
(fill formula, no-lookahead reference) intact, add a test for any behaviour
change, and never commit API keys. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, NeuGI contributors. Market data by CoinGecko.
