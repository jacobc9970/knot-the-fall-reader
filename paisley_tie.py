"""Paisley version of the Water Fall tie code (BLUE ONLY).
usage: python paisley_tie.py "ALL CLEAR"      -> paisley_strip_blue.png (print file), paisley_mockup_blue.png (tie mockup)

Each code symbol is a paisley of the SAME size; its body colour (one of 5 blues) is the symbol.
Everything else is decoration: smaller bright paisleys (too small to be read as symbols), and
dark low-contrast big paisleys, vines, pendulum arcs, curls and dotted trails (too dark to be seen).
"""
import sys, math, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from wf_common import PALETTES, symbols_for

W, H, SS = 1200, 6000, 2
LANES, ROWS = 6, 30
PITCH_X = 118
TOP, BOT = 420, 5800
R_CODE = 34
GROUND, TONES, _ = PALETTES["blue"]
DECOR = (14, 22, 50)          # darker than every tone, brighter than the ground: the "low-contrast navy"
RING = GROUND                 # inner detail lines are ground-coloured (do not change the symbol colour)

def spine(R, hand, curl, tilt_deg, n=70):
    """Centre line of a paisley: bulb at (0,0), tail running up then curling sideways. -> list of (x, y, radius)."""
    L = 2.5 * R
    x = y = 0.0; out = []
    t = math.radians(tilt_deg); c, s_ = math.cos(t), math.sin(t)
    for i in range(n + 1):
        s = i / n
        r = R * (1 - s) ** 1.1 + 1.2
        out.append((x * c - y * s_, x * s_ + y * c, r))
        phi = -math.pi / 2 + hand * curl * s ** 1.3
        x += math.cos(phi) * L / n; y += math.sin(phi) * L / n
    return out

def stamp(dr, pts, cx, cy, color, k=1.0, shrink=0.0):
    for x, y, r in pts:
        rr = r * k - shrink
        if rr > 0:
            dr.ellipse([(cx + x - rr) * SS, (cy + y - rr) * SS, (cx + x + rr) * SS, (cy + y + rr) * SS], fill=color)

def paisley(dr, cx, cy, R, hand, curl, tilt, color, detail=True, ring=RING):
    pts = spine(R, hand, curl, tilt)
    stamp(dr, pts, cx, cy, color)
    if detail:                                           # inner outline + little dots, ground-coloured, <20% of the body
        stamp(dr, pts[:46], cx, cy, ring, k=0.55)
        stamp(dr, pts[:46], cx, cy, color, k=0.55, shrink=max(2.2, 0.085 * R))
        for i, rad in ((0, 0.16), (14, 0.09), (24, 0.07)):
            x, y, r = pts[i]
            rr = max(1.5, rad * R)
            dr.ellipse([(cx + x - rr) * SS, (cy + y - rr) * SS, (cx + x + rr) * SS, (cy + y + rr) * SS], fill=ring)
    return [(cx + x, cy + y, r) for x, y, r in pts[::5]]

def dots_along(dr, rnd, curve, step, rad, color):
    acc = 0; px, py = curve[0]
    for x, y in curve[1:]:
        acc += math.hypot(x - px, y - py); px, py = x, y
        if acc >= step:
            acc = 0; rr = rad * rnd.uniform(0.7, 1.3)
            dr.ellipse([(x - rr) * SS, (y - rr) * SS, (x + rr) * SS, (y + rr) * SS], fill=color)

def line(dr, curve, width, color):
    dr.line([(x * SS, y * SS) for x, y in curve], fill=color, width=int(width * SS), joint="curve")

def spiral(cx, cy, r0, turns, ph, hand):
    pts = []
    for i in range(60):
        a = ph + hand * i / 59 * turns * 2 * math.pi
        r = r0 * (1 - i / 62)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def build(message, out_png="paisley_strip_blue.png", meta_json="paisley_meta.json", seed=11):
    rnd = random.Random(seed)
    cap = LANES * ROWS
    payload, all_syms = symbols_for(message, cap)
    img = Image.new("RGB", (W * SS, H * SS), GROUND)
    dr = ImageDraw.Draw(img)

    # --- 1. dark decoration: pendulum arcs, vines, curls, dotted trails, big dim paisleys (all below the decoder threshold)
    for _ in range(26):                                  # oval pendulum loops
        cx, cy = rnd.uniform(0, W), rnd.uniform(0, H)
        a, b = rnd.uniform(160, 460), rnd.uniform(260, 900)
        a0 = rnd.uniform(0, 360); span = rnd.uniform(120, 300)
        crv = [(cx + a * math.cos(math.radians(t)), cy + b * math.sin(math.radians(t)))
               for t in np.linspace(a0, a0 + span, 90)]
        line(dr, crv, rnd.uniform(2.5, 4.5), DECOR)
        if rnd.random() < 0.6:
            crv2 = [(cx + (a + 24) * math.cos(math.radians(t)), cy + (b + 24) * math.sin(math.radians(t)))
                    for t in np.linspace(a0, a0 + span, 90)]
            dots_along(dr, rnd, crv2, 17, 3.2, DECOR)
    for _ in range(34):                                  # falling vines with curls
        x0 = rnd.uniform(-60, W + 60); A = rnd.uniform(25, 85); lam = rnd.uniform(900, 2000); ph = rnd.uniform(0, 6.3)
        y_start = rnd.uniform(-200, H - 600); y_end = min(H + 100, y_start + rnd.uniform(1500, 3800))
        crv = [(x0 + A * math.sin(2 * math.pi * (y - y_start) / lam + ph) + 0.03 * (y - y_start), y) for y in np.arange(y_start, y_end, 12)]
        line(dr, crv, rnd.uniform(3, 5.5), DECOR)
        for k in range(8, len(crv) - 8, rnd.randint(14, 24)):
            hand = rnd.choice((-1, 1))
            x, y = crv[k]
            line(dr, spiral(x + hand * 26, y, 26, 1.3, 0 if hand > 0 else math.pi, hand), 3.2, DECOR)
        dots_along(dr, rnd, [(x + 18, y) for x, y in crv], 26, 2.6, DECOR)
    for _ in range(46):                                  # big dim paisleys, overlapping freely
        paisley(dr, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(46, 92), rnd.choice((-1, 1)), rnd.uniform(1.2, 2.3),
                rnd.uniform(-25, 25), DECOR, detail=True, ring=GROUND)

    # --- 2. the code paisleys (all same size, colour = symbol), lane by lane, top to bottom
    code_circles = []; truth = []
    k = 0
    for lane in range(LANES):
        hand = 1 if lane % 2 == 0 else -1
        for row in range(ROWS):
            sym = all_syms[k]; k += 1
            y = TOP + row * (BOT - TOP) / ROWS + (0.5 * (BOT - TOP) / ROWS if lane % 2 else 0) + rnd.uniform(-5, 5)
            x = W / 2 + (lane - (LANES - 1) / 2) * PITCH_X + 14 * math.sin(2 * math.pi * y / 1100 + 0.3) + rnd.uniform(-4, 4)
            h2 = hand if rnd.random() < 0.8 else -hand
            circ = paisley(dr, x, y, R_CODE, h2, rnd.uniform(1.0, 1.7), h2 * rnd.uniform(3, 12), TONES[sym])
            code_circles += circ; truth.append((lane, row, sym, round(x), round(y)))

    # --- 3. bright decoration in the same five blues, in sizes the decoder rejects:
    #        small/medium (< 0.5x a code paisley's area) and big (> 1.6x). Never touching a code paisley.
    cc = np.array(code_circles)
    ref = cc.copy()
    plan = [(18, 66, 82), (300, 16, 20), (520, 8, 13), (150, 4, 6)]    # (count, Rmin, Rmax)
    nplaced = 0
    for count, r0, r1 in plan:
        got = tries = 0
        while got < count and tries < 40000:
            tries += 1
            R = rnd.uniform(r0, r1)
            hand = rnd.choice((-1, 1)); curl = rnd.uniform(1.2, 2.2); tilt = rnd.uniform(-35, 35)
            x, y = rnd.uniform(0, W), rnd.uniform(0, H)
            pts = np.array([(x + p, y + q, r) for p, q, r in spine(R, hand, curl, tilt)[::5]])
            near = ref[(np.abs(ref[:, 0] - x) < 260) & (np.abs(ref[:, 1] - y) < 300)]
            if len(near):
                dd = np.hypot(pts[:, None, 0] - near[None, :, 0], pts[:, None, 1] - near[None, :, 1]) - pts[:, None, 2] - near[None, :, 2]
                if dd.min() < 26: continue
            col = TONES[rnd.choices(range(5), weights=(3, 3, 3, 2, 2))[0]]
            ref = np.vstack([ref, pts]); paisley(dr, x, y, R, hand, curl, tilt, col, detail=R > 9)
            got += 1
        nplaced += got
    placed = [0] * (14 * nplaced)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(out_png, dpi=(339, 339))
    json.dump({"message": message, "lanes": LANES, "rows": ROWS, "truth": truth, "n_small": len(placed) // 14}, open(meta_json, "w"))
    return payload, truth

# ---------------- mockup ----------------
def blade_halfwidth(y_frac):
    t = min(1.0, y_frac / 0.60); sm = t * t * (3 - 2 * t)
    w = 0.72 + 0.28 * sm
    if y_frac < 0.045:                                   # pinched neck under the knot (no code up here)
        u = y_frac / 0.045; w = 0.58 + (0.72 - 0.58) * u * u * (3 - 2 * u)
    return 0.5 * w

def mockup(strip_png="paisley_strip_blue.png", out_png="paisley_mockup_blue.png", k=0.40):
    from scipy import ndimage
    strip = Image.open(strip_png).convert("RGB")
    bw, bh = int(W * k), int(H * k)
    blade = strip.resize((bw, bh), Image.LANCZOS)
    CW, CH, X0, Y0 = bw + 200, bh + 420, 100, 330      # canvas; blade top-left at (X0, Y0)
    def blade_poly():
        pts_l, pts_r = [], []
        for yy in np.linspace(0, 0.92, 120):
            hw = blade_halfwidth(yy) * bw
            pts_l.append((X0 + bw / 2 - hw, Y0 + yy * bh)); pts_r.append((X0 + bw / 2 + hw, Y0 + yy * bh))
        tip = (X0 + bw / 2, Y0 + bh)
        return pts_l + [tip] + pts_r[::-1]
    SSM = 3
    mask = Image.new("L", (CW * SSM, CH * SSM), 0)
    md = ImageDraw.Draw(mask)
    md.polygon([(x * SSM, y * SSM) for x, y in blade_poly()], fill=255)
    cxm = X0 + bw / 2
    knot = [(cxm - 150, 50), (cxm + 150, 50), (cxm + 170, 190), (cxm + 152, 300), (cxm + 140, 395), (cxm - 140, 395), (cxm - 152, 300), (cxm - 170, 190)]
    kmask = Image.new("L", (CW * SSM, CH * SSM), 0)
    ImageDraw.Draw(kmask).polygon([(x * SSM, y * SSM) for x, y in knot], fill=255)
    mask_b = mask.resize((CW, CH), Image.LANCZOS); mask_k = kmask.resize((CW, CH), Image.LANCZOS)
    full = np.maximum(np.asarray(mask_b), np.asarray(mask_k)).astype(float) / 255
    # fabric: blade pattern placed at (X0,Y0); knot uses the top of the pattern, shifted up so it fills
    fab = Image.new("RGB", (CW, CH), GROUND)
    fab.paste(blade, (X0, Y0))
    kn = Image.new("RGB", (CW, CH), GROUND)
    kn.paste(blade.crop((0, 700, bw, 1120)), (X0, 0))     # one clean piece of pattern for the knot (no repeat seam)
    km = np.asarray(mask_k).astype(float)[..., None] / 255
    fa = np.asarray(fab).astype(float); fk = np.asarray(kn).astype(float) * 0.78
    # knot sits on top of the blade
    arr = fa * (1 - km) + fk * km
    # silk shading: darker toward the edges (rounded fabric) + soft diagonal sheen + knot underside shadow
    dist = ndimage.distance_transform_edt(full > 0.5)
    edge = 0.62 + 0.38 * np.clip(dist / 26, 0, 1) ** 0.8
    yy, xx = np.mgrid[0:CH, 0:CW]
    sheen = 1 + 0.10 * np.exp(-(((xx - (cxm - 40) - 0.05 * yy) / 70.0) ** 2))
    kdist = ndimage.distance_transform_edt(km[..., 0] > 0.5)
    under = 1 - 0.35 * np.exp(-np.clip(ndimage.distance_transform_edt(km[..., 0] < 0.5) / 14, 0, 6)) * (km[..., 0] < 0.5)
    arr = np.clip(arr * (edge * sheen * under)[..., None], 0, 255)
    # compose on white with soft drop shadow
    white = np.full((CH, CW, 3), 255.0)
    sh = Image.fromarray((full * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
    sh = np.roll(np.asarray(sh).astype(float) / 255, (10, 12), axis=(0, 1))[..., None] * 0.28
    white = white * (1 - sh) + 90 * sh
    out = white * (1 - full[..., None]) + arr * full[..., None]
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_png)
    return full

if __name__ == "__main__":
    msg = sys.argv[1] if len(sys.argv) > 1 else "ALL CLEAR"
    payload, truth = build(msg)
    print("coded drops:", len(payload), "of", LANES * ROWS, "(rest are filler paisleys)")
    mockup()
