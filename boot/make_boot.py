"""hopebreakerOS bootanimation v2 — PS1 x old-anime terminal vibe.

part0 (once):  black -> low-poly diamond (PS1 style) -> serif title card
               -> corrupted error log + red flood -> big crystal
part1 (loop):  crystal spins (seamless), PRESS (X) TO CONTINUE blinks

Everything here is original: no logos or frames from other works.
Fonts: Gamestation (OFL), Noto Serif CJK (OFL) — licenses in fonts/.
Usage: python make_boot.py  ->  bootanimation.zip + preview.gif
"""
import math, os, random, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, FPS = 800, 1340, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "..", "fonts")
OUT = os.path.join(HERE, "bootanimation")
random.seed(11)

ORANGE = (255, 138, 0)
ORANGE_DIM = (110, 55, 0)
RED = (232, 16, 42)
GREEN = (80, 255, 110)
WHITE = (240, 240, 235)
BLACK = (0, 0, 0)


def f(name, size, index=0):
    return ImageFont.truetype(os.path.join(FD, name), size, index=index)


SERIF = "NotoSerifCJK-Black-subset.otf"
F_COND = "GamestationCondensed-GYay.otf"
F_TEXT = "GamestationText-RL1l.otf"
F_DISP = "GamestationDisplay-zexG.otf"

f_log = f(F_TEXT, 20)
f_lbl = f(F_COND, 26)
f_big = f(F_COND, 150)
f_name = f(F_DISP, 54)
f_prompt = f(F_TEXT, 34)
f_jp_small = f(SERIF, 26)

# ------------------------------------------------------------ helpers
def tw(d, text, font):
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font)
    return x1 - x0, y1 - y0, x0, y0


def center(d, text, font, y, fill):
    w, _, x0, _ = tw(d, text, font)
    d.text(((W - w) // 2 - x0, y), text, font=font, fill=fill)


def squashed_text(text, size, sx=0.72, fill=WHITE):
    """heavy serif, horizontally compressed — the classic anime title-card look"""
    font = f(SERIF, size)
    tmp = Image.new("L", (1, 1))
    w, h, x0, y0 = tw(ImageDraw.Draw(tmp), text, font)
    m = Image.new("L", (w + 4, h + 4), 0)
    ImageDraw.Draw(m).text((2 - x0, 2 - y0), text, font=font, fill=255)
    m = m.resize((max(1, int(m.width * sx)), m.height), Image.LANCZOS)
    tile = Image.new("RGB", m.size, fill)
    return tile, m


def paste_text(img, text, size, x, y, sx=0.72, fill=WHITE):
    tile, m = squashed_text(text, size, sx, fill)
    if x == "c":
        x = (W - m.width) // 2
    img.paste(tile, (x, y), m)
    return m.width, m.height


def hexagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(60 * i - 30)),
             cy + r * math.sin(math.radians(60 * i - 30))) for i in range(6)]


# ------------------------------------------------------------ CRT overlay
scan = Image.new("L", (W, H), 255)
sd = ImageDraw.Draw(scan)
for y in range(0, H, 3):
    sd.line([(0, y), (W, y)], fill=120)
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
for i in range(40):
    vd.rectangle([i * 5, i * 8, W - i * 5, H - i * 8], fill=int(255 * (i / 40) ** 0.5))
CRT = ImageChops.multiply(scan, vig)


def crt(img, t, glitch=0.0):
    if glitch > 0:  # horizontal tearing + RGB split
        src = img.copy()
        for _ in range(int(10 * glitch) + 2):
            y = random.randrange(H)
            h = random.randrange(6, 60)
            dx = random.randint(-int(80 * glitch), int(80 * glitch))
            img.paste(src.crop((0, y, W, y + h)), (dx, y))
        r, g, b = img.split()
        s = int(12 * glitch)
        img = Image.merge("RGB", (ImageChops.offset(r, -s, 0), g, ImageChops.offset(b, s, 0)))
    flick = 230 + random.randint(0, 25)
    mask = CRT.point(lambda v: v * flick // 255)
    img = Image.composite(img, Image.new("RGB", (W, H)), mask)
    d = ImageDraw.Draw(img)
    ry = (t % 90) * H // 90
    d.rectangle([0, ry, W, ry + 2], fill=(35, 30, 25))
    return img


# ------------------------------------------------------------ PS1-style diamond
def diamond(angle, size=150, low=3, tint=1.0):
    """flat-shaded low-poly octahedron, rendered low-res then nearest-upscaled"""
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
        nx = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if nx >= 0:
            continue
        light = 0.55 + 0.45 * abs(math.sin(angle + i))
        col = tuple(int(ch * light * tint) for ch in cols[i]) + (255,)
        d.polygon([a[:2], b[:2], c[:2]], fill=col)
    return img.resize((n * low, n * low), Image.NEAREST)


def stars(d, t, count=140, seed=3):
    rnd = random.Random(seed)
    for _ in range(count):
        x, y, ph = rnd.randrange(W), rnd.randrange(H), rnd.random()
        b = int(255 * (0.3 + 0.7 * abs(math.sin(math.pi * (t / 45 + ph)))))
        d.point((x, y), fill=(b, b, b))


# ------------------------------------------------------------ terminal screen
LOG = [
    ("CORE-01  KERNEL", "ONLINE"),
    ("CORE-02  VENDOR", "ONLINE"),
    ("CORE-03  SYSTEMUI", "ONLINE"),
    ("PATTERN  BLACK/WHITE", "LOCKED"),
    ("NOISE    CRT", "ACTIVE"),
    ("HOPE     BUFFER", "EMPTY"),
    ("USER     spookytake", "SYNCED"),
]
HEX_N = 10


def hazard(img, y, h, offset):
    band = Image.new("RGB", (W + 2 * h, h), BLACK)
    bd = ImageDraw.Draw(band)
    step = h
    for x in range(-2 * h, W + 2 * h, step * 2):
        bd.polygon([(x, h), (x + step, h), (x + 2 * step, 0), (x + step, 0)], fill=ORANGE)
    img.paste(band.crop((offset % (2 * step), 0, offset % (2 * step) + W, h)), (0, y))


def terminal(t, progress, log_lines, stripe_off, prompt_on, standby):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)

    # faint hex grid background
    r = 34
    for row in range(-1, H // int(r * 1.5) + 2):
        for col in range(-1, W // int(r * 1.73) + 2):
            cx = col * r * 1.732 + (row % 2) * r * 0.866
            cy = row * r * 1.5
            d.polygon(hexagon(cx, cy, r - 2), outline=(28, 14, 0))

    # header
    hazard(img, 40, 22, stripe_off)
    d.text((40, 78), "HOPEBREAKER // BOOT PROTOCOL", font=f_lbl, fill=ORANGE)
    d.text((40, 112), "起動シーケンス  第壱段階", font=f_jp_small, fill=WHITE)
    d.text((W - 150, 78), f"T+{t / FPS:05.2f}", font=f_lbl, fill=ORANGE)
    d.line([(40, 156), (W - 40, 156)], fill=ORANGE, width=2)

    # spinning diamond inside a hex frame
    cx, cy = W // 2, 330
    d.polygon(hexagon(cx, cy, 150), outline=ORANGE, width=3)
    d.polygon(hexagon(cx, cy, 162), outline=ORANGE_DIM, width=1)
    dm = diamond(t * 0.09, size=210)
    img.paste(dm, (cx - dm.width // 2, cy - dm.height // 2), dm)
    for a in range(0, 360, 30):  # tick marks
        ax = cx + 180 * math.cos(math.radians(a)); ay = cy + 180 * math.sin(math.radians(a))
        bx = cx + 192 * math.cos(math.radians(a)); by = cy + 192 * math.sin(math.radians(a))
        d.line([(ax, ay), (bx, by)], fill=ORANGE, width=2)

    # big digits
    d.text((40, 540), "SYNC RATE", font=f_lbl, fill=ORANGE)
    val = f"{progress * 100:05.1f}"
    d.text((34, 560), val, font=f_big, fill=WHITE if progress < 1 else ORANGE)
    w, _, _, _ = tw(d, val, f_big)
    d.text((48 + w, 650), "%", font=f_name, fill=ORANGE)

    # hex progress chain
    lit = int(progress * HEX_N + 1e-6)
    y = 760
    for i in range(HEX_N):
        x = 70 + i * 73
        poly = hexagon(x, y, 34)
        if i < lit:
            d.polygon(poly, fill=ORANGE, outline=ORANGE)
            d.text((x - 9, y - 12), f"{i:02d}", font=f_log, fill=BLACK)
        elif i == lit and progress < 1 and (t // 3) % 2 == 0:
            d.polygon(poly, fill=RED, outline=RED)
        else:
            d.polygon(poly, outline=ORANGE_DIM, width=2)
    d.text((40, 806), "PHASE", font=f_log, fill=ORANGE_DIM)
    d.text((W - 220, 806), "■ NOMINAL" if progress < 1 else "■ COMPLETE", font=f_log,
           fill=GREEN if progress >= 1 else ORANGE)

    # boot log
    d.line([(40, 846), (W - 40, 846)], fill=ORANGE_DIM, width=1)
    for i, (k, v) in enumerate(LOG[:log_lines]):
        yy = 862 + i * 30
        d.text((40, yy), k, font=f_log, fill=ORANGE)
        d.text((430, yy), "." * 14, font=f_log, fill=ORANGE_DIM)
        d.text((W - 150, yy), v, font=f_log, fill=RED if v == "EMPTY" else GREEN)

    # name plate
    center(d, "hopebreakerOS", f_name, 1090, WHITE)

    # bottom
    hazard(img, H - 62, 22, -stripe_off)
    if standby:
        box = [120, 1180, W - 120, 1250]
        d.rectangle(box, outline=RED, width=3)
        if prompt_on:
            d.rectangle([box[0] + 6, box[1] + 6, box[2] - 6, box[3] - 6], fill=RED)
            col = BLACK
        else:
            col = RED
        # PRESS (X) TO CONTINUE — X drawn as a circled cross
        label_l, label_r = "PRESS", "TO CONTINUE"
        wl, _, _, _ = tw(d, label_l, f_prompt)
        wr, _, _, _ = tw(d, label_r, f_prompt)
        total = wl + 60 + wr
        x0 = (W - total) // 2
        d.text((x0, 1196), label_l, font=f_prompt, fill=col)
        ccx, ccy = x0 + wl + 30, 1215
        d.ellipse([ccx - 19, ccy - 19, ccx + 19, ccy + 19], outline=col, width=3)
        d.line([(ccx - 9, ccy - 9), (ccx + 9, ccy + 9)], fill=col, width=4)
        d.line([(ccx - 9, ccy + 9), (ccx + 9, ccy - 9)], fill=col, width=4)
        d.text((x0 + wl + 60, 1196), label_r, font=f_prompt, fill=col)
    return img


# ------------------------------------------------------------ title card
def title_card(t, flash):
    img = Image.new("RGB", (W, H), BLACK)
    paste_text(img, "BOOT : 01", 44, 80, 330, sx=0.8)
    paste_text(img, "HOPE", 210, 70, 400)
    paste_text(img, "BREAKER", 210, 70, 610, sx=0.62)
    paste_text(img, "起動", 260, 380, 830, sx=0.8, fill=WHITE if not flash else RED)
    paste_text(img, "SYSTEM  ONLINE.", 46, 80, 1150, sx=0.8)
    return img


# ------------------------------------------------------------ intro (PS-like)
def intro(t, k):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    stars(d, t)
    # sweeping light beam
    sweep = int(-300 + k * (W + 600))
    for i in range(40):
        a = int(90 * (1 - i / 40))
        d.line([(sweep + i * 3, 0), (sweep - 400 + i * 3, H)], fill=(a, a // 2, 0), width=3)
    dm = diamond(t * 0.14, size=330, low=4, tint=min(1, k * 2))
    img.paste(dm, ((W - dm.width) // 2, 420), dm)
    if k > 0.45:
        center(d, "hopebreakerOS", f_name, 840, WHITE)
        center(d, "licensed by nobody. built by spookytake.", f_log, 920, (150, 150, 150))
    return img




# ------------------------------------------------------------ corruption burst
f_mono = f("DejaVuSansMono.ttf", 26)
ERR = [
    "bad expression: hope = NULL",
    "bad expression: WHO IS THERE",
    "bad expression: $memory = CORRUPTED",
    "bad expression: DON'T LOOK AT THE SCREEN",
    "bad expression: hello again",
    "bad expression: I KEPT YOUR LIGHT ON",
    "bad expression: $signal = LOST",
    "bad expression: WE NEVER LEFT",
    "bad expression: hope = NULL",
    "bad expression: STAY STAY STAY STAY",
    "bad expression: you are being watched",
    "bad expression: H E L L O",
]
GLYPHS = "#$%&@!?*+=<>/\\|~^_01ABCDEFXYZ.:;"


def _garble(text, k):
    return "".join(c if random.random() > k or c == " " else random.choice(GLYPHS) for c in text)


def _err_line(d, text, y, alpha=1.0):
    w, _, x0, _ = tw(d, text, f_mono)
    d.rectangle([14, y - 3, 14 + w + 16, y + 33], fill=(int(235 * alpha), int(40 * alpha), int(40 * alpha)))
    d.text((22 - x0, y), text, font=f_mono, fill=WHITE)


def corruption(t, i, n):
    img = Image.new("RGB", (W, H), (18, 18, 18))
    d = ImageDraw.Draw(img)
    # ghost crystal, blown-out to pure black/white
    dm = diamond(t * 0.3, size=520, low=8).convert("L")
    dm = dm.point(lambda v: 255 if v > 70 else 0)
    img.paste((150, 150, 150), (W - 520, 380), dm)
    # falling glyph columns
    rnd = random.Random(i)
    for _ in range(9):
        x = rnd.randrange(W)
        for k in range(rnd.randrange(6, 22)):
            d.text((x, (i * 22 + k * 30 + rnd.randrange(80)) % H), rnd.choice(GLYPHS),
                   font=f_mono, fill=(60, 60, 60))
    shown = min(len(ERR), 1 + i * len(ERR) // int(n * 0.65))
    garble = max(0.0, (i - n * 0.55) / (n * 0.3))
    for k in range(shown):
        line = _garble(ERR[k], garble * (0.3 + 0.7 * k / len(ERR)))
        if garble > 0.5 and k % 3 == 1:
            line = " ".join(line.upper())
        _err_line(d, line, 30 + k * 44)
    return img


def red_flood(i, n):
    """noise static on top, solid red rising from the bottom"""
    small = Image.effect_noise((W // 4, H // 4), 120).convert("RGB")
    r, g, b = small.split()
    small = Image.merge("RGB", (r, ImageChops.offset(g, 3, 0), ImageChops.offset(b, -4, 1)))
    img = small.resize((W, H), Image.NEAREST)
    top = int(H * (1 - (i + 1) / n * 0.75))
    ImageDraw.Draw(img).rectangle([0, top, W, H], fill=(255, 0, 0))
    return img

# ------------------------------------------------------------ finale (replaces terminal)
DIA_N = 12
STEP = 2 * math.pi / 90          # one full turn per 3 s, loop is seamless


def finale(t, angle, prompt_on, standby, ghost=None):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    stars(d, t)
    cx, cy = W // 2, 520
    # soft orange halo
    for r in range(260, 120, -10):
        a = int(26 * (1 - (r - 120) / 140))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(a, a // 2, 0))
    dm = diamond(angle, size=400, low=4)
    img.paste(dm, (cx - dm.width // 2, cy - dm.height // 2), dm)

    center(d, "hopebreakerOS", f_name, 820, WHITE)
    if ghost:  # one stray error line bleeding through
        _err_line(d, ghost, 1000, 1.0)

    if standby:
        col = WHITE if prompt_on else (0, 0, 0)
        if prompt_on:
            label_l, label_r = "PRESS", "TO CONTINUE"
            wl, _, _, _ = tw(d, label_l, f_prompt)
            wr, _, _, _ = tw(d, label_r, f_prompt)
            xs = (W - (wl + 60 + wr)) // 2
            yy = 1150
            d.text((xs, yy), label_l, font=f_prompt, fill=col)
            ccx, ccy = xs + wl + 30, yy + 19
            d.ellipse([ccx - 19, ccy - 19, ccx + 19, ccy + 19], outline=col, width=3)
            d.line([(ccx - 9, ccy - 9), (ccx + 9, ccy + 9)], fill=col, width=4)
            d.line([(ccx - 9, ccy + 9), (ccx + 9, ccy - 9)], fill=col, width=4)
            d.text((xs + wl + 60, yy), label_r, font=f_prompt, fill=col)
    return img

# ------------------------------------------------------------ build
if os.path.exists(OUT):
    shutil.rmtree(OUT)
for p in ("part0", "part1"):
    os.makedirs(os.path.join(OUT, p))

frames0, frames1 = [], []
t = 0
for i in range(8):                                   # black + noise flash
    img = Image.new("RGB", (W, H), BLACK)
    frames0.append(crt(img, t, glitch=0.8 if i in (5, 6) else 0)); t += 1
for i in range(54):                                  # PS-like intro, ~1.8s
    g = 0.6 if i in (50, 51) else 0
    frames0.append(crt(intro(t, i / 53), t, g)); t += 1
for i in range(30):                                  # title card, 1s
    g = 0.9 if i < 2 or i in (27, 28) else 0
    frames0.append(crt(title_card(t, flash=i in (12, 13)), t, g)); t += 1
CN = 48                                              # corruption burst, 1.6s
for i in range(CN):
    g = 0.25 + 0.6 * (i / CN) if i % 4 == 0 else 0.1
    frames0.append(crt(corruption(t, i, CN), t, g)); t += 1
for i in range(6):                                   # red flood
    frames0.append(crt(red_flood(i, 6), t, 0.5)); t += 1
for i in range(3):                                   # hard cut to black
    frames0.append(crt(Image.new("RGB", (W, H), BLACK), t)); t += 1
FN = 45                                              # crystal fades back in, 1.5s
for i in range(FN):
    ang = (i - FN) * STEP
    g = 0.6 if i < 2 else 0
    frames0.append(crt(finale(t, ang, False, False), t, g)); t += 1

t = 0
for i in range(90):                                  # loop: 3s, one full turn
    ghost = "bad expression: hope = NULL" if i in (61, 62) else None
    g = 0.5 if i in (61, 62) else 0
    img = finale(t, i * STEP, (i // 15) % 2 == 0, True, ghost)
    frames1.append(crt(img, t, g)); t += 1

for p, fr in (("part0", frames0), ("part1", frames1)):
    for i, img in enumerate(fr):
        img.quantize(64, dither=Image.Dither.ORDERED if hasattr(Image.Dither, "ORDERED") else 0).save(os.path.join(OUT, p, f"{i:05d}.png"), optimize=True)

with open(os.path.join(OUT, "desc.txt"), "w", newline="\n") as fh:
    fh.write(f"{W} {H} {FPS}\np 1 0 part0\np 0 0 part1\n")

zpath = os.path.join(HERE, "bootanimation.zip")
with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_STORED) as z:
    z.write(os.path.join(OUT, "desc.txt"), "desc.txt")
    snd = os.path.join(HERE, "audio.wav")   # made by make_sound.py
    if os.path.exists(snd):
        z.write(snd, "part0/audio.wav")
    for p in ("part0", "part1"):
        for name in sorted(os.listdir(os.path.join(OUT, p))):
            z.write(os.path.join(OUT, p, name), f"{p}/{name}")

prev = [im.resize((W // 2, H // 2), Image.NEAREST) for im in (frames0 + frames1 * 2)[::2]]
prev[0].save(os.path.join(HERE, "preview.gif"), save_all=True,
             append_images=prev[1:], duration=66, loop=0)
print("ok:", zpath, len(frames0), "+", len(frames1), "frames")
