import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, so the shared modules import
"""Make 'phone photo'-like test images from a rendered strip: roll, blur, noise, brightness/gamma shift,
colour cast, uneven lighting, optional stain.   NOT a substitute for testing on real printed fabric."""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw

def camera(src, dst, roll=2.0, scale=0.55, blur=1.2, noise=6, gain=0.85, gamma=1.2, cast=(1.0, 0.97, 0.93), sheen=0.12, stain=False, seed=1):
    rng = np.random.default_rng(seed)
    im = Image.open(src).convert("RGB")
    bg = tuple(int(v) for v in np.asarray(im)[2, 2])
    if stain:  # a coffee-coloured spot over part of the strip
        w, h = im.size
        ImageDraw.Draw(im).ellipse([w * .30, h * .35, w * .30 + 70, h * .35 + 70], fill=(120, 90, 60))
    im = im.rotate(roll, resample=Image.BICUBIC, expand=True, fillcolor=bg)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    a = (np.asarray(im).astype(float) / 255) ** gamma * 255 * gain
    a *= np.array(cast)
    h, w, _ = a.shape
    a *= (1 - sheen * np.linspace(0, 1, w))[None, :, None]       # uneven light/silk sheen: left side brighter than right
    a += rng.normal(0, noise, a.shape)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst)

if __name__ == "__main__":
    for pal in ("blue", "silver"):
        camera(f"strip_{pal}.png", f"photo_{pal}.png")
        camera(f"strip_{pal}.png", f"photo_{pal}_stain.png", stain=True, seed=2)
        print("wrote photo_%s.png, photo_%s_stain.png" % (pal, pal))
