# Knot The Fall reader (Water Fall tie)

An open-source encoder and reader for a necktie whose pattern spells out a short text message.

The tie looks like an ordinary paisley (or falling-drop) pattern. Hidden in plain sight, each
standard-size motif is drawn in one of **5 colour/brightness tones**, and each tone stands for one
base-5 digit. Read the motifs lane by lane, top to bottom (the "falling" order), and the tones turn
back into text. The sample tie in this repo encodes **"ALL CLEAR"**.

The idea is inspired by [ggwave](https://github.com/ggerganov/ggwave), which sends short data as
sound, and by the [Gibberlink](https://elevenlabs.io/blog/what-happens-when-two-ai-voice-assistants-have-a-conversation)
demo in which two AI voice assistants switched from speech to ggwave tones once they recognised each
other. Here the "tones" are colours on fabric instead of sounds.

> **Please read [Honest limits](#honest-limits) before using this for anything.** The pattern is a
> readable signal for anyone who runs this open reader. It is **not** encryption or security.

![Paisley tie mockup encoding ALL CLEAR](samples/paisley_mockup_blue.png)

## How the 5-tone scheme works

| Step | Detail |
| --- | --- |
| Symbols | Each code motif (teardrop or standard-size paisley) has one of 5 tones = one base-5 symbol, 0 to 4. |
| Bytes | 4 symbols make one byte (5^4 = 625, which is more than 256). |
| Payload | `[length][message bytes]` followed by 8 Reed-Solomon parity bytes, which can correct up to 4 wrong bytes per copy. |
| Frame | `START (0 1 2 3 4)` + payload + `STOP (4 3 2 1 0)`. |
| Copies | The whole frame is written twice, so a damaged first copy can fall back to the second. |
| Order | Lane 1 top to bottom, then lane 2 top to bottom, and so on. |
| Calibration | The START ramp shows all 5 tones in order, so the reader learns what each tone looks like under the current lighting and camera before reading the rest. |
| Filler | Motifs after the last STOP are random filler so the pattern runs to the bottom of the tie. |
| Decoration | Smaller or larger bright paisleys, dark vines, arcs, curls, dots and specks are decoration. The reader ignores them by size and brightness. |

**Tones (blue palette):** navy, cobalt, cornflower, sky, ice, from darkest (0) to lightest (4).
The teardrop version also has a silver palette of 5 grey levels.

**Capacity:** messages are short. The teardrop strip (8 lanes x 22 = 176 drops) holds up to
**10 bytes**, and the paisley print file (6 lanes x 30 = 180 paisleys) holds up to **11 bytes**.
"ALL CLEAR" is 9 bytes.

## Repository layout

| File | What it is |
| --- | --- |
| `encode.py` | Encoder: text to teardrop tie strip (blue and silver). |
| `decode.py` | Reader/decoder for teardrop strips and photos of them. |
| `paisley_tie.py` | Paisley generator (blue only): print-file strip plus a tie mockup. Also writes `paisley_meta.json` with the symbol positions. |
| `decode_paisley.py` | Reader/decoder for the paisley tie. |
| `wf_common.py` | Shared scheme definitions: tones, palettes, frames, Reed-Solomon. |
| `tools/degrade.py` | Makes simulated "phone photo" images (roll, blur, noise, lighting, optional stain). |
| `tools/test_errors.py` | Flips symbols on purpose to show Reed-Solomon repair and its limit. |
| `tools/levels_sim.py` | Monte Carlo estimate of how many brightness levels a camera could tell apart. |
| `samples/` | Example images, all encoding "ALL CLEAR" (see [Samples](#samples)). |

## Install

Requires Python 3.9 or newer.

```bash
git clone https://github.com/jacobc9970/knot-the-fall-reader.git
cd knot-the-fall-reader
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Encode

Teardrop strip, blue and silver:

```bash
python encode.py "ALL CLEAR" strip
# writes strip_blue.png and strip_silver.png
```

Paisley tie (blue):

```bash
python paisley_tie.py "ALL CLEAR"
# writes paisley_strip_blue.png (1200x6000 print file), paisley_mockup_blue.png and paisley_meta.json
```

If the message is too long for the grid, the encoder stops with an error saying how many motifs it needs.

## Decode

```bash
python decode.py strip_blue.png strip_silver.png
python decode_paisley.py paisley_strip_blue.png
```

Each file prints the decoded text, which copy of the frame was read, and how many bytes
Reed-Solomon had to correct. If nothing valid is found it prints `None`.

Try it on the included samples:

```bash
python decode.py samples/strip_blue.png samples/strip_silver.png samples/photo_blue.png samples/photo_silver.png
python decode_paisley.py samples/paisley_strip_blue.png samples/paisley_photo_blue.png samples/paisley_photo_blue_stain.png samples/paisley_photo_harsh.png
```

The reader expects the flat pattern (the strip or a photo of it). The tie mockup has a white
background, a knot and shading, so it is a picture for people to look at, not an input for the reader.

## Samples

All samples encode "ALL CLEAR".

| File | Description |
| --- | --- |
| `samples/paisley_mockup_blue.png` | The paisley tie mockup (shown above). |
| `samples/paisley_strip_blue.png` | Paisley print file, 1200x6000. |
| `samples/paisley_photo_blue.png` | Simulated phone photo of the paisley strip. |
| `samples/paisley_photo_blue_stain.png` | Same, with a simulated stain. |
| `samples/paisley_photo_harsh.png` | Simulated photo under harsher lighting and roll. |
| `samples/paisley_meta.json` | Symbol and position data written by `paisley_tie.py`. |
| `samples/strip_blue.png`, `samples/strip_silver.png` | Teardrop strips. |
| `samples/photo_*.png` | Simulated phone photos of the teardrop strips, with and without a stain. |
| `samples/side_by_side.png` | Blue and silver teardrop strips side by side. |

![Blue and silver teardrop strips](samples/side_by_side.png)

Simulated photos can be regenerated with `python tools/degrade.py` after `python encode.py`.

## Honest limits

- **Anyone can read it.** The pattern is a readable signal for anyone who runs this open reader.
  Nothing is hidden from a person or program that has the reader, and the tones are visible to the eye.
- **It is not encryption or security.** There is no key, no scrambling and no protection against
  reading, copying or altering the message. Do not use it to protect private or sensitive information.
- **Arbitrary AIs do not obey it.** It is not a protocol that AI assistants or agents understand or
  follow on their own. An AI would only "read" it if someone gave it this reader or explained the scheme.
- **Prototype only.** It has been tested on rendered images and simulated photos, never on printed,
  woven or worn fabric, and not on real phone photos.
- **Short messages only**, about 10 to 11 bytes, and the paisley version is blue only.
- **Error correction is limited.** Reed-Solomon repairs up to 4 wrong bytes per copy; heavy damage,
  cropping or bad lighting can make a tie unreadable.

## Inspiration and related work

- ggwave: https://github.com/ggerganov/ggwave
- ggwave sound markers discussion: https://github.com/ggerganov/ggwave/discussions/13
- Gibberlink (ElevenLabs): https://elevenlabs.io/blog/what-happens-when-two-ai-voice-assistants-have-a-conversation
- JAB Code: https://en.wikipedia.org/wiki/JAB_Code
- High Capacity Color Barcode: https://en.wikipedia.org/wiki/High_Capacity_Color_Barcode

## License

[MIT](LICENSE) © 2026 Jacob Conner
