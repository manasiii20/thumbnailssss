"""Tag the final covers as 12 x 12 in (run after render_cover.cjs)."""
from PIL import Image

for name in ["collateral/cover-12x12-final.png", "collateral/cover-12x12-final@300dpi.png"]:
    im = Image.open(name)
    d = im.width / 12
    im.save(name, dpi=(d, d))
    print(name, im.size, f"{d:.0f} dpi")
