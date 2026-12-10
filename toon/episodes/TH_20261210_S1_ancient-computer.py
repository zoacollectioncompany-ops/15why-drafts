#!/usr/bin/env python3
"""TH_20261210_S1 — The Antikythera mechanism: in 1900 Greek sponge divers sheltering from a storm found a shipwreck
holding a 2,000-year-old geared astronomical calculator, often called the first computer.
Usage: python3 TH_20261210_S1_ancient-computer.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261210_S1_ancient-computer"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.0, "en-us"
SPD = {"hook": 1.3}; GAP = {"lump": .3}
LINES = [
 ("hook",  "These divers found an ancient computer."),
 ("storm", "In 1900, Greek sponge divers hid from a storm by a tiny island."),
 ("wreck", "Below them: a shipwreck full of statues."),
 ("lump",  "And one corroded lump. Inside it, someone spotted gears."),
 ("gears", "30 bronze gears, about 2,000 years old."),
 ("does",  "It tracked the sun and moon, predicted eclipses, even the Olympic Games."),
 ("gap",   "Nothing like it shows up again for over 1,000 years."),
 ("share", "Send this to someone who still can't set a clock."),
 ("ask",   "Pure luck or fate?"),
]
EV = {"hook": [.12, .5, .85], "storm": [.06, .45, .7, .9], "wreck": [.1, .5, .8], "lump": [.08, .3, .5], "gears": [.06, .5, .8],
      "does": [.08, .3, .58, .82], "gap": [.08, .3, .7], "share": [.1, .6], "ask": [.1]}
SAY = {"storm": "In nineteen hundred, Greek sponge divers hid from a storm, by a tiny island.",
       "gears": "Thirty bronze gears, about two thousand years old.",
       "gap": "Nothing like it shows up again for over a thousand years."}  # spoken form where the caption shows digits
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPD.get(sc, SPEED), lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.08
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (GAP.get(sc, .16) if i < len(LINES) - 1 else 1.1)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
NAVY = "#1b1f3b"; SKIN = "#f2c9a0"
try:
    from PIL import ImageFont
    _fp = subprocess.run(["fc-match", "-f", "%{file}", "Poppins:bold"], capture_output=True, text=True).stdout.strip(); _F = ImageFont.truetype(_fp, 92) if "Poppins" in _fp else None
except Exception: _F = None
def tw(w): return _F.getlength(w) if _F else len(w) * 92 * .655  # real glyph widths so caption words never touch
def fit(s, size, maxw=920): return min(size, int(size * maxw / max(1., tw(s) * size / 92)))  # largest size that keeps s inside maxw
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
    size = fit(s, size, 840); w = tw(s) * size / 92 + 90; sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-58" width="{w:.0f}" height="104" rx="52" fill="{fill}" stroke="{NAVY}" stroke-width="9"/><text y="{size * .34 - 2:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{tc}">{s}</text></g>'
def stamp(s, x, y, k, rot=-12, size=150, col="#e23b3b"):
    if k <= 0: return ""
    size = fit(s, size, 800); sc = slam(k); w = tw(s) * size / 92 + 80
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})" opacity="{cl(k / .05):.2f}"><rect x="{-w/2:.0f}" y="{-size * .72:.0f}" width="{w:.0f}" height="{size * 1.3:.0f}" rx="24" fill="#fff" fill-opacity=".9" stroke="{col}" stroke-width="18"/><text y="{size * .3:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{s}</text></g>'
def burst(s, x, y, k, r=170, fill="#ff5d5d", size=88, rot=-8):
    if k <= 0: return ""
    sc = back(k / .1); pts = " ".join(f"{math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .74):.0f},{math.sin(i * math.pi / 9) * (r * .62 if i % 2 == 0 else r * .46):.0f}" for i in range(18))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="{size * .34:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#fff" stroke="{NAVY}" stroke-width="5" paint-order="stroke">{s}</text></g>'
def grad(c1, c2): return f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
# ---------- palette (new: Aegean ultramarine deep / copper + bronze + verdigris / marble-cream museum) ----------
GOLD = "#ffd23f"; BRONZE = "#c98a3c"; DBRONZE = "#8f5a22"; VERD = "#4fae96"; DVERD = "#2f7f6e"; CREAM = "#fff4dc"; SUIT = "#eadfb8"; COPPER = "#d9773a"
INK = "#1c1820"; RED = "#e2402f"; SAND = "#e6c98a"; WOOD = "#8a5a3c"; DWOOD = "#5a3b28"; MARBLE = "#f3efe6"; TEAL = "#7fe9d0"
def gear(x, y, r, n=12, rot=0., fill=BRONZE, sw=8):
    pts = []
    for i in range(n * 4):
        a = math.radians(rot) + i * math.pi / (n * 2); rr = r if i % 4 in (0, 1) else r * .8
        pts.append(f"{x + math.cos(a) * rr:.1f},{y + math.sin(a) * rr:.1f}")
    g = f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{NAVY}" stroke-width="{sw}" stroke-linejoin="round"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .52:.1f}" fill="none" stroke="{NAVY}" stroke-width="{sw * .7:.1f}" opacity=".5"/>'
    for j in range(4):
        a = math.radians(rot) + j * math.pi / 2
        g += f'<path d="M{x:.1f} {y:.1f} L{x + math.cos(a) * r * .52:.1f} {y + math.sin(a) * r * .52:.1f}" stroke="{NAVY}" stroke-width="{sw * .7:.1f}" opacity=".5"/>'
    return g + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .14:.1f}" fill="{NAVY}"/>'
def mech(x, y, s=1., t=0., glow=0.):  # cartoon of the find: corroded bronze plate with gears showing
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    if glow > 0:
        g += f'<circle r="{240 + 16 * math.sin(t * 6):.0f}" fill="#fff6b0" opacity="{.3 * glow:.2f}"/>'
        g += "".join(f'<path d="M0 0 L{math.cos(a + t * .8) * 340:.0f} {math.sin(a + t * .8) * 340:.0f} L{math.cos(a + .2 + t * .8) * 340:.0f} {math.sin(a + .2 + t * .8) * 340:.0f}Z" fill="#fff6b0" opacity="{.28 * glow:.2f}"/>' for a in [i * math.pi / 5 for i in range(10)])
    g += f'<path d="M-160 -120 Q-60 -176 60 -156 Q166 -140 176 -30 Q196 84 112 136 Q0 176 -124 136 Q-198 60 -160 -120Z" fill="{VERD}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += f'<circle cx="-110" cy="-80" r="14" fill="{DVERD}"/><circle cx="130" cy="-70" r="18" fill="{DVERD}"/><circle cx="20" cy="130" r="12" fill="{DVERD}"/>'
    return g + gear(-20, -10, 105, 14, t * 40, BRONZE) + gear(98, 72, 52, 8, -t * 70 + 10, GOLD) + gear(-98, 88, 40, 7, -t * 92, "#e0a050") + '</g>'
def deep(t, top="#2a86e0", bot="#0d2f78", floor=1470, n=14):
    s = grad(top, bot)
    for i, x in enumerate((120, 430, 760, 1010)):
        sway = math.sin(t * .7 + i) * 40
        s += f'<polygon points="{x - 60},-200 {x + 80},-200 {x + 260 + sway:.0f},{floor} {x - 40 + sway:.0f},{floor}" fill="#bfe9ff" opacity=".11"/>'
    for i in range(n):
        bx = (i * 173 + 60) % 1080; by = 1900 - ((t * (90 + i * 11) + i * 211) % 1900)
        s += f'<circle cx="{bx + math.sin(t * 2 + i) * 14:.0f}" cy="{by:.0f}" r="{8 + i % 4 * 4}" fill="none" stroke="#d6f3ff" stroke-width="5" opacity=".7"/>'
    pts = " ".join(f"{x},{floor + 16 * math.sin(x / 140 + 1):.0f}" for x in range(-200, W + 240, 60))
    s += f'<polygon points="-200,{H + 300} {pts} {W + 240},{H + 300}" fill="{SAND}" stroke="{NAVY}" stroke-width="8"/>'
    for i, x in enumerate((50, 1010, 950)):
        sw_ = math.sin(t * 1.6 + i) * 22
        s += f'<path d="M{x} {floor + 10} Q{x + sw_:.0f} {floor - 110} {x + sw_ * 1.6:.0f} {floor - 230 + i * 50}" stroke="#2c9c6e" stroke-width="22" fill="none" stroke-linecap="round"/>'
    return s
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (62, -62), "give": (14, -96), "wave": (14, -150), "hips": (48, -48), "both": (104, -104)}
def face(cx, cy, mood, sc=1.):
    g = f'<g transform="translate({cx},{cy}) scale({sc})">'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-2" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="0" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="52" rx="16" ry="20" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -2 q16 -18 32 0 M18 -2 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 36 q38 40 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-2" r="10" fill="{NAVY}"/><circle cx="34" cy="-2" r="10" fill="{NAVY}"/><path d="M-26 {42 if mood == "ok" else 52} q28 {20 if mood == "ok" else -14} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    return g + '</g>'
def diver(x, y, s=1., t=0., arm="down", mood="ok", flip=False, walk=0., rot=0., hose=True):
    a = math.sin(t * 9) * 16 * walk; fl = math.sin(t * 2.4 + x) * 8  # slow underwater float
    g = f'<g transform="translate({x:.1f},{y - 40 + fl:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    if hose: g += f'<path d="M40 -480 Q{170 + 30 * math.sin(t * 1.3):.0f} -900 60 -1700" stroke="{INK}" stroke-width="12" fill="none" stroke-linecap="round" opacity=".8"/>'
    for sg in (1, -1): g += f'<g transform="translate({sg * 36},-40) rotate({sg * a:.1f})"><rect x="-34" y="-6" width="72" height="44" rx="14" fill="#6b5a4a" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<path d="M-88 -300 Q-100 -150 -104 -30 Q0 -12 104 -30 Q100 -150 88 -300Z" fill="{SUIT}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M-102 -140 Q0 -120 102 -140" stroke="{WOOD}" stroke-width="20" fill="none"/><rect x="-26" y="-160" width="52" height="46" rx="8" fill="#9aa3ad" stroke="{NAVY}" stroke-width="6"/>'
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * 84},-262) rotate({ar:.1f})"><rect x="-22" y="-14" width="44" height="106" rx="20" fill="{SUIT}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="98" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<path d="M-120 -256 Q0 -326 120 -256 L98 -300 Q0 -350 -98 -300Z" fill="{COPPER}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<circle cx="0" cy="-392" r="106" fill="{COPPER}" stroke="{NAVY}" stroke-width="9"/><circle cx="-100" cy="-392" r="24" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-500" r="16" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
    g += f'<circle cx="12" cy="-386" r="72" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/><circle cx="12" cy="-386" r="58" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/>' + face(10, -396, mood, .62)
    return g + '</g>'
def gent(x, y, s=1., t=0., mood="ok", arm="down", flip=False, lean=0., glass=False):
    col = "#3d5a80"; g = f'<g transform="translate({x:.1f},{y - 40:.1f}) rotate({lean:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<rect x="{sg * 34 - 30}" y="-40" width="64" height="34" rx="14" fill="{INK}" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<path d="M-84 -300 Q-96 -150 -100 -30 Q0 -14 100 -30 Q96 -150 84 -300Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M-34 -300 L0 -196 L34 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M0 -276 l-13 30 l13 56 l13 -56Z" fill="{RED}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>'
    la, ra = ARMS[arm]
    for sg, ar in ((-1, la), (1, ra)):
        g += f'<g transform="translate({sg * 80},-270) rotate({ar:.1f})"><rect x="-22" y="-14" width="44" height="106" rx="20" fill="{col}" stroke="{NAVY}" stroke-width="8"/>'
        if glass and sg == 1: g += f'<path d="M0 110 V150" stroke="{DWOOD}" stroke-width="18" stroke-linecap="round"/><circle cx="0" cy="206" r="60" fill="#d6f3ff" fill-opacity=".55" stroke="{NAVY}" stroke-width="12"/><path d="M-28 186 q10 -22 34 -26" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>'
        g += f'<circle cx="0" cy="98" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>' + face(0, -380, mood)
    g += f'<path d="M-94 -396 Q-104 -486 0 -484 Q104 -486 94 -396 Q60 -452 0 -440 Q-60 -452 -94 -396Z" fill="#4a3526" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    g += f'<path d="M-44 -348 Q-20 -372 2 -352 Q24 -372 48 -348 Q24 -338 2 -344 Q-20 -338 -44 -348Z" fill="#4a3526" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>'
    return g + '</g>'
def boat(x, y, s=1., t=0., ph=0.):
    bob = math.sin(t * 3 + ph) * 18; r = math.sin(t * 2.3 + ph) * 8
    g = f'<g transform="translate({x:.0f},{y + bob:.0f}) rotate({r:.1f}) scale({s:.3f})"><rect x="-8" y="-340" width="16" height="310" fill="{DWOOD}" stroke="{NAVY}" stroke-width="6"/>'
    g += f'<path d="M14 -330 L200 -86 L14 -86Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    for hx, c in ((-150, RED), (-70, "#3d5a80")): g += f'<circle cx="{hx}" cy="-78" r="40" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/><path d="M{hx - 42} -90 Q{hx} -140 {hx + 42} -90Z" fill="{c}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/><circle cx="{hx - 12}" cy="-74" r="6" fill="{NAVY}"/><circle cx="{hx + 14}" cy="-74" r="6" fill="{NAVY}"/>'
    g += f'<path d="M-260 -50 Q-236 -74 -204 -40 L214 -40 Q252 -70 276 -96 L244 22 Q222 62 172 62 L-172 62 Q-226 50 -260 -50Z" fill="#c8553d" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-232 -4 L250 -4" stroke="{CREAM}" stroke-width="12"/>'
    return g + '</g>'
def waves(t, cols, hy=1060, mid="", amp=22, spd=2.2):
    s = ""
    for i, c in enumerate(cols):
        y = hy + i * 130
        pts = " ".join(f"{x},{y + amp * math.sin(x / 110 + t * (spd + i * .7) + i * 1.7):.0f}" for x in range(-200, W + 240, 40))
        s += f'<polygon points="-200,{H + 300} {pts} {W + 240},{H + 300}" fill="{c}" stroke="{NAVY}" stroke-width="7"/>'
        if i == 0: s += mid
    return s
def statue(x, y, s=1., rot=0.):  # marble bust half-buried in sand
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-90 40 Q-100 -60 -50 -90 L50 -90 Q100 -60 90 40Z" fill="{MARBLE}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cy="-170" r="86" fill="{MARBLE}" stroke="{NAVY}" stroke-width="9"/><path d="M-80 -196 Q-90 -270 0 -268 Q90 -270 80 -196 Q40 -232 0 -226 Q-40 -232 -80 -196Z" fill="#d8d2c4" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-36 -170 h22 M18 -170 h22 M-18 -128 q18 10 36 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
def amphora(x, y, s=1., rot=0.):
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})"><path d="M-30 -150 L30 -150 L26 -110 Q80 -60 60 30 Q40 110 0 150 Q-40 110 -60 30 Q-80 -60 -26 -110Z" fill="#c9683f" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-28 -130 Q-80 -120 -62 -50 M28 -130 Q80 -120 62 -50" stroke="{NAVY}" stroke-width="9" fill="none"/></g>'
def hull(x, y):  # broken ribs of the wreck
    s = f'<g transform="translate({x},{y})"><path d="M-430 60 Q-380 -40 -300 -60 L360 -60 Q420 -20 440 60Z" fill="{DWOOD}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    for i, rx in enumerate(range(-300, 361, 110)): s += f'<path d="M{rx} -50 Q{rx - 30} {-220 - (i % 3) * 60} {rx + 30} {-300 - (i % 2) * 90}" stroke="{WOOD}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M{rx} -50 Q{rx - 30} {-220 - (i % 3) * 60} {rx + 30} {-300 - (i % 2) * 90}" stroke="{NAVY}" stroke-width="6" fill="none" stroke-linecap="round" opacity=".35"/>'
    return s + '</g>'
def museum():
    s = grad("#f8ead0", "#ecd3a4")
    for x in (-30, 900): s += f'<rect x="{x}" y="560" width="210" height="860" fill="{MARBLE}" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<rect x="{x + 34 + i * 48}" y="600" width="14" height="800" fill="#d8d2c4"/>' for i in range(4)) + f'<rect x="{x - 26}" y="500" width="262" height="70" rx="12" fill="{MARBLE}" stroke="{NAVY}" stroke-width="9"/>'
    return s + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#b98f62"/><rect x="-200" y="1400" width="{W + 400}" height="14" fill="{NAVY}" opacity=".35"/>'
def lump(x, y, s=1., k=0., t=0.):  # the corroded lump; k>0 opens a crack with a gear inside
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-170 40 Q-200 -70 -110 -120 Q-20 -170 80 -130 Q190 -100 180 0 Q170 80 60 90 Q-80 100 -170 40Z" fill="#6f9a7e" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += f'<circle cx="-100" cy="-40" r="20" fill="#5a8068"/><circle cx="110" cy="10" r="26" fill="#8a6a44"/><circle cx="-20" cy="50" r="16" fill="#8a6a44"/><circle cx="60" cy="-90" r="14" fill="#5a8068"/>'
    if k > 0: g += f'<g transform="scale({back(k / .12):.3f})"><circle cx="0" cy="-30" r="96" fill="{INK}" stroke="{NAVY}" stroke-width="8"/>' + gear(0, -30, 78, 12, t * 60, GOLD, 7) + '</g>'
    return g + '</g>'
def clock(x, y, s=1., t=0.):
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-150" y="-110" width="300" height="220" rx="36" fill="{RED}" stroke="{NAVY}" stroke-width="10"/><rect x="-116" y="-76" width="232" height="152" rx="18" fill="{INK}" stroke="{NAVY}" stroke-width="8"/>' + (txt("12:00", 0, 34, 84, "#7dff9a", 0) if int(t * 3) % 2 == 0 else "") + f'<rect x="-110" y="110" width="40" height="30" fill="{NAVY}"/><rect x="70" y="110" width="40" height="30" fill="{NAVY}"/></g>'
def tower(x, y, k, t=0.):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({back(k / .12) * 1.22:.3f})"><rect x="-90" y="-420" width="180" height="420" fill="#b9a58a" stroke="{NAVY}" stroke-width="9"/><path d="M-110 -420 L0 -560 L110 -420Z" fill="#8a4a3a" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cy="-300" r="66" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/><path d="M0 -300 L0 -346 M0 -300 L{30 * math.cos(t * 3):.0f} {-300 + 30 * math.sin(t * 3):.0f}" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><rect x="-30" y="-110" width="60" height="110" rx="30" fill="{DWOOD}" stroke="{NAVY}" stroke-width="8"/></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def card(k, rows, y=620, h=560):
    if k <= 0: return ""
    sc = back(k / .12); s = f'<g transform="translate(540,{y}) scale({sc:.3f})"><rect x="-470" y="{-h / 2}" width="940" height="{h}" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
    y0 = -h / 2 + 130
    for i, (tx, c, sz) in enumerate(rows): s += txt(tx, 0, y0 + i * 112, fit(tx, sz, 860), c, 0)
    return s + '</g>'
def found(t, lk, e, moodb="shock"):  # the hook picture: two helmet divers on the seabed, one lifting the glowing gear find
    s = deep(t) + statue(545, 1520, .62, 8) + amphora(60, 1470, .7, -60)
    s += mech(540, 905 + 10 * math.sin(t * 2.4), 1.08 + .04 * math.sin(t * 5), t, 1.)
    return s + diver(235, 1620, 1.1, t, "up", "grin") + diver(845, 1620, 1.1, t + 1, "up", moodb, flip=True)
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += found(t, lk, e)
        s += txt("THESE DIVERS FOUND", 540, 290, fit("THESE DIVERS FOUND", 100, 940), "#fff", 24) + txt("AN ANCIENT", 540, 425, 124, GOLD, 24) + txt("COMPUTER", 540, 566, fit("COMPUTER", 140, 940), TEAL, 24)
        s += burst("WHOA!", 870, 730, lk - e[0], 135, "#ff7a3d", 62, 10) + stamp("TRUE STORY", 250, 715, lk - e[1], -8, 70, "#2fa36a")
    elif n == "storm":
        k1 = lk - e[2]; fl = 0 < k1 < .09 or .13 < k1 < .17
        s += grad("#262a57" if not fl else "#8f93c8", "#6d6796")
        s += "".join(f'<ellipse cx="{(cx + t * 60) % 1500 - 200:.0f}" cy="{cy}" rx="{rx}" ry="90" fill="#3a3d68" stroke="{NAVY}" stroke-width="8"/>' for cx, cy, rx in ((100, 720, 260), (560, 680, 300), (1000, 740, 260), (1350, 700, 240)))
        s += f'<path d="M560 1080 Q650 900 770 884 Q870 850 950 940 Q1050 970 1300 1080Z" fill="#59587c" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
        if fl: s += f'<polygon points="250,640 330,640 280,800 350,800 210,1040 260,850 200,850" fill="#fff6b0" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
        s += waves(t, ("#44709f", "#335a88", "#27466f"), 1080, boat(380, 1130, 1.05, t), 40, 3.6)
        s += "".join(f'<path d="M{(i * 97 + t * 500) % 1300 - 100:.0f} {(i * 173 + t * 1500) % 1500 + 200:.0f} l-18 60" stroke="#cfe3ff" stroke-width="5" opacity=".6" stroke-linecap="round"/>' for i in range(34))
        s += badge("1900", 540, 290, lk - e[0], "#fff", 84) + badge("GREEK SPONGE DIVERS", 540, 440, lk - e[1], GOLD, 58) + badge("ANTIKYTHERA", 730, 850, lk - e[3], "#fff", 44)
        if fl: s += f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="#fff" opacity=".25"/>'
    elif n == "wreck":
        s += deep(t, "#1f6fc4", "#0a2460", 1480, 10) + hull(540, 1480) + statue(250, 1500, .95, -8) + statue(840, 1520, .7, 12) + amphora(600, 1470, .8, 70)
        s += f'<g transform="translate(470,1500) rotate(-12)"><rect x="-22" y="-190" width="44" height="200" rx="20" fill="{BRONZE}" stroke="{NAVY}" stroke-width="8"/><circle cy="-200" r="30" fill="{BRONZE}" stroke="{NAVY}" stroke-width="8"/></g>'
        dy = 1250 - 760 * (1 - ease(cl(lk / .5)))
        s += diver(700, dy, .95, t, "wave" if lk < e[1] else "up", "shock" if lk > e[1] else "ok", flip=True)
        s += badge("BELOW THEM...", 540, 290, lk - e[0], "#fff", 64) + stamp("SHIPWRECK!", 540, 500, lk - e[1], -8, 120, RED) + badge("FULL OF STATUES", 540, 720, lk - e[2], GOLD, 60)
    elif n == "lump":
        k = lk - e[2]
        s += museum() + f'<rect x="330" y="1180" width="420" height="230" fill="{MARBLE}" stroke="{NAVY}" stroke-width="9"/><rect x="300" y="1130" width="480" height="60" rx="10" fill="{MARBLE}" stroke="{NAVY}" stroke-width="9"/>'
        s += lump(540, 1060, 1.15 + (.06 * math.sin(t * 20) if 0 < k < .1 else 0), k, t)
        s += gent(880, 1640, 1.12, t, "shock" if k > 0 else "ok", "point", flip=True, lean=-6 if k > 0 else 0, glass=True)
        s += badge("ONE CORRODED LUMP", 540, 290, lk - e[0], "#fff", 60) + badge("ATHENS MUSEUM", 540, 430, lk - e[1], GOLD, 60) + stamp("GEARS?!", 400, 740, lk - e[2], -10, 108, RED)
    elif n == "gears":
        s += grad("#2a1f5c", "#0f1030") + f'<circle cx="540" cy="1050" r="560" fill="#5b4bb0" opacity=".28"/>'
        s += gear(400, 1080, 250, 18, t * 30, BRONZE, 9) + gear(742, 842, 150, 10, -t * 54 + 9, GOLD, 9) + gear(770, 1290, 118, 8, -t * 67.5 + 4, VERD, 9) + gear(190, 1420, 96, 8, -t * 67.5 + 20, "#e0a050", 9)
        nn = int(round(30 * ease(cl((lk - e[0]) / .25)))); k = lk - e[0]
        if k > 0: s += f'<g transform="translate(540,330) scale({back(k / .12):.3f})">' + txt(f"{nn}", -210, 40, 230, GOLD, 30) + txt("BRONZE", 170, -40, 84, "#fff", 20) + txt("GEARS", 170, 70, 100, "#fff", 20) + '</g>'
        s += stamp("2,000 YEARS OLD", 540, 620, lk - e[1], -6, 96, "#2fa36a") + badge("ABOUT", 250, 520, lk - e[1], "#fff", 40)
    elif n == "does":
        s += grad("#c65f3a", "#84301f") + "".join(f'<path d="M{x} 1490 h60 v-60 h-120 v120 h180" stroke="{INK}" stroke-width="12" fill="none" opacity=".35"/>' for x in range(-60, 1200, 240))
        s += f'<rect x="210" y="640" width="660" height="760" rx="30" fill="{WOOD}" stroke="{NAVY}" stroke-width="10"/><circle cx="540" cy="960" r="262" fill="{BRONZE}" stroke="{NAVY}" stroke-width="10"/><circle cx="540" cy="960" r="214" fill="{CREAM}" stroke="{NAVY}" stroke-width="8"/>'
        s += "".join(f'<path d="M{540 + math.cos(i * math.pi / 6) * 190:.0f} {960 + math.sin(i * math.pi / 6) * 190:.0f} L{540 + math.cos(i * math.pi / 6) * 214:.0f} {960 + math.sin(i * math.pi / 6) * 214:.0f}" stroke="{NAVY}" stroke-width="8"/>' for i in range(12))
        a1 = t * 1.6; a2 = t * 4.2
        s += f'<path d="M540 960 L{540 + math.cos(a1) * 170:.0f} {960 + math.sin(a1) * 170:.0f}" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/><circle cx="{540 + math.cos(a1) * 170:.0f}" cy="{960 + math.sin(a1) * 170:.0f}" r="40" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>'
        s += f'<path d="M540 960 L{540 + math.cos(a2) * 110:.0f} {960 + math.sin(a2) * 110:.0f}" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><circle cx="{540 + math.cos(a2) * 110:.0f}" cy="{960 + math.sin(a2) * 110:.0f}" r="26" fill="#dfe6f2" stroke="{NAVY}" stroke-width="7"/><circle cx="540" cy="960" r="20" fill="{NAVY}"/>'
        s += f'<g transform="translate(900,1010) rotate({t * 240:.0f})"><rect x="-12" y="-70" width="24" height="70" rx="10" fill="{DBRONZE}" stroke="{NAVY}" stroke-width="7"/><circle cy="-78" r="22" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/></g>'
        k = lk - e[2]
        if k > 0:
            mv = ease(cl(k / .16)); s += f'<g transform="translate(540,1300) scale({back(k / .12):.3f})"><circle r="74" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/><circle cx="{150 - 150 * mv:.0f}" r="70" fill="{INK}" stroke="{NAVY}" stroke-width="8"/></g>'
        k3 = lk - e[3]
        if k3 > 0:
            s += f'<g transform="translate(540,1300) scale({back(k3 / .12):.3f})">' + "".join(f'<ellipse cx="{sg * (110 + 18 * math.sin(i * .6))}" cy="{60 - i * 34}" rx="44" ry="19" transform="rotate({sg * (-50 + i * 10)} {sg * 110} {60 - i * 34})" fill="#3fa04f" stroke="{NAVY}" stroke-width="6"/>' for sg in (-1, 1) for i in range(5)) + '</g>'
        s += badge("SUN + MOON", 540, 290, lk - e[0], GOLD, 66) + badge("ECLIPSES", 300, 440, k, "#fff", 60) + badge("OLYMPIC GAMES", 700, 560, k3, "#3fa04f", 54, "#fff")
    elif n == "gap":
        s += grad("#f4dfae", "#e6b56c") + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#c99a5a"/>'
        p = ease(cl((lk - e[1]) / .4)); s += f'<path d="M150 1330 H{150 + 780 * p:.0f}" stroke="{NAVY}" stroke-width="16" stroke-linecap="round" stroke-dasharray="4 34"/>'
        s += mech(310, 1030, 1.2, t, .6) + tower(850, 1400, lk - e[2], t)
        s += stamp("NOTHING LIKE IT", 540, 310, lk - e[0], -6, 86, RED)
        k = lk - e[1]
        if k > 0: s += f'<g transform="translate(540,590) scale({back(k / .12):.3f})">' + txt("FOR 1,000+ YEARS", 0, 0, fit("FOR 1,000+ YEARS", 120, 850), GOLD, 24) + '</g>'
    elif n == "share":
        s += museum() + f'<rect x="330" y="1300" width="420" height="110" fill="{MARBLE}" stroke="{NAVY}" stroke-width="9"/>' + clock(540, 1190, .9, t) + gent(170, 1640, .8, t, "grin", "point")
        s += card(lk - e[0], [("SEND THIS TO", NAVY, 84), ("SOMEONE WHO STILL", NAVY, 84), ("CAN'T SET", "#c8323c", 96), ("A CLOCK", "#c8323c", 96)])
    elif n == "ask":
        s += found(t, lk, e, "grin"); k = lk - e[0]
        if k > 0:
            s += badge("LUCK", 230, 760, k, "#ff7a3d", 60, "#fff") + badge("FATE", 850, 760, k, GOLD, 60)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("PURE LUCK", 0, -60, 124, "#fff", 24) + txt("OR FATE?", 0, 90, 140, GOLD, 24) + '</g>'
    return s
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
                act = a2 <= p < a2 + wlen(w); a2 += wlen(w); sp.append((w.upper().rstrip(",.:"), "#ffd23f" if act else "#fff"))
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1900)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def bouz(f, d, vol):  # double-course plucked string (two slightly detuned strings, metallic attack)
        m = int(d * SR); x = np.arange(m) / SR
        w = sum((np.sin(2 * np.pi * f * h * x) + np.sin(2 * np.pi * f * 1.006 * h * x)) / h ** 1.05 * np.exp(-x * (4 + h * 2.2)) for h in range(1, 9))
        return (w * np.minimum(1, x / .002) * vol).astype(np.float32)
    # Aegean island dance in 7/8 (3+2+2), 208 eighths per minute, A harmonic-minor colour: bouzouki melody, bass on 1, hand-drum on the 3+2+2 accents
    e8 = 60 / 208; sc = [220., 246.9, 261.6, 293.7, 329.6, 349.2, 415.3, 440., 493.9, 523.3]
    mel = [7, -1, 6, 7, -1, 8, 7,  5, -1, 4, 5, -1, 6, 4,  4, -1, 3, 2, -1, 3, 4,  2, -1, 1, 0, -1, -1, -1,
           0, -1, 2, 4, -1, 5, 4,  7, -1, 6, 5, -1, 4, 5,  4, -1, 2, 3, -1, 2, 1,  0, -1, -1, 0, -1, 4, -1]
    tt = 0; i = 0
    while tt < DUR:
        b = i % 7; m = int(.2 * SR); xx = np.arange(m) / SR
        if b == 0: add(mix, (np.sin(2 * np.pi * (70 * np.exp(-xx * 9) + 58) * xx) * np.exp(-xx * 13) * .36).astype(np.float32), tt); add(mix, bouz(110. if (i // 7) % 4 < 2 else 82.4, e8 * 5, .13), tt)
        if b in (3, 5): add(mix, (rng.standard_normal(m) * np.exp(-xx * 55) * .07 + np.sin(2 * np.pi * 190 * xx) * np.exp(-xx * 30) * .12).astype(np.float32), tt)
        k = mel[i % len(mel)]
        if k >= 0: add(mix, bouz(sc[k], e8 * 2.6, .075), tt); add(mix, bouz(sc[k], e8 * 1.2, .04), tt + e8 * .5)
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
