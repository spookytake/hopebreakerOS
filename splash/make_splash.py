"""hopebreakerOS bootloader splash (up_param) for Galaxy Tab A7 Lite.

Replaces logo.jpg (800x1340) and svb_orange.jpg (624x1200) with a static
frame that matches the first shot of the boot animation: black, low-poly
crystal in the same spot, 'hopebreakerOS' under it. Everything else in the
original up_param.tar is copied unchanged, in the same order and tar format.

Usage: python make_splash.py path/to/original_up_param.tar
       -> up_param_hopebreaker.tar + splash_preview.png
"""
import io, math, os, sys, tarfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "GamestationDisplay-zexG.otf")
FONT_S = os.path.join(HERE, "..", "fonts", "GamestationText-RL1l.otf")
W, H = 800, 1340
RED, ORANGE = (232, 16, 42), (255, 138, 0)


def diamond(angle, size=330, low=4):
    """same low-poly crystal as make_boot.py"""
    n = size // low
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    v = [(1, 0, 0), (-1, 0, 0), (0, 1.35, 0), (0, -1.35, 0), (0, 0, 1), (0, 0, -1)]
    faces = [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0),
             (0, 4, 3), (4, 1, 3), (1, 5, 3), (5, 0, 3)]
    cols = [RED, ORANGE, (255, 200, 40), (200, 30, 60),
            ORANGE, RED, (255, 90, 20), (180, 20, 40)]
    ca, sa = math.cos(angle), math.sin(angle)
    cb, sb = math.cos(0.45), math.sin(0.45)
    pts = []
    for x, y, z in v:
        x, z = x * ca + z * sa, -x * sa + z * ca
        y, z = y * cb - z * sb, y * sb + z * cb
        p = 3.2 / (z + 4.2)
        pts.append((n / 2 + x * p * n * 0.36, n / 2 - y * p * n * 0.36, z))
    order = sorted(range(len(faces)), key=lambda i: -sum(pts[k][2] for k in faces[i]))
    for i in order:
        a, b, c = (pts[k] for k in faces[i])
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) >= 0:
            continue
        light = 0.55 + 0.45 * abs(math.sin(angle + i))
        d.polygon([a[:2], b[:2], c[:2]], fill=tuple(int(ch * light) for ch in cols[i]) + (255,))
    return img.resize((n * low, n * low), Image.NEAREST)


def splash():
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    dm = diamond(0.35)
    img.paste(dm, ((W - dm.width) // 2, 420), dm)       # same spot as the animation intro
    f = ImageFont.truetype(FONT, 54)
    x0, _, x1, _ = d.textbbox((0, 0), "hopebreakerOS", font=f)
    d.text(((W - (x1 - x0)) // 2 - x0, 840), "hopebreakerOS", font=f, fill=(240, 240, 235))
    fs = ImageFont.truetype(FONT_S, 20)
    s = "spookytake"
    x0, _, x1, _ = d.textbbox((0, 0), s, font=fs)
    d.text(((W - (x1 - x0)) // 2 - x0, 1250), s, font=fs, fill=(90, 90, 90))
    # faint scanlines so it already feels like the CRT animation
    for y in range(0, H, 3):
        d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)
    return img


def jpg(img):
    b = io.BytesIO()
    img.save(b, "JPEG", quality=92, optimize=False, progressive=False, subsampling=2)
    return b.getvalue()


def main(src):
    full = splash()
    # svb_orange is 624x1200; assume the bootloader centres it on the 800x1340 panel
    ox, oy = (W - 624) // 2, (H - 1200) // 2
    svb = full.crop((ox, oy, ox + 624, oy + 1200))
    repl = {"logo.jpg": jpg(full), "svb_orange.jpg": jpg(svb)}

    out = os.path.join(HERE, "up_param_hopebreaker.tar")
    with tarfile.open(src) as tin, tarfile.open(out, "w", format=tarfile.GNU_FORMAT) as tout:
        for m in tin.getmembers():
            data = repl.get(m.name) or tin.extractfile(m).read()
            info = tarfile.TarInfo(m.name)
            info.size, info.mode, info.mtime = len(data), m.mode, m.mtime
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tout.addfile(info, io.BytesIO(data))
    full.save(os.path.join(HERE, "splash_preview.png"))
    print("ok:", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "up_param.tar")
