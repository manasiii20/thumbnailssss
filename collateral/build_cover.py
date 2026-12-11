"""Cut the bias characters out of the two strips and line them up above the mockup,
then put the three link pills below it.

The characters share one baseline, sit GAP px above the browser window, and run
from its left edge to its right edge with equal gaps between them. The pills
(rendered by render_pills.cjs) span the same width, GAP px below the window.
"""
import numpy as np
from PIL import Image

BASE = "collateral/cover-12x12.png"
STRIPS = ["collateral/characters/strip-1.png", "collateral/characters/strip-2.png"]
OUT = "collateral/cover-12x12-final"
PILLS = "collateral/pills.png"           # 1x render, 30 px shadow margin all round
PILLS_PRINT = "collateral/pills@1.8x.png"
PILL_MARGIN = 30

# Left-to-right order, by number in the strips (1-5 first strip, 6-10 second).
# Pink "too far in" opens the row; the orange "I remember this" closes it, away
# from the brightest orange in the glow.
ORDER = [4, 1, 2, 3, 5, 7, 8, 9, 10, 6]

MOCK_LEFT, MOCK_RIGHT = 180, 1819   # browser window edges in the 2000 px cover
MOCK_TOP = 298 + 288                # cover padding + window top in the source
MOCK_BOTTOM = 298 + 1115            # cover padding + window bottom in the source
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

pills_top = MOCK_BOTTOM + GAP
pills = Image.open(PILLS).convert("RGBA")
cover.alpha_composite(pills, (MOCK_LEFT - PILL_MARGIN, pills_top - PILL_MARGIN))
cover = cover.convert("RGB")
cover.save(f"{OUT}.png", dpi=(cover.width / 12, cover.width / 12))

# Print version: enlarge the cover, then lay the pills on again from the sharper
# 1.8x render so their text stays crisp.
k = 3600 / cover.width
big = cover.resize((3600, 3600), Image.LANCZOS).convert("RGBA")
pills_hi = Image.open(PILLS_PRINT).convert("RGBA")
# clear the enlarged pills first by pasting the enlarged base underneath them
base_big = Image.open(BASE).convert("RGBA").resize((3600, 3600), Image.LANCZOS)
box = (round((MOCK_LEFT - PILL_MARGIN) * k), round((pills_top - PILL_MARGIN) * k))
region = (box[0], box[1], box[0] + pills_hi.width, box[1] + pills_hi.height)
big.paste(base_big.crop(region), region[:2])
big.alpha_composite(pills_hi, box)
big.convert("RGB").save(f"{OUT}@300dpi.png", dpi=(300, 300))
print("gap between characters:", round(gap, 1), "px; tallest:", max(c.height for c in chars))
