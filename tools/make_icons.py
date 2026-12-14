"""Generate the app icons (run once; output committed)."""
from PIL import Image, ImageDraw
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "icons")
os.makedirs(OUT, exist_ok=True)

def icon(size, safe=1.0):
    S = 4 * size
    img = Image.new("RGB", (S, S))
    px = img.load()
    a, b = (139, 108, 255), (40, 16, 90)
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * S)
            px[x, y] = tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))
    d = ImageDraw.Draw(img)
    c = S / 2
    k = S * 0.34 * safe
    nodes = [(c, c - k * 0.62), (c - k * 0.62, c + k * 0.42), (c + k * 0.62, c + k * 0.42)]
    w = int(S * 0.045 * safe)
    for n in nodes[1:]:
        d.line([nodes[0], n], fill=(255, 255, 255), width=w)
    r = S * 0.12 * safe
    for i, (x, y) in enumerate(nodes):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
        if i == 0:
            r2 = r * 0.45
            d.ellipse([x - r2, y - r2, x + r2, y + r2], fill=(139, 108, 255))
    return img.resize((size, size), Image.LANCZOS)

icon(180).save(os.path.join(OUT, "icon-180.png"))
icon(192).save(os.path.join(OUT, "icon-192.png"))
icon(512).save(os.path.join(OUT, "icon-512.png"))
icon(512, safe=0.78).save(os.path.join(OUT, "icon-maskable-512.png"))
print("icons written")
