"""Build the site's images: portrait crops, the link-preview card and the favicons.

Run from the repo root after changing the photo or the colours:
    python tools/make_assets.py
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "portfolio" / "static"

INK = (7, 8, 13)
TEAL = (45, 212, 191)
BLUE = (96, 165, 250)
VIOLET = (167, 139, 250)
TEXT = (236, 239, 245)
MUTED = (148, 156, 173)

# Windows, then Linux (DejaVu ships with most distros).
FONT_DIRS = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu")]
BOLD = ["segoeuib.ttf", "DejaVuSans-Bold.ttf"]
REGULAR = ["segoeui.ttf", "DejaVuSans.ttf"]


def font(names, size):
    for d in FONT_DIRS:
        for n in names:
            if (d / n).exists():
                return ImageFont.truetype(str(d / n), size)
    return ImageFont.load_default(size)


def lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def gradient(size, stops):
    """Left-to-right gradient through the given colours."""
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for x in range(w):
        t = x / max(w - 1, 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        c = lerp(stops[i], stops[i + 1], t - i)
        for y in range(h):
            px[x, y] = c
    return img


def glow(base, centre, radius, colour, strength):
    layer = Image.new("RGB", base.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = centre
    d.ellipse([x - radius, y - radius, x + radius, y + radius], fill=colour)
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.6))
    return Image.blend(base, Image.composite(layer, base, layer.convert("L")), strength)


def portrait():
    src = Image.open(STATIC / "profile.jpg").convert("RGB")
    # 4:5 crop around the head and shoulders.
    crop = src.crop((80, 30, 940, 1105)).resize((640, 800), Image.LANCZOS)
    crop.save(STATIC / "profile-640.webp", quality=82, method=6)
    crop.save(STATIC / "profile-640.jpg", quality=84, optimize=True, progressive=True)


def og_card():
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), INK)
    img = glow(img, (1020, 120), 260, TEAL, 0.55)
    img = glow(img, (1150, 520), 240, VIOLET, 0.5)
    img = glow(img, (120, 640), 220, BLUE, 0.35)
    d = ImageDraw.Draw(img)

    for x in range(0, w, 48):
        d.line([(x, 0), (x, h)], fill=(16, 19, 28))
    for y in range(0, h, 48):
        d.line([(0, y), (w, y)], fill=(16, 19, 28))

    # A small scatter of linked points, like a nearest-neighbour graph.
    rnd = random.Random(7)
    pts = [(rnd.randint(700, 1160), rnd.randint(60, 580)) for _ in range(26)]
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 < 120 ** 2:
                d.line([a, b], fill=(60, 90, 120), width=1)
    for x, y in pts:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=TEAL)

    d.text((80, 150), "Dhruv Sharma", font=font(BOLD, 92), fill=TEXT)
    alias_font = font(BOLD, 52)
    label = "Dhruvii"
    box = d.textbbox((0, 0), label, font=alias_font)
    tw, th = box[2] - box[0], box[3] - box[1] + 16
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).text((-box[0], -box[1]), label, font=alias_font, fill=255)
    img.paste(gradient((tw, th), [TEAL, BLUE, VIOLET]), (84, 272), mask)

    d.text((80, 372), "Python & data science, applied to hospital operations",
           font=font(REGULAR, 32), fill=MUTED)

    pill = font(BOLD, 28)
    d.rounded_rectangle([80, 500, 300, 556], radius=28, outline=TEAL, width=2)
    d.text((104, 510), "dhruvii.dev", font=pill, fill=TEXT)
    img.save(STATIC / "og-card.png", optimize=True)


def icon(size):
    s = size * 4  # draw large, then shrink for smooth edges
    img = gradient((s, s), [TEAL, BLUE, VIOLET]).convert("RGBA")
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=s // 4, fill=255)
    img.putalpha(mask)
    d = ImageDraw.Draw(img)
    f = font(BOLD, int(s * 0.62))
    box = d.textbbox((0, 0), "D", font=f)
    x = (s - (box[2] - box[0])) / 2 - box[0]
    y = (s - (box[3] - box[1])) / 2 - box[1]
    d.text((x, y), "D", font=f, fill=INK)
    return img.resize((size, size), Image.LANCZOS)


def favicons():
    icons = STATIC / "icons"
    icons.mkdir(exist_ok=True)
    for size in (48, 96, 192, 512):
        icon(size).save(icons / f"icon-{size}.png", optimize=True)
    # Apple wants a square without transparency.
    touch = Image.new("RGB", (180, 180), INK)
    touch.paste(icon(180), (0, 0), icon(180))
    touch.save(icons / "apple-touch-icon.png", optimize=True)
    icon(48).save(STATIC / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])


if __name__ == "__main__":
    portrait()
    og_card()
    favicons()
    print("assets written to", STATIC)
