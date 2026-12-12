# Contributing

Thanks for looking. This is a small, single-file audit tool; keep it that way.

## Ground rules

- **Never commit API keys.** `COINGECKO_API_KEY` and `SUBQ_API_KEY` come from
  the environment only.
- **Do not change the two verified mapping decisions** without live evidence:
  fill = `volume_in_usd / base_token_amount` (never `price_from/to_in_usd`),
  and the reference is the close of the last completed 1-minute candle
  before the trade (no lookahead). Both are covered by tests.
- **Numbers must reconcile.** If you touch the sample wallet, the demo
  totals, `results/report.md`, the README table, and the evidence chart
  must all agree. `tools/make_assets.py` asserts this; run it.
- **Honest limits stay in the README.** Outliers on illiquid pools are
  flagged, not claimed as slippage. No profit claims.

## Workflow

```bash
python3 -m unittest discover tests   # 7 tests, must pass
python3 slippage_audit.py demo       # offline smoke test
```

Add a test for any behaviour change. CI runs Python 3.10 and 3.12.
The audit tool is standard-library only; asset generation
(`tools/make_assets.py`) may use matplotlib and Pillow.
