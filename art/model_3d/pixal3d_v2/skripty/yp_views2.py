"""Frame the black-background views for Pixal3D: 1024x1024, one world scale, widest extent = 1/1.1 of the frame.
No background removal: the pictures were generated on black, only near-black noise is clamped to pure black."""
import os
import numpy as np
from PIL import Image, ImageOps

BASE = r"C:\Users\extai\Desktop\ART yellow pimp\pohledy_v2"
OUT = os.path.join(BASE, "pro_pixal3d")
os.makedirs(OUT, exist_ok=True)


def load(path):
    a = np.array(Image.open(path).convert("RGB"))
    a[a.max(axis=2) < 9] = 0
    return Image.fromarray(a)


def bbox(im):
    m = np.array(im).max(axis=2) > 14
    cols = np.nonzero(m.sum(axis=0) > 2)[0]
    rows = np.nonzero(m.sum(axis=1) > 2)[0]
    return (cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)


def figures(sheet):
    """Split the turnaround sheet into figures at the empty columns."""
    on = (np.array(sheet).max(axis=2) > 14).sum(axis=0) > 2
    spans, start = [], None
    for x, v in enumerate(list(on) + [False]):
        if v and start is None:
            start = x
        elif not v and start is not None:
            if x - start > sheet.width * 0.05:
                spans.append((start, x))
            start = None
    assert len(spans) == 4, spans
    return [sheet.crop((a, 0, b, sheet.height)) for a, b in spans]


def frame(name, views):
    views = {k: v.crop(bbox(v)) for k, v in views.items()}
    h = max(v.height for v in views.values())
    views = {k: v.resize((round(v.width * h / v.height), h), Image.LANCZOS) for k, v in views.items()}
    if name == "auto":
        # front/rear shots carry a little perspective: hold width/length at a real muscle car's 0.43
        length = views["left"].width
        for k in ("front", "back"):
            target = round(length * 0.43)
            print(name, k, "width/length before", round(views[k].width / length, 3))
            if views[k].width > target:
                views[k] = views[k].resize((target, h), Image.LANCZOS)
    f = 1024 / 1.1 / max(max(v.size) for v in views.values())
    for k, v in views.items():
        v = v.resize((round(v.width * f), round(v.height * f)), Image.LANCZOS)
        canvas = Image.new("RGB", (1024, 1024))
        canvas.paste(v, ((1024 - v.width) // 2, (1024 - v.height) // 2))
        canvas.save(os.path.join(OUT, f"{name}_{k}.png"))
        print(name, k, v.size)


car = os.path.join(BASE, "bez_cedule")
left = load(os.path.join(car, "auto_bok_levy_1536.png"))
frame("auto", {"front": load(os.path.join(car, "auto_predek_1536.png")), "left": left,
               "back": load(os.path.join(car, "auto_zadek_1536.png")), "right": ImageOps.mirror(left)})
fig = figures(load(os.path.join(BASE, "postava_101_2304.png")))
frame("postava", {"front": fig[0], "left": fig[1], "back": fig[2], "right": ImageOps.mirror(fig[1])})

sheet = Image.new("RGB", (4 * 384, 2 * 384))
for row, n in enumerate(("auto", "postava")):
    for col, k in enumerate(("front", "left", "back", "right")):
        sheet.paste(Image.open(os.path.join(OUT, f"{n}_{k}.png")).resize((384, 384)), (col * 384, row * 384))
sheet.save(os.path.join(OUT, "prehled.png"))
