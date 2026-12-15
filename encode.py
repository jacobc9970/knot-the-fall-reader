"""Encoder: text -> falling-drip tie strip PNG.   usage: python encode.py "ALL CLEAR" [out_prefix]"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from wf_common import *

PITCH_X, PITCH_Y, R_DROP, SS = 74, 84, 20, 3

def teardrop(draw, cx, cy, r, tilt_deg, color, ss):
    """Falling drop: round belly at the bottom, pointed tail toward the top. Coordinates scaled by ss."""
    d = r * 2.3
    tp = [(sign * r * math.sqrt(1 - (r / d) ** 2), -r * (r / d)) for sign in (-1, 1)]
    poly = [(0, -d)] + [tp[1], tp[0]]
    t = math.radians(tilt_deg); c, s = math.cos(t), math.sin(t)
    def tr(p): return ((cx + p[0] * c - p[1] * s) * ss, (cy + p[0] * s + p[1] * c) * ss)
    draw.polygon([tr(p) for p in poly], fill=color)
    draw.ellipse([(cx - r) * ss, (cy - r) * ss, (cx + r) * ss, (cy + r) * ss], fill=color)

def render(message, palette, out_png, seed=3):
    ground, tones, decor = PALETTES[palette]
    cap = LANES * ROWS
    payload, all_syms = symbols_for(message, cap)
    W = LANES * PITCH_X + 2 * 50
    H = ROWS * PITCH_Y + 2 * 60
    rnd = random.Random(seed)
    img = Image.new("RGB", (W * SS, H * SS), ground)
    dr = ImageDraw.Draw(img)
    # decoration only (dim, small): dotted falling lines between lanes and scattered specks. Decoder ignores them.
    for lane in range(LANES + 1):
        x = 50 + lane * PITCH_X - PITCH_X / 2
        for y in range(40, H - 40, 15):
            xx = x + 6 * math.sin(y / 70.0 + lane)
            dr.ellipse([(xx - 2) * SS, y * SS, (xx + 2) * SS, (y + 4) * SS], fill=decor)
    for _ in range(140):
        x, y = rnd.uniform(20, W - 20), rnd.uniform(20, H - 20)
        dr.ellipse([(x - 2.5) * SS, (y - 2.5) * SS, (x + 2.5) * SS, (y + 2.5) * SS], fill=decor)
    # the drops: lane by lane, top to bottom (falling order)
    k = 0
    for lane in range(LANES):
        for row in range(ROWS):
            sym = all_syms[k]; k += 1
            cx = 50 + PITCH_X / 2 + lane * PITCH_X + rnd.uniform(-5, 5)
            cy = 60 + 24 + row * PITCH_Y + (PITCH_Y / 2 if lane % 2 else 0) * 0.5 + rnd.uniform(-4, 4)
            teardrop(dr, cx, cy, R_DROP, rnd.uniform(-7, 7), tones[sym], SS)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(out_png)
    return payload

if __name__ == "__main__":
    msg = sys.argv[1] if len(sys.argv) > 1 else "ALL CLEAR"
    prefix = sys.argv[2] if len(sys.argv) > 2 else "strip"
    for pal in PALETTES:
        syms = render(msg, pal, f"{prefix}_{pal}.png")
        print(pal, "->", f"{prefix}_{pal}.png", f"({len(syms)} coded drops of {LANES*ROWS}; rest are decorative filler)")
    print("first 30 symbols:", "".join(map(str, build_frame(msg)[:30])))
