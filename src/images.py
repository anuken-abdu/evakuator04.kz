# -*- coding: utf-8 -*-
"""Иконка, логотип и иллюстрация из images/ -> assets/ (нужен Pillow, запускается локально)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
R = Path(__file__).resolve().parent.parent; SRC = R / "images"; A = R / "assets"; I = A / "img"; I.mkdir(parents=True, exist_ok=True)

# круглая иконка: всё за пределами круга — прозрачное
ic = Image.open(SRC / "icon-src.png").convert("RGBA")
g = ic.convert("L").point(lambda v: 255 if v < 235 else 0)
ic = ic.crop(g.getbbox()); S = min(ic.size); ic = ic.crop((0, 0, S, S))
big = S * 2; m = Image.new("L", (big, big), 0); ImageDraw.Draw(m).ellipse((4, 4, big - 5, big - 5), fill=255)
ic.putalpha(m.resize((S, S), Image.LANCZOS))
def circle(size): return ic.resize((size, size), Image.LANCZOS)
for s in (44, 88): circle(s).save(I / f"icon-{s}.webp", "WEBP", quality=90, method=6)
circle(32).save(A / "favicon-32.png")
circle(48).save(A / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
def on_black(size, k):
    c = Image.new("RGBA", (size, size), (14, 14, 14, 255)); t = circle(int(size * k)); c.paste(t, ((size - t.width) // 2, (size - t.height) // 2), t)
    return c.convert("RGB")
on_black(192, .92).save(A / "icon-192.png"); on_black(512, .92).save(A / "icon-512.png")
on_black(180, .9).save(A / "apple-touch-icon.png"); on_black(512, .78).save(A / "icon-maskable-512.png")
circle(600).save(I / "icon-600.png")

# иллюстрация: обрезать белые поля
lg = Image.open(SRC / "logo-src.png").convert("RGB")
bb = ImageChops.difference(lg, Image.new("RGB", lg.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
lg = lg.crop((max(0, bb[0] - 20), max(0, bb[1] - 20), min(lg.width, bb[2] + 20), min(lg.height, bb[3] + 20)))
# светлый фон -> прозрачный: заливкой от краёв, чтобы белая кабина осталась белой
mn = ImageChops.darker(ImageChops.darker(*lg.split()[:2]), lg.split()[2])
m = mn.point(lambda v: 255 if v >= 232 else 0)            # светлые пиксели
for xy in [(0, 0), (lg.width - 1, 0), (0, lg.height - 1), (lg.width - 1, lg.height - 1)] + [(x, 0) for x in range(0, lg.width, 40)] + [(x, lg.height - 1) for x in range(0, lg.width, 40)]:
    if m.getpixel(xy) == 255: ImageDraw.floodfill(m, xy, 128)
# замкнутые светлые «окна» между колёсами и под кузовом пикапа (левее кабины) — тоже фон
W, H = m.size
for y in range(0, H, 6):
    for x in range(0, int(W * 0.62), 6):
        if m.getpixel((x, y)) == 255:
            ImageDraw.floodfill(m, (x, y), 100)
            comp = m.point(lambda v: 255 if v == 100 else 0); bb = comp.getbbox()
            bw, bh = (bb[2] - bb[0], bb[3] - bb[1]) if bb else (0, 0)
            hub = bw < 90 and bh < 90          # мелкие светлые части (диски колёс) не трогаем
            if bb and bb[2] < W * 0.66 and bw * bh > 60 and not hub:
                m.paste(128, mask=comp)
            else:
                m.paste(60, mask=comp)
bg = m.point(lambda v: 255 if v == 128 else 0)             # фон, связанный с краями
from PIL import ImageFilter
bg = bg.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
alpha = ImageChops.invert(bg)
lg = lg.convert("RGBA"); lg.putalpha(alpha)
for w in (640, 1000, 1400):
    lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS).save(I / f"truck-{w}.webp", "WEBP", quality=88, method=6)
print("ok", lg.size)
