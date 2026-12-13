#!/usr/bin/env python3
"""Regenerate README screenshots (PIL, research-ledger identity).

The build VM has no browser, so these are rendered from real captured
outputs — every number comes from examples/*.json|md, and each image
states its source in the footer. See assets/README.md (provenance).
Requires Pillow (dev-only; the agent itself is stdlib-only).
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PAPER, PANEL, INK = (233, 237, 228), (246, 247, 241), (29, 43, 35)
PINE, OCHRE, BRICK, MUTED = (23, 102, 63), (138, 93, 14), (163, 53, 42), (90, 104, 94)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def verdict_color(v):
    return PINE if v.startswith("RESEARCH") else OCHRE if v.startswith("WATCH") else BRICK


def verdict_sheet():
    rows = []
    for name in ("sol", "jup", "bonk", "usdc"):
        d = json.loads((ROOT / f"examples/live-{name}.json").read_text())
        price = next(f["value"] for f in d["facts"] if f["label"] == "Price")
        rows.append((d["symbol"], d["name"], price, d["risk_score"],
                     d["verdict"].split(" —")[0]))
    rows.sort(key=lambda r: r[3])
    img = Image.new("RGB", (1200, 640), PAPER)
    dr = ImageDraw.Draw(img)
    dr.rectangle([40, 40, 1160, 600], fill=PANEL, outline=INK, width=2)
    dr.text((70, 65), "LongTail Scout — verdict ledger", font=font(SERIF, 40), fill=INK)
    dr.text((70, 120), "Safest-first · risk 0-100, lower is safer · every figure cites its endpoint",
            font=font(SANS, 22), fill=MUTED)
    dr.line([70, 165, 1130, 165], fill=INK, width=3)
    dr.line([70, 172, 1130, 172], fill=INK, width=1)
    y = 195
    for col, x in (("TOKEN", 70), ("PRICE", 520), ("VERDICT", 760), ("RISK", 1010)):
        dr.text((x, y), col, font=font(SANS_B, 20), fill=MUTED)
    y += 45
    for sym, name, price, risk, verdict in rows:
        dr.line([70, y - 8, 1130, y - 8], fill=(200, 206, 194), width=1)
        dr.text((70, y), sym, font=font(SANS_B, 30), fill=INK)
        dr.text((180, y + 4), name, font=font(SANS, 24), fill=MUTED)
        dr.text((520, y + 2), price, font=font(MONO, 26), fill=INK)
        c = verdict_color(verdict)
        dr.rounded_rectangle([760, y, 760 + 22 + dr.textlength(verdict, font=font(SANS_B, 22)), y + 38],
                             4, outline=c, width=2)
        dr.text((771, y + 5), verdict, font=font(SANS_B, 22), fill=c)
        dr.text((1010, y), f"{risk}", font=font(SANS_B, 32), fill=c)
        dr.text((1010 + dr.textlength(f"{risk}", font=font(SANS_B, 32)) + 4, y + 8),
                "/100", font=font(SANS, 20), fill=MUTED)
        y += 72
    dr.text((70, 545), "Real CoinGecko data captured 11 Dec 2026 (examples/live-*.json) — snapshot, not current prices.",
            font=font(SANS, 19), fill=MUTED)
    img.save(ROOT / "assets/screenshot-verdict-ledger.png")
    return rows


def rpc_memo_sheet():
    d = json.loads((ROOT / "examples/live-bonk-rpc-2026-12-12.json").read_text())
    oc = d["onchain_verification"]
    img = Image.new("RGB", (1200, 800), PAPER)
    dr = ImageDraw.Draw(img)
    dr.rectangle([40, 40, 1160, 760], fill=PANEL, outline=INK, width=2)
    dr.text((70, 65), f"{d['name']} ({d['symbol']}) — {d['verdict'].split(' —')[0]}",
            font=font(SERIF, 40), fill=INK)
    dr.text((70, 122), f"Risk {d['risk_score']}/100 · itemised checks · live 12 Dec 2026",
            font=font(SANS, 23), fill=MUTED)
    dr.line([70, 168, 1130, 168], fill=INK, width=3)
    dr.line([70, 175, 1130, 175], fill=INK, width=1)
    y = 200
    for check in d["checks"]:
        c = {"PASS": PINE, "WARN": OCHRE, "FAIL": BRICK}.get(check["verdict"], MUTED)
        dr.text((70, y), check["verdict"], font=font(SANS_B, 22), fill=c)
        dr.text((210, y), check["name"], font=font(SANS, 24), fill=INK)
        dr.text((1040, y), f"+{check['points']}", font=font(MONO, 24), fill=c)
        y += 42
    y += 12
    dr.rectangle([70, y, 1130, y + 92], outline=PINE, width=2)
    dr.text((92, y + 14), f"Verified on-chain: {oc['outcome']} · {oc['program']} · slot {oc['slot']}",
            font=font(SANS_B, 25), fill=PINE)
    dr.text((92, y + 50), "Solana RPC getAccountInfo confirms CoinGecko authority flags",
            font=font(SANS, 21), fill=MUTED)
    dr.text((70, y + 112), "Source: examples/live-bonk-rpc-2026-12-12.md — real CoinGecko + Solana RPC, 12 Dec 2026.",
            font=font(SANS, 19), fill=MUTED)
    img.save(ROOT / "assets/screenshot-live-bonk-memo.png")
    return oc


if __name__ == "__main__":
    print("verdict rows:", verdict_sheet())
    print("onchain:", rpc_memo_sheet()["outcome"])
    print("screenshots regenerated in assets/")
