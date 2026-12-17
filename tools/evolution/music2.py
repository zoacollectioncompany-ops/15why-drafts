#!/usr/bin/env python3
"""Original background music, several styles so videos never share one loop.

  python3 music2.py OUT.wav DURATION STYLE [SEED] [CHANGE_AT]

STYLE: marimba (curious, 104 BPM) | cinematic (tense pulse + taiko, 92 BPM) | funk (slap bass + claps, 112 BPM)
       | lofi (swung keys + soft drums, 86 BPM) | synth (arp + four-on-floor, 122 BPM)
SEED changes key and chord progression. CHANGE_AT (s): the beat drops out for one bar there and comes back
fuller (pattern interrupt for the twist). Output: stereo 44.1 kHz, peak ~0.9 (mix level is set later).
"""
import sys, wave
import numpy as np

SR = 44100
OUT, DUR, STYLE = sys.argv[1], float(sys.argv[2]), sys.argv[3]
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 1
CHANGE = float(sys.argv[5]) if len(sys.argv) > 5 else -1
rng = np.random.default_rng(SEED)
N = int(SR * (DUR + 0.5)); L = np.zeros(N); R = np.zeros(N)
BPM = {"marimba": 104, "cinematic": 92, "funk": 112, "lofi": 86, "synth": 122}[STYLE]; B = 60 / BPM
KEY = 45 + int(rng.integers(0, 7))
PROGS = [[0, 5, 3, 4], [0, 3, 5, 4], [0, 4, 5, 3], [5, 3, 0, 4]]
SCALE = [0, 2, 3, 5, 7, 8, 10]  # natural minor
prog = PROGS[int(rng.integers(0, len(PROGS)))]


def hz(m): return 440 * 2 ** ((m - 69) / 12)
def triad(deg): return [KEY + SCALE[(deg + i) % 7] + 12 * ((deg + i) // 7) for i in (0, 2, 4)]


def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig)); s = sig[:j - i] * g; L[i:j] += s * (1 - pan); R[i:j] += s * (1 + pan)


def env(n, a=.005, d=.2): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def tone(f, dur, harm=(1,), d=.3, a=.004):
    n = int(dur * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * k * t) / (i + 1) for i, k in enumerate(harm)) * env(n, a, d)
def saw(f, dur, d=.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 10)) + sum(np.sin(2 * np.pi * f * 1.007 * k * t) / k for k in range(1, 10))) * .5 * env(n, .01, d)
def kick(g=1.0, f0=110):
    n = int(.4 * SR); t = np.arange(n) / SR; f = 42 + f0 * np.exp(-t * 30); return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)) * g
def noise_hit(dur, d, hp=True):
    n = int(dur * SR); x = rng.standard_normal(n)
    if hp: x = np.diff(np.concatenate([[0], x]))
    return x * env(n, .001, d)
def clap():
    n = int(.25 * SR); x = noise_hit(.25, .05); e = np.zeros(n)
    for k in (0, .01, .021): i = int(k * SR); e[i:] += np.exp(-np.arange(n - i) / SR / .05)
    return x * e * .3
def taiko():
    n = int(.8 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 15)) * t) * np.exp(-t * 4) + noise_hit(.8, .03, False) * .2)


bars = int(np.ceil((DUR + .5) / (4 * B)))
for b in range(bars):
    t0 = b * 4 * B; ch = triad(prog[b % 4]); root = ch[0]
    if CHANGE > 0 and t0 <= CHANGE < t0 + 4 * B:  # break bar: pad only + riser
        add(saw(hz(root - 12), 4 * B, 2.5) * .05, t0)
        n = int(4 * B * SR); tt = np.arange(n) / n
        add(np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same") * tt ** 3 * .18, t0)
        continue
    full = CHANGE > 0 and t0 > CHANGE
    for k in range(4):
        tb = t0 + k * B
        if STYLE == "marimba":
            for s in range(4):
                m = ch[(k * 2 + s) % 3] + 12 + (12 if (s + b) % 5 == 0 else 0)
                add(tone(hz(m), B * .6, (1, 4, 10), .12) * .16, tb + s * B / 4 + (0.012 if s % 2 else 0), 1, .35 if s % 2 else -.35)
            add(tone(hz(root - 12), B * .9, (1, 2), .25) * .35, tb)
            if k in (1, 3): add(noise_hit(.08, .02) * .12, tb)
            if full or k == 0: add(kick(.55, 70), tb)
            add(noise_hit(.05, .012) * .08, tb + B / 2, 1, .4)
        elif STYLE == "cinematic":
            for s in range(4):
                add(saw(hz(root - 12), B / 4 * .9, .07) * .07, tb + s * B / 4)
            if k == 0: add(taiko() * .8, tb); add(saw(hz(ch[2]), 4 * B, 1.8) * .035, tb, 1, .3); add(saw(hz(ch[1]), 4 * B, 1.8) * .035, tb, 1, -.3)
            if k == 2 or full: add(taiko() * .45, tb + B / 2)
            if full and k in (1, 3): add(clap() * .7, tb)
        elif STYLE == "funk":
            add(kick(.9), tb) if k in (0, 2) else add(clap(), tb)
            for s in range(4):
                if (s + k) % 3 != 1:
                    add(tone(hz(root - 24 + (12 if s == 3 else 0)), B / 4 * .8, (1, 2, 3), .07) * .5, tb + s * B / 4)
                add(noise_hit(.04, .01) * (.12 if s % 2 else .06), tb + s * B / 4, 1, .3)
            if k % 2: add(sum(tone(hz(m + 12), B * .3, (1, 3), .06) for m in ch) * .09, tb + B * .5)
        elif STYLE == "lofi":
            sw = B * .58
            if k == 0: add(sum(tone(hz(m), 4 * B, (1, 2, 3), 1.6, .02) for m in ch + [ch[0] + 14]) * .09, tb)
            add(kick(.55, 60), tb) if k in (0, 2) else add(noise_hit(.18, .05, False) * .22, tb)
            add(noise_hit(.04, .015) * .09, tb + sw, 1, .3); add(noise_hit(.04, .015) * .05, tb, 1, -.3)
            add(tone(hz(root - 24), B * .8, (1, 2), .3) * .4, tb)
        elif STYLE == "synth":
            add(kick(.9), tb)
            if k in (1, 3): add(clap(), tb)
            for s in range(4):
                m = ch[(k * 4 + s) % 3] + 12 + (12 if s == 3 else 0)
                add(saw(hz(m), B / 4 * .9, .06) * .06, tb + s * B / 4, 1, -.4 if s % 2 else .4)
            add(saw(hz(root - 24), B / 2 * .9, .1) * .14, tb + B / 2)
            add(noise_hit(.05, .015) * .1, tb + B / 2, 1, .3)


def verb(x):
    y = x.copy()
    for d, g in ((.029, .3), (.043, .26), (.067, .22), (.101, .17), (.157, .12)):
        k = int(d * SR); y[k:] += x[:-k] * g
    return y


L = verb(L); R = verb(R)
out = np.stack([L, R], 1)[:int(DUR * SR)]
out = np.tanh(out / (np.max(np.abs(out)) + 1e-9) * 1.2) * .9
fade = int(.6 * SR); out[-fade:] *= np.linspace(1, 0, fade)[:, None]
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()
