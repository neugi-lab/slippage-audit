#!/usr/bin/env python3
"""Execution-Quality / Slippage Audit for Solana DEX trades.

Every fill is compared with the market reference price at trade time.
Hidden cost = adverse slippage + fees. No profit claims, no trade execution.

Modes:
  demo   offline, bundled synthetic sample wallet (labelled as such)
  live   CoinGecko Onchain API (Analyst plan): pool trades + pool OHLCV
         for a Solana pool; each trade audited vs the OHLCV close of its
         candle. Needs COINGECKO_API_KEY.
  --subq optional: send the whole audit corpus in ONE SubQ Savant request
         for a skeptical second-opinion verdict. Needs SUBQ_API_KEY.
"""
import argparse, json, os, statistics, sys, urllib.request, urllib.error
from collections import defaultdict
from pathlib import Path

CG_BASE = "https://pro-api.coingecko.com/api/v3"
SUBQ_URL = "https://api.subq.ai/v1/chat/completions"
SUBQ_MODEL = "subq-savant-1.4"  # overridden by --model if needed


def audit_trades(trades):
    rows = []
    for t in trades:
        fill, mkt, qty = t["fill_price_usd"], t["market_price_usd"], t["qty"]
        adverse = (fill - mkt) if t["side"] == "buy" else (mkt - fill)
        slip_usd = adverse * qty
        slip_bps = adverse / mkt * 10000 if mkt else 0.0
        rows.append({**t, "slippage_bps": round(slip_bps, 1),
                     "slippage_usd": round(slip_usd, 2),
                     "hidden_cost_usd": round(slip_usd + t.get("fee_usd", 0), 2),
                     "notional_usd": round(fill * qty, 2)})
    total_notional = sum(r["notional_usd"] for r in rows)
    total_slip = sum(r["slippage_usd"] for r in rows)
    total_fees = sum(r.get("fee_usd", 0) for r in rows)
    by_dex = defaultdict(lambda: {"trades": 0, "hidden": 0.0, "notional": 0.0})
    for r in rows:
        d = by_dex[r.get("dex", "unknown")]
        d["trades"] += 1; d["hidden"] += r["hidden_cost_usd"]; d["notional"] += r["notional_usd"]
    bps = [r["slippage_bps"] for r in rows]
    summary = {
        "trades": len(rows),
        "notional_usd": round(total_notional, 2),
        "slippage_usd": round(total_slip, 2),
        "fees_usd": round(total_fees, 2),
        "hidden_cost_usd": round(total_slip + total_fees, 2),
        "hidden_cost_bps_of_notional": round((total_slip + total_fees) / total_notional * 10000, 1) if total_notional else 0,
        "median_slippage_bps": round(statistics.median(bps), 1) if bps else 0,
        "p90_slippage_bps": round(sorted(bps)[int(len(bps) * 0.9) - 1], 1) if len(bps) >= 10 else (max(bps) if bps else 0),
        "trades_over_100bps": sum(1 for b in bps if b > 100),
        "trades_over_1000bps": sum(1 for b in bps if abs(b) > 1000),
        "by_dex": {k: {"trades": v["trades"], "hidden_cost_usd": round(v["hidden"], 2),
                       "hidden_bps": round(v["hidden"] / v["notional"] * 10000, 1) if v["notional"] else 0}
                   for k, v in sorted(by_dex.items())},
        "worst_5": sorted(rows, key=lambda r: -r["hidden_cost_usd"])[:5],
    }
    return rows, summary


def render_report(rows, s, source_label):
    lines = [f"# Slippage Audit ({source_label})", "",
             f"- Trades audited: **{s['trades']}**  Notional: **${s['notional_usd']:,.2f}**",
             f"- Hidden cost (slippage + fees): **${s['hidden_cost_usd']:,.2f}** "
             f"({s['hidden_cost_bps_of_notional']} bps of notional)",
             f"- Slippage ${s['slippage_usd']:,.2f} + fees ${s['fees_usd']:,.2f}; "
             f"median {s['median_slippage_bps']} bps, p90 {s['p90_slippage_bps']} bps, "
             f"{s['trades_over_100bps']} trades over 100 bps",
             f"- Outliers over 1000 bps (either direction): {s.get('trades_over_1000bps',0)} "
             "(on illiquid pools these usually mean the 1-minute reference lagged a fast "
             "market move, not proven slippage; negative hidden cost = fills beat the reference)", "",
             "## By DEX / route", "",
             "| DEX | Trades | Hidden cost | Hidden bps |", "|---|---|---|---|"]
    for dex, v in s["by_dex"].items():
        lines.append(f"| {dex} | {v['trades']} | ${v['hidden_cost_usd']:,.2f} | {v['hidden_bps']} |")
    lines += ["", "## Worst 5 trades", "",
              "| Time | DEX | Side | Qty | Fill | Market | Slip bps | Hidden $ |",
              "|---|---|---|---|---|---|---|---|"]
    for r in s["worst_5"]:
        lines.append(f"| {r['ts']} | {r.get('dex','?')} | {r['side']} | {r['qty']} | "
                     f"{r['fill_price_usd']} | {r['market_price_usd']} | {r['slippage_bps']} | {r['hidden_cost_usd']} |")
    lines += ["", "Method: adverse slippage = fill vs market reference at trade time "
              "(buy: fill-market, sell: market-fill), plus reported fees. "
              "Reference-price choice moves the numbers; treat as audit evidence, not accounting."]
    return "\n".join(lines) + "\n"


def cg_get(path, key):
    req = urllib.request.Request(CG_BASE + path, headers={
        "x-cg-pro-api-key": key, "accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def _pool_info(pool, key):
    """Pool metadata: base/quote token addresses, DEX id, display name."""
    raw = cg_get(f"/onchain/networks/solana/pools/{pool}", key)
    item = raw["data"]; rel = item.get("relationships", {})
    def addr(kind):
        tid = rel.get(kind, {}).get("data", {}).get("id", "")
        return tid.split("_", 1)[1] if "_" in tid else tid
    return {"base": addr("base_token"), "quote": addr("quote_token"),
            "dex": rel.get("dex", {}).get("data", {}).get("id", "solana"),
            "name": item["attributes"].get("name", "pool")}


def _candles(pool, key):
    raw = cg_get(f"/onchain/networks/solana/pools/{pool}/ohlcv/minute?aggregate=1&limit=1000", key)
    return sorted(raw["data"]["attributes"]["ohlcv_list"], key=lambda c: c[0])


def _ref_price(candles, ts):
    """No-lookahead reference: close of the last completed 1-minute candle
    before the trade; fall back to the containing candle's open."""
    done = [c for c in candles if c[0] + 60 <= ts]
    if done:
        return done[-1][4]
    containing = [c for c in candles if c[0] <= ts]
    return containing[-1][1] if containing else None


def _normalise(a, info, candles):
    """Map one CoinGecko trade to base-token terms.

    Verified against live Analyst responses (12 Dec 2026): price_from/to
    are reference snapshots, not the effective fill. The effective fill is
    volume_in_usd divided by the base-token amount, for both buys
    (quote -> base) and sells (base -> quote)."""
    from datetime import datetime
    if a.get("is_anomalous"):
        return None
    base = info["base"]
    if a.get("from_token_address") == base:
        base_qty = float(a.get("from_token_amount") or 0)
    elif a.get("to_token_address") == base:
        base_qty = float(a.get("to_token_amount") or 0)
    else:
        return None
    volume = float(a.get("volume_in_usd") or 0)
    if not base_qty or not volume:
        return None
    ts = int(datetime.fromisoformat(a["block_timestamp"].replace("Z", "+00:00")).timestamp())
    ref = _ref_price(candles, ts)
    if not ref:
        return None
    return {"id": a.get("tx_hash", "?"), "ts": a["block_timestamp"],
            "dex": info["dex"], "side": a.get("kind", "buy"),
            "token": info["name"].split(" / ")[0], "qty": base_qty,
            "fill_price_usd": volume / base_qty,
            "market_price_usd": ref, "fee_usd": 0.0}


def live_trades(pool, key):
    """CoinGecko Onchain: pool trades audited vs prior-minute OHLCV close."""
    info = _pool_info(pool, key)
    candles = _candles(pool, key)
    raw = cg_get(f"/onchain/networks/solana/pools/{pool}/trades", key)
    return [t for t in (_normalise(i["attributes"], info, candles)
                        for i in raw.get("data", [])) if t]


def live_wallet_trades(wallet, key, per_page=300):
    """CoinGecko Onchain Analyst+: wallet trades across pools; each pool's
    base token and OHLCV reference resolved once and cached."""
    raw = cg_get(f"/onchain/networks/solana/wallets/{wallet}/trades?per_page={per_page}", key)
    cache = {}
    trades = []
    for item in raw.get("data", []):
        a = item["attributes"]; pool = a.get("pool_address")
        if not pool:
            continue
        if pool not in cache:
            try:
                cache[pool] = (_pool_info(pool, key), _candles(pool, key))
            except Exception:
                cache[pool] = None
        if not cache[pool]:
            continue
        info, candles = cache[pool]
        t = _normalise(a, info, candles)
        if t:
            trades.append(t)
    return trades


def subq_verdict(report_md, rows, model):
    key = os.environ.get("SUBQ_API_KEY", "")
    if not key:
        raise SystemExit("SUBQ_API_KEY not set")
    corpus = report_md + "\n\nALL TRADES JSON:\n" + json.dumps(rows)
    prompt = ("You are a skeptical execution-quality auditor. The corpus below is a complete "
              "slippage audit. In under 250 words: (1) is the hidden-cost claim credible, "
              "(2) which DEX/route leaks most and why, (3) one concrete fix. Quote exact "
              "numbers from the corpus; invent nothing.\n\n" + corpus)
    body = json.dumps({"model": model, "temperature": 1, "max_tokens": 4000,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(SUBQ_URL, data=body, method="POST", headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=900) as r:
        out = json.loads(r.read())
    return out["choices"][0]["message"]["content"], out.get("usage", {})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["demo", "live"])
    ap.add_argument("--pool", help="Solana pool address (live mode)")
    ap.add_argument("--wallet", help="Solana wallet address (live mode, Analyst+)")
    ap.add_argument("--subq", action="store_true", help="one Savant verdict request")
    ap.add_argument("--per-page", type=int, default=300, help="wallet trades to fetch (live wallet mode)")
    ap.add_argument("--model", default=SUBQ_MODEL)
    ap.add_argument("--out", default="results/report.md")
    args = ap.parse_args()
    if args.mode == "demo":
        data = json.loads((Path(__file__).parent / "examples/sample_wallet.json").read_text())
        trades, label = data["trades"], "offline demo, synthetic sample wallet"
    else:
        key = os.environ.get("COINGECKO_API_KEY", "")
        if not key or not (args.pool or args.wallet):
            raise SystemExit("live needs COINGECKO_API_KEY and --wallet or --pool")
        if args.wallet:
            trades, label = live_wallet_trades(args.wallet, key, args.per_page), f"CoinGecko Onchain live wallet {args.wallet[:8]}..."
        else:
            trades, label = live_trades(args.pool, key), f"CoinGecko Onchain live, pool {args.pool[:8]}..."
    rows, summary = audit_trades(trades)
    report = render_report(rows, summary, label)
    if args.subq:
        verdict, usage = subq_verdict(report, rows, args.model)
        report += f"\n## SubQ Savant skeptical verdict (one request, usage {usage})\n\n{verdict}\n"
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report)
    print(report)
    print(f"DEMO OK: {summary['trades']} trades, hidden ${summary['hidden_cost_usd']:,.2f} "
          f"({summary['hidden_cost_bps_of_notional']} bps) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
