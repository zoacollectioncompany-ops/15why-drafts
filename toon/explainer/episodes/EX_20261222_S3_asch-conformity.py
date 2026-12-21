#!/usr/bin/env python3
"""EX_20261222_S3 — Asch conformity (1951): seven actors give the same wrong line answer.
Explainer v1 (method of the user's "Video explainer maker" agent, see toon/explainer/RUNBOOK.md):
5-7 scenes of 6-10 s, flat illustration, label chip at the top, caption band with one yellow key word,
soft 4-chord music made with code, Kokoro narration. Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "EX_20261222_S3_asch-conformity"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.15, "en-us"
# (scene, label chip, narration, key word shown in yellow)
SCENES = [
 ("hook",    "THE TEST",          ["Would you give a wrong answer just because everyone else did?", "Most people say no."], "WRONG"),
 ("lines",   "SWARTHMORE, 1951",  ["In 1951, Solomon Asch showed students three lines and asked which one matched.", "Alone, almost nobody got it wrong."], "MATCHED"),
 ("actors",  "THE SETUP",         ["But in the room, the other seven were actors.", "And they all gave the same wrong answer, out loud."], "ACTORS"),
 ("result",  "THE RESULT",        ["About one in three answers went along with the group.", "Three in four people caved at least once."], "CAVED"),
 ("answer",  "CASA LUMI",         ["It's called the Asch conformity effect.", "A group can make us doubt our own eyes."], "EYES"),
 ("ask",     "YOUR TURN",         ["Send this to someone who always follows the crowd.", "Would you stand alone? Yes or no?"], "CROWD"),
]
SAY = {"1951": "nineteen fifty one"}
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, lab, sents, kw) in enumerate(SCENES):
        for j, s in enumerate(sents):
            say = s
            for a, b in SAY.items(): say = say.replace(a, b)
            a, sr = k.create(say, voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/s{i}_{j}.wav", a, sr); print(i, j, round(len(a) / sr, 2))
    sys.exit()
# timeline: each sentence is one caption; scenes are the sum of their sentences
sents = []; scenes = []; t = 0.1
for i, (sc, lab, ss, kw) in enumerate(SCENES):
    s0 = t
    for j, s in enumerate(ss):
        a, _ = sf.read(f"{OUT}/vo/s{i}_{j}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
        sents.append(dict(scene=i, text=s, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + .22
    t += .25 if i < len(SCENES) - 1 else 1.2
    scenes.append(dict(name=sc, label=lab, kw=kw, s0=s0 - (0.1 if i == 0 else .2), s1=None))
for i, s in enumerate(scenes): s["s1"] = scenes[i + 1]["s0"] if i < len(scenes) - 1 else t
scenes[0]["s0"] = 0
DUR = t; NF = int(DUR * FPS)
PUNCH = [.7, 1.5, 2.6, 3.3] + [sc["s0"] + .2 + x for sc in scenes[1:] for x in (1.5, 3.5) if sc["s0"] + .2 + x < sc["s1"] - .3]
NAVY = "#18213a"; CREAM = "#fbf3e2"; TEAL = "#2a7c74"; TEAL2 = "#1f5f59"; ORANGE = "#f6b26b"; SUN = "#ffd54a"; CORAL = "#ee6a5a"; SKIN = "#f3c8a2"; WOOD = "#9a6a3e"; WOOD2 = "#6d4a2a"; BLUE = "#4d7fd6"; PINK = "#f39a9a"; GREEN = "#5fae6b"
from PIL import ImageFont
_F = ImageFont.truetype(subprocess.run(["fc-match", "-f", "%{file}", "Poppins:extrabold"], capture_output=True, text=True).stdout.strip(), 100)
def tw(w, size): return _F.getlength(w) * size / 100
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def pop(k, d=.35): return back(k / d) if k > 0 else 0
def T(s, x, y, size, fill=NAVY, anchor="middle", weight=800):
    return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="Poppins" font-weight="{weight}" font-size="{size}" fill="{fill}">{s}</text>'
def G(x, y, sc, inner, rot=0): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({sc:.3f})">{inner}</g>' if sc > 0 else ""
OL = f'stroke="{NAVY}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"'
def person(x, y, s=1., t=0., coat=BLUE, hair="#5a3a22", hat=None, mood="smile", arm=0., look=0, bob=True, wig=False):
    b = 4 * math.sin(t * 3.2 + x) if bob else 0
    mouth = {"smile": f'<path d="M-16 8 Q0 24 16 8" fill="none" {OL}/>', "frown": f'<path d="M-16 20 Q0 6 16 20" fill="none" {OL}/>', "o": f'<ellipse cx="0" cy="14" rx="9" ry="11" fill="{NAVY}"/>', "flat": f'<path d="M-14 14 L14 14" {OL}/>'}[mood]
    head = f'<g transform="translate(0,{-230 + b:.1f})">'
    if wig: head += f'<circle cx="-62" cy="8" r="24" fill="#e8e4dc" {OL}/><circle cx="62" cy="8" r="24" fill="#e8e4dc" {OL}/>'
    head += f'<circle cx="0" cy="0" r="62" fill="{SKIN}" {OL}/>'
    if not wig: head += f'<path d="M-60 -14 Q-50 -66 0 -64 Q52 -66 60 -14 Q30 -38 -60 -14Z" fill="{hair}" {OL}/>'
    else: head += f'<path d="M-60 -10 Q-56 -66 0 -64 Q56 -66 60 -10 Q40 -40 0 -44 Q-40 -40 -60 -10Z" fill="#e8e4dc" {OL}/>'
    head += f'<circle cx="{-20 + look}" cy="-6" r="6" fill="{NAVY}"/><circle cx="{20 + look}" cy="-6" r="6" fill="{NAVY}"/>' + mouth
    if mood == "frown": head += f'<path d="M-34 -26 L-8 -18 M34 -26 L8 -18" {OL}/>'
    if hat == "top": head += f'<rect x="-46" y="-150" width="92" height="96" rx="6" fill="{NAVY}"/><rect x="-70" y="-62" width="140" height="16" rx="8" fill="{NAVY}"/>'
    head += '</g>'
    ar = -arm * 70
    body = f'<path d="M-70 -150 Q-78 0 -66 0 L66 0 Q78 0 70 -150 Q60 -178 0 -178 Q-60 -178 -70 -150Z" fill="{coat}" {OL}/>'
    body += f'<path d="M62 -140 Q{110:.0f} {-90 + ar:.0f} {96:.0f} {-40 + ar * 1.4:.0f}" fill="none" stroke="{NAVY}" stroke-width="24" stroke-linecap="round"/><path d="M62 -140 Q{110:.0f} {-90 + ar:.0f} {96:.0f} {-40 + ar * 1.4:.0f}" fill="none" stroke="{coat}" stroke-width="12" stroke-linecap="round"/>'
    body += f'<path d="M-30 -178 L0 -146 L30 -178" fill="#fff" {OL}/>'
    return G(x, y, s, body + head)
def room(wall=CREAM, stripe="#f1e5cc", floor=ORANGE):
    s = f'<rect x="-100" y="-100" width="1280" height="1500" fill="{wall}"/>' + "".join(f'<rect x="{x}" y="-100" width="40" height="1180" fill="{stripe}"/>' for x in range(-60, 1180, 110))
    return s + f'<rect x="-100" y="1060" width="1280" height="400" fill="{floor}"/><rect x="-100" y="1050" width="1280" height="16" fill="{WOOD2}"/>'
def window(x, y): return f'<rect x="{x}" y="{y}" width="190" height="200" rx="8" fill="#9fd3ea" {OL}/><path d="M{x + 95} {y} V{y + 200} M{x} {y + 100} H{x + 190}" {OL}/>'
def book(x, y, s=1., rot=0, col=CORAL, open_=0.):
    if open_ <= 0:
        inner = f'<rect x="-70" y="-95" width="140" height="190" rx="10" fill="{col}" {OL}/><rect x="-48" y="-60" width="96" height="40" rx="6" fill="{SUN}" {OL}/><path d="M-70 70 H70" {OL}/>'
    else:
        inner = f'<path d="M0 -80 Q-60 -100 -130 -80 V90 Q-60 70 0 90Z" fill="#fff" {OL}/><path d="M0 -80 Q60 -100 130 -80 V90 Q60 70 0 90Z" fill="#fff" {OL}/>' + "".join(f'<path d="M{sx * 25} {yy} H{sx * 105}" stroke="#c9c2b4" stroke-width="6"/>' for sx in (-1, 1) for yy in (-40, -10, 20, 50))
    return G(x, y, s, inner, rot)
def letter(x, y, s=1., rot=0): return G(x, y, s, f'<rect x="-90" y="-60" width="180" height="120" rx="8" fill="#fff" {OL}/><path d="M-90 -60 L0 10 L90 -60" fill="none" {OL}/><path d="M0 34 C-22 14 -36 34 0 52 C36 34 22 14 0 34Z" fill="{CORAL}"/>', rot)
def heart(x, y, s=1.): return G(x, y, s, f'<path d="M0 30 C-70 -20 -40 -80 0 -40 C40 -80 70 -20 0 30Z" fill="{CORAL}" {OL}/>')
def bubble(x, y, k, inner, w=300, h=200):
    return G(x, y, pop(k), f'<ellipse cx="0" cy="0" rx="{w / 2}" ry="{h / 2}" fill="#fff" {OL}/><circle cx="{-w * .3}" cy="{h * .62}" r="16" fill="#fff" {OL}/><circle cx="{-w * .4}" cy="{h * .8}" r="9" fill="#fff" {OL}/>' + inner)
def rays(cx, cy, c1, c2, t, n=18):
    s = f'<rect x="-100" y="-100" width="1280" height="1500" fill="{c1}"/>'
    for i in range(n):
        a = i * 2 * math.pi / n + t * .15; b = a + math.pi / n
        if i % 2 == 0: s += f'<path d="M{cx} {cy} L{cx + 2000 * math.cos(a):.0f} {cy + 2000 * math.sin(a):.0f} L{cx + 2000 * math.cos(b):.0f} {cy + 2000 * math.sin(b):.0f}Z" fill="{c2}"/>'
    return s
def hall(t):  # assembly hall: columns + benches
    s = f'<rect x="-100" y="-100" width="1280" height="1500" fill="#f4dcb8"/>'
    for x in (90, 380, 700, 990): s += f'<rect x="{x - 45}" y="80" width="90" height="980" fill="#fff6e6" {OL}/><rect x="{x - 65}" y="60" width="130" height="34" fill="#fff6e6" {OL}/>'
    s += f'<path d="M-100 60 H1180" {OL}/><rect x="-100" y="1060" width="1280" height="400" fill="{TEAL}"/>'
    return s
def linecard(x, y, s, k=9., hl=-1):
    inner = f'<rect x="-330" y="-170" width="660" height="340" rx="20" fill="#fff" {OL}/><path d="M-280 -150 V150" stroke="#eee" stroke-width="4"/>'
    inner += f'<path d="M-230 -110 V110" stroke="{NAVY}" stroke-width="16" stroke-linecap="round"/>' + ""
    for j, (h, lab) in enumerate(((150, "A"), (110, "B"), (220, "C"))):
        xx = -40 + 130 * j; col = CORAL if j == hl else NAVY
        inner += f'<path d="M{xx} {110 - h * ease(k / .5)} V110" stroke="{col}" stroke-width="16" stroke-linecap="round"/>' + T(lab, xx, 160, 44, col)
    inner += f'<path d="M-130 -150 V150" {OL}/>'
    return G(x, y, s, inner)
def scene(i, t):
    sc = scenes[i]; n = sc["name"]; k = t - sc["s0"]; d = sc["s1"] - sc["s0"]; s = ""
    k2 = k - (sents[[x["scene"] for x in sents].index(i) + 1]["start"] - sc["s0"])
    if n == "hook":
        s += rays(540, 700, SUN, "#ffe27a", t)
        s += person(250, 1180, 1.3, t, BLUE, mood="flat" if k < 2.4 else "o", look=10) + person(830, 1180, 1.3, t, "#7b5ea8", hair="#222", mood="smile", look=-10, arm=.8)
        s += bubble(820, 700, k - .7, T("B!", 0, 30, 110, CORAL), 220, 180)
        s += bubble(260, 700, k - 2.2, T("?", 0, 40, 130, NAVY), 200, 180)
        s += G(540, 300, 1 + .03 * math.sin(t * 5), f'<rect x="-400" y="-100" width="800" height="200" rx="30" fill="#fff" {OL}/>' + T("WOULD YOU LIE", 0, -12, 72) + T("TO FIT IN?", 0, 70, 80, CORAL))
    elif n == "lines":
        s += room(CREAM, "#f1e5cc", ORANGE)
        s += linecard(540, 520, 1.15 * pop(k - .2), k - .4, hl=2 if k2 > .3 else -1)
        s += person(540, 1190, 1.25, t, BLUE, mood="smile" if k2 > .3 else "flat", look=0, arm=.7 if k2 > .3 else 0)
        if k2 > .3: s += G(800, 880, pop(k2 - .3), f'<rect x="-120" y="-60" width="240" height="120" rx="60" fill="{GREEN}" {OL}/>' + T("C", 0, 30, 80, "#fff"))
    elif n == "actors":
        s += room(CREAM, "#f1e5cc", TEAL)
        s += linecard(540, 330, .7, 9, hl=-1)
        cols = (TEAL, "#7b5ea8", GREEN, CORAL, "#7b5ea8", TEAL, GREEN)
        for j in range(8):
            x = 92 + 128 * j; real = j == 6
            s += person(x, 1130 + (0 if j % 2 else 30), .74, t, BLUE if real else cols[min(j, 6)], hair="#5a3a22" if real else "#222", mood=("o" if k2 > .6 else "flat") if real else "smile", look=0)
            if not real and k2 > .2 + .08 * j: s += G(x, 760, pop(k2 - .2 - .08 * j), f'<circle r="44" fill="#fff" {OL}/>' + T("B", 0, 18, 52, CORAL))
            if not real: s += G(x, 1215, pop(k - .6 - .1 * j), f'<rect x="-50" y="-22" width="100" height="44" rx="22" fill="{SUN}" {OL}/>' + T("ACTOR", 0, 10, 22))
        s += G(860, 560, pop(k - .3), T("REAL ONE", 0, 0, 40, CORAL) + f'<path d="M0 20 V70 M-15 55 L0 72 L15 55" {OL}/>')
    elif n == "result":
        s += f'<rect x="-100" y="-100" width="1280" height="1500" fill="{TEAL2}"/>'
        a = ease((k - .4) / 1.0)
        s += G(540, 520, pop(k - .2), f'<circle r="230" fill="#cfd8d6" {OL}/><path d="M0 0 L0 -230 A230 230 0 0 1 {230 * math.sin(2.094 * a):.1f} {-230 * math.cos(2.094 * a):.1f}Z" fill="{CORAL}" {OL}/>')
        s += G(540, 860, pop(k - 1.2), T("1 IN 3 ANSWERS", 0, 0, 70, "#fff"))
        for j in range(4):
            x = 210 + 220 * j
            s += G(x, 1230, pop(k2 - .2 * j), person(0, 0, .8, t, CORAL if j < 3 else BLUE, mood="o" if j < 3 else "smile"))
        s += G(540, 260, pop(k2 - .9), T("3 IN 4 CAVED ONCE", 0, 0, 64, SUN))
    elif n == "answer":
        s += rays(540, 640, SUN, "#ffe27a", t)
        s += G(540, 520, pop(k - .15), f'<rect x="-440" y="-190" width="880" height="380" rx="30" fill="{CREAM}" {OL}/>' + T("THE ASCH", 0, -70, 90) + T("CONFORMITY", 0, 40, 110, CORAL) + T("EFFECT", 0, 140, 90), -2 + 1.5 * math.sin(t * 1.5))
        s += person(540, 1280, 1.15, t, BLUE, mood="o" if k2 > 0 else "flat")
        if k2 > 0: s += bubble(800, 900, k2, T("?", 0, 36, 110, CORAL), 180, 160)
    elif n == "ask":
        s += room(CREAM, "#f1e5cc", TEAL)
        s += G(540, 380, pop(k - .15), f'<rect x="-440" y="-170" width="880" height="340" rx="30" fill="#fff" {OL}/>' + T("SEND THIS TO SOMEONE", 0, -60, 56) + T("WHO FOLLOWS", 0, 20, 80, CORAL) + T("THE CROWD", 0, 105, 80, CORAL))
        s += G(320, 820, pop(k2), f'<rect x="-150" y="-60" width="300" height="120" rx="60" fill="{GREEN}" {OL}/>' + T("YES", 0, 26, 66, "#fff"))
        s += G(760, 820, pop(k2 - .15), f'<rect x="-150" y="-60" width="300" height="120" rx="60" fill="{CORAL}" {OL}/>' + T("NO", 0, 26, 66, "#fff"))
        s += person(540, 1300, 1.2, t, BLUE, mood="smile", arm=.8)
    return s
CAP_Y = 1600
def caption(t):
    cur = [x for x in sents if (x["start"] - .05 if x is not sents[0] else -1) <= t <= x["end"] + .2]
    if not cur: return ""
    se = cur[0]; kw = scenes[se["scene"]]["kw"]
    words = se["text"].upper().split(); lines_ = [[]]; size = 66
    for w in words:
        if tw(" ".join(lines_[-1] + [w]), size) > 900: lines_.append([])
        lines_[-1].append(w)
    p = cl((t - se["start"]) / (se["end"] - se["start"])); shown = int(p * len(words) + 1)
    o = ""; idx = 0; y0 = CAP_Y - (len(lines_) - 1) * 44
    for li, ln in enumerate(lines_):
        tot = tw(" ".join(ln), size); x = 540 - tot / 2
        for w in ln:
            col = SUN if w.strip(".,?!'").startswith(kw) else "#fff"
            op = 1 if idx < shown else .28
            o += f'<text x="{x:.0f}" y="{y0 + li * 88:.0f}" font-family="Poppins" font-weight="800" font-size="{size}" fill="{col}" opacity="{op}">{w}</text>'
            x += tw(w + " ", size); idx += 1
    return o
def chip(i, t):
    sc = scenes[i]; k = t - sc["s0"]; lab = sc["label"]; w = tw(lab, 40) + 70
    return G(540, 120, pop(k - .05, .25), f'<rect x="{-w / 2:.0f}" y="-36" width="{w:.0f}" height="72" rx="36" fill="#fff" {OL}/>' + T(lab, 0, 14, 40))
def cur_scene(t):
    for i, s in enumerate(scenes):
        if s["s0"] <= t < s["s1"]: return i
    return len(scenes) - 1
def frame_svg(t):
    i = cur_scene(t); sc = scenes[i]; k = t - sc["s0"]; d = sc["s1"] - sc["s0"]
    z = 1.0 + .04 * (k / d)  # slow push-in, no shake
    for it in PUNCH:  # soft punch-in zoom on beats (no shake, no flash)
        dd = t - it
        if 0 <= dd < .5: z += .07 * math.exp(-dd * 9)
    slide = 0 if i == 0 else (1 - ease(k / .3)) * 1080
    art = f'<g transform="translate({540 + slide:.1f},{700:.1f}) scale({z:.4f}) translate(-540,-700)">{scene(i, t)}</g>'
    clip = f'<defs><clipPath id="c"><rect x="0" y="0" width="{W}" height="1330"/></clipPath></defs>'
    bar = f'<rect x="0" y="0" width="{W * t / DUR:.0f}" height="12" fill="{SUN}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{clip}<rect width="{W}" height="{H}" fill="{NAVY}"/><g clip-path="url(#c)">{art}</g><rect x="0" y="1326" width="{W}" height="8" fill="{SUN}"/>{chip(i, t)}{caption(t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def build_audio():
    """Agent rule: slow loop of 4 chords, soft sine/triangle tones, 70-90 bpm, light pulse, 1 s fade in, 2 s fade out, peaks ~1/4 of full scale."""
    n = int(DUR * SR) + SR; mus = np.zeros(n, np.float32)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def tri(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * x))
        env = np.minimum(1, x / .08) * np.minimum(1, (d - x) / .3); return (w * env * vol).astype(np.float32)
    def pluck(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; return (np.sin(2 * np.pi * f * x) * np.exp(-x * 4) * np.minimum(1, x / .004) * vol).astype(np.float32)
    bpm = 72; beat = 60 / bpm; bar = 4 * beat
    # Em - C - G - D, 72 bpm
    chords = [(164.8, 196.0, 246.9), (130.8, 164.8, 196.0), (196.0, 246.9, 293.7), (146.8, 185.0, 220.0)]
    bass = [82.4, 65.4, 98.0, 73.4]; mel = [493.9, 587.3, 523.3, 493.9, 392.0, 440.0, 493.9, 440.0]
    tt = 0; b = 0
    while tt < DUR:
        c = chords[b % 4]
        for f in c: add(mus, tri(f, bar, .07), tt)
        add(mus, tri(bass[b % 4], bar, .12), tt)
        for q in range(4): add(mus, pluck(c[q % 3] * 2, beat * .9, .05 + (.02 if q == 0 else 0)), tt + q * beat)
        add(mus, pluck(mel[(2 * b) % 8], beat * 1.8, .05), tt + beat * 1.5); add(mus, pluck(mel[(2 * b + 1) % 8], beat * 1.8, .045), tt + beat * 3)
        tt += bar; b += 1
    e = int(DUR * SR); mus = mus[:e]; fi = SR; fo = 2 * SR
    mus[:fi] *= np.linspace(0, 1, fi); mus[e - fo:] *= np.linspace(1, 0, fo)
    mus = mus / (np.abs(mus).max() + 1e-9) * .25
    vo = np.zeros(e, np.float32)
    for x in sents: add(vo, x["audio"], x["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 4) / (SR // 4), "same"); mus *= (1 - .45 * np.minimum(1, duck * 3))
    sf.write(f"{OUT}/music.wav", mus, SR); sf.write(f"{OUT}/audio.wav", vo + mus, SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(s["name"], round(s["s0"], 2), round(s["s1"], 2)) for s in scenes]); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14.8:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/_pass1.mp4"], check=True)
    # second loudnorm pass on the audio only (one pass lands ~-16.4 LUFS)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/_pass1.mp4", "-c:v", "copy", "-af", "loudnorm=I=-14.8:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
