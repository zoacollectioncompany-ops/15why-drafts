"""Original synthesized music bed, one of several styles so videos do not all sound the same.

  STYLE=<edm|trap|synthwave|lofi|epic|funk|chiptune> KEY=<semitones> PROG=<0-5> BPM=160 DROP=<s> \
  python3 music.py OUT.wav DURATION [END]

STYLE/KEY/PROG default to values derived from SEED (any string, e.g. the episode id), so each video gets its own track.
Beats stay on BPM (the videos cut on the beat). DROP = time of the drop (intro before it), END = final hit.
"""
import numpy as np, wave, sys, os, hashlib

SR = 44100; BPM = float(os.environ.get('BPM', 120)); B = 60 / BPM
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 24.0
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N)
STYLES = ["edm", "trap", "synthwave", "lofi", "epic", "funk", "chiptune"]
h = int(hashlib.md5(os.environ.get('SEED', 'x').encode()).hexdigest(), 16)
STYLE = os.environ.get('STYLE') or STYLES[h % len(STYLES)]
KEY = int(os.environ.get('KEY', (h // 7) % 12 - 5))
PROGS = [[(57, 'm'), (53, 'M'), (48, 'M'), (55, 'M')],   # Am F C G
         [(57, 'm'), (55, 'M'), (53, 'M'), (52, 'M')],   # Am G F E
         [(48, 'M'), (55, 'M'), (57, 'm'), (53, 'M')],   # C G Am F
         [(50, 'm'), (58, 'M'), (53, 'M'), (48, 'M')],   # Dm Bb F C
         [(57, 'm'), (57, 'm'), (53, 'M'), (55, 'M')],   # Am Am F G
         [(52, 'm'), (48, 'M'), (55, 'M'), (50, 'M')]]   # Em C G D
PROG = PROGS[int(os.environ.get('PROG', (h // 97) % len(PROGS)))]
rng = np.random.default_rng(h % 2 ** 32)
DROP = float(os.environ.get('DROP', 4.0)); END = float(sys.argv[3]) if len(sys.argv) > 3 else DUR - 2 * B


def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    s = sig[:j - i] * g; L[i:j] += s * (1 - pan); R[i:j] += s * (1 + pan)


def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)


def hz(m): return 440 * 2 ** ((m + KEY - 69) / 12)


def chord(root, q): return [root, root + (3 if q == 'm' else 4), root + 7]


def kick(dec=6.5, pitch=110):
    n = int(.45 * SR); t = np.arange(n) / SR; f = 45 + pitch * np.exp(-t * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(2.2 * np.sin(ph) * np.exp(-t * dec))


def clap(d=.06):
    n = int(.3 * SR); x = rng.standard_normal(n); e = np.zeros(n)
    for k in (0, .011, .022): i = int(k * SR); e[i:] += np.exp(-np.arange(n - i) / SR / d)
    x = np.diff(np.concatenate([[0], x])); return x * e * .35


def snare():
    n = int(.25 * SR); t = np.arange(n) / SR
    return (rng.standard_normal(n) * np.exp(-t * 18) * .4 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .5)


def hat(op=False):
    n = int((.18 if op else .05) * SR); x = np.diff(np.concatenate([[0], rng.standard_normal(n)]))
    return x * env(n, .001, .06 if op else .015) * .25


def tom(f=90):
    n = int(.6 * SR); t = np.arange(n) / SR; ff = f * (1 + .5 * np.exp(-t * 20))
    return np.tanh(1.5 * np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t * 5))


def tone(f, n, shape='saw', d=.3, a=.004):
    t = np.arange(n) / SR
    if shape == 'saw':
        s = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 9)) * .5 + sum(np.sin(2 * np.pi * f * 1.006 * k * t) / k for k in range(1, 9)) * .5
    elif shape == 'square':
        s = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 12, 2))
    elif shape == 'epiano':
        s = (np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * f * t) * np.exp(-t * 4)) * (1 + .15 * np.sin(2 * np.pi * 5 * t)))
    elif shape == 'bass808':
        s = np.sin(2 * np.pi * f * t) + .2 * np.sin(4 * np.pi * f * t)
    else:
        s = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)
    return s * env(n, a, d)


def pad(ch, n, g=.05, shape='sine'):
    t = np.arange(n) / SR
    if shape == 'saw':
        p = sum(tone(hz(m), n, 'saw', 99, .3) * .25 for m in ch)
    else:
        p = sum(np.sin(2 * np.pi * hz(m) * t + np.sin(2 * np.pi * .3 * t)) for m in ch)
    return p * g * np.minimum(1, t / .4) * np.minimum(1, (n / SR - t) / .3)


bars = int(np.ceil(DUR / (4 * B))) + 1
for b in range(bars):
    t0 = b * 4 * B; root, q = PROG[b % 4]; ch = chord(root, q); nb = int(4 * B * SR)
    pre = t0 < DROP
    if STYLE in ("edm", "synthwave", "epic"):
        add(pad(ch, nb, .05 if STYLE != "epic" else .07, 'saw' if STYLE != 'edm' else 'sine'), t0, 1.0 if pre else .7)
    elif STYLE == "lofi":
        for k2 in (0, 2):
            for m in ch: add(tone(hz(m + 12), int(2 * B * SR), 'epiano', .9) * .06, t0 + k2 * B + .02 * k2)
    elif STYLE in ("trap", "funk", "chiptune"):
        add(pad(ch, nb, .035), t0, .8)
    for k in range(4):
        tb = t0 + k * B
        if tb >= END: break
        if pre:
            add(hat(), tb + B / 2, .6); continue
        if STYLE == "edm":
            add(kick(), tb, .9)
            if k in (1, 3): add(clap(), tb)
            add(hat(), tb + B / 2, 1, .3); add(hat(), tb + B / 4, .4, -.3); add(hat(), tb + 3 * B / 4, .4, -.3)
            for e in (0, .5): add(tone(hz(root - 24), int(B / 2 * SR), 'saw', .12) * .22, tb + e * B)
            for s in range(4): add(tone(hz(ch[(k * 4 + s) % 3] + 12 + (12 if s == 3 else 0)), int(B / 4 * SR * 1.5), 'sine', .09) * .13, tb + s * B / 4, 1, (-.4 if s % 2 else .4))
        elif STYLE == "trap":
            if k == 0 or (k == 2 and b % 2): add(kick(3.0, 140), tb, .9)
            if k == 2: add(clap(.09), tb, 1.1)
            roll = 8 if (k == 3 and b % 2) else 4
            for s in range(roll): add(hat(), tb + s * B / roll, .7 if s % 2 == 0 else .45, .2)
            if k == 0: add(tone(hz(root - 24), int(2.5 * B * SR), 'bass808', 1.2) * .35, tb)
            if k in (1, 3): add(tone(hz(ch[2] + 12), int(B * SR), 'sine', .25) * .1, tb + B / 2, 1, -.3)
        elif STYLE == "synthwave":
            add(kick(), tb, .85)
            if k in (1, 3): add(snare(), tb, 1.0)
            add(hat(), tb + B / 2, .7)
            for e in range(2): add(tone(hz(root - 12), int(B / 2 * SR), 'saw', .15) * .18, tb + e * B / 2)
            for s in range(4): add(tone(hz(ch[s % 3] + 12), int(B / 4 * SR * 1.2), 'square', .07) * .05, tb + s * B / 4, 1, (-.5 if s % 2 else .5))
        elif STYLE == "lofi":
            sw = B * .58
            if k in (0, 2) or (k == 3 and b % 2): add(kick(8, 70), tb + (B / 2 if k == 3 else 0), .7)
            if k in (1, 3): add(snare(), tb, .5)
            add(hat(), tb, .35); add(hat(), tb + sw, .25)
            if k == 0: add(tone(hz(root - 24), int(3 * B * SR), 'sine', .8) * .3, tb)
        elif STYLE == "epic":
            if k in (0, 2): add(tom(70), tb, .9)
            if k == 3: add(tom(110), tb, .6); add(tom(95), tb + B / 2, .6)
            for e in range(2): add(tone(hz(root - 12), int(B / 2 * SR * .8), 'saw', .1) * .16, tb + e * B / 2)
            for s in range(2): add(tone(hz(ch[(k + s) % 3] + 12), int(B / 2 * SR * .7), 'saw', .08) * .05, tb + s * B / 2, 1, (-.3 if s else .3))
        elif STYLE == "funk":
            if k == 0 or (k == 2) or (k == 1 and b % 2): add(kick(), tb + (3 * B / 4 if k == 1 else 0), .85)
            if k in (1, 3): add(snare(), tb, .9)
            for s in range(4): add(hat(), tb + s * B / 4, .5 if s % 2 else .3)
            pat = [0, 12, 0, 10] if k % 2 == 0 else [0, 7, 12, 0]
            for s, iv in enumerate(pat): add(tone(hz(root - 24 + iv), int(B / 4 * SR), 'saw', .07) * .25, tb + s * B / 4)
            if k in (1, 3): add(sum(tone(hz(m + 12), int(B / 4 * SR), 'square', .06) for m in ch) * .04, tb + B / 2)
        elif STYLE == "chiptune":
            add(kick(9, 160), tb, .7)
            if k in (1, 3): add(hat(True), tb, 1.0)
            for s in range(4): add(tone(hz(ch[s % 3] + 24), int(B / 4 * SR), 'square', .05) * .06, tb + s * B / 4)
            add(tone(hz(root - 12), int(B / 2 * SR), 'square', .1) * .1, tb)
# intro riser + roll into drop
n = int(max(DROP, .1) * SR); t = np.arange(n) / SR
riser = np.convolve(rng.standard_normal(n), np.ones(6) / 6, 'same') * (t / max(DROP, .1)) ** 3 * .3
add(riser, 0)
if DROP > 1:
    for k in range(8): add(clap() if STYLE != "epic" else tom(120), DROP - B + k * B / 8, .2 + .5 * k / 8)
add(kick() if STYLE != "epic" else tom(60), DROP, 1.1)
add(kick(), END, 1.2); add(clap() if STYLE != "epic" else tom(80), END, 1.0)
add(tone(hz(PROG[0][0] - 12), int(3 * SR), 'saw', 1.4) * .25, END)
for m in chord(*PROG[0]): add(tone(hz(m + 12), int(3.5 * SR), 'saw' if STYLE != 'lofi' else 'epiano', 1.8) * .06, END)
if STYLE == "lofi":  # vinyl crackle
    cr = np.zeros(N); idx = rng.integers(0, N, int(DUR * 25)); cr[idx] = rng.standard_normal(len(idx)) * .3
    L += cr; R += cr


def verb(x):
    y = x.copy()
    for d, g in ((.031, .35), (.047, .3), (.071, .25), (.113, .2), (.167, .15)):
        k = int(d * SR); y[k:] += x[:-k] * g
    return y


L = verb(L); R = verb(R)
if STYLE in ("edm", "synthwave", "trap"):
    pump = np.ones(N)
    for b in np.arange(DROP, DUR - 2 * B, B):
        i = int(b * SR); k = int(.25 * SR); m = min(k, N - i)
        if m > 0: pump[i:i + m] = np.minimum(pump[i:i + m], .55 + .45 * (np.arange(m) / k))
    L *= pump; R *= pump
out = np.stack([L, R], 1); pk = np.max(np.abs(out)) or 1; out = np.tanh(out / pk * 1.3) * .89
fade = int(.4 * SR); out[-fade:] *= np.linspace(1, 0, fade)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
print(f"music style={STYLE} key={KEY:+d} prog={PROGS.index(PROG)}", file=sys.stderr)
