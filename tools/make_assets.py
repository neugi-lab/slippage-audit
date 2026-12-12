#!/usr/bin/env python3
"""Regenerate README evidence assets from the bundled sample wallet.

Numbers are asserted against results/report.md so the chart can never
drift from the audited totals. Run: python3 tools/make_assets.py
Needs matplotlib + Pillow (asset generation only; the audit tool itself
is standard-library only).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from slippage_audit import audit_trades

ROOT = Path(__file__).resolve().parent.parent
BG, CREAM, MUTED, VOLT, AMBER = "#111310", "#f3eee2", "#9aa08f", "#a3ff00", "#e8a94b"

trades = json.loads((ROOT / "examples/sample_wallet.json").read_text())["trades"]
rows, s = audit_trades(trades)
assert s["trades"] == 60 and s["notional_usd"] == 301455.97, s
assert s["hidden_cost_usd"] == 2357.13 and s["hidden_cost_bps_of_notional"] == 78.2, s
assert s["median_slippage_bps"] == 39.5 and s["trades_over_100bps"] == 6, s
assert s["by_dex"]["Orca"]["hidden_bps"] == 89.9 and s["by_dex"]["Meteora"]["hidden_bps"] == 87.5, s

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": CREAM,
                     "axes.edgecolor": MUTED, "axes.labelcolor": CREAM,
                     "xtick.color": MUTED, "ytick.color": MUTED})
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.6), dpi=150)
fig.patch.set_facecolor(BG)
for ax in (ax1, ax2):
    ax.set_facecolor(BG)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.grid(axis="y", color=MUTED, alpha=0.25, linewidth=0.6)
    ax.set_axisbelow(True)

bps = sorted(r["slippage_bps"] for r in rows)
ax1.hist(bps, bins=[-50, 0, 25, 50, 75, 100, 150, 200, 300], color=AMBER, edgecolor=BG)
ax1.axvline(39.5, color=VOLT, linewidth=2, label="median 39.5 bps")
ax1.axvline(100, color=CREAM, linewidth=1.2, linestyle="--", label="100 bps (6 trades over)")
ax1.set_xlabel("Adverse slippage per trade (bps)")
ax1.set_ylabel("Trades")
ax1.set_title("Demo wallet: slippage distribution (60 trades, synthetic)", color=CREAM, fontsize=11, loc="left")
ax1.legend(facecolor=BG, edgecolor=MUTED, labelcolor=CREAM, fontsize=9)

dex = sorted(s["by_dex"].items(), key=lambda kv: -kv[1]["hidden_bps"])
names = [k for k, _ in dex]; vals = [v["hidden_bps"] for _, v in dex]
dollars = [v["hidden_cost_usd"] for _, v in dex]
bars = ax2.bar(names, vals, color=[VOLT if v == max(vals) else AMBER for v in vals], edgecolor=BG)
for bar, v, d in zip(bars, vals, dollars):
    ax2.text(bar.get_x() + bar.get_width() / 2, v + 2, f"{v} bps\n\\${d:,.2f}",
             ha="center", color=CREAM, fontsize=9)
ax2.set_ylim(0, max(vals) * 1.25)
ax2.set_ylabel("Hidden cost (bps of notional)")
ax2.set_title("Hidden cost by DEX / route (15 trades each)", color=CREAM, fontsize=11, loc="left")

fig.suptitle(r"Slippage Audit demo evidence: \$301,455.97 notional, \$2,357.13 hidden (78.2 bps)",
             color=CREAM, fontsize=13, x=0.015, ha="left", fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.92))
out = ROOT / "assets/demo-evidence.png"
fig.savefig(out, facecolor=BG)
print("wrote", out)

# Poster: first demo frame + play affordance, from demo.mp4 via ffmpeg if present.
import subprocess, shutil
if shutil.which("ffmpeg"):
    poster = ROOT / "assets/demo-poster.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", str(ROOT / "demo.mp4"),
                    "-frames:v", "1", str(poster)], check=True)
    from PIL import Image, ImageDraw, ImageFont
    img = Image.open(poster).convert("RGB"); d = ImageDraw.Draw(img)
    cx, cy, r = int(img.width * 0.80), img.height // 2, 90
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(163, 255, 0))
    d.polygon([(cx - 28, cy - 42), (cx - 28, cy + 42), (cx + 48, cy)], fill=(17, 19, 16))
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", 40)
    except OSError:
        font = ImageFont.load_default()
    d.text((cx, cy + r + 36), "Watch the 89-second demo", font=font, fill=(243, 238, 226), anchor="ma")
    img.save(poster)
    print("wrote", poster)
