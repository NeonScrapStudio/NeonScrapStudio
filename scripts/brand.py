"""Render the Neon Scrap Studio avatar and banner.

Letters are custom monoline "neon tube" glyphs drawn from geometry (no font files),
so the artwork is fully original. Run:  python scripts/brand.py
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = Path(__file__).resolve().parent.parent / "assets"
BG = (6, 7, 10)
CYAN = (70, 220, 255)
AMBER = (255, 168, 64)
GOLD = (201, 164, 107)


def arc(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# Glyphs on a 7 x 10 grid (y down). Each glyph: (advance width, [strokes]).
G = {
    "N": (7, [[(0, 10), (0, 0), (7, 10), (7, 0)]]),
    "E": (6, [[(6, 0), (0, 0), (0, 10), (6, 10)], [(0, 5), (4.6, 5)]]),
    "O": (7, [arc(3.5, 3.5, 3.5, 180, 360) + arc(3.5, 6.5, 3.5, 0, 180) + [(0, 3.5)]]),
    "S": (7, [[(7, 0)] + arc(2.5, 2.5, 2.5, 270, 90) + arc(4.5, 7.5, 2.5, 270, 450) + [(0, 10)]]),
    "C": (7, [[(7, 0)] + arc(3.5, 3.5, 3.5, 270, 180) + arc(3.5, 6.5, 3.5, 180, 90) + [(7, 10)]]),
    "G": (7, [[(7, 0)] + arc(3.5, 3.5, 3.5, 270, 180) + arc(3.5, 6.5, 3.5, 180, 90) + [(7, 10), (7, 6), (4.2, 6)]]),
    "R": (7, [[(0, 10), (0, 0)] + arc(4.5, 2.5, 2.5, 270, 450) + [(0, 5)], [(3.6, 5), (7, 10)]]),
    "A": (7, [[(0, 10)] + arc(3.5, 3.5, 3.5, 180, 360) + [(7, 10)], [(0, 6.2), (7, 6.2)]]),
    "P": (7, [[(0, 10), (0, 0)] + arc(4.5, 2.5, 2.5, 270, 450) + [(0, 5)]]),
    "T": (7, [[(0, 0), (7, 0)], [(3.5, 0), (3.5, 10)]]),
    "U": (7, [[(0, 0)] + arc(3.5, 6.5, 3.5, 180, 0) + [(7, 0)]]),
    "D": (7, [[(0, 0)] + arc(3.5, 3.5, 3.5, 270, 360) + arc(3.5, 6.5, 3.5, 0, 90) + [(0, 10), (0, 0)]]),
    "I": (0, [[(0, 0), (0, 10)]]),
    "M": (8, [[(0, 10), (0, 0), (4, 6.5), (8, 0), (8, 10)]]),
    " ": (5, []),
}


def text_strokes(text, tracking):
    strokes, x = [], 0.0
    for i, ch in enumerate(text):
        w, ss = G[ch]
        strokes += [[(px + x, py) for px, py in s] for s in ss]
        x += w + (tracking if i < len(text) - 1 else 0)
    return strokes, x


def draw_strokes(size, strokes, scale, ox, oy, width):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    for s in strokes:
        pts = [(ox + px * scale, oy + py * scale) for px, py in s]
        r = width / 2
        for a, b in zip(pts, pts[1:]):
            d.line([a, b], fill=255, width=round(width))
        for p in pts:  # round joins and caps, no gaps at vertices
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
    return m


def gradient(size, x0, x1, c0=CYAN, c1=AMBER):
    w, h = size
    row = Image.new("RGB", (w, 1))
    for x in range(w):
        t = min(1, max(0, (x - x0) / max(1, x1 - x0)))
        t = t * t * (3 - 2 * t)
        row.putpixel((x, 0), tuple(round(a + (b - a) * t) for a, b in zip(c0, c1)))
    return row.resize(size)


def tint(img, color_img, mask, k=1.0):
    layer = Image.composite(color_img, Image.new("RGB", img.size, 0), mask.point(lambda v: round(v * k)))
    return ImageChops.screen(img, layer)


def neon(img, mask, grad, glow):
    """Layered neon: wide haze, tight glow, coloured tube, hot white core."""
    out = tint(img, grad, mask.filter(ImageFilter.GaussianBlur(glow * 3)), 0.55)
    out = tint(out, grad, mask.filter(ImageFilter.GaussianBlur(glow)), 0.9)
    out = tint(out, grad, mask)
    core = mask.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    whiteish = Image.blend(grad, Image.new("RGB", img.size, (255, 255, 255)), 0.7)
    return tint(out, whiteish, core, 0.85)


def finish(img, final_size):
    noise = Image.effect_noise(img.size, 10).convert("RGB")
    img = Image.blend(img, ImageChops.screen(img, noise.point(lambda v: max(0, v - 128) // 12)), 1)
    return img.resize(final_size, Image.LANCZOS)


def avatar():
    S, N = 2048, 1024
    img = Image.new("RGB", (S, S), BG)
    # soft centre light
    halo = Image.new("L", (S, S), 0)
    ImageDraw.Draw(halo).ellipse([S * .2, S * .2, S * .8, S * .8], fill=40)
    img = tint(img, gradient((S, S), S * .25, S * .75), halo.filter(ImageFilter.GaussianBlur(220)))
    # thin ring
    ring = Image.new("L", (S, S), 0)
    ImageDraw.Draw(ring).ellipse([S * .09, S * .09, S * .91, S * .91], outline=255, width=16)
    grad = gradient((S, S), S * .15, S * .85)
    img = tint(img, grad, ring.filter(ImageFilter.GaussianBlur(30)), 0.5)
    img = tint(img, grad, ring, 0.85)
    # NSS monogram
    strokes, w = text_strokes("NSS", 3.6)
    scale = S * .56 / w
    m = draw_strokes((S, S), strokes, scale, (S - w * scale) / 2, (S - 10 * scale) / 2, 52)
    img = neon(img, m, grad, 28)
    finish(img, (N, N)).save(OUT / "avatar.png", optimize=True)


def banner():
    W, H, F = 3200, 1000, (1600, 500)
    img = Image.new("RGB", (W, H), BG)
    grad = gradient((W, H), W * .22, W * .78)
    halo = Image.new("L", (W, H), 0)
    ImageDraw.Draw(halo).ellipse([W * .2, H * .25, W * .8, H * .75], fill=34)
    img = tint(img, grad, halo.filter(ImageFilter.GaussianBlur(260)))

    strokes, w = text_strokes("NEON SCRAP STUDIO", 4.4)
    scale = W * .64 / w
    top = H * .36
    m = draw_strokes((W, H), strokes, scale, (W - w * scale) / 2, top, 16)
    img = neon(img, m, grad, 18)

    # divider: two fading hairlines and a small gold diamond
    y = top + 10 * scale + 120
    line = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(line)
    for i in range(260):
        a = round(200 * (i / 260))
        d.line([(W / 2 - 300 + i, y), (W / 2 - 299 + i, y)], fill=a, width=3)
        d.line([(W / 2 + 300 - i, y), (W / 2 + 299 - i, y)], fill=a, width=3)
    img = tint(img, grad, line)
    gold = Image.new("L", (W, H), 0)
    ImageDraw.Draw(gold).polygon([(W / 2, y - 14), (W / 2 + 14, y), (W / 2, y + 14), (W / 2 - 14, y)],
                                 outline=255, width=3)
    img = tint(img, Image.new("RGB", (W, H), GOLD), gold)

    # caption in small monoline caps, muted
    strokes, w = text_strokes("INDEPENDENT GAME STUDIO", 6)
    cs = 2.6
    cap = draw_strokes((W, H), strokes, cs, (W - w * cs) / 2, y + 70, 4)
    img = tint(img, Image.new("RGB", (W, H), (150, 156, 170)), cap)
    finish(img, F).save(OUT / "banner.png", optimize=True)


if __name__ == "__main__":
    avatar()
    banner()
    print("saved", OUT / "avatar.png", OUT / "banner.png")
