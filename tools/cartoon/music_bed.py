#!/usr/bin/env python3
"""Placeholder calm music bed (soft pad + sparse plucks, 72 bpm). python3 music_bed.py OUT.wav [seconds]
The skill wants ONE real recorded calm track (Freesound CC0/CC BY, credited) at ~-31 LUFS; Freesound is blocked in the
cloud container, so this synth bed is the stand-in until a licensed track is added (toonshort mixes it at -31 LUFS)."""
import sys, numpy as np, soundfile as sf
out_path = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 70
SR = 48000; t = np.arange(int(SR * dur)) / SR; out = np.zeros_like(t)
chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]; bar = 4 * 60 / 72
f = lambda m: 440 * 2 ** ((m - 69) / 12)
for i in range(int(dur / bar) + 1):
    c = chords[i % 4]; t0 = i * bar; m = (t >= t0) & (t < t0 + bar + 1.5); tt = t[m] - t0
    env = np.minimum(1, tt / 1.2) * np.exp(-np.maximum(0, tt - bar) / 0.6)
    for n in c: out[m] += 0.06 * env * (np.sin(2 * np.pi * f(n - 12) * tt) + 0.3 * np.sin(2 * np.pi * f(n) * tt + 0.5))
    for k, n in enumerate([c[0] + 12, c[2] + 12, c[1] + 12, c[2] + 12]):
        tp = t0 + k * bar / 4; mm = (t >= tp) & (t < tp + 1.6); x = t[mm] - tp
        out[mm] += 0.05 * np.exp(-x * 3.5) * np.sin(2 * np.pi * f(n) * x) * (1 - np.exp(-x * 200))
sf.write(out_path, out / np.abs(out).max() * 0.5, SR)
