"""Key out the green backdrop and frame the views as Pixal3D expects:
1024x1024, black background, one common world scale, the widest extent filling 1/1.1 of the frame."""
import glob, os
import numpy as np
from PIL import Image, ImageFilter

SRC = r"C:\Users\extai\Desktop\ART yellow pimp\pohledy_3d\zelene"
OUT = r"C:\Users\extai\Desktop\ART yellow pimp\pohledy_3d\pro_pixal3d"
os.makedirs(OUT, exist_ok=True)


def cut(path):
    im = Image.open(path).convert("RGB")
    a = np.array(im).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = (g > 90) & (g - np.maximum(r, b) > 40)
    mask = Image.fromarray(np.where(green, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    a[..., 1] = np.minimum(g, np.maximum(r, b) + 25)  # remove green spill on edges
    im = Image.fromarray(a.astype(np.uint8))
    box = mask.getbbox()
    return im.crop(box), mask.crop(box)


for name in ("auto", "postava"):
    cuts = {v: cut(glob.glob(os.path.join(SRC, f"{name}_{v}_*.png"))[0]) for v in ("front", "left", "back")}
    ref_h = max(m.height for _, m in cuts.values())
    scaled = {}
    for v, (im, m) in cuts.items():
        size = (round(m.width * ref_h / m.height), ref_h)  # same world height in every view
        scaled[v] = (im.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS))
    f = 1024 / 1.1 / max(max(m.size) for _, m in scaled.values())
    for v, (im, m) in scaled.items():
        size = (round(m.width * f), round(m.height * f))
        canvas = Image.new("RGB", (1024, 1024), (0, 0, 0))
        canvas.paste(im.resize(size, Image.LANCZOS), ((1024 - size[0]) // 2, (1024 - size[1]) // 2), m.resize(size, Image.LANCZOS))
        canvas.save(os.path.join(OUT, f"{name}_{v}.png"))
        print(name, v, size)

sheet = Image.new("RGB", (3 * 384, 2 * 384))
for row, n in enumerate(("auto", "postava")):
    for col, v in enumerate(("front", "left", "back")):
        sheet.paste(Image.open(os.path.join(OUT, f"{n}_{v}.png")).resize((384, 384)), (col * 384, row * 384))
sheet.save(os.path.join(OUT, "prehled.png"))
