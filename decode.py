"""Decoder: tie-strip PNG (or photo-like image) -> text.   usage: python decode.py strip_blue.png"""
import sys, math
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from reedsolo import RSCodec, ReedSolomonError
from wf_common import *

def find_drops(path):
    rgb = Image.open(path).convert("RGB")
    arr = np.asarray(rgb).astype(float)
    lum = np.asarray(rgb.convert("L").filter(ImageFilter.GaussianBlur(1.5))).astype(float)
    ground = np.median(lum); hi = np.percentile(lum, 99.5)
    mask = lum > ground + 0.08 * (hi - ground)
    lab, n = ndimage.label(mask)
    idx = np.arange(1, n + 1)
    areas = ndimage.sum(mask, lab, idx)
    cents = np.array(ndimage.center_of_mass(mask, lab, idx))  # (y, x)
    ref = 0.5 * np.median(np.sort(areas)[-60:])               # drops are the big blobs; specks/dots are far smaller
    keep = areas >= ref
    areas, cents = areas[keep], cents[keep]
    diam = 2 * math.sqrt(np.median(areas) / math.pi)
    cols = []
    for (y, x), a in zip(cents, areas):
        rad = max(2, int(0.3 * math.sqrt(a / math.pi)))
        y0, x0 = int(round(y)), int(round(x))
        patch = arr[max(0, y0 - rad):y0 + rad + 1, max(0, x0 - rad):x0 + rad + 1].reshape(-1, 3)
        cols.append(np.median(patch, axis=0))
    return cents[:, ::-1], np.array(cols), diam   # (x, y)

def order_drops(xy, diam):
    # gravity gives "down"; estimate small camera roll so lanes stay straight
    best, ang = -1, 0.0
    for a in np.radians(np.linspace(-8, 8, 65)):
        proj = xy[:, 0] * math.cos(a) + xy[:, 1] * math.sin(a)
        h, _ = np.histogram(proj, bins=int((proj.max() - proj.min()) / 4) + 1)
        sc = (h.astype(float) ** 2).sum()
        if sc > best: best, ang = sc, a
    u = xy[:, 0] * math.cos(ang) + xy[:, 1] * math.sin(ang)       # across the tie
    v = -xy[:, 0] * math.sin(ang) + xy[:, 1] * math.cos(ang)      # down the tie (falling direction)
    o = np.argsort(u); gaps = np.diff(u[o])
    cuts = np.where(gaps > 0.6 * diam)[0]
    lanes = np.split(o, cuts + 1)
    seq = []
    for ln in lanes:
        seq += list(ln[np.argsort(v[ln])])
    return seq, len(lanes), math.degrees(ang)

def decode_image(path, verbose=True, finder=None):
    xy, cols, diam = (finder or find_drops)(path)
    seq, nlanes, ang = order_drops(xy, diam)
    cols = cols[seq]
    refs = cols[:5]                                   # START strip = calibration of the 5 tones as seen by this camera
    lums = refs @ np.array([0.299, 0.587, 0.114])
    if not np.all(np.diff(lums) > 0):
        raise ValueError("calibration strip not found / not in order")
    d2 = ((cols[:, None, :] - refs[None, :, :]) ** 2).sum(-1)
    syms = d2.argmin(1).tolist()
    if verbose: print(f"  found {len(syms)} drops in {nlanes} lanes, camera roll {ang:+.1f} deg, tone gaps (lum) {np.round(np.diff(lums),0).tolist()}")
    # find frames: START ... STOP, trying every STOP candidate on the 4-symbol byte grid
    pos = 0; results = []
    while True:
        try: s = next(i for i in range(pos, len(syms) - 4) if syms[i:i + 5] == START or i == 0)
        except StopIteration: break
        if syms[s:s + 5] != START: pos = s + 1; continue
        for e in range(s + 5 + 4 * (NSYM + 1), len(syms) - 4, 4):
            if syms[e:e + 5] != STOP: continue
            try:
                dec = RSCodec(NSYM).decode(syms_to_bytes(syms[s + 5:e]))
                data, errata = bytes(dec[0]), dec[2]
                if data and data[0] == len(data) - 1:
                    return data[1:].decode("utf-8", "replace"), len(errata), len(results) + 1
            except ReedSolomonError:
                pass
        results.append(s); pos = s + 5
        if pos >= len(syms) - 5: break
    return None, None, None

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p)
        msg, fixed, frame = decode_image(p)
        print("  ->", repr(msg), "" if msg is None else f"(frame copy {frame}, {fixed} wrong byte(s) corrected by Reed-Solomon)")
