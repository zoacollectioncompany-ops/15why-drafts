#!/usr/bin/env python3
"""TH_20261215_S1 — the Red Flag Act: Britain's 1865 Locomotive Act put a man on foot with a red flag ahead of every road engine;
thirty years later it still caught the first motor cars (Walter Arnold, Kent, January 1896) until Parliament dropped it in 1896.
story_standard_v4: hook = person + odd act + object, "You see," twice, answer at the end, no CTA / question / loop.
Usage: python3 TH_20261215_S1_red-flag.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261215_S1_red-flag"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.32, "en-us"; SPD = {"hook": 1.42}
# (scene, beat, caption text)
LINES = [
 ("hook",   "hook",       "A man with a red flag walked ahead of every engine on Britain's roads."),
 ("doubt",  "doubt",      "It looked like a parade. It was the law."),
 ("act",    "stakes",     "You see, in 1865, Parliament passed a law for every engine that used the road."),
 ("crew",   "stakes",     "Each one needed a crew of three. And one of them had to walk sixty yards ahead, carrying a red flag."),
 ("speed",  "escalation", "The speed limit was four miles an hour in the country. And two in town. Slower than a stroll."),
 ("cars",   "escalation", "Thirty years later, motor cars arrived. Light. Quick. And stuck behind a man on foot."),
 ("arnold", "escalation", "In January 1896, Walter Arnold drove his Benz through a village in Kent. With nobody walking ahead."),
 ("chase",  "escalation", "The story goes he was doing eight miles an hour. And that a policeman chased him on a bicycle, for five miles."),
 ("court",  "escalation", "Walter was fined for speeding. In a two mile an hour zone. Britain's first speeding ticket."),
 ("turn",   "turn",       "But that same year, Parliament changed its mind. The walking man was abolished. And the limit jumped to fourteen miles an hour."),
 ("reveal", "reveal",     "You see, the red flag law was never meant for cars. It was written for heavy steam engines, back when the roads belonged to horses."),
 ("end",    "payoff",     "So that November, about thirty cars lined up in London to drive to Brighton. And before they set off, somebody took a red flag, and tore it in half."),
]
EV = {"hook": [.08, .55], "doubt": [.06, .55], "act": [.15, .32, .5, .78], "crew": [.1, .22, .5, .7, .92], "speed": [.08, .24, .62, .84],
      "cars": [.05, .3, .45, .56, .78], "arnold": [.05, .25, .6, .85], "chase": [.05, .3, .55, .88], "court": [.12, .45, .72, .9],
      "turn": [.08, .3, .54, .84], "reveal": [.05, .34, .48, .62, .86], "end": [.03, .13, .28, .68, .88]}
SAY = {"act": "You see, in eighteen sixty-five, Parliament passed a law for every engine that used the road.",
       "arnold": "In January eighteen ninety-six, Walter Arnold drove his Benz through a village in Kent. With nobody walking ahead.",
       "court": "Walter was fined for speeding. In a two mile an hour zone. Britain's first speeding ticket."}
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, bt, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPD.get(sc, SPEED), lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.0
for i, (sc, bt, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 100):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, beat=bt, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.07 if i < len(LINES) - 1 else .78)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
NAVY = "#1b1f3b"; SKIN = "#f2c9a0"; RED = "#d7383b"
KS = 1.
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def slam(k): return 0 if k <= 0 else (3.2 - 2.2 * ease(k / .09))
def txt(s, x, y, size, fill="#fff", sw=16, rot=0, anchor="middle"):
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
    b = f'x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="Poppins" font-weight="700" font-size="{size}"{tr}'
    return (f'<text {b} fill="none" stroke="{NAVY}" stroke-width="{sw}" stroke-linejoin="round">{s}</text>' if sw else "") + f'<text {b} fill="{fill}">{s}</text>'
def badge(s, x, y, k, fill="#ffd23f", size=64, tc=NAVY):
    if k <= 0: return ""
    k = k * KS
    w = len(s) * size * .66 + 80; sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-58" width="{w:.0f}" height="104" rx="52" fill="{fill}" stroke="{NAVY}" stroke-width="9"/><text y="20" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{tc}">{s}</text></g>'
def stamp(s, x, y, k, rot=-12, size=150, col="#e23b3b"):
    if k <= 0: return ""
    k = k * KS
    sc = slam(k); w = len(s) * size * .68 + 70
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})" opacity="{cl(k / .05):.2f}"><rect x="{-w/2:.0f}" y="{-size * .72:.0f}" width="{w:.0f}" height="{size * 1.3:.0f}" rx="24" fill="#fff" fill-opacity=".9" stroke="{col}" stroke-width="18"/><text y="{size * .3:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{s}</text></g>'
def burst(s, x, y, k, r=170, fill="#ff5d5d", size=88, rot=-8):
    if k <= 0: return ""
    k = k * KS
    sc = back(k / .1); pts = " ".join(f"{math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .74):.0f},{math.sin(i * math.pi / 9) * (r * .62 if i % 2 == 0 else r * .46):.0f}" for i in range(18))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="{size * .34:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#fff" stroke="{NAVY}" stroke-width="5" paint-order="stroke">{s}</text></g>'
def grad(c1, c2): return f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
# ---------- palette (new: "country road" — sky blue, hedge green, dust road, engine green + brass, flag red) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; FLAG = "#e02b2b"; FLAG2 = "#a81b22"; IRON = "#3d4a5c"; BRASS = "#e0a93b"; GRASS = "#8cc56a"; GRASS2 = "#6aa84f"
ROAD = "#d8c198"; ROAD2 = "#b39a70"; WOOD = "#b9793f"; WOOD2 = "#8a5528"; TEAL = "#1f8a8a"; MAROON = "#8c2f39"; PAVE = "#c9c2b4"; BRICK2 = "#96503a"
EGREEN = "#2f7d5b"; EGREEN2 = "#235f45"; PAPERC = "#fffaf0"; HORSE = "#9a6239"; STONE = "#dcc590"
def cloud(x, y, s=1.): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity=".92"><circle cx="-70" cy="10" r="50" fill="#fff"/><circle cx="0" cy="-20" r="72" fill="#fff"/><circle cx="80" cy="12" r="54" fill="#fff"/><rect x="-110" y="14" width="230" height="50" rx="25" fill="#fff"/></g>'
def floor(G, col=PAVE): return f'<rect x="-200" y="{G}" width="{W + 400}" height="1000" fill="{col}"/><rect x="-200" y="{G}" width="{W + 400}" height="18" fill="{NAVY}" opacity=".3"/>'
def rowhouses(G, h0=420, var=130, cols=("#b5654a", "#c98a5c", "#a9765e", "#b86a6a", "#d2a77a", "#9a6a58")):
    s = ""; x = -40; i = 0
    while x < 1120:
        w = 190 + (i * 37) % 60; h = h0 + (i * 71) % var; c = cols[i % len(cols)]
        s += f'<rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/><path d="M{x - 8} {G - h} L{x + w / 2} {G - h - 90} L{x + w + 8} {G - h}Z" fill="#5a4a5a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="{x + w - 60}" y="{G - h - 120}" width="34" height="80" fill="{BRICK2}" stroke="{NAVY}" stroke-width="6"/>'
        for r in range(int((h - 30) // 130)):
            for cx in range(2): s += f'<rect x="{x + 28 + cx * (w - 102)}" y="{G - h + 40 + r * 130}" width="46" height="74" rx="6" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/>'
        x += w; i += 1
    return s
def pop(k, d=.12): return 0 if k <= 0 else back(k * KS / d)
def bike(x, y, s=1., t=0., roll=0.):
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
    for wx in (-130, 130):
        g += f'<g transform="translate({wx},-92) rotate({roll:.0f})"><circle r="92" fill="none" stroke="{NAVY}" stroke-width="16"/><circle r="92" fill="none" stroke="#4a4a5e" stroke-width="7"/>' + "".join(f'<path d="M0 0 L{92 * math.cos(i * math.pi / 4):.0f} {92 * math.sin(i * math.pi / 4):.0f}" stroke="#8a93a8" stroke-width="4"/>' for i in range(8)) + f'<circle r="12" fill="{NAVY}"/></g>'
    g += f'<path d="M-130 -92 L-40 -230 L90 -230 L20 -92 L-130 -92 M-40 -230 L20 -92 M90 -230 L130 -92 M90 -230 L76 -276" stroke="{NAVY}" stroke-width="20" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="M-130 -92 L-40 -230 L90 -230 L20 -92 L-130 -92 M-40 -230 L20 -92 M90 -230 L130 -92 M90 -230 L76 -276" stroke="{TEAL}" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    return g + f'<path d="M46 -284 H112" stroke="{NAVY}" stroke-width="16" stroke-linecap="round"/><path d="M-78 -244 H-10" stroke="{NAVY}" stroke-width="24" stroke-linecap="round"/><path d="M-40 -230 V-244" stroke="{NAVY}" stroke-width="12"/><circle cx="20" cy="-92" r="20" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/></g>'
def country(t, G=1500, sp=30.):
    s = grad("#9fd8f0", "#eaf6d8") + cloud((t * 18 + 160) % 1500 - 200, 380, .7) + cloud((t * 11 + 900) % 1500 - 200, 560, .5)
    s += f'<ellipse cx="200" cy="{G + 60}" rx="620" ry="330" fill="{GRASS2}"/><ellipse cx="900" cy="{G + 80}" rx="640" ry="400" fill="{GRASS}"/>'
    for i in range(6):
        x = ((i * 260 - t * sp) % 1560) - 240
        s += f'<rect x="{x - 12:.0f}" y="{G - 150}" width="24" height="150" fill="{WOOD2}" stroke="{NAVY}" stroke-width="6"/><circle cx="{x:.0f}" cy="{G - 190}" r="{70 + (i * 17) % 30}" fill="#4f9a4a" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<rect x="-200" y="{G}" width="1480" height="1000" fill="{ROAD}"/><rect x="-200" y="{G}" width="1480" height="16" fill="{NAVY}" opacity=".3"/>'
    for i in range(8):
        x = ((i * 200 - t * sp * 2) % 1600) - 260
        s += f'<path d="M{x:.0f} {G + 70} h90" stroke="{ROAD2}" stroke-width="8" stroke-linecap="round"/>'
    return s
def town(t, G=1500): return grad("#b9dbe8", "#f3e6c8") + cloud((t * 14 + 300) % 1500 - 200, 400, .6) + rowhouses(G, 540, 150) + floor(G) + "".join(f'<path d="M{i * 190 - 80} {G + 50} h110" stroke="#aaa294" stroke-width="7" stroke-linecap="round"/>' for i in range(8))
def parliament(G=1500, sky=("#f6d9a0", "#f3b98a")):
    s = grad(*sky) + f'<rect x="-40" y="{G - 430}" width="800" height="430" fill="{STONE}" stroke="{NAVY}" stroke-width="10"/>'
    s += "".join(f'<path d="M{i * 100 - 30} {G - 430} l25 -90 l25 90Z" fill="{STONE}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>' for i in range(8))
    s += "".join(f'<rect x="{i * 100 - 16}" y="{G - 350}" width="46" height="230" rx="23" fill="#8a6a4a" stroke="{NAVY}" stroke-width="7"/>' for i in range(8))
    s += f'<rect x="770" y="{G - 960}" width="220" height="960" fill="{STONE}" stroke="{NAVY}" stroke-width="10"/><path d="M756 {G - 960} L880 {G - 1210} L1004 {G - 960}Z" fill="#5a6a7a" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    s += f'<circle cx="880" cy="{G - 800}" r="82" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/><path d="M880 {G - 800} v-56 M880 {G - 800} h38" stroke="{NAVY}" stroke-width="10" stroke-linecap="round"/>'
    s += "".join(f'<rect x="{800 + i * 56}" y="{G - 640}" width="30" height="{520}" rx="12" fill="#8a6a4a" opacity=".55"/>' for i in range(3))
    return s + floor(G, "#b9a88a")
def wheel(cx, cy, r, rot, col=FLAG2, n=8, sw=14):
    g = f'<g transform="translate({cx},{cy}) rotate({rot:.0f})"><circle r="{r}" fill="none" stroke="{NAVY}" stroke-width="{sw + 12}"/><circle r="{r}" fill="none" stroke="{col}" stroke-width="{sw}"/>'
    g += "".join(f'<path d="M0 0 L{r * math.cos(i * 2 * math.pi / n):.0f} {r * math.sin(i * 2 * math.pi / n):.0f}" stroke="{col}" stroke-width="{sw * .6:.0f}"/>' for i in range(n))
    return g + f'<circle r="{r * .2:.0f}" fill="{BRASS}" stroke="{NAVY}" stroke-width="6"/></g>'
def head(x, y, s, col="#5a4a3a", mood="ok"):
    m = f'<path d="M-16 26 q16 12 32 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/>' if mood == "ok" else f'<path d="M-16 32 q16 -12 32 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-56" y="70" width="112" height="120" rx="30" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle r="74" fill="{SKIN}" stroke="{NAVY}" stroke-width="8"/><circle cx="-22" cy="-6" r="8" fill="{NAVY}"/><circle cx="30" cy="-6" r="8" fill="{NAVY}"/>{m}<path d="M-74 -30 Q-64 -96 0 -96 Q68 -96 78 -36Z" fill="{col}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M50 -36 H122" stroke="{NAVY}" stroke-width="15" stroke-linecap="round"/></g>'
def engine(x, yb, s=1., t=0., roll=0., crew=2, puff=True):
    g = f'<g transform="translate({x:.1f},{yb + 3 * math.sin(t * 14):.1f}) scale({s})">'
    if puff:
        for i in range(4):
            u = (t * .6 + i * .25) % 1
            g += f'<circle cx="{250 - 110 * u:.0f}" cy="{-690 - 280 * u:.0f}" r="{34 + 64 * u:.0f}" fill="#fff" opacity="{.9 * (1 - u):.2f}"/>'
    if crew >= 1: g += head(-250, -500, .8, "#6b5a48")
    if crew >= 2: g += head(-110, -500, .8, "#4a5a78")
    g += f'<path d="M-326 -620 V-380 M-36 -620 V-420" stroke="{NAVY}" stroke-width="14"/><rect x="-356" y="-652" width="360" height="34" rx="12" fill="{FLAG2}" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<rect x="220" y="-650" width="64" height="240" fill="{IRON}" stroke="{NAVY}" stroke-width="10"/><rect x="202" y="-676" width="100" height="36" rx="10" fill="{BRASS}" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<rect x="-130" y="-440" width="470" height="200" rx="96" fill="{EGREEN}" stroke="{NAVY}" stroke-width="11"/>' + "".join(f'<path d="M{bx} -438 V-242" stroke="{BRASS}" stroke-width="12"/>' for bx in (-20, 110, 240))
    g += f'<rect x="-350" y="-430" width="240" height="290" rx="18" fill="{EGREEN2}" stroke="{NAVY}" stroke-width="11"/><rect x="-318" y="-398" width="176" height="74" rx="10" fill="{EGREEN}" stroke="{BRASS}" stroke-width="7"/>'
    g += f'<circle cx="80" cy="-470" r="26" fill="{BRASS}" stroke="{NAVY}" stroke-width="8"/>' + wheel(-40, -410, 72, roll * 3, BRASS, 6, 8)
    return g + wheel(-220, -152, 152, roll, FLAG2, 10, 18) + wheel(236, -92, 92, roll * 1.65, FLAG2, 8, 14) + '</g>'
def car(x, yb, s=1., t=0., roll=0., col="#7a2f3a", rider=None):
    g = f'<g transform="translate({x:.1f},{yb + 4 * math.sin(t * 20):.1f}) scale({s})">'
    g += f'<rect x="-250" y="-350" width="56" height="130" rx="14" fill="{WOOD2}" stroke="{NAVY}" stroke-width="9"/>'
    if rider: g += gent(-96, -120, .8, t, rider[0], rider[1], arm="hold")
    g += f'<path d="M120 -226 L100 -330 h-56" stroke="{NAVY}" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    g += f'<path d="M-250 -150 H200 Q240 -150 242 -196 L246 -236 H60 V-262 H-250Z" fill="{col}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><path d="M-230 -178 H210" stroke="{GOLD}" stroke-width="7"/>'
    g += f'<rect x="-256" y="-286" width="270" height="44" rx="18" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/><circle cx="232" cy="-262" r="24" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>'
    return g + wheel(-140, -104, 104, roll, "#e6d6ad", 10, 10) + wheel(168, -78, 78, roll * 1.33, "#e6d6ad", 8, 9) + '</g>'
def horse(x, yb, s=1., t=0., rear=0., flip=False, col=HORSE):
    g = f'<g transform="translate({x:.1f},{yb:.1f}) scale({-s if flip else s:.3f},{s:.3f}) rotate({-rear:.1f} -130 0)">'
    g += f'<path d="M-196 -330 Q-280 -300 -262 -150" stroke="{NAVY}" stroke-width="34" fill="none" stroke-linecap="round"/><path d="M-196 -330 Q-280 -300 -262 -150" stroke="#3a2a22" stroke-width="18" fill="none" stroke-linecap="round"/>'
    for j, lx in enumerate((-160, -110, 84, 134)):
        kick = (-50 * rear / 30 if lx > 0 else 0) + (10 * math.sin(t * 9 + j * 1.6) if rear == 0 else 0)
        g += f'<g transform="translate({lx},-230) rotate({kick:.0f})"><rect x="-18" y="0" width="36" height="230" rx="14" fill="{col}" stroke="{NAVY}" stroke-width="8"/><rect x="-22" y="200" width="44" height="34" rx="8" fill="#3a2a22" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<ellipse cx="-10" cy="-300" rx="205" ry="108" fill="{col}" stroke="{NAVY}" stroke-width="10"/><path d="M110 -360 L226 -540 L296 -480 L196 -262Z" fill="{col}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += f'<path d="M120 -372 L226 -540" stroke="#3a2a22" stroke-width="26" stroke-linecap="round"/><ellipse cx="290" cy="-520" rx="96" ry="54" transform="rotate(24 290 -520)" fill="{col}" stroke="{NAVY}" stroke-width="10"/>'
    g += f'<path d="M224 -566 l-6 -56 l44 34Z" fill="{col}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><circle cx="286" cy="-540" r="{16 if rear else 10}" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="288" cy="-540" r="7" fill="{NAVY}"/><circle cx="356" cy="-488" r="8" fill="{NAVY}"/>'
    return g + '</g>'
def sign(x, yb, top, big, k, s=1., col=CREAM):
    if k <= 0: return ""
    return f'<g transform="translate({x},{yb}) scale({pop(k) * s:.3f})"><rect x="-14" y="-330" width="28" height="330" fill="{WOOD2}" stroke="{NAVY}" stroke-width="8"/><rect x="-200" y="-570" width="400" height="260" rx="24" fill="{col}" stroke="{NAVY}" stroke-width="11"/><text y="-498" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="46" fill="{MAROON}">{top}</text><text y="-372" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="118" fill="{NAVY}">{big}</text></g>'
def sheet(x, y, w, h, k, lines_, rot=-4., col=PAPERC):
    if k <= 0: return ""
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({pop(k):.3f})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="14" fill="{col}" stroke="{NAVY}" stroke-width="10"/>'
    for (tx, yy, sz, c) in lines_: g += f'<text y="{yy}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{sz}" fill="{c}">{tx}</text>'
    return g + '</g>'
def flagcloth(t, w=190, h=132, y0=232):
    a = 24 * math.sin(t * 9)
    return f'<path d="M0 {y0} q{w / 4:.0f} {a:.0f} {w / 2:.0f} 0 t{w / 2:.0f} 0 v{h} q{-w / 4:.0f} {-a:.0f} {-w / 2:.0f} 0 t{-w / 2:.0f} 0Z" fill="{FLAG}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
def bigflag(x, y, k, tear=0., t=0.):
    if k <= 0: return ""
    u = ease(tear / .07); ap = 110 * u; ro = 16 * u; a = 14 * math.sin(t * 7) * (1 - u)
    zl = "L0 -170 L-26 -120 L22 -70 L-22 -14 L24 40 L-20 96 L10 170"; zr = "L10 170 L-20 96 L24 40 L-22 -14 L22 -70 L-26 -120 L0 -170"
    g = f'<g transform="translate({x},{y}) scale({pop(k):.3f})">'
    g += f'<g transform="translate({-ap:.0f},{30 * u:.0f}) rotate({-ro:.1f})"><path d="M-300 {-170 + a:.0f} {zl} L-300 {170 + a:.0f}Z" fill="{FLAG}" stroke="{NAVY}" stroke-width="12" stroke-linejoin="round"/><rect x="-326" y="-210" width="26" height="520" rx="10" fill="{WOOD2}" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate({ap:.0f},{50 * u:.0f}) rotate({ro:.1f})"><path d="M300 {-170 - a:.0f} L0 -170 {zr[9:]} L300 {170 - a:.0f}Z" fill="{FLAG}" stroke="{NAVY}" stroke-width="12" stroke-linejoin="round"/></g>'
    return g + '</g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "hips": (38, -38), "wave": (14, -162), "both": (50, -62)}
KINDS = {"flag": ("#3f6fb0", "#3d3d55", "#5a3a26", "cap"), "arnold": ("#c9a05a", "#4a3a2a", "#5a3a26", "cap"), "cop": ("#1f2a55", "#1b2448", "#3a2a22", "helmet"),
         "mp": ("#2b2f45", "#3d3d55", "#c9c9d2", "top"), "judge": ("#8c2f39", "#2b2f45", "#eeeeee", "wig"), "stroll": ("#7a4a6a", "#3d3d55", "#5a3a26", "bowler")}
def gent(x, y, s=1., t=0., kind="flag", mood="ok", flip=False, arm="down", rot=0., prop=None, walk=False):
    col, col2, hair, hd = KINDS[kind]
    if walk: y -= 12 * abs(math.sin(t * 7)); rot += 3 * math.sin(t * 7)
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for j, sg in enumerate((1, -1)):
        lr = 15 * math.sin(t * 7 + j * math.pi) if walk else 0
        g += f'<g transform="translate({sg * 34},-110) rotate({lr:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    if kind not in ("cop",): g += f'<path d="M-82 -170 L-100 -44 L-22 -62 L0 -120 L22 -62 L100 -44 L82 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if kind == "cop": g += "".join(f'<circle cx="0" cy="{-262 + i * 40}" r="8" fill="#dfe6f2" stroke="{NAVY}" stroke-width="3"/>' for i in range(3)) + f'<rect x="-82" y="-150" width="164" height="24" fill="#111" stroke="{NAVY}" stroke-width="6"/><rect x="-16" y="-154" width="32" height="32" rx="6" fill="#dfe6f2" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "judge": g += f'<path d="M-26 -300 L-18 -210 L0 -226 L18 -210 L26 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else: g += f'<path d="M-40 -300 L0 -190 L40 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-30 -282 L0 -268 L30 -282 L30 -252 L0 -266 L-30 -252Z" fill="{FLAG if kind == "flag" else "#2a2f4a"}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' + "".join(f'<circle cx="0" cy="{-170 + i * 30}" r="7" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(2))
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 9) * 16
    def one(sg, ar):
        ex = ""
        if sg == 1 and prop == "flag": ex = f'<path d="M0 60 V372" stroke="{NAVY}" stroke-width="22" stroke-linecap="round"/><path d="M0 60 V372" stroke="{WOOD}" stroke-width="10" stroke-linecap="round"/>' + flagcloth(t)
        if sg == 1 and prop == "gavel": ex = f'<path d="M0 80 V230" stroke="{NAVY}" stroke-width="20" stroke-linecap="round"/><path d="M0 80 V230" stroke="{WOOD}" stroke-width="9" stroke-linecap="round"/><rect x="-60" y="210" width="120" height="64" rx="14" fill="{WOOD2}" stroke="{NAVY}" stroke-width="8"/>'
        return f'<g transform="translate({sg * 86},-270) rotate({ar:.1f})">{ex}<rect x="-17" y="-14" width="34" height="104" rx="17" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += one(-1, la) + one(1, ra)
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if hd != "wig": g += "".join(f'<ellipse cx="{sg * 80}" cy="-348" rx="22" ry="40" fill="{hair}" stroke="{NAVY}" stroke-width="7"/>' for sg in (-1, 1))
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-322" rx="18" ry="22" fill="{NAVY}"/>'
    elif mood == "ugh":
        g += f'<path d="M-50 -408 L-22 -392 L-50 -376 M54 -408 L26 -392 L54 -376" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M-22 -318 q24 -16 48 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -338 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "stern":
        g += f'<path d="M-54 -416 L-16 -402 M58 -416 L20 -402" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><circle cx="-30" cy="-384" r="9" fill="{NAVY}"/><circle cx="34" cy="-384" r="9" fill="{NAVY}"/><path d="M-22 -322 h48" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-332 if mood == "ok" else -320} q28 {24 if mood == "ok" else -16} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if kind in ("flag", "cop", "mp"): g += f'<path d="M2 -352 q-26 -22 -50 4 q26 16 50 2 q24 14 50 -2 q-24 -26 -50 -4Z" fill="{hair}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    if hd == "cap": g += f'<path d="M-94 -418 Q-86 -500 0 -500 Q88 -500 98 -424Z" fill="#6b5a48" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M60 -424 H150" stroke="{NAVY}" stroke-width="20" stroke-linecap="round"/>'
    elif hd == "top": g += f'<rect x="-72" y="-610" width="144" height="160" rx="8" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/><rect x="-72" y="-492" width="144" height="26" fill="{MAROON}" stroke="{NAVY}" stroke-width="5"/><path d="M-124 -450 H124" stroke="{NAVY}" stroke-width="24" stroke-linecap="round"/>'
    elif hd == "helmet": g += f'<path d="M-92 -428 Q-88 -566 0 -576 Q88 -566 92 -428Z" fill="#1f2a55" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cx="0" cy="-590" r="15" fill="#dfe6f2" stroke="{NAVY}" stroke-width="5"/><path d="M-108 -426 H112" stroke="{NAVY}" stroke-width="20" stroke-linecap="round"/><path d="M0 -520 l20 34 l-20 34 l-20 -34Z" fill="#dfe6f2" stroke="{NAVY}" stroke-width="5"/>'
    elif hd == "wig": g += "".join(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#f1f1f1" stroke="{NAVY}" stroke-width="7"/>' for cx, cy in ((-92, -330), (-98, -390), (-70, -446), (-24, -474), (24, -474), (70, -446), (98, -390), (92, -330)))
    else: g += f'<path d="M-78 -430 Q-84 -542 0 -546 Q84 -542 78 -430Z" fill="#2b2f45" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-124 -428 Q0 -400 124 -428" stroke="{NAVY}" stroke-width="26" fill="none" stroke-linecap="round"/>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def rays(t, c1, c2, cy=1000):
    return grad(c1, c2) + "".join(f'<path d="M540 {cy} L{540 + 1600 * math.cos(i * math.pi / 8 + t * .25):.0f} {cy + 1600 * math.sin(i * math.pi / 8 + t * .25):.0f} L{540 + 1600 * math.cos(i * math.pi / 8 + .2 + t * .25):.0f} {cy + 1600 * math.sin(i * math.pi / 8 + .2 + t * .25):.0f}Z" fill="#fff" opacity=".13"/>' for i in range(16))
def scene(l, t):
    global KS
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""; KS = max(1., (l["end"] - l["start"]) / 3.6)
    K = [lk - x for x in e]
    if n == "hook":
        s += country(t, 1500, 46) + engine(330, 1600, .68, t, t * 50, 2)
        s += gent(700, 1650, 1.34, t, "flag", "ok", arm="wave", prop="flag", walk=True)
        s += burst("MAKE WAY!", 330, 900, K[0], 190, FLAG, 52, -6) + stamp("TRUE STORY", 330, 720, K[1], -6, 60, "#e23b3b")
    elif n == "doubt":
        s += rays(t, "#f7cf7a", "#f0a35c") + gent(520, 1640, 1.62, t, "flag", "grin" if K[1] <= 0 else "ok", arm="wave", prop="flag", walk=True)
        if K[1] <= 0: s += stamp("A PARADE?", 540, 430, K[0], -8, 130, "#e23b3b")
        else: s += stamp("THE LAW", 540, 430, K[1], -5, 160, TEAL)
    elif n == "act":
        s += parliament(1500) + gent(250, 1650, 1.25, t, "mp", "stern", arm="point" if K[2] > 0 else "hips")
        s += badge("1865", 400, 330, K[0], GOLD, 92) + badge("PARLIAMENT", 380, 500, K[1], "#fff", 60)
        s += sheet(650, 1130, 470, 560, K[2], [("LOCOMOTIVE", -180, 62, NAVY), ("ACT", -100, 84, FLAG), ("for every", -20, 46, "#5a5a6a"), ("ROAD ENGINE", 44, 58, NAVY)], 5)
        if K[3] > 0: s += f'<g transform="translate(640,1330) rotate(5) scale({pop(K[3]) * .28:.3f})">' + engine(0, 230, 1., t, t * 40, 0, False) + '</g>'
    elif n == "crew":
        s += country(t, 1500, 20) + engine(270, 1600, .66, t, t * 30, 2) + gent(870, 1620, 1.02, t, "flag", "ok", arm="wave" if K[2] > 0 else "down", prop="flag", walk=True)
        s += badge("CREW OF 3", 540, 320, K[0], GOLD, 96)
        for i, (bx, by) in enumerate(((104, 1130), (196, 1060), (870, 1000))):
            kk = K[1] - i * .05
            if kk > 0: s += f'<g transform="translate({bx},{by}) scale({pop(kk):.3f})"><circle r="52" fill="{FLAG if i == 2 else "#fff"}" stroke="{NAVY}" stroke-width="9"/><text y="24" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="66" fill="{"#fff" if i == 2 else NAVY}">{i + 1}</text></g>'
        if K[3] > 0:
            u = ease(K[3] * KS / .1); x1 = 470 + (800 - 470) * u
            s += f'<path d="M470 800 H{x1:.0f}" stroke="{NAVY}" stroke-width="12" stroke-dasharray="26 16"/><path d="M470 770 V830 M{x1:.0f} 770 V830" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/>' + badge("60 YARDS AHEAD", 620, 690, K[3], "#fff", 60)
        s += burst("RED FLAG", 800, 500, K[4], 170, FLAG, 50, 6)
    elif n == "speed":
        if K[2] <= 0:
            s += country(t, 1500, 14) + engine(380, 1600, .8, t, t * 22, 2) + badge("SPEED LIMIT", 540, 320, K[0], "#fff", 70)
            s += sign(770, 1580, "COUNTRY", "4 MPH", K[1], 1.02)
        else:
            sx = -200 + 1500 * cl(K[3] * KS / .5) if K[3] > 0 else -400
            s += town(t) + engine(380, 1600, .8, t, t * 12, 2) + sign(770, 1580, "IN TOWN", "2 MPH", K[2], 1.02, GOLD)
            s += gent(sx, 1690, 1.15, t * 1.6, "stroll", "grin", arm="down", walk=True) + stamp("SLOWER THAN A STROLL", 540, 420, K[3], -4, 48, "#e23b3b")
    elif n == "cars":
        cx = -400 + 720 * ease(K[1] * KS / .14) if K[1] > 0 else -500
        s += town(t) + badge("30 YEARS LATER", 540, 320, K[0], GOLD, 80)
        s += gent(830, 1640, 1.12, t * .6, "flag", "ok", arm="down", walk=True) + car(cx, 1620, .92, t, t * 30, rider=("arnold", "ugh" if K[4] > 0 else "ok"))
        s += badge("LIGHT", 300, 520, K[2], "#fff", 76) + badge("QUICK", 700, 520, K[3], "#fff", 76) + stamp("STUCK", 500, 800, K[4], -8, 150, "#e23b3b")
    elif n == "arnold":
        cx = 240 + 330 * ease(lk)
        s += country(t, 1500, 200) + "".join(f'<path d="M{cx - 330 - i * 70:.0f} {1300 + i * 70} h-{120 + i * 40}" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".8"/>' for i in range(3))
        s += car(cx, 1620, 1.05, t, t * 420, rider=("arnold", "grin"))
        s += badge("JANUARY 1896", 540, 320, K[0], GOLD, 84) + badge("WALTER ARNOLD", 540, 480, K[1], "#fff", 66) + badge("A VILLAGE IN KENT", 540, 640, K[2], CREAM, 58)
        if K[3] > 0: s += f'<g opacity=".28">' + gent(930, 1640, 1.05, t, "flag", "ok", arm="down") + '</g>' + stamp("NOBODY AHEAD", 540, 860, K[3], -6, 80, "#e23b3b")
    elif n == "chase":
        px = -400 + 660 * ease(K[2] * KS / .16) if K[2] > 0 else -500
        s += country(t, 1500, 320) + car(790, 1600, .86, t, t * 520, rider=("arnold", "shock" if K[2] > 0 else "grin"))
        s += gent(px, 1440, .9, t, "cop", "stern", arm="point", rot=10) + bike(px + 10, 1640, .95, t, t * 520)
        s += badge("THE STORY GOES…", 540, 320, K[0], "#fff", 60)
        if K[1] > 0 and K[3] <= 0: s += f'<g transform="translate(540,560) scale({pop(K[1]):.3f})">' + txt("8 MPH", 0, 0, 170, GOLD, 30) + '</g>'
        if K[2] > 0 and K[3] <= 0: s += burst("STOP!", 300, 860, K[2], 170, "#3f6fb0", 70, -8)
        if K[3] > 0: s += f'<g transform="translate(540,560) scale({pop(K[3]):.3f})">' + txt("5 MILES", 0, 0, 160, GOLD, 30) + '</g>' + badge("ON A BICYCLE", 540, 730, K[3], "#fff", 60)
    elif n == "court":
        hit = max(0., 1 - abs(K[0]) / .05)
        s += grad("#c9a877", "#a9825a") + "".join(f'<rect x="{i * 230 - 40}" y="300" width="180" height="760" rx="10" fill="#8a5a3c" stroke="{NAVY}" stroke-width="7" opacity=".6"/>' for i in range(5)) + floor(1480, "#6f4a34")
        s += gent(560, 1130, 1.2, t, "judge", "stern", arm="up" if K[0] < -.02 else "point", prop="gavel") + f'<rect x="180" y="1040" width="760" height="330" rx="16" fill="{WOOD}" stroke="{NAVY}" stroke-width="12"/><rect x="150" y="1000" width="820" height="60" rx="14" fill="{WOOD2}" stroke="{NAVY}" stroke-width="10"/>'
        s += gent(260, 1720, 1.3, t, "arnold", "ugh" if K[0] > 0 else "ok", arm="hips") + stamp("FINED", 310, 440 + 10 * hit, K[0], -8, 120, "#e23b3b")
        s += badge("2 MPH ZONE", 800, 410, K[1], GOLD, 60)
        if K[2] > 0: s += sheet(660, 1230, 520, 250, K[2], [("BRITAIN'S FIRST", -40, 54, MAROON), ("SPEEDING TICKET", 50, 58, NAVY)], -4)
    elif n == "turn":
        s += parliament(1500, ("#a9d8f0", "#eaf3d8")) + badge("SAME YEAR: 1896", 540, 320, K[0], GOLD, 76)
        if K[2] <= 0: s += gent(300, 1650, 1.25, t, "mp", "ok", arm="up" if K[1] > 0 else "hips") + burst("NEW LAW!", 330, 760, K[1], 190, TEAL, 62, -6)
        else:
            wx = 300 - 700 * ease((K[2] - .1) * KS / .3) if K[3] <= 0 else -500
            s += gent(wx, 1650, 1.25, t, "flag", "sad", arm="down", walk=K[2] > .1) + (stamp("ABOLISHED", 420, 820, K[2], -8, 110, "#e23b3b") if K[3] <= 0 else "")
        if K[3] > 0:
            s += car(-300 + 1700 * cl(K[3] * KS / .5) ** .8, 1640, 1., t, t * 600, rider=("arnold", "grin"))
            s += f'<g transform="translate(470,700) scale({pop(K[3]):.3f})">' + txt("14 MPH", 0, 0, 190, GOLD, 32) + '</g>' + badge("NEW LIMIT", 470, 480, K[3], "#fff", 64)
    elif n == "reveal":
        if K[2] <= 0:
            s += rays(t, "#f3e2b8", "#e2c48a") + sheet(540, 560, 620, 330, K[0], [("THE RED FLAG", -40, 70, FLAG), ("LAW", 60, 90, NAVY)], -3)
            s += car(540, 1640, 1.25, t, 0, rider=("arnold", "ok")) + stamp("NOT FOR CARS", 540, 870, K[1], -8, 96, "#e23b3b")
        else:
            rr = 22 * ease(K[4] * KS / .1) if K[4] > 0 else 0
            s += country(t, 1500, 0) + engine(290, 1600, .62, t, t * 30, 2) + horse(880, 1620, .7, t, rr, True)
            s += badge("WRITTEN FOR", 540, 320, K[2], "#fff", 62) + badge("HEAVY STEAM ENGINES", 540, 470, K[3], GOLD, 64)
            s += burst("NEIGH!", 760, 800, K[4], 160, "#f08a24", 62, 8)
    elif n == "end":
        go = 500 * ease((K[4] - .06) * KS / .5) if K[4] > .06 else 0
        s += town(t) + car(220 + go, 1500, .5, t, t * 30 + go, "#2f5d8a", ("stroll", "grin")) + car(560 + go, 1500, .5, t, t * 30 + go, "#2f7d5b", ("mp", "grin")) + car(900 + go, 1500, .5, t, t * 30 + go, "#b9793f", ("stroll", "ok")) + car(520 + go, 1700, .86, t, t * 30 + go, "#7a2f3a", ("arnold", "grin"))
        if K[3] <= 0: s += badge("NOVEMBER 14, 1896", 540, 320, K[0], GOLD, 70) + badge("ABOUT 30 CARS", 540, 470, K[1], "#fff", 72) + badge("LONDON TO BRIGHTON", 540, 620, K[2], CREAM, 62)
        else:
            s += bigflag(560, 560, K[3], K[4], t)
            if K[4] > 0: s += burst("RIP!", 560, 560, K[4] if K[4] < .09 else 0, 200, GOLD, 90, -6) + stamp("NO MORE RED FLAG", 540, 980, K[4] - .05, -5, 70, "#e23b3b")
    return s
try:
    from PIL import ImageFont
    _fp = subprocess.run(["fc-match", "-f", "%{file}", "Poppins:bold"], capture_output=True, text=True).stdout.strip(); _F = ImageFont.truetype(_fp, 92) if "Poppins" in _fp else None
except Exception: _F = None
def tw(w): return _F.getlength(w) if _F else len(w) * 92 * .655
def wlen(w): return 20 if w[0].isdigit() else len(w)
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
                act = a2 <= p < a2 + wlen(w); a2 += wlen(w); sp.append((w.upper().strip(",.:\""), "#ffd23f" if act else "#fff"))
            sc = 1 + .14 * (1 - ease((p - g0) / tot * (l["end"] - l["start"]) / .08))
            ws_ = [tw(w) for w, _ in sp]; totw = sum(ws_) + 34 * (len(sp) - 1); x0 = -totw / 2; o = ""
            for (w, c_), ww in zip(sp, ws_): o += txt(w, x0 + ww / 2, 0, 92, c_, 24); x0 += ww + 34
            return f'<g transform="translate(540,1660) scale({sc * min(1, 880 / totw):.3f})">{o}</g>'
        acc += n
    return ""
def frame_svg(t):
    l = cur(t); tl = t - l["s0"]; first = l["s0"] == 0
    z = 1.04 + (0 if first else .16 * (1 - ease(tl / .16))) + .05 * (tl / (l["s1"] - l["s0"]))
    dx = dy = 0.
    for it in IMP:
        d = t - it
        if 0 <= d < .35: a = 22 * math.exp(-d * 11); dx += a * math.sin(d * 95); dy += a * math.cos(d * 80); z += .04 * math.exp(-d * 12)
    slide = 0 if first else (1 - ease(tl / .14)) * 260
    fl = "" if first or tl > .1 else f'<rect width="{W}" height="{H}" fill="#fff" opacity="{.55 * (1 - tl / .1):.2f}"/>'
    bar = f'<rect x="0" y="0" width="{W * t / DUR:.0f}" height="12" fill="#ffd23f"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{NAVY}"/><g transform="translate({540 + dx + slide:.1f},{1000 + dy:.1f}) scale({z:.4f}) translate(-540,-1080)">{scene(l, t)}</g>{fl}{caption(l, t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1865)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def chug(f, d, vol):  # low reedy bass, like an engine ticking over
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x) + .25 * np.sin(6 * np.pi * f * x) + .12 * np.sin(8 * np.pi * f * x)
        return (w * np.minimum(1, x / .008) * np.exp(-x * 9.0) * vol).astype(np.float32)
    def pizz(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = sum(np.sin(2 * np.pi * f * h * x) / h * np.exp(-x * (11 + 4 * h)) for h in (1, 2, 3))
        return (w * np.minimum(1, x / .003) * vol).astype(np.float32)
    def glock(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 14) + .2 * np.sin(2 * np.pi * f * 5.4 * x) * np.exp(-x * 22)
        return (w * np.minimum(1, x / .002) * np.exp(-x * 5.5) * vol).astype(np.float32)
    # steam-engine march: D major, 2/4 at 126 bpm, chugging bass on every eighth, pizzicato off-beats, glockenspiel tune
    q = 60 / 126; e8 = q / 2
    prog = [(73.42, (293.66, 369.99, 440.0)), (61.74, (293.66, 369.99, 493.88)), (49.0, (293.66, 392.0, 493.88)), (55.0, (277.18, 329.63, 440.0))]
    mel = [1174.66, 0, 1479.98, 1174.66, 1760.0, 0, 1479.98, 0, 1318.51, 1479.98, 1567.98, 0, 1479.98, 0, 1174.66, 0,
           1567.98, 0, 1975.53, 1567.98, 1760.0, 1479.98, 1174.66, 0, 1318.51, 0, 1108.73, 1318.51, 1174.66, 0, 0, 0]
    L = {l["scene"]: l for l in lines}
    def at(sc, f): return L[sc]["start"] + f * (L[sc]["end"] - L[sc]["start"])
    gain_from = L["turn"]["s0"]; tt = 0; b = 0
    while tt < DUR:
        root, ch = prog[(b // 8) % 4]; pos = b % 8; g = 1.0 + .45 * cl((tt - gain_from) / 1.5)
        add(mix, chug(root * (1 if pos % 2 == 0 else 1.5), e8 * 1.2, (.3 if pos % 4 == 0 else .2) * g), tt)
        if pos in (2, 6):
            for cf in ch: add(mix, pizz(cf, q, .04 * g), tt)
        f = mel[b % len(mel)]
        if f: add(mix, glock(f, e8 * 3, .028 * g), tt)
        tt += e8; b += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.26 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (170 * np.exp(-x * 10) + 50) * x) * np.exp(-x * 13) * .7 + rng.standard_normal(m) * np.exp(-x * 45) * .2; add(sfx, th.astype(np.float32), it)
    def hiss(a_, d=.5, vol=.28):  # steam
        m = int(d * SR); x = np.arange(m) / m; w = np.diff(rng.standard_normal(m + 1)) * np.sin(np.pi * x) ** 1.5; add(sfx, (w * vol).astype(np.float32), a_)
    def bell(a_, vol=.4):
        for dt in (0, .16):
            m = int(.5 * SR); x = np.arange(m) / SR; add(sfx, ((np.sin(2 * np.pi * 2350 * x) + .6 * np.sin(2 * np.pi * 3520 * x)) * np.exp(-x * 9) * vol).astype(np.float32), a_ + dt)
    def whistle(a_, vol=.3):
        m = int(.45 * SR); x = np.arange(m) / SR; add(sfx, (np.sin(2 * np.pi * 2100 * x + 6 * np.sin(2 * np.pi * 38 * x)) * np.minimum(1, x / .01) * np.clip((.45 - x) / .05, 0, 1) * vol).astype(np.float32), a_)
    def boom(a_, vol=.9):
        m = int(.5 * SR); x = np.arange(m) / SR; add(sfx, ((np.sin(2 * np.pi * (90 * np.exp(-x * 6) + 38) * x) * np.exp(-x * 8) + rng.standard_normal(m) * np.exp(-x * 18) * .35) * vol).astype(np.float32), a_)
    def knock(a_, vol=.7):
        m = int(.12 * SR); x = np.arange(m) / SR; add(sfx, (np.sin(2 * np.pi * 420 * x) * np.exp(-x * 40) * vol).astype(np.float32), a_)
    def rip(a_, vol=.6):
        m = int(.4 * SR); x = np.arange(m) / m; w = rng.standard_normal(m) * (.4 + .6 * (np.sin(2 * np.pi * 34 * x) > 0)) * np.sin(np.pi * x) ** .7; add(sfx, (w * vol).astype(np.float32), a_)
    hiss(.02, .6, .22); hiss(at("crew", .02)); hiss(at("speed", .05)); hiss(at("reveal", EV["reveal"][2]))
    bell(at("chase", EV["chase"][2])); whistle(at("chase", EV["chase"][2]) + .15)
    knock(at("court", EV["court"][0])); knock(at("court", EV["court"][0]) + .14)
    boom(at("doubt", EV["doubt"][1]), .6); boom(at("cars", EV["cars"][4]), .6); boom(at("turn", EV["turn"][3]), .8); boom(at("end", EV["end"][4]), .9)
    rip(at("end", EV["end"][4]))
    for l in lines[1:]:
        m = int(.22 * SR); x = np.arange(m) / m; wh = np.convolve(rng.standard_normal(m), np.ones(12) / 12, "same") * np.sin(np.pi * x) ** 2 * .5; add(sfx, wh.astype(np.float32), l["s0"] - .1)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .5 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .55; out = np.tanh(out * 1.5) * .8
    e = int(DUR * SR); fo = int(.5 * SR); out[e - fo:e] *= np.linspace(1, .4, fo); sf.write(f"{OUT}/audio.wav", out[:e], SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    if "--audio" in sys.argv: build_audio(); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
