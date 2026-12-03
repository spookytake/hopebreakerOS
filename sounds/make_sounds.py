"""hopebreakerOS system sounds — synthesized, PS1 / 8-bit flavoured.
Writes OGG Vorbis files with the exact names Android looks up in
media/audio/ui, plus notification / ringtone / alarm tones.
Usage: python make_sounds.py  (needs ffmpeg with libvorbis)
"""
import os, subprocess, tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
rng = np.random.default_rng(3)


def t(d):
    return np.arange(int(SR * d)) / SR


def note(n):
    return 440 * 2 ** ((n - 69) / 12)


def sq(f, d, duty=0.5):
    ph = (t(d) * f) % 1
    return np.where(ph < duty, 1.0, -1.0)


def tri(f, d):
    ph = (t(d) * f) % 1
    return 4 * np.abs(ph - 0.5) - 1


def bell(f, d, decay=3.0):
    tt = t(d)
    mod = np.sin(2 * np.pi * f * 3.5 * tt) * np.exp(-tt * 6) * 2.0
    return np.sin(2 * np.pi * f * tt + mod) * np.exp(-tt * decay)


def env(d, a=0.003, r=0.03):
    n = int(SR * d)
    e = np.ones(n)
    na, nr = max(1, min(int(SR * a), n // 4)), max(1, min(int(SR * r), n // 2))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lp(x, c):
    a = np.exp(-2 * np.pi * c / SR)
    return lfilter([1 - a], [1, -a], x)


def seq(parts):
    """parts: list of (start_s, signal)"""
    end = max(s + len(x) / SR for s, x in parts)
    out = np.zeros(int(SR * end) + 1)
    for s, x in parts:
        i = int(SR * s)
        out[i:i + len(x)] += x
    return out


def echo(x, delay=0.11, fb=0.35, n=4):
    out = np.concatenate([x, np.zeros(int(SR * delay * n))])
    for k in range(1, n + 1):
        i = int(SR * delay * k)
        out[i:i + len(x)] += x * fb ** k
    return out


def blip(m, d, shape="sq", vol=1.0, duty=0.5):
    f = note(m)
    s = sq(f, d, duty) if shape == "sq" else tri(f, d)
    return lp(s, 5000) * env(d) * vol


def save(name, x, folder, gain=0.8):
    x = np.tanh(x * 1.1)
    x = x / (np.max(np.abs(x)) + 1e-9) * gain
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wavfile.write(tmp.name, SR, (x * 32767).astype(np.int16))
        dst = os.path.join(OUT, folder, name)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name,
                        "-c:a", "libvorbis", "-q:a", "5", "-ac", "1", dst], check=True)
    os.unlink(tmp.name)


# ---------------- ui
save("Lock.ogg", seq([(0, blip(76, .05)), (.05, blip(69, .05)), (.1, blip(57, .09, "tri"))]), "ui", .55)
save("Unlock.ogg", seq([(0, blip(57, .05, "tri")), (.05, blip(69, .05)), (.1, blip(81, .08, duty=.25))]), "ui", .55)
save("LowBattery.ogg", seq([(i * .18, blip(m, .14, duty=.25)) for i, m in enumerate([72, 67, 60])]), "ui", .6)
save("Trusted.ogg", seq([(0, blip(76, .06, "tri")), (.07, blip(83, .1, "tri"))]), "ui", .5)
ch = seq([(i * .07, blip(m, .09, "tri")) for i, m in enumerate([60, 64, 67, 72])])
save("ChargingStarted.ogg", ch, "ui", .5)
save("WirelessChargingStarted.ogg", ch, "ui", .5)
# camera: noise burst + mechanical double click
nz = rng.uniform(-1, 1, int(SR * .06)) * np.exp(-t(.06) * 60)
click = lp(nz, 3500)
save("camera_click.ogg", seq([(0, click), (.07, click * .7)]), "ui", .7)
save("camera_focus.ogg", blip(88, .03, duty=.125), "ui", .4)
save("VideoRecord.ogg", seq([(0, blip(72, .06)), (.08, blip(84, .08))]), "ui", .5)
save("VideoStop.ogg", seq([(0, blip(84, .06)), (.08, blip(72, .08))]), "ui", .5)
# keyboard: tiny tick variations
for name, m in [("KeypressStandard.ogg", 96), ("KeypressSpacebar.ogg", 88),
                ("KeypressDelete.ogg", 84), ("KeypressReturn.ogg", 91), ("KeypressInvalid.ogg", 60)]:
    save(name, blip(m, .018, duty=.125), "ui", .35)
save("Effect_Tick.ogg", blip(100, .012, duty=.125), "ui", .3)
# dock / undock / plug
save("Dock.ogg", seq([(0, blip(64, .05, "tri")), (.06, blip(71, .07, "tri"))]), "ui", .45)
save("Undock.ogg", seq([(0, blip(71, .05, "tri")), (.06, blip(64, .07, "tri"))]), "ui", .45)

# ---------------- notifications
sig = seq([(0, bell(note(86), .9, 4)), (.09, bell(note(93), .9, 4) * .7)])
save("hb_signal.ogg", echo(sig, .12, .3, 3), "notifications", .7)
err = seq([(i * .09, blip(m, .07, duty=.25)) for i, m in enumerate([81, 81, 74])])
save("hb_bad_expression.ogg", err, "notifications", .6)
crys = seq([(i * .085, bell(note(m), 1.2, 3)) for i, m in enumerate([86, 93, 98, 102])])
save("hb_crystal.ogg", echo(crys, .14, .25, 3), "notifications", .7)

# ---------------- ringtone: 4-bar 8-bit loop (original melody)
bpm, step = 132, 60 / 132 / 2
mel = [74, None, 77, 81, 79, None, 77, 74, 72, None, 74, 76, 77, None, None, None,
       74, None, 77, 81, 84, None, 83, 81, 79, None, 77, 76, 74, None, None, None]
bass = [50, 50, 57, 57, 46, 46, 53, 53, 48, 48, 55, 55, 45, 45, 52, 52]
parts = []
for i, m in enumerate(mel):
    if m:
        parts.append((i * step, blip(m, step * .9, duty=.25, vol=.6)))
for i, m in enumerate(bass):
    parts.append((i * step * 2, blip(m, step * 1.8, "tri", vol=.9)))
ring = seq(parts)
save("hb_call.ogg", np.concatenate([ring, ring]), "ringtones", .75)

# ---------------- alarm: rising arpeggio, gets busier
parts = []
for bar in range(6):
    base = 60 + bar * 2
    for i, iv in enumerate([0, 7, 12, 16, 12, 7]):
        parts.append((bar * .6 + i * .1, blip(base + iv, .09, duty=.25, vol=.5 + bar * .08)))
save("hb_wake.ogg", seq(parts), "alarms", .8)
print("ok")
