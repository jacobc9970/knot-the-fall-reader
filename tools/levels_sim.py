import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, so the shared modules import
"""How many brightness levels can a phone tell apart? Monte-Carlo of the DECISION step only (not a real camera, not real fabric).
Each drop's measured brightness = gain * level + noise, where gain = how much brighter/darker this spot is than the spot where the START strip was measured; the decoder calibrates on the START strip (all n levels, measured in lane 1)
and picks the nearest. Levels are evenly spaced between 70 and 245 on a 0-255 scale (ground = ~10)."""
import numpy as np
rng = np.random.default_rng(0)
SCEN = {  # (noise sigma on 0-255 scale after averaging pixels of one drop, brightness drift between calibration spot and drop, +-fraction)
    "studio (sigma 3, drift 3%)":      (3, 0.03),
    "phone indoors (sigma 6, drift 8%)": (6, 0.08),
    "rough (sigma 10, drift 15%)":      (10, 0.15),
}
N = 40000
print(f"{'scenario':38s}" + "".join(f"{n:>8d}" for n in range(3, 9)) + "   <- levels; cells = drop misread rate")
for name, (sig, drift) in SCEN.items():
    row = []
    for n in range(3, 9):
        lv = np.linspace(70, 245, n)
        gain_ref = 1.0   # calibration strip defines gain 1
        ref = lv[None, :] * gain_ref + rng.normal(0, sig, (N, n))           # START strip as seen in lane 1
        gain = 1 + rng.uniform(-drift, drift, N)
        truth = rng.integers(0, n, N)
        obs = lv[truth] * gain + rng.normal(0, sig, N)
        pred = np.abs(obs[:, None] - ref).argmin(1)
        row.append((pred != truth).mean())
    print(f"{name:38s}" + "".join(f"{100*e:7.2f}%" for e in row))
