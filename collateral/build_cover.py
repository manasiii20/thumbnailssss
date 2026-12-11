"""Cut the bias characters out of the two strips and line them up above the mockup,
as the layer the link pills are rendered onto (see cover.html).

The characters share one baseline, sit GAP px above the browser window, and run
from its left edge to its right edge with equal gaps between them.

Run:  python3 collateral/build_cover.py && node collateral/render_cover.cjs && python3 collateral/set_dpi.py
"""
import numpy as np
from PIL import Image

BASE = "collateral/cover-12x12.png"
STRIPS = ["collateral/characters/strip-1.png", "collateral/characters/strip-2.png"]
LAYER = "collateral/layers/cover-characters"

# Left-to-right order, by number in the strips (1-5 first strip, 6-10 second).
# Pink "too far in" opens the row; the orange "I remember this" closes it, away
# from the brightest orange in the glow.
ORDER = [4, 1, 2, 3, 5, 7, 8, 9, 10, 6]

MOCK_LEFT, MOCK_RIGHT = 180, 1819   # browser window edges in the 2000 px cover
MOCK_TOP = 298 + 288                # cover padding + window top in the source
GAP = 44                            # space between characters' feet and the window
SCALE = 1.0


def cut(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)[..., 3] > 6
    cols = a.any(0)
    runs, s = [], None
    for x, on in enumerate(list(cols) + [False]):
        if on and s is None:
            s = x
        elif not on and s is not None:
            runs.append([s, x]); s = None
    # merge specks that belong to a neighbouring character
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 40:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    out = []
    for x0, x1 in merged:
        rows = np.where(a[:, x0:x1].any(1))[0]
        out.append(im.crop((x0, rows[0], x1, rows[-1] + 1)))
    return out


chars = [c for p in STRIPS for c in cut(p)]
assert len(chars) == 10, len(chars)
for i, c in enumerate(chars, 1):
    c.save(f"collateral/characters/character-{i:02d}.png")

chars = [chars[i - 1] for i in ORDER]

if SCALE != 1:
    chars = [c.resize((round(c.width * SCALE), round(c.height * SCALE)), Image.LANCZOS) for c in chars]

span = MOCK_RIGHT - MOCK_LEFT
gap = (span - sum(c.width for c in chars)) / (len(chars) - 1)
baseline = MOCK_TOP - GAP

cover = Image.open(BASE).convert("RGBA")
x = MOCK_LEFT
for c in chars:
    cover.alpha_composite(c, (round(x), baseline - c.height))
    x += c.width + gap

# This is the layer under the pills; render_cover.cjs adds the pills on top.
cover.save(f"{LAYER}.png")
cover.resize((3600, 3600), Image.LANCZOS).save(f"{LAYER}@3600.png")
