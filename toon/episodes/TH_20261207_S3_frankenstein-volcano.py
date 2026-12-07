#!/usr/bin/env python3
"""TH_20261207_S3 — Mary Shelley, the Year Without a Summer (1816) and Frankenstein. Usage: python3 TH_20261207_S3_frankenstein-volcano.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261207_S3_frankenstein-volcano"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.15, "en-us"
LINES = [
 ("hook",    "This teen wrote Frankenstein. Blame a volcano."),
 ("volcano", "In 1815, Mount Tambora erupted in Indonesia, and cooled the whole planet."),
 ("summer",  "1816 became the year without a summer. Snow fell in New England in June."),
 ("villa",   "At Lake Geneva, storms trapped Mary, Lord Byron and friends indoors."),
 ("dare",    "Byron challenged them all to write a horror story."),
 ("idea",    "Mary was just eighteen. Her story became Frankenstein, published in 1818."),
 ("share",   "Send this to someone who blames the weather."),
 ("ask",     "Volcano or genius?"),
]
EV = {"hook": [.12, .62], "volcano": [.06, .4, .78], "summer": [.06, .3, .62, .8], "villa": [.08, .4, .72], "dare": [.08, .35, .72], "idea": [.08, .5, .85], "share": [.1, .6], "ask": [.1]}
SAY = {"volcano": "In eighteen fifteen, Mount Tambora erupted in Indonesia, and cooled the whole planet.",
       "summer": "Eighteen sixteen became the year without a summer. Snow fell in New England in June.",
       "idea": "Mary was just eighteen. Her story became Frankenstein, published in eighteen eighteen."}  # spoken form where the caption shows digits
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.08
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.16 if i < len(LINES) - 1 else 1.1)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
NAVY = "#1b1f3b"; SKIN = "#f2c9a0"; RED = "#d7383b"; BLUE = "#2e4f9e"
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def slam(k): return 0 if k <= 0 else (3.2 - 2.2 * ease(k / .09))  # scale for stamp slams
def txt(s, x, y, size, fill="#fff", sw=16, rot=0, anchor="middle"):
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
    b = f'x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="Poppins" font-weight="700" font-size="{size}"{tr}'
    return (f'<text {b} fill="none" stroke="{NAVY}" stroke-width="{sw}" stroke-linejoin="round">{s}</text>' if sw else "") + f'<text {b} fill="{fill}">{s}</text>'
def badge(s, x, y, k, fill="#ffd23f", size=64, tc=NAVY):
    if k <= 0: return ""
    w = len(s) * size * .66 + 80; sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-58" width="{w:.0f}" height="104" rx="52" fill="{fill}" stroke="{NAVY}" stroke-width="9"/><text y="20" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{tc}">{s}</text></g>'
def stamp(s, x, y, k, rot=-12, size=150, col="#e23b3b"):
    if k <= 0: return ""
    sc = slam(k); w = len(s) * size * .68 + 70
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})" opacity="{cl(k / .05):.2f}"><rect x="{-w/2:.0f}" y="{-size * .72:.0f}" width="{w:.0f}" height="{size * 1.3:.0f}" rx="24" fill="#fff" fill-opacity=".88" stroke="{col}" stroke-width="18"/><text y="{size * .3:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{s}</text></g>'
def burst(s, x, y, k, r=170, fill="#ff5d5d", size=88, rot=-8):
    if k <= 0: return ""
    sc = back(k / .1); pts = " ".join(f"{math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .74):.0f},{math.sin(i * math.pi / 9) * (r * .62 if i % 2 == 0 else r * .46):.0f}" for i in range(18))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="{size * .34:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#fff" stroke="{NAVY}" stroke-width="5" paint-order="stroke">{s}</text></g>'
def grad(c1, c2): return f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
# ---------- palette (new: storm indigo / lava orange / snow white "1816 gothic") ----------
GOLD = "#ffd23f"; LAVA = "#ff6a2b"; STORM = "#2b2350"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; TEAL = "#1f8a8a"
def stars(seed=3, n=26, col="#fff", o=.7):
    r = random.Random(seed); return "".join(f'<circle cx="{r.randint(-100, 1180)}" cy="{r.randint(-100, 900)}" r="{r.choice((4, 6, 8))}" fill="{col}" opacity="{o}"/>' for _ in range(n))
def rain(t, n=40, col="#9fb6ff", o=.55):
    r = random.Random(7); s = ""
    for i in range(n):
        x = r.randint(-200, 1280); y = (r.randint(0, 2000) + t * 1400) % 2100 - 200
        s += f'<path d="M{x:.0f} {y:.0f} l-26 70" stroke="{col}" stroke-width="7" stroke-linecap="round" opacity="{o}"/>'
    return s
def snow(t, n=46):
    r = random.Random(11); s = ""
    for i in range(n):
        x = r.randint(-100, 1180) + 30 * math.sin(t * 2 + i); y = (r.randint(0, 2000) + t * 160) % 2100 - 100
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice((8, 11, 14))}" fill="#fff" opacity=".9"/>'
    return s
def bolt(x, y, k, s=1.):
    if k <= 0 or k > .35: return ""
    return f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="#fff" opacity="{.35 * (1 - k / .35):.2f}"/><g transform="translate({x},{y}) scale({s})"><path d="M0 0 L-60 220 L10 210 L-50 440 L90 160 L20 170 L70 0Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/></g>'
def study(t):
    s = grad("#1f1a3d", "#3d2f6b") + f'<rect x="680" y="300" width="320" height="460" rx="20" fill="#120f2a" stroke="{NAVY}" stroke-width="10"/>' + rain(t, 14, "#9fb6ff", .6).replace('<path', '<path clip-path="url(#win)"') + f'<path d="M840 300 V760 M680 530 H1000" stroke="#6b4a2f" stroke-width="16"/>'
    s = f'<defs><clipPath id="win"><rect x="680" y="300" width="320" height="460"/></clipPath></defs>' + s
    s += "".join(f'<rect x="{60 + i * 46}" y="{430 + (i % 3) * 8}" width="40" height="{150 - (i % 3) * 8}" rx="4" fill="{["#a3461f", "#2e4f9e", "#3d7a4a", "#7a64b0"][i % 4]}" stroke="{NAVY}" stroke-width="5"/>' for i in range(8)) + f'<rect x="40" y="580" width="420" height="22" fill="#6b4a2f" stroke="{NAVY}" stroke-width="6"/>'
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#4a2f3a"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".35"/>'
    return s
def desk(t, book=None):
    fl = .85 + .15 * math.sin(t * 13) * math.sin(t * 7)
    s = f'<ellipse cx="880" cy="1180" rx="{220 * fl:.0f}" ry="{170 * fl:.0f}" fill="#ffd27a" opacity=".22"/>'
    s += f'<rect x="-100" y="1300" width="{W + 200}" height="60" rx="12" fill="#8a5a3c" stroke="{NAVY}" stroke-width="10"/><rect x="-60" y="1356" width="{W + 120}" height="200" fill="#6b4328" stroke="{NAVY}" stroke-width="9"/>'
    s += f'<rect x="860" y="1170" width="40" height="130" rx="8" fill="#fff4dc" stroke="{NAVY}" stroke-width="7"/><path d="M880 1170 q-22 -40 0 -80 q22 40 0 80Z" fill="{LAVA}" stroke="{NAVY}" stroke-width="5" transform="scale(1 {fl:.2f})" transform-origin="880 1170"/>'
    s += f'<rect x="500" y="1250" width="260" height="52" rx="6" fill="#fff8e6" stroke="{NAVY}" stroke-width="7" transform="rotate(-4 630 1276)"/>'
    return s + (book or "")
def book(x, y, k, title="FRANKENSTEIN", sub=None, rot=-6, s=1.):
    if k <= 0: return ""
    sc = back(k / .14) * s
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><rect x="-210" y="-280" width="420" height="560" rx="16" fill="#3d2f6b" stroke="{NAVY}" stroke-width="10"/><rect x="-210" y="-280" width="44" height="560" fill="#2b2350" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<path d="M-120 -160 h240 M-120 160 h240" stroke="{GOLD}" stroke-width="8"/>' + txt(title, 20, -40, 48, GOLD, 0) + f'<path d="M-60 40 l40 20 l-20 30 l60 30" stroke="{CREAM}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-50 50 l12 -14 M-10 70 l12 -14 M30 110 l12 -14" stroke="{CREAM}" stroke-width="6"/>'
    if sub: g += txt(sub, 20, 230, 52, CREAM, 0)
    return g + '</g>'
def volcano(t, k, x=540, y=1420, s=1.):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    if k > 0:
        kk = ease(cl(k / .5))
        for i in range(7):
            r = (90 + i * 50) * kk; cy = -560 - i * 120 * kk + 10 * math.sin(t * 3 + i)
            g += f'<circle cx="{(i % 3 - 1) * 90 * kk:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{["#6b6680", "#857f99", "#5a5570"][i % 3]}" stroke="{NAVY}" stroke-width="8"/>'
        g += "".join(f'<circle cx="{math.cos(i * 1.9 + t) * 160 * kk:.0f}" cy="{-560 - abs(math.sin(i * 2.3 + t * 2)) * 260 * kk:.0f}" r="18" fill="{LAVA}" stroke="{NAVY}" stroke-width="5"/>' for i in range(8))
    g += f'<path d="M-560 0 L-160 -560 L160 -560 L560 0Z" fill="#6b4a3a" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><path d="M-160 -560 L-90 -470 L-30 -540 L40 -460 L100 -540 L160 -560Z" fill="{LAVA}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    g += f'<path d="M-90 -470 q-40 120 -10 240 q20 60 -20 140" stroke="{LAVA}" stroke-width="26" fill="none" stroke-linecap="round"/>' if k > .2 else ""
    return g + '</g>'
def globe(x, y, r, k, t):
    c = "#4fa3e0" if k <= 0 else ("#4fa3e0" if k < .2 else "#a8c8e8")
    g = f'<g transform="translate({x},{y})"><circle r="{r}" fill="{c}" stroke="{NAVY}" stroke-width="10"/>'
    off = (t * 40) % 240
    g += f'<g clip-path="url(#gc)"><path d="M{-180 + off:.0f} -60 q60 -60 120 -20 q40 50 -10 90 q-70 20 -110 -70Z M{40 + off:.0f} 30 q50 -40 100 0 q10 60 -50 70Z M{-420 + off:.0f} 0 q60 -60 120 -10 q-20 70 -100 40Z" fill="{"#3d7a4a" if k < .2 else "#e9f2ff"}" stroke="{NAVY}" stroke-width="6"/></g>'
    if k > 0: g += f'<circle r="{r + 30}" fill="#5a5570" opacity="{.35 * ease(cl(k / .4)):.2f}"/>'
    return f'<defs><clipPath id="gc"><circle r="{r}"/></clipPath></defs>' + g + '</g>'
def town(t):
    s = grad("#8fa3c8", "#dfe6f3") + snow(t)
    for i, (x, h, c) in enumerate(((-30, 300, "#c0504d"), (220, 380, "#e8dcc0"), (480, 320, "#9e5f3f"), (740, 400, "#e8dcc0"), (980, 300, "#c0504d"))):
        s += f'<rect x="{x}" y="{1400 - h}" width="220" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/><path d="M{x - 20} {1400 - h} L{x + 110} {1400 - h - 110} L{x + 240} {1400 - h}Z" fill="#fff" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
        s += f'<rect x="{x + 70}" y="{1400 - h + 60}" width="80" height="90" rx="8" fill="#ffe9a8" stroke="{NAVY}" stroke-width="6"/>'
    return s + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#f4f8ff"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".2"/>'
def calendar(x, y, k, month="JUNE"):
    if k <= 0: return ""
    sc = back(k / .12)
    return f'<g transform="translate({x},{y}) rotate(6) scale({sc:.3f})"><rect x="-150" y="-170" width="300" height="340" rx="18" fill="#fff" stroke="{NAVY}" stroke-width="10"/><rect x="-150" y="-170" width="300" height="100" rx="18" fill="#e23b3b" stroke="{NAVY}" stroke-width="10"/>' + txt(month, 0, -100, 58, "#fff", 0) + "".join(f'<rect x="{-120 + c * 60}" y="{-40 + r * 50}" width="40" height="34" rx="6" fill="#dfe6f3"/>' for r in range(4) for c in range(5)) + '</g>'
def snowman(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><circle cx="0" cy="-110" r="110" fill="#fff" stroke="{NAVY}" stroke-width="9"/><circle cx="0" cy="-290" r="80" fill="#fff" stroke="{NAVY}" stroke-width="9"/><circle cx="-26" cy="-300" r="9" fill="{NAVY}"/><circle cx="26" cy="-300" r="9" fill="{NAVY}"/><path d="M0 -284 l60 14 l-60 10Z" fill="{LAVA}" stroke="{NAVY}" stroke-width="5"/><path d="M-80 -220 q80 30 160 0" stroke="#e23b3b" stroke-width="22" fill="none"/></g>'
def villa(t):
    s = grad("#151233", "#3b3070") + rain(t, 46)
    s += f'<path d="M-200 1180 Q200 1100 540 1160 Q860 1110 1300 1180 V1420 H-200Z" fill="#2c3f6b" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<g transform="translate(540,1200)"><rect x="-330" y="-470" width="660" height="470" fill="#d9cdb0" stroke="{NAVY}" stroke-width="10"/><path d="M-370 -470 L0 -640 L370 -470Z" fill="#7a3b2e" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    s += "".join(f'<rect x="{-280 + c * 150}" y="{-420 + r * 200}" width="90" height="130" rx="10" fill="#ffd27a" stroke="{NAVY}" stroke-width="7"/>' for r in range(2) for c in range(4)) + '</g>'
    return s + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#1e2c4f"/>' + "".join(f'<path d="M{(i * 210 + t * 40) % 1400 - 200:.0f} {1470 + (i % 3) * 110} h120" stroke="#3d5a8c" stroke-width="10" stroke-linecap="round"/>' for i in range(9))
def salon(t):
    s = grad("#3a2a4f", "#5a4270") + f'<rect x="380" y="300" width="320" height="420" rx="160" fill="#120f2a" stroke="{NAVY}" stroke-width="10"/>' + f'<defs><clipPath id="arch"><rect x="380" y="300" width="320" height="420" rx="160"/></clipPath></defs><g clip-path="url(#arch)">' + rain(t, 18) + '</g>'
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#4a2f3a"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".35"/>'
    s += f'<rect x="60" y="1060" width="120" height="340" rx="10" fill="#6b4328" stroke="{NAVY}" stroke-width="8"/><path d="M120 1060 q-24 -50 0 -100 q24 50 0 100Z" fill="{LAVA}" stroke="{NAVY}" stroke-width="5"/>'
    return s
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
def minivolc(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .12) * s
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><circle cx="-30" cy="-200" r="60" fill="#857f99" stroke="{NAVY}" stroke-width="7"/><circle cx="40" cy="-240" r="70" fill="#6b6680" stroke="{NAVY}" stroke-width="7"/><path d="M-160 0 L-50 -150 L50 -150 L160 0Z" fill="#6b4a3a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-50 -150 L0 -110 L50 -150Z" fill="{LAVA}" stroke="{NAVY}" stroke-width="6"/></g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "stop": (14, -130), "wave": (14, -150), "pose": (150, -30), "think": (14, -150)}
KINDS = {"hedy": ("#6a4fb0", "#6a4fb0"), "composer": ("#2a2f4a", "#3d3d55"), "navy": ("#3f6fb0", "#3d3d55"), "modern": ("#ff8a4c", "#3d5a99"), "sailor": ("#f1ede0", "#23356e")}
def person(x, y, s=1., t=0., kind="hedy", mood="ok", walk=0., flip=False, arm="down", rot=0., blink=False):
    col, col2 = KINDS[kind]; woman = kind == "hedy"
    a = math.sin(t * 16) * 30 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    if woman: g += f'<ellipse cx="0" cy="-372" rx="128" ry="132" fill="#a3461f" stroke="{NAVY}" stroke-width="9"/><path d="M-120 -360 Q-150 -250 -96 -200 Q-60 -250 -70 -330Z M120 -360 Q150 -250 96 -200 Q60 -250 70 -330Z" fill="#a3461f" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    for sg in (1, -1):
        if woman: g += f'<g transform="translate({sg * 34},-30)"><rect x="-30" y="0" width="64" height="32" rx="14" fill="{CORAL}" stroke="{NAVY}" stroke-width="8"/></g>'
        else: g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})">'
    if woman:
        g += f'<path d="M-70 -170 L-126 -20 Q0 6 126 -20 L70 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-60 -120 L-40 -24 M0 -110 V-14 M60 -120 L40 -24" stroke="#57409a" stroke-width="7"/>'
        g += f'<rect x="-72" y="-300" width="144" height="150" rx="44" fill="{col}" stroke="{NAVY}" stroke-width="9"/><path d="M-40 -298 Q0 -250 40 -298" fill="{SKIN}" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-262" r="10" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>'
    else:
        g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
        if kind == "composer": g += f'<path d="M-44 -300 L0 -200 L44 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7"/><path d="M-30 -300 q30 40 60 0" fill="#fff" stroke="{NAVY}" stroke-width="6"/>'
        elif kind == "navy": g += f'<path d="M-36 -300 L0 -230 L36 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-290" r="14" fill="#fff" stroke="{NAVY}" stroke-width="5"/>'
        elif kind == "modern": g += f'<path d="M-50 -300 Q0 -250 50 -300" stroke="{NAVY}" stroke-width="7" fill="#e86f36"/><rect x="-46" y="-200" width="92" height="56" rx="16" fill="#e86f36" stroke="{NAVY}" stroke-width="6"/>'
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    sh = 74 if woman else 86; ac = SKIN if woman else col
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * sh},-270) rotate({ar:.1f})"><rect x="-17" y="-14" width="34" height="104" rx="17" fill="{ac}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if woman:
        g += f'<path d="M-96 -390 Q-90 -484 0 -478 Q90 -484 96 -390 Q60 -452 10 -430 Q-30 -462 -96 -390Z" fill="#a3461f" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
        g += f'<path d="M-82 -406 q-24 -8 -30 18" stroke="#5a3a26" stroke-width="7" fill="none"/><circle cx="-62" cy="-350" r="14" fill="#ff9aa2" opacity=".6"/><circle cx="66" cy="-350" r="14" fill="#ff9aa2" opacity=".6"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood in ("grin", "wink"):
        le = f'<path d="M-46 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>' if mood == "grin" else f'<path d="M-46 -390 h32" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
        g += le + f'<path d="M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="{"#d7383b" if woman else "#fff"}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        if blink: g += f'<path d="M-42 -390 h24 M22 -390 h24" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
        else: g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/>'
        if woman: g += f'<path d="M-40 -400 l-14 -10 M44 -400 l14 -10" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>'
        g += f'<path d="M-26 {-338 if mood == "ok" else -326} q28 {24 if mood == "ok" else -16} 56 0" stroke="{"#d7383b" if woman else NAVY}" stroke-width="{11 if woman else 8}" fill="none" stroke-linecap="round"/>'
        if mood == "think": g += f'<path d="M-50 -428 L-14 -420 M58 -432 L20 -420" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
    if kind == "composer": g += f'<path d="M-90 -400 Q-80 -486 0 -482 Q84 -486 92 -404 Q40 -450 -90 -400Z" fill="#2a1d18" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>' + "".join(f'<circle cx="{cx}" cy="{cy}" r="30" fill="#2a1d18" stroke="{NAVY}" stroke-width="6"/>' for cx, cy in ((-80, -430), (-40, -470), (10, -480), (55, -465), (85, -425))) + f''
    elif kind == "navy": g += f'<path d="M-96 -390 Q-100 -490 0 -484 Q100 -490 96 -390 Q70 -440 20 -446 Q-40 -420 -96 -390Z" fill="#e8c46a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    elif kind == "modern": g += f'<path d="M-92 -396 Q-90 -482 0 -478 Q90 -482 92 -396 Q50 -440 -92 -396Z" fill="#5a3a26" stroke="{NAVY}" stroke-width="8"/>' + ''.join(f'<circle cx="{ex}" cy="-372" r="16" fill="#fff" stroke="{NAVY}" stroke-width="6"/>' for ex in (-94, 94))
    return g + '</g></g>'
# ---------- scenes ----------
# ---------- scenes ----------
def quill(x, y, t):
    w = 8 * math.sin(t * 9)
    return f'<g transform="translate({x},{y}) rotate({-30 + w:.1f})"><path d="M0 0 Q-30 -120 10 -220 Q40 -120 0 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7"/><path d="M0 0 L6 -200" stroke="{NAVY}" stroke-width="4"/></g>'
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += study(t) + person(340, 1500, 1.2, t, "hedy", "grin", arm="hold") + desk(t) + quill(720, 1270, t)
        s += book(840, 1000, 1, "FRANKENSTEIN", None, 8, .5) + bolt(820, 280, lk - e[0], .8)
        s += txt("THIS TEEN WROTE", 540, 290, 100, "#fff", 22) + txt("FRANKENSTEIN", 540, 420, 118, GOLD, 24)
        s += stamp("AGE 18", 280, 790, lk - e[0], -10, 96, "#e23b3b") + minivolc(850, 800, lk - e[1], .7) + badge("BLAME A VOLCANO", 540, 600, lk - e[1], LAVA, 56, "#fff")
    elif n == "volcano":
        s += grad("#ffb36b", "#ffd9a8") + f'<path d="M-200 1300 Q300 1200 1300 1320 V2200 H-200Z" fill="#2b6fa8"/>' + volcano(t, lk - e[1], 540, 1440, .95)
        s += badge("MOUNT TAMBORA, 1815", 540, 290, lk - e[0], "#fff", 56) + burst("BOOM!", 830, 560, lk - e[1], 150, LAVA, 76, 8)
        k = lk - e[2]
        if k > 0: s += f'<g transform="translate(280,640) scale({back(k / .12) * .8:.3f})">' + globe(0, 0, 150, k, t) + '</g>' + badge("PLANET COOLED", 290, 860, k, "#a8c8e8", 46)
    elif n == "summer":
        s += town(t) + snowman(800, 1560, .95) + person(330, 1620, 1.05, t, "navy", "shock", arm="up")
        s += badge("1816", 540, 290, lk - e[0], "#fff", 80) + stamp("NO SUMMER", 560, 560, lk - e[1], -9, 120, TEAL) + calendar(820, 900, lk - e[2])
        s += badge("NEW ENGLAND", 300, 900, lk - e[3], GOLD, 50)
    elif n == "villa":
        s += villa(t) + bolt(220, 120, lk - e[1], 1.)
        s += badge("LAKE GENEVA", 540, 290, lk - e[0], "#fff", 66) + stamp("TRAPPED INDOORS", 540, 520, lk - e[2], -8, 82, "#e23b3b")
        for i, (px, kd) in enumerate(((330, "hedy"), (540, "composer"), (750, "navy"))):
            s += f'<g transform="translate({px - 540},0)"></g>'
        s += f'<g transform="translate(0,0)">' + "".join(f'<g transform="translate({px},{1000}) scale(.36)">' + person(0, 0, 1, t + i, kd, "sad", arm="down") + '</g>' for i, (px, kd) in enumerate(((330, "hedy"), (540, "composer"), (750, "navy")))) + '</g>'
    elif n == "dare":
        s += salon(t) + person(250, 1620, 1.05, t, "hedy", "shock" if lk > e[1] else "ok", arm="down") + person(820, 1620, 1.05, t, "navy", "grin", flip=True, arm="hold")
        s += person(540, 1640, 1.2, t, "composer", "grin", arm="point")
        s += badge("LORD BYRON", 540, 290, lk - e[0], "#fff", 66) + burst("A CHALLENGE!", 540, 520, lk - e[1], 260, LAVA, 64, -6) + badge("WRITE A HORROR STORY", 540, 760, lk - e[2], GOLD, 50)
    elif n == "idea":
        s += study(t) + person(300, 1500, 1.2, t, "hedy", "grin" if lk > e[1] else "think", arm="up" if lk > e[1] else "hold") + desk(t) + quill(560, 1270, t)
        s += badge("MARY, AGE 18", 540, 290, lk - e[0], "#fff", 66) + book(760, 830, lk - e[1], "FRANKENSTEIN", "1818", -6, .9) + bolt(760, 200, lk - e[1], .7)
        s += stamp("PUBLISHED", 760, 1180, lk - e[2], -10, 90, TEAL)
    elif n == "share":
        s += villa(t)
        s += person(270, 1640, .95, t, "hedy", "grin", arm="point")
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 84, NAVY, 0) + txt("BLAMES THE", 0, 60, 88, "#c8323c", 0) + txt("WEATHER", 0, 170, 96, "#c8323c", 0) + '</g>'
        s += f'<g transform="translate({800 + 40 * math.sin(t * 3):.0f},{1100 - 30 * math.cos(t * 3):.0f})"><circle cx="-40" cy="0" r="60" fill="#857f99" stroke="{NAVY}" stroke-width="8"/><circle cx="40" cy="-20" r="74" fill="#6b6680" stroke="{NAVY}" stroke-width="8"/><circle cx="110" cy="10" r="50" fill="#857f99" stroke="{NAVY}" stroke-width="8"/></g>' if k > .1 else ""
    elif n == "ask":
        s += study(t) + person(540, 1600, 1.3, t, "hedy", "grin", arm="up")
        k = lk - e[0]
        if k > 0:
            s += minivolc(220, 1180, k, .8) + badge("VOLCANO", 230, 1250, k, LAVA, 54, "#fff") + badge("GENIUS", 850, 1250, k, GOLD, 54)
            s += f'<g transform="translate(850,1060) scale({back(k / .12) * .8:.3f})"><circle cx="0" cy="-30" r="86" fill="#fff6a8" stroke="{NAVY}" stroke-width="9"/><rect x="-40" y="50" width="80" height="60" rx="10" fill="#8a93a8" stroke="{NAVY}" stroke-width="8"/></g>'
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("VOLCANO OR", 0, -60, 116, "#fff", 24) + txt("GENIUS?", 0, 90, 130, GOLD, 24) + '</g>'
    return s
try:
    from PIL import ImageFont
    _fp = subprocess.run(["fc-match", "-f", "%{file}", "Poppins:bold"], capture_output=True, text=True).stdout.strip(); _F = ImageFont.truetype(_fp, 92) if "Poppins" in _fp else None
except Exception: _F = None
def tw(w): return _F.getlength(w) if _F else len(w) * 92 * .655  # real glyph widths so caption words never touch
def wlen(w): return 20 if w[0].isdigit() else len(w)  # spoken numbers take longer than their digits
def caption(l, t):
    if not (l["start"] - .03 <= t <= l["end"] + .2): return ""
    ws = l["text"].split(); ch = []; c = []
    for w in ws:
        c.append(w)
        if len(c) == 3 or w[-1] in ".,?!:": ch.append(c); c = []
    if c: ch.append(c)
    tot = sum(wlen(w) for g in ch for w in g); p = cl((t - l["start"]) / (l["end"] - l["start"]), 0, .999) * tot; acc = 0
    for g in ch:
        g0 = acc; n = sum(wlen(w) for w in g)
        if p < g0 + n:
            sp = []; a2 = g0
            for w in g:
                act = a2 <= p < a2 + wlen(w); a2 += wlen(w); sp.append((w.upper().strip(",.:"), "#ffd23f" if act else "#fff"))
            sc = 1 + .14 * (1 - ease((p - g0) / tot * (l["end"] - l["start"]) / .08))
            ws_ = [tw(w) for w, _ in sp]; totw = sum(ws_) + 34 * (len(sp) - 1); x0 = -totw / 2; o = ""
            for (w, c_), ww in zip(sp, ws_): o += txt(w, x0 + ww / 2, 0, 92, c_, 24); x0 += ww + 34
            return f'<g transform="translate(540,1640) scale({sc * min(1, 1000 / totw):.3f})">{o}</g>'
        acc += n
    return ""
def frame_svg(t):
    l = cur(t); tl = t - l["s0"]; first = l["s0"] == 0
    z = 1.04 + (0 if first else .16 * (1 - ease(tl / .16))) + .06 * (tl / (l["s1"] - l["s0"]))
    dx = dy = 0.;
    for it in IMP:
        d = t - it
        if 0 <= d < .35: a = 26 * math.exp(-d * 11); dx += a * math.sin(d * 95); dy += a * math.cos(d * 80); z += .05 * math.exp(-d * 12)
    slide = 0 if first else (1 - ease(tl / .14)) * 260
    fl = "" if first or tl > .1 else f'<rect width="{W}" height="{H}" fill="#fff" opacity="{.55 * (1 - tl / .1):.2f}"/>'
    bar = f'<rect x="0" y="0" width="{W * t / DUR:.0f}" height="12" fill="#ffd23f"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{NAVY}"/><g transform="translate({540 + dx + slide:.1f},{1000 + dy:.1f}) scale({z:.4f}) translate(-540,-1080)">{scene(l, t)}</g>{fl}{caption(l, t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def tone(f, d, vol=.3, sq=True):
    n = int(d * SR); x = np.arange(n) / SR; w = np.sin(2 * np.pi * f * x) + ((.35 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x)) if sq else 0)
    return (w * np.minimum(1, x / .006) * np.exp(-x / (d * .5)) * vol).astype(np.float32)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(41)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def harp(f, d, vol):  # harpsichord-ish pluck: bright partials, fast decay
        m = int(d * SR); x = np.arange(m) / SR
        w = sum(np.sin(2 * np.pi * f * h * x) / h ** 1.2 for h in range(1, 7))
        return (w * np.minimum(1, x / .003) * np.exp(-x * 7) * vol).astype(np.float32)
    # gothic 6/8 arpeggios in D minor at 138 eighth-notes/min with a low drone pulse (new meter, mode, timbre)
    e8 = 60 / 138 * .5 * 2 / 2; e8 = 60 / 276 * 2
    prog = [(146.8, 174.6, 220, 293.7), (116.5, 146.8, 174.6, 233.1), (130.8, 164.8, 196, 261.6), (110, 138.6, 164.8, 220)]
    top = [587.3, 523.3, 440, 466.2, 440, 392, 349.2, 392, 440, 523.3, 493.9, 440]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 6) % 4; p = prog[bar]; pos = i % 6
        add(mix, harp([p[0], p[1], p[2], p[3], p[2], p[1]][pos] * 2, e8 * 2.2, .05), tt)
        if pos == 0: add(mix, tone(p[0] / 2, e8 * 5.5, .22, False), tt); add(mix, harp(top[(i // 6) % 12], e8 * 4, .07), tt)
        if pos == 3: add(mix, harp(top[((i // 6) + 5) % 12], e8 * 2.5, .05), tt)
        tt += e8; i += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.26 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (170 * np.exp(-x * 10) + 50) * x) * np.exp(-x * 13) * .7 + rng.standard_normal(m) * np.exp(-x * 45) * .2; add(sfx, th.astype(np.float32), it)
    for l in lines[1:]:
        m = int(.22 * SR); x = np.arange(m) / m; wh = np.convolve(rng.standard_normal(m), np.ones(12) / 12, "same") * np.sin(np.pi * x) ** 2 * .5; add(sfx, wh.astype(np.float32), l["s0"] - .1)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .5 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .6; fo = int(.8 * SR); e = int(DUR * SR); out[e - fo:e] *= np.linspace(1, .3, fo); sf.write(f"{OUT}/audio.wav", out[:e], SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
