"""Shared definitions for the Water Fall tie code prototype.

Scheme (see README.md):
  * 5 tones -> one base-5 symbol per teardrop
  * one byte = 4 symbols (5^4 = 625 >= 256)
  * payload bytes = [length][message bytes] + 8 Reed-Solomon parity bytes (GF(256))
  * frame = START(0 1 2 3 4) + payload symbols + STOP(4 3 2 1 0); the frame is written twice
  * reading order = falling order: lane 1 top->bottom, lane 2 top->bottom, ...
"""
from reedsolo import RSCodec

NSYM = 8                      # RS parity bytes -> corrects up to 4 wrong bytes per frame
START = [0, 1, 2, 3, 4]       # also the colour/brightness calibration strip
STOP = [4, 3, 2, 1, 0]
COPIES = 2
LANES, ROWS = 8, 22           # drop grid of the sample strip (176 drops)

PALETTES = {
    # name: (ground colour, five tones from symbol 0..4, decorative-only colour)
    "blue": ((6, 10, 22),
             [(28, 52, 140), (31, 79, 216), (91, 141, 239), (126, 195, 242), (214, 236, 255)],  # navy, cobalt, cornflower, sky, ice
             (26, 36, 62)),
    "silver": ((10, 10, 10),
               [(70, 70, 70), (112, 112, 112), (154, 154, 154), (199, 199, 199), (240, 240, 240)],  # 5 grey levels, black->silver
               (32, 32, 32)),
}

def bytes_to_syms(bs):
    out = []
    for b in bs:
        d = []
        for _ in range(4):
            d.append(b % 5); b //= 5
        out += d[::-1]
    return out

def syms_to_bytes(syms):
    assert len(syms) % 4 == 0
    out = []
    for i in range(0, len(syms), 4):
        v = 0
        for s in syms[i:i + 4]:
            v = v * 5 + s
        if v > 255:
            v = 255   # impossible value = symbol error; RS will treat it as a wrong byte
        out.append(v)
    return bytes(out)

def build_frame(message: str):
    m = message.encode("utf-8")
    if len(m) > 200:
        raise ValueError("message too long")
    cw = bytes(RSCodec(NSYM).encode(bytes([len(m)]) + m))
    return START + bytes_to_syms(cw) + STOP

def symbols_for(message: str, capacity: int, seed=7):
    import random
    rnd = random.Random(seed)
    syms = build_frame(message) * COPIES
    if len(syms) > capacity:
        raise ValueError(f"needs {len(syms)} drops, grid has {capacity}")
    filler = [rnd.randrange(5) for _ in range(capacity - len(syms))]   # decorative drops after the last STOP
    return syms, syms + filler
