"""Extend the mockup image to a square by continuing the coral glow above and below.

The browser mockup is copied pixel-for-pixel. Only the background is grown:
each column's glow is carried outward with a Gaussian-like falloff fitted to
the original image, so it fades softly towards white the way the source does.
"""
import sys
import numpy as np
from PIL import Image


def gaussian_filter1d(a, sigma, axis=0, mode="nearest"):
    r = int(3 * sigma + 0.5)
    x = np.arange(-r, r + 1)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    k /= k.sum()
    a = np.moveaxis(a, axis, 0)
    p = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)])
    o = sum(k[i] * p[i:i + a.shape[0]] for i in range(len(k)))
    return np.moveaxis(o, 0, axis)

SRC = sys.argv[1] if len(sys.argv) > 1 else "collateral/source-mockup.webp"
OUT = sys.argv[2] if len(sys.argv) > 2 else "collateral/cover-12x12"

src = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64)
H, W, _ = src.shape
side = W
pad_top = (side - H) // 2
pad_bot = side - H - pad_top

# Falloff of the glow, measured from the image: log-deficit drops ~0.175 per
# 40 px near the edge and steepens by ~0.012 per 40 px further out.
A = 0.175 / 40
B = 0.012 / 3200


def falloff(k):
    """Multiplier for the glow k px further out than the reference row."""
    return np.exp(-(A * k + B * k * np.abs(k)))


def ref_row(rows):
    d = 255.0 - src[rows].mean(axis=0)            # (W, 3) glow deficit
    return gaussian_filter1d(d, 40, axis=0, mode="nearest")


rng = np.random.default_rng(7)
# Grain level of the original background, so the new area doesn't look plastic.
hp = src[20:120, 100:1900] - gaussian_filter1d(gaussian_filter1d(src[20:120, 100:1900], 3, axis=0), 3, axis=1)
grain = float(hp.std()) * 0.9

BLEND = 48  # rows of the original background cross-faded into the new area


def extend(ref, ref_y, ys, direction):
    """Synthesize background rows ys (in output coords relative to source)."""
    k = (ref_y - ys) * direction                   # distance outward from ref row
    d = ref[None, :, :] * falloff(k)[:, None, None]
    return 255.0 - d


out = np.empty((side, W, 3))
out[pad_top:pad_top + H] = src

# Top
top_ref = ref_row(slice(0, 7))
ys = np.arange(-pad_top, BLEND)
syn = extend(top_ref, 3, ys, +1)
syn += rng.normal(0, grain, syn.shape)
t = np.clip((ys - 0) / BLEND, 0, 1)[:, None, None]
t = t * t * (3 - 2 * t)
orig = np.zeros_like(syn)
orig[ys >= 0] = src[ys[ys >= 0]]
out[ys + pad_top] = np.where((ys >= 0)[:, None, None], syn * (1 - t) + orig * t, syn)

# Bottom
bot_ref = ref_row(slice(H - 7, H))
ys = np.arange(H - BLEND, H + pad_bot)
syn = extend(bot_ref, H - 4, ys, -1)
syn += rng.normal(0, grain, syn.shape)
t = np.clip((H - 1 - ys) / BLEND, 0, 1)[:, None, None]
t = t * t * (3 - 2 * t)
orig = np.zeros_like(syn)
orig[ys < H] = src[ys[ys < H]]
out[ys + pad_top] = np.where((ys < H)[:, None, None], syn * (1 - t) + orig * t, syn)

img = Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))
img.save(f"{OUT}.png", dpi=(side / 12, side / 12))
# Print size: 12 in at 300 dpi. Upscaled from the 2000 px source.
img.resize((3600, 3600), Image.LANCZOS).save(f"{OUT}@300dpi.png", dpi=(300, 300))
print("saved", side, "x", side, "pad", pad_top, pad_bot, "grain", round(grain, 2))
