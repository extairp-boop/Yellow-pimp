"""Frame the head views on a common scale (cap top to chin) for Pixal3D."""
from PIL import Image

D = r"C:\Users\extai\Desktop\ART yellow pimp\pohledy_hlava"
OUT = r"C:\Users\extai\Desktop\ART yellow pimp\pohledy_v2\pro_pixal3d"
front = Image.open(D + r"\predek_1536.png").convert("RGB")
sheet = Image.open(D + r"\sada33_2304.png").convert("RGB")
sheet.paste((0, 0, 0), (0, 600, 825, 1296))  # sliver of the neighbouring head
# pixel rows measured on the enlarged pictures: cap top, and a cut just under the goatee
front = front.crop((0, 55, 1536, 1424))
views = {"front": front.resize((round(1536 * 0.712), 975), Image.LANCZOS),
         "left": sheet.crop((736, 143, 1518, 1118)),
         "back": sheet.crop((1524, 128, 2300, 1103))}
for k, v in views.items():
    mask = v.point(lambda p: 255 if p > 14 else 0).convert("L").point(lambda p: 255 if p > 0 else 0)
    x0, _, x1, _ = mask.getbbox()
    views[k] = v.crop((x0, 0, x1, v.height))
f = 1024 / 1.1 / max(max(v.size) for v in views.values())
strip = Image.new("RGB", (3 * 512, 512))
for i, (k, v) in enumerate(views.items()):
    v = v.resize((round(v.width * f), round(v.height * f)), Image.LANCZOS)
    canvas = Image.new("RGB", (1024, 1024))
    canvas.paste(v, ((1024 - v.width) // 2, (1024 - v.height) // 2))
    canvas.save(OUT + rf"\hlava_{k}.png")
    strip.paste(canvas.resize((512, 512)), (i * 512, 0))
    print(k, v.size)
strip.save(D + r"\zaramovane.png")
