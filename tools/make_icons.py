"""Generate Wird launcher icons + splash screens from code (no binary assets in the repo).

Usage: python3 tools/make_icons.py <android res dir>
Design: night palette (near-black, mint crescent, gold bead) - direction "ليل".
"""
import math
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFilter

BG_TOP = (12, 12, 22)
BG_BOT = (4, 4, 8)
MINT = (111, 227, 192)
GOLD = (232, 196, 122)
DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def background(size):
    img = Image.new("RGBA", (size, size), BG_BOT + (255,))
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (size, y)], fill=c + (255,))
    glow = Image.new("L", (size, size), 0)
    gd = ImageDraw.Draw(glow)
    for i in range(60, 0, -1):
        r = size * 0.62 * i / 60
        a = int(46 * (1 - i / 60) ** 1.6)
        gd.ellipse([size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r], fill=a)
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.03))
    layer = Image.new("RGBA", (size, size), MINT + (0,))
    layer.putalpha(glow)
    return Image.alpha_composite(img, layer)


def mark(size):
    """Crescent + gold bead on a transparent canvas."""
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size / 2
    r = size * 0.325
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([c - r, c - r, c + r, c + r], fill=255)
    md.ellipse([c - r * 0.60, c - r * 1.04, c + r * 1.40, c + r * 0.96], fill=0)
    crescent = Image.new("RGBA", (size, size), MINT + (0,))
    crescent.putalpha(mask)
    layer = Image.alpha_composite(layer, crescent)
    ang = 304
    rr = r * 0.98
    x = c + rr * math.cos(math.radians(ang))
    y = c + rr * math.sin(math.radians(ang))
    dr = size * 0.047
    ImageDraw.Draw(layer).ellipse([x - dr, y - dr, x + dr, y + dr], fill=GOLD + (255,))
    return layer


def icon(size):
    return Image.alpha_composite(background(size), mark(size))


def round_icon(size):
    img = icon(size)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def foreground(size):
    inner = int(size * 0.88)
    small = mark(inner)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    off = int((size - inner) / 2)
    out.paste(small, (off, off), small)
    return out


def main():
    res = sys.argv[1] if len(sys.argv) > 1 else "android/app/src/main/res"
    for name, mult in DENSITIES.items():
        d = os.path.join(res, "mipmap-" + name)
        os.makedirs(d, exist_ok=True)
        icon(int(48 * mult)).save(os.path.join(d, "ic_launcher.png"))
        round_icon(int(48 * mult)).save(os.path.join(d, "ic_launcher_round.png"))
        foreground(int(108 * mult)).save(os.path.join(d, "ic_launcher_foreground.png"))

    values = os.path.join(res, "values")
    os.makedirs(values, exist_ok=True)
    bgfile = os.path.join(values, "ic_launcher_background.xml")
    if os.path.exists(bgfile):
        txt = open(bgfile, encoding="utf-8").read()
        txt = re.sub(r'(<color name="ic_launcher_background">)[^<]*(</color>)', r"\g<1>#06060C\g<2>", txt)
        open(bgfile, "w", encoding="utf-8").write(txt)
    else:
        open(bgfile, "w", encoding="utf-8").write(
            '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
            '    <color name="ic_launcher_background">#06060C</color>\n</resources>\n'
        )

    splash = background(2732)
    box = int(2732 * 0.45)
    small = mark(box)
    splash.paste(small, (int((2732 - box) / 2), int((2732 - box) / 2)), small)
    for entry in sorted(os.listdir(res)):
        if entry.startswith("drawable") and os.path.isdir(os.path.join(res, entry)):
            splash.convert("RGB").save(os.path.join(res, entry, "splash.png"))
    print("icons written to", res)


if __name__ == "__main__":
    main()
