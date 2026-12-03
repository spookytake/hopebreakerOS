"""hopebreakerOS wallpapers: 1600x1600 (works in portrait and landscape).
Black, halftone, pixel stars, CRT lines, the crystal, vertical serif 希望破壊.
Usage: python make_wallpaper.py -> wallpaper_main.png, wallpaper_lock.png
"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "splash"))
from make_splash import diamond  # noqa: E402  same crystal as the boot

FD = os.path.join(HERE, "..", "fonts")
S = 1600
WHITE, RED, GREY = (236, 236, 230), (232, 16, 42), (70, 70, 70)


def font(name, size, index=0):
    return ImageFont.truetype(os.path.join(FD, name), size, index=index)


def vertical(img, text, size, x, y, sx=0.78, fill=WHITE):
    """stack CJK glyphs vertically, compressed like an anime title card"""
    f = font("NotoSerifCJK-Black-subset.otf", size)
    for ch in text:
        m = Image.new("L", (size + 20, size + 20), 0)
        ImageDraw.Draw(m).text((10, 0), ch, font=f, fill=255)
        bbox = m.getbbox()
        m = m.crop(bbox)
        m = m.resize((int(m.width * sx), m.height), Image.LANCZOS)
        img.paste(fill, (x - m.width // 2, y), m)
        y += m.height + int(size * 0.08)
    return y


def base(seed):
    rnd = random.Random(seed)
    img = Image.new("RGB", (S, S), (0, 0, 0))
    d = ImageDraw.Draw(img)
    # halftone falling off from the bottom-left corner
    step = 22
    for gy in range(0, S + step, step):
        for gx in range(0, S + step, step):
            dist = math.hypot(gx, S - gy) / (S * 1.15)
            r = max(0.0, (1 - dist)) ** 2.2 * step * 0.48
            if r > 0.6:
                d.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(34, 34, 34))
    for _ in range(260):  # pixel stars
        x, y = rnd.randrange(S), rnd.randrange(S)
        c = rnd.choice([90, 140, 200, 255])
        s = rnd.choice([2, 2, 2, 4])
        d.rectangle([x, y, x + s - 1, y + s - 1], fill=(c, c, c))
    return img, d


def scanlines(img):
    d = ImageDraw.Draw(img)
    for y in range(0, S, 4):
        d.line([(0, y), (S, y)], fill=(0, 0, 0))
    return img


def main_wall():
    img, d = base(1)
    dm = diamond(0.6, size=440, low=5)
    img.paste(dm, (S // 2 - dm.width // 2 - 80, S // 2 - dm.height // 2 - 40), dm)
    vertical(img, "希望破壊", 170, S - 250, 260)
    f = font("GamestationText-RL1l.otf", 30)
    d.text((120, 1360), "hopebreakerOS // SYSTEM ONLINE", font=f, fill=GREY)
    d.text((120, 1404), "bad expression: hope = NULL", font=font("DejaVuSansMono.ttf", 26), fill=RED)
    d.line([(120, 1340), (760, 1340)], fill=GREY, width=2)
    return scanlines(img)


def lock_wall():
    img, d = base(2)
    vertical(img, "起動", 300, S // 2, 330, sx=0.82, fill=RED)
    f = font("GamestationDisplay-zexG.otf", 64)
    x0, _, x1, _ = d.textbbox((0, 0), "hopebreakerOS", font=f)
    d.text(((S - (x1 - x0)) // 2 - x0, 1120), "hopebreakerOS", font=f, fill=WHITE)
    fs = font("GamestationText-RL1l.otf", 28)
    s = "PRESS  X  TO CONTINUE"
    x0, _, x1, _ = d.textbbox((0, 0), s, font=fs)
    d.text(((S - (x1 - x0)) // 2 - x0, 1220), s, font=fs, fill=GREY)
    return scanlines(img)


if __name__ == "__main__":
    main_wall().save(os.path.join(HERE, "wallpaper_main.png"))
    lock_wall().save(os.path.join(HERE, "wallpaper_lock.png"))
    print("ok")
