import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root, so the shared modules import
"""Flip drops on purpose (in BOTH copies) and check Reed-Solomon repairs them. Also shows the limit (5 bad bytes)."""
import encode, wf_common
from decode import decode_image

orig = wf_common.symbols_for
def run(nbad):
    def patched(message, capacity, seed=7):
        payload, allsyms = orig(message, capacity, seed)
        L = len(payload) // wf_common.COPIES
        allsyms = list(allsyms)
        for c in range(wf_common.COPIES):
            for b in range(nbad):               # damage nbad different bytes in every copy (skip the 5 START drops)
                i = c * L + 5 + 4 * (b + 1) + 1
                allsyms[i] = (allsyms[i] + 2) % 5
        return payload, allsyms
    encode.symbols_for = patched
    encode.render("ALL CLEAR", "blue", "tmp_err.png")
    return decode_image("tmp_err.png", verbose=False)
for n in (0, 2, 4, 5):
    print(n, "wrong drops (different bytes) in every copy ->", run(n))
