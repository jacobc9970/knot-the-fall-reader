"""Decoder for the paisley tie.   usage: python decode_paisley.py paisley_strip_blue.png [photo.png ...]
Finds paisley-sized bright blobs only (ignores small/big bright decoration and the dark low-contrast decoration),
reads them lane by lane top->bottom, calibrates on the START ramp, fixes errors with Reed-Solomon."""
import sys, math
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from decode import decode_image

def find_paisleys(path, thr_frac=0.20, lo=0.65, hi=1.45):
    rgb = Image.open(path).convert("RGB")
    arr = np.asarray(rgb).astype(float)
    lum = np.asarray(Image.fromarray(arr.max(axis=2).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(float)   # brightest channel: keeps dark navy well above the dark decoration
    ground = np.median(lum); top = np.percentile(lum, 99.5)
    mask = lum > ground + thr_frac * (top - ground)           # dark decoration sits below this line
    mask = ndimage.binary_closing(mask, iterations=2)          # close the thin inner outline of each paisley
    lab, n = ndimage.label(mask)
    idx = np.arange(1, n + 1)
    areas = ndimage.sum(mask, lab, idx)
    ref = np.median(np.sort(areas)[-250:])                     # symbol paisleys are the most common large size
    keep = (areas >= lo * ref) & (areas <= hi * ref)
    slices = ndimage.find_objects(lab)
    xs, cols, ars = [], [], []
    for i in np.where(keep)[0]:
        sl = slices[i]
        if sl[0].start < 8 or sl[1].start < 8 or sl[0].stop > lab.shape[0] - 8 or sl[1].stop > lab.shape[1] - 8:
            continue                                         # motif cut by the image edge: not a full symbol
        m = lab[sl] == (i + 1)
        core = ndimage.binary_erosion(m, iterations=3)
        if core.sum() < 20: core = m
        px = arr[sl][core]
        cy, cx = ndimage.center_of_mass(m)
        xs.append((cx + sl[1].start, cy + sl[0].start)); cols.append(np.median(px, axis=0)); ars.append(m.sum())
    return np.array(xs), np.array(cols), 2 * math.sqrt(np.median(ars) / math.pi)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p)
        msg, fixed, frame = decode_image(p, finder=find_paisleys)
        print("  ->", repr(msg), "" if msg is None else f"(frame copy {frame}, {fixed} wrong byte(s) corrected by Reed-Solomon)")
