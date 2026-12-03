"""hopebreakerOS boot sound — synthesized from scratch, synced to part0 frames.

Timeline (30 fps, part0 = 194 frames = 6.47 s):
 0.00  noise flash           -> bitcrushed static stutter
 0.27  PS1-like intro        -> sub swell + crystalline chime arpeggio
 2.07  title card 起動        -> BOOM: pitch-dropping sub + dark brass stab
 3.07  corruption log        -> data chatter, error beeps, rising detuned drone
 4.67  red flood             -> wall of noise + hum, then hard cut
 4.97  crystal returns       -> lone chime with a long tail
Output: audio.wav (16-bit PCM, 44.1 kHz, stereo) — bootanimation plays it
when part0 starts.
"""
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter

SR = 44100
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)

F = lambda frame: frame / FPS             # frame -> seconds
T_NOISE, T_INTRO, T_TITLE = F(0), F(8), F(62)
T_CORR, T_FLOOD, T_BLACK, T_FINAL = F(92), F(140), F(146), F(149)
LENGTH = F(194)

N = int(SR * LENGTH)
L = np.zeros(N)
R = np.zeros(N)


def t_arr(dur):
    return np.arange(int(SR * dur)) / SR


def add(sig, start, pan=0.0, gain=1.0):
    i = int(SR * start)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414
    R[i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414


def env(dur, a=0.005, d=0.0, s=1.0, r=0.1, curve=1.0):
    n = int(SR * dur)
    e = np.ones(n) * s
    na, nd, nr = int(SR * a), int(SR * d), int(SR * r)
    if na:
        e[:na] = np.linspace(0, 1, na) ** curve
    if nd:
        e[na:na + nd] = np.linspace(1, s, nd)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** curve
    return e


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


def lowpass_sweep(x, cutoffs, block=441):
    """lowpass with a cutoff that changes over time (block-wise)"""
    out = np.zeros_like(x)
    zi = np.zeros(1)
    for i in range(0, len(x), block):
        a = np.exp(-2 * np.pi * float(cutoffs[i]) / SR)
        out[i:i + block], zi = lfilter([1 - a], [1, -a], x[i:i + block], zi=zi)
    return out


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def bitcrush(x, bits=6, hold=4):
    q = 2 ** bits
    x = np.round(x * q) / q
    return np.repeat(x[::hold], hold)[: len(x)]


def saw(freq, dur, harmonics=18):
    t = t_arr(dur)
    out = np.zeros_like(t)
    for k in range(1, harmonics + 1):
        if freq * k > SR / 2.2:
            break
        out += np.sin(2 * np.pi * freq * k * t) / k
    return out * 0.6


def bell(freq, dur, decay=1.6):
    """inharmonic FM-ish bell: crystal chime"""
    t = t_arr(dur)
    mod = np.sin(2 * np.pi * freq * 3.5 * t) * np.exp(-t * 6) * 2.2
    car = np.sin(2 * np.pi * freq * t + mod)
    shim = np.sin(2 * np.pi * freq * 2.76 * t) * 0.25 * np.exp(-t * 3)
    return (car + shim) * np.exp(-t * decay)


def reverb(x, mix=0.35, size=1.0):
    """tiny Schroeder reverb"""
    combs = [1557, 1617, 1491, 1422]
    out = np.zeros(len(x) + SR * 2)
    xp = np.concatenate([x, np.zeros(SR * 2)])
    for c in combs:
        d = int(c * size)
        b = np.zeros(d + 1); b[0] = 1
        a = np.zeros(d + 1); a[0] = 1; a[d] = -0.82
        out += lfilter(b, a, xp)
    out /= len(combs)
    for d in (225, 556):
        b = np.zeros(d + 1); b[0] = -0.5; b[d] = 1
        a = np.zeros(d + 1); a[0] = 1; a[d] = -0.5
        out = lfilter(b, a, out)
    return xp * (1 - mix) + lowpass(out, 6000) * mix


def note(n):  # midi -> Hz
    return 440 * 2 ** ((n - 69) / 12)


# ---------------------------------------------------------------- 0. noise flash
d = T_INTRO - T_NOISE
nz = rng.uniform(-1, 1, int(SR * d))
gate = (np.floor(t_arr(d) * 38) % 2 == 0).astype(float)
add(bitcrush(nz * gate, 4, 8) * env(d, 0.002, r=0.03), T_NOISE, gain=0.35)

# ---------------------------------------------------------------- 1. PS1-like intro
d = T_TITLE - T_INTRO
swell = env(d, a=d * 0.8, r=0.15, curve=2.2)
pad = (saw(note(38), d, 8) + saw(note(45), d, 8) * 0.7 + saw(note(50), d, 6) * 0.5)
pad = lowpass(pad * swell, 900)
sub = np.sin(2 * np.pi * note(26) * t_arr(d)) * swell
add(reverb(pad * 0.5 + sub * 0.6, 0.4), T_INTRO, gain=0.55)
# shimmer noise riser
riser = highpass(rng.uniform(-1, 1, int(SR * d)), 3000) * swell * 0.25
add(riser, T_INTRO, pan=-0.3)
# crystal chime arpeggio when the logo text appears (~k=0.45)
t_chime = T_INTRO + d * 0.45
for i, (m, p) in enumerate([(86, -0.5), (93, 0.4), (98, -0.2), (102, 0.6), (105, 0.0)]):
    add(reverb(bell(note(m), 2.0, 2.2), 0.45, 1.1), t_chime + i * 0.085, pan=p, gain=0.22)
# little glitch blip at intro frames 50-51
add(bitcrush(saw(note(76), 0.07), 3, 6) * env(0.07, r=0.02), T_INTRO + F(50), gain=0.3)

# ---------------------------------------------------------------- 2. title card BOOM
d = 1.6
t = t_arr(d)
freq = 38 + 110 * np.exp(-t * 9)
phase = 2 * np.pi * np.cumsum(freq) / SR
boom = np.sin(phase) * np.exp(-t * 2.4)
click = highpass(rng.uniform(-1, 1, len(t)), 2000) * np.exp(-t * 80)
stab = sum(saw(note(m), d, 14) for m in (38, 41, 45, 50)) * np.exp(-t * 3.0)
stab = lowpass(stab, 1400)
hit = np.tanh((boom * 1.6 + click * 0.6 + stab * 0.35) * 1.4)
add(reverb(hit, 0.3, 1.3), T_TITLE, gain=0.9)
# reversed swell into the corruption
d2 = 0.35
rev = (highpass(rng.uniform(-1, 1, int(SR * d2)), 1500) * np.linspace(0, 1, int(SR * d2)) ** 3)
add(rev, T_CORR - d2, gain=0.35)

# ---------------------------------------------------------------- 3. corruption
d = T_FLOOD - T_CORR
t = t_arr(d)
prog = t / d
drone = (saw(55, d, 10) + saw(55 * 1.013, d, 10) + saw(55 * 0.987 * 1.5, d, 10) * 0.5)
drone *= (0.5 + 0.5 * np.sin(2 * np.pi * (3 + 14 * prog) * t)) * (0.3 + 0.7 * prog)
add(bitcrush(lowpass_sweep(drone, 700 + 2500 * prog), 7, 2), T_CORR, gain=0.35)
# error beep on every new log line (mirrors make_boot: shown = 1 + i*12//31)
prev = 0
for i in range(48):
    shown = min(12, 1 + i * 12 // int(48 * 0.65))
    if shown != prev:
        bd = 0.06
        f0 = [880, 932, 1046, 830][shown % 4]
        bp = np.sign(np.sin(2 * np.pi * f0 * t_arr(bd))) * env(bd, 0.001, r=0.01)
        add(bp, T_CORR + F(i), pan=rng.uniform(-0.6, 0.6), gain=0.16)
        prev = shown
# data chatter, gets denser
for k in range(140):
    st = T_CORR + d * (rng.random() ** 0.6)
    bd = rng.uniform(0.012, 0.045)
    f0 = rng.uniform(600, 4200)
    blip = np.sign(np.sin(2 * np.pi * f0 * t_arr(bd))) * env(bd, 0.001, r=0.005)
    add(blip, st, pan=rng.uniform(-1, 1), gain=0.06)

# ---------------------------------------------------------------- 4. red flood + cut
d = T_BLACK - T_FLOOD
t = t_arr(d)
wall = rng.uniform(-1, 1, len(t)) * 0.8 + np.sign(np.sin(2 * np.pi * 60 * t)) * 0.5
wall *= np.linspace(0.6, 1.0, len(t))
add(np.tanh(bitcrush(wall, 5, 3) * 2.0), T_FLOOD, gain=0.55)
# hard cut: silence everything from T_BLACK until the finale
i0, i1 = int(SR * T_BLACK), int(SR * T_FINAL)
L[i0:i1] = 0
R[i0:i1] = 0

# ---------------------------------------------------------------- 5. crystal returns
d = LENGTH - T_FINAL
hum = np.sin(2 * np.pi * note(38) * t_arr(d)) * env(d, a=0.6, r=0.6) * 0.25
add(lowpass(hum, 400), T_FINAL)
add(reverb(bell(note(86), d, 1.2), 0.5, 1.3), T_FINAL + 0.12, pan=-0.2, gain=0.22)
add(reverb(bell(note(93), d - 0.4, 1.0), 0.5, 1.3), T_FINAL + 0.5, pan=0.3, gain=0.14)
# no hard cut at the end: gentle fade
fade = int(SR * 0.4)
L[-fade:] *= np.linspace(1, 0, fade)
R[-fade:] *= np.linspace(1, 0, fade)

# ---------------------------------------------------------------- master
st = np.stack([L, R], axis=1)
st = np.tanh(st * 1.2)
st *= 0.89 / np.max(np.abs(st))
wavfile.write(os.path.join(HERE, "audio.wav"), SR, (st * 32767).astype(np.int16))
print("ok: audio.wav", round(LENGTH, 2), "s")
