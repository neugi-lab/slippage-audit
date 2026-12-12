#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import subprocess, pathlib
W,H=1920,1080; BG=(17,19,16); CREAM=(243,238,226); MUTED=(154,160,143); VOLT=(163,255,0); AMBER=(232,169,75)
B="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"; R="/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"; M="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def f(p,s): return ImageFont.truetype(p,s)
scenes=[
 ("$2,357 LEAKED","60 trades  ·  $301,456 notional  ·  78.2 bps hidden cost","Your DEX fills leak money you never see."),
 ("FILL vs MARKET","CoinGecko Onchain: wallet trades + pool trades + pool OHLCV (Solana)","Every fill judged against the market at trade time."),
 ("MEDIAN 39.5 BPS","6 trades over 100 bps  ·  worst fill 280.2 bps","Adverse slippage plus fees, per trade, per DEX."),
 ("ORCA 89.9 · METEORA 87.5","Jupiter 69.2 bps  ·  Raydium 64.0 bps hidden","Which route leaks most, named with numbers."),
 ("SUBQ SKEPTICAL VERDICT","One Savant request reconciled every total exactly","Fees are a third of the hidden cost. It caught that."),
 ("SLIPPAGE AUDIT","python3 slippage_audit.py demo   ·   live: --wallet <address>","No profit claims. Audit evidence. By NeuGI, data by CoinGecko."),
]
pathlib.Path("frames").mkdir(exist_ok=True)
for i,(big,sub,cap) in enumerate(scenes):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,10],fill=VOLT)
    d.text((90,60),"SLIPPAGE AUDIT · SOLANA EXECUTION QUALITY",font=f(M,30),fill=MUTED)
    d.text((W-90,60),f"{i+1:02d} / 06",font=f(M,30),fill=MUTED,anchor="ra")
    d.text((90,380),big,font=f(B,110),fill=CREAM)
    d.text((90,540),sub,font=f(R,44),fill=AMBER)
    d.text((90,920),cap,font=f(B,46),fill=VOLT)
    img.save(f"frames/scene{i}.png")
print("frames ok")
