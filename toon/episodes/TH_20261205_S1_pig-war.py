#!/usr/bin/env python3
"""TH_20261205_S1 — The Pig War (San Juan Island, 1859). Usage: python3 TH_20261205_S1_pig-war.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261205_S1_pig-war"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "A pig nearly started a war between America and Britain."),
 ("island",  "San Juan Island, 1859. Both countries claim it."),
 ("shot",    "An American farmer catches a British pig in his potatoes, and shoots it."),
 ("arrest",  "The British threaten to arrest him. So the American army moves in."),
 ("standoff", "Soon, 461 American soldiers face five British warships."),
 ("admiral", "But the British admiral refuses to go to war over a squabble about a pig."),
 ("end",     "They share the island for twelve years, until it goes to America. The only casualty? The pig."),
 ("ask",     "Would you go to war over a pig?"),
]
EV = {"hook": [.42, .62, .84], "island": [.05, .66], "shot": [.08, .42, .86], "arrest": [.4, .64, .8], "standoff": [.1, .62, .88], "admiral": [.22, .4, .72], "end": [.27, .5, .92], "ask": [.1]}
SAY = {"island": "San Juan Island, eighteen fifty-nine. Both countries claim it."}  # spoken form where the caption shows digits
SPLIT_END = .71  # "The only casualty?" starts here (share of the line)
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
# ---------- backgrounds ----------
def grad(c1, c2): return f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
def pine(x, y, h, col="#2f7d5b"):
    w = h * .5
    return f'<rect x="{x - 9:.0f}" y="{y - h * .2:.0f}" width="18" height="{h * .22:.0f}" fill="#7a5236" stroke="{NAVY}" stroke-width="5"/>' + "".join(f'<path d="M{x - w / 2 * (1 - i * .22):.0f} {y - h * (.15 + i * .26):.0f} L{x:.0f} {y - h * (.58 + i * .21):.0f} L{x + w / 2 * (1 - i * .22):.0f} {y - h * (.15 + i * .26):.0f}Z" fill="{col}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>' for i in range(3))
def isle(c1, c2, sea, ground, far="#5fae8c", sun="#fff6cf", tree="#2f7d5b"):
    random.seed(11); s = grad(c1, c2) + f'<circle cx="850" cy="560" r="120" fill="{sun}"/>'
    s += '<g fill="#fff" opacity=".9"><ellipse cx="180" cy="640" rx="140" ry="42"/><ellipse cx="270" cy="610" rx="96" ry="46"/><ellipse cx="760" cy="860" rx="150" ry="40"/><ellipse cx="840" cy="836" rx="80" ry="40"/></g>'
    s += f'<rect x="-200" y="1120" width="{W + 400}" height="320" fill="{sea}"/><path d="M-200 1136 Q60 960 330 1110 Q560 1000 800 1100 Q1010 1010 1300 1136Z" fill="{far}"/>'
    s += "".join(f'<path d="M{80 + i * 230} {1200 + (i % 2) * 70} q40 -26 80 0 t80 0" stroke="#fff" stroke-width="8" fill="none" opacity=".55" stroke-linecap="round"/>' for i in range(5))
    x = -70
    while x < W + 70: s += pine(x, 1428, random.uniform(170, 320), tree); x += random.uniform(80, 160)
    return s + f'<rect x="-200" y="1410" width="{W + 400}" height="900" fill="{ground}"/><rect x="-200" y="1410" width="{W + 400}" height="16" fill="{NAVY}" opacity=".25"/>'
MORN = isle("#8fe0d2", "#fff1c9", "#3aa6b9", "#86c96a"); EVE = isle("#ff9eb0", "#ffe3ad", "#5a7fc0", "#7dbb62", "#7a8fc9", "#fff0c0", "#3c6e7d")
def mapbg():
    s = grad("#2f9fb5", "#57c2cf")
    isl = "M300 800 Q420 650 600 715 Q800 700 840 890 Q900 1070 760 1210 Q640 1350 470 1290 Q270 1270 250 1050 Q220 900 300 800Z"
    s += f'<path d="{isl}" fill="#f3e2a9" stroke="{NAVY}" stroke-width="12" stroke-linejoin="round"/><path d="{isl}" fill="#86c96a" transform="translate(545,1000) scale(.86) translate(-545,-1000)"/>'
    for px, py, ph in ((380, 900, 90), (450, 860, 110), (690, 850, 100), (740, 960, 90), (600, 1190, 100), (420, 1180, 90), (520, 830, 80)): s += pine(px, py, ph)
    s += f'<g transform="translate(900,560)"><circle r="78" fill="#fff" fill-opacity=".85" stroke="{NAVY}" stroke-width="8"/><path d="M0 -58 L18 0 L0 58 L-18 0Z" fill="#e23b3b" stroke="{NAVY}" stroke-width="5"/>' + txt("N", 0, -84, 44, NAVY, 0) + '</g>'
    return s
MAP = mapbg()
def shorebg():
    s = grad("#7fc8f8", "#e3f5ff") + '<g fill="#fff" opacity=".9"><ellipse cx="230" cy="250" rx="150" ry="44"/><ellipse cx="320" cy="222" rx="90" ry="44"/><ellipse cx="840" cy="640" rx="140" ry="38"/></g>'
    s += f'<rect x="-200" y="760" width="{W + 400}" height="620" fill="#2f8fa8"/><path d="M-200 770 Q200 700 520 760 Q820 715 1300 770Z" fill="#5fae8c"/><rect x="-200" y="1330" width="{W + 400}" height="900" fill="#ecdca4"/><rect x="-200" y="1330" width="{W + 400}" height="16" fill="{NAVY}" opacity=".2"/>'
    return s
SHORE = shorebg()
def deckbg():
    s = grad("#ffab73", "#ffe9bd") + '<circle cx="250" cy="640" r="140" fill="#fff3c4"/>' + f'<rect x="-200" y="900" width="{W + 400}" height="420" fill="#2f7f9c"/><rect x="150" y="930" width="200" height="14" rx="7" fill="#fff3c4" opacity=".8"/><rect x="190" y="980" width="120" height="12" rx="6" fill="#fff3c4" opacity=".6"/>'
    s += f'<path d="M940 240 L-200 1130 M940 240 L1300 900" stroke="{NAVY}" stroke-width="7" opacity=".55"/><rect x="900" y="-300" width="76" height="1620" fill="#8a5a3c" stroke="{NAVY}" stroke-width="9"/>'
    s += "".join(f'<rect x="{-60 + i * 200}" y="1120" width="34" height="200" fill="#a8703f" stroke="{NAVY}" stroke-width="8"/>' for i in range(7)) + f'<rect x="-200" y="1096" width="{W + 400}" height="40" rx="12" fill="#b9834d" stroke="{NAVY}" stroke-width="9"/>'
    s += f'<rect x="-200" y="1310" width="{W + 400}" height="900" fill="#d3a56d"/><rect x="-200" y="1310" width="{W + 400}" height="14" fill="{NAVY}" opacity=".3"/>' + "".join(f'<rect x="-200" y="{1400 + i * 96}" width="{W + 400}" height="8" fill="#a67a4b"/>' for i in range(7))
    return s
DECK = deckbg()
def rays(t, c1="#fff1c9", c2="#ffd98a"):
    s = f'<rect x="-200" y="-200" width="1500" height="2400" fill="{c1}"/><g transform="translate(540,1250) rotate({t * 14:.1f})">'
    for i in range(12): a = math.radians(i * 30); b = math.radians(i * 30 + 15); s += f'<path d="M0 0 L{math.cos(a) * 1900:.0f} {math.sin(a) * 1900:.0f} L{math.cos(b) * 1900:.0f} {math.sin(b) * 1900:.0f}Z" fill="{c2}"/>'
    return s + '</g>'
# ---------- props ----------
def flag(x, y, kind, s=1., t=0., flip=False, k=1.):
    if k <= 0: return ""
    sc = s * back(k / .12)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({-sc if flip else sc:.3f},{sc:.3f})"><rect x="-9" y="-440" width="18" height="440" rx="6" fill="#8a5a3c" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-448" r="15" fill="#ffd23f" stroke="{NAVY}" stroke-width="6"/><g transform="translate(9,-430) skewY({math.sin(t * 5 + x) * 4:.1f})">'
    if kind == "us":
        g += '<rect width="210" height="133" fill="#fff"/>' + "".join(f'<rect y="{i * 19}" width="210" height="19" fill="{RED}"/>' for i in (0, 2, 4, 6)) + f'<rect width="92" height="76" fill="{BLUE}"/>' + "".join(f'<circle cx="{16 + (i % 4) * 20}" cy="{14 + (i // 4) * 24}" r="5" fill="#fff"/>' for i in range(12))
    else:
        g += f'<defs><clipPath id="ukc"><rect width="210" height="133"/></clipPath></defs><g clip-path="url(#ukc)"><rect width="210" height="133" fill="{BLUE}"/><path d="M0 0 L210 133 M210 0 L0 133" stroke="#fff" stroke-width="26"/><path d="M0 0 L210 133 M210 0 L0 133" stroke="{RED}" stroke-width="9"/><path d="M105 0 V133 M0 66.5 H210" stroke="#fff" stroke-width="40"/><path d="M105 0 V133 M0 66.5 H210" stroke="{RED}" stroke-width="22"/></g>'
    return g + f'<rect width="210" height="133" fill="none" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/></g></g>'
def spud(x, y, r=26, rot=0): return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"><ellipse rx="{r * 1.3:.0f}" ry="{r}" fill="#c9a26b" stroke="{NAVY}" stroke-width="6"/><circle cx="{-r * .4:.0f}" cy="{-r * .2:.0f}" r="3.5" fill="#8a6a3c"/><circle cx="{r * .5:.0f}" cy="{r * .2:.0f}" r="3.5" fill="#8a6a3c"/></g>'
def patch(x0, x1, y):
    s = f'<rect x="{x0}" y="{y - 26}" width="{x1 - x0}" height="70" rx="34" fill="#8a5a3c" stroke="{NAVY}" stroke-width="8"/>'
    for i, x in enumerate(range(x0 + 50, x1 - 30, 84)): s += f'<path d="M{x} {y - 22} q-34 -50 -44 -18 M{x} {y - 22} q0 -70 6 -26 M{x} {y - 22} q34 -50 44 -18" stroke="#3f9a4f" stroke-width="13" fill="none" stroke-linecap="round"/>' + (spud(x + 36, y + 8, 15, i * 40) if i % 2 == 0 else "")
    return s
def fence(y):
    return "".join(f'<rect x="-200" y="{y - 120 + j * 56}" width="{W + 400}" height="20" rx="6" fill="#c9a26b" stroke="{NAVY}" stroke-width="6"/>' for j in range(2)) + "".join(f'<rect x="{-20 + i * 190}" y="{y - 160}" width="30" height="170" rx="8" fill="#b98d54" stroke="{NAVY}" stroke-width="7"/>' for i in range(7))
def pig(x, y, s=1., t=0., mood="ok", flip=False, root=0.):
    P, P2 = "#f7b2c1", "#ee8fa8"; nod = math.sin(t * 13) * root
    tail = "M-160 -176 q-48 -6 -42 -46 q8 -32 34 -16 q18 14 -6 30"
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})"><path d="{tail}" stroke="{NAVY}" stroke-width="24" fill="none" stroke-linecap="round"/><path d="{tail}" stroke="{P2}" stroke-width="11" fill="none" stroke-linecap="round"/>'
    for lx in (-104, -44, 30, 90): g += f'<rect x="{lx - 21}" y="-80" width="42" height="80" rx="12" fill="{P2}" stroke="{NAVY}" stroke-width="8"/><rect x="{lx - 21}" y="-24" width="42" height="24" rx="8" fill="#7a4a55" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<ellipse cx="-10" cy="-156" rx="168" ry="114" fill="{P}" stroke="{NAVY}" stroke-width="9"/><ellipse cx="-70" cy="-190" rx="44" ry="30" fill="{P2}" opacity=".55"/>'
    g += f'<g transform="translate(118,{-200 + root * 74 + nod * 12:.1f}) rotate({root * 24 + nod * 7:.1f})">'
    g += f'<path d="M-80 -50 L-100 -134 L-26 -88Z" fill="{P2}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M80 -50 L100 -134 L26 -88Z" fill="{P2}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><circle r="102" fill="{P}" stroke="{NAVY}" stroke-width="9"/>'
    if mood == "shock": g += ''.join(f'<circle cx="{ex}" cy="-26" r="24" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-24" r="9" fill="{NAVY}"/>' for ex in (-42, 42))
    elif mood == "happy": g += f'<path d="M-58 -22 q16 -20 32 0 M26 -22 q16 -20 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    else: g += f'<circle cx="-42" cy="-26" r="11" fill="{NAVY}"/><circle cx="42" cy="-26" r="11" fill="{NAVY}"/><circle cx="-38" cy="-30" r="4" fill="#fff"/><circle cx="46" cy="-30" r="4" fill="#fff"/>'
    g += f'<ellipse cx="-66" cy="14" rx="20" ry="13" fill="#ff7f9a" opacity=".7"/><ellipse cx="66" cy="14" rx="20" ry="13" fill="#ff7f9a" opacity=".7"/><path d="M-24 66 q24 22 48 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="32" rx="52" ry="37" fill="{P2}" stroke="{NAVY}" stroke-width="8"/><ellipse cx="-18" cy="32" rx="8" ry="14" fill="{NAVY}"/><ellipse cx="18" cy="32" rx="8" ry="14" fill="{NAVY}"/>'
    return g + '</g></g>'
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "stop": (14, -130), "wave": (14, -150)}
def person(x, y, s=1., t=0., kind="farmer", mood="ok", walk=0., flip=False, arm="down", gun=None):
    col, col2 = {"farmer": ("#e0a23a", "#3d5a9e"), "red": (RED, "#f1ede0"), "usa": (BLUE, "#8fb4e0"), "admiral": ("#1d2a5c", "#f1ede0")}[kind]
    a = math.sin(t * 16) * 30 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if kind == "farmer": g += f'<path d="M-44 -296 V-230 M44 -296 V-230" stroke="{col2}" stroke-width="20"/><rect x="-56" y="-236" width="112" height="132" rx="14" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><circle cx="-34" cy="-214" r="8" fill="#ffd23f"/><circle cx="34" cy="-214" r="8" fill="#ffd23f"/>'
    elif kind == "red": g += f'<path d="M-66 -288 L66 -116 M66 -288 L-66 -116" stroke="#fff" stroke-width="18" stroke-linecap="round"/><circle cx="0" cy="-202" r="17" fill="#ffd23f" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "usa": g += ''.join(f'<circle cx="0" cy="{-262 + i * 40}" r="9" fill="#ffd23f" stroke="{NAVY}" stroke-width="4"/>' for i in range(3)) + f'<rect x="-82" y="-150" width="164" height="24" fill="#222" stroke="{NAVY}" stroke-width="6"/><rect x="-16" y="-154" width="32" height="32" rx="6" fill="#ffd23f" stroke="{NAVY}" stroke-width="5"/>'
    else: g += ''.join(f'<circle cx="{bx}" cy="{-256 + i * 44}" r="9" fill="#ffd23f" stroke="{NAVY}" stroke-width="4"/>' for i in range(3) for bx in (-26, 26)) + f'<path d="M-30 -300 L0 -262 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="7"/>'
    if gun == "up": g += f'<rect x="166" y="-560" width="18" height="500" rx="7" fill="#8a5a3c" stroke="{NAVY}" stroke-width="7"/><rect x="169" y="-610" width="12" height="130" rx="5" fill="#9aa0a8" stroke="{NAVY}" stroke-width="5"/>'
    if gun == "aim": g += f'<path d="M70 -310 h170 v26 h-150 l-30 30 h-24Z" fill="#8a5a3c" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><rect x="236" y="-308" width="200" height="16" rx="6" fill="#9aa0a8" stroke="{NAVY}" stroke-width="6"/>'
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-19" y="-16" width="38" height="108" rx="19" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="98" r="23" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    if kind == "admiral": g += ''.join(f'<g transform="translate({sx},-292)"><rect x="-44" y="-16" width="88" height="34" rx="14" fill="#ffd23f" stroke="{NAVY}" stroke-width="7"/><path d="M-30 18 v16 M-10 18 v18 M10 18 v18 M30 18 v16" stroke="#e0a800" stroke-width="8" stroke-linecap="round"/></g>' for sx in (-84, 84))
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if kind == "farmer": g += f'<path d="M-84 -366 q0 96 84 96 q84 0 84 -96 q-84 46 -168 0Z" fill="#8a5a3c" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    if kind == "admiral": g += f'<ellipse cx="-86" cy="-352" rx="22" ry="40" fill="#fff" stroke="{NAVY}" stroke-width="6"/><ellipse cx="86" cy="-352" rx="22" ry="40" fill="#fff" stroke="{NAVY}" stroke-width="6"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-338 if mood == "ok" else -326} q28 {24 if mood == "ok" else -16} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
        if mood == "angry": g += f'<path d="M-56 -424 L-14 -406 M60 -424 L18 -406" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    if kind == "farmer": g += f'<ellipse cx="0" cy="-446" rx="154" ry="24" fill="#f2d27a" stroke="{NAVY}" stroke-width="8"/><path d="M-80 -448 q0 -86 80 -86 q80 0 80 86Z" fill="#f2d27a" stroke="{NAVY}" stroke-width="8"/><path d="M-78 -462 h156" stroke="#c9773c" stroke-width="16"/>'
    elif kind == "red": g += f'<circle cx="0" cy="-612" r="20" fill="#fff" stroke="{NAVY}" stroke-width="6"/><rect x="-72" y="-600" width="144" height="150" rx="12" fill="#1c1c2b" stroke="{NAVY}" stroke-width="8"/><path d="M-80 -452 h176 q10 0 4 14 h-180Z" fill="#111" stroke="{NAVY}" stroke-width="6"/><path d="M0 -560 l22 30 l-22 30 l-22 -30Z" fill="#ffd23f" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "usa": g += f'<rect x="-80" y="-516" width="160" height="74" rx="12" fill="#243f80" stroke="{NAVY}" stroke-width="8"/><path d="M-84 -446 h190 q10 0 4 12 h-194Z" fill="#111" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-480" r="14" fill="#ffd23f" stroke="{NAVY}" stroke-width="4"/>'
    else: g += f'<path d="M-166 -436 Q0 -650 166 -436 Q0 -486 -166 -436Z" fill="#1c1c2b" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-150 -442 Q0 -492 150 -442" stroke="#ffd23f" stroke-width="9" fill="none"/><circle cx="0" cy="-520" r="18" fill="#ffd23f" stroke="{NAVY}" stroke-width="5"/>'
    return g + '</g></g>'
def ship(x, y, s=1., t=0., ph=0.):
    bob = math.sin(t * 2.6 + ph) * 8; rot = math.sin(t * 2.6 + ph + 1) * 1.6
    g = f'<g transform="translate({x:.0f},{y + bob:.0f}) rotate({rot:.1f}) scale({s:.3f})"><path d="M240 -84 L340 -140" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/>'
    for mx, mh, ns in ((-120, 330, 2), (10, 420, 3), (135, 300, 2)):
        g += f'<rect x="{mx - 7}" y="{-80 - mh}" width="14" height="{mh}" fill="#7a5236" stroke="{NAVY}" stroke-width="5"/>'
        for j in range(ns): y0 = -80 - mh + 26 + j * 112; hw = 62 + j * 12; g += f'<path d="M{mx - hw} {y0} h{2 * hw} q-18 46 0 92 h-{2 * hw} q18 -46 0 -92Z" fill="#fff8e6" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    g += f'<rect x="-250" y="-200" width="9" height="120" fill="#7a5236" stroke="{NAVY}" stroke-width="4"/><rect x="-241" y="-200" width="78" height="50" fill="{BLUE}"/><path d="M-202 -200 v50 M-241 -175 h78" stroke="#fff" stroke-width="16"/><path d="M-202 -200 v50 M-241 -175 h78" stroke="{RED}" stroke-width="8"/><rect x="-241" y="-200" width="78" height="50" fill="none" stroke="{NAVY}" stroke-width="5"/>'
    g += f'<path d="M-260 -84 h520 l-66 104 h-388Z" fill="#3b2b22" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-232" y="-60" width="464" height="28" fill="#ffd23f"/>' + "".join(f'<rect x="{-212 + i * 62}" y="-56" width="24" height="20" fill="#111"/>' for i in range(7))
    return g + '</g>'
def cannon(x, y, s=1., flip=False): return f'<g transform="translate({x},{y}) scale({-s if flip else s},{s})"><g transform="rotate(-20 0 -50)"><rect x="-50" y="-76" width="190" height="52" rx="22" fill="#3a3d4d" stroke="{NAVY}" stroke-width="8"/><rect x="128" y="-82" width="22" height="64" rx="8" fill="#3a3d4d" stroke="{NAVY}" stroke-width="8"/></g><circle cx="0" cy="-48" r="48" fill="#8a5a3c" stroke="{NAVY}" stroke-width="9"/><circle cx="0" cy="-48" r="12" fill="{NAVY}"/><path d="M0 -92 V-4 M-44 -48 H44" stroke="{NAVY}" stroke-width="6"/></g>'
def puff(x, y, k, r=120, col="#fff"):
    if k <= 0: return ""
    sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})" fill="{col}" stroke="{NAVY}" stroke-width="8">' + "".join(f'<circle cx="{math.cos(i * 1.05) * r * .62:.0f}" cy="{math.sin(i * 1.05) * r * .42:.0f}" r="{r * .5:.0f}"/>' for i in range(6)) + f'<circle r="{r * .7:.0f}" stroke="none"/></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += MORN + flag(150, 1500, "us", 1.4, t) + flag(930, 1500, "uk", 1.4, t, True)
        for i in range(5): p = (t * .45 + i / 5) % 1; s += spud(300 + i * 120 + math.sin(t * 3 + i) * 30, 1130 - p * 160, 22, t * 120 + i * 70)
        s += pig(505, 1560 - abs(math.sin(t * 6)) * 14, 1.42, t, mood="happy")
        s += txt("A PIG NEARLY", 540, 300, 104, "#fff", 22) + txt("STARTED A WAR", 540, 424, 100, "#ffd23f", 24)
        s += burst("WAR?!", 540, 610, lk - e[0], 235, "#ff5d5d", 124) + badge("AMERICA", 270, 800, lk - e[1], "#fff", 54) + badge("BRITAIN", 810, 800, lk - e[2], "#fff", 54)
    elif n == "island":
        s += MAP + "".join(f'<path d="M{(i * 263 + int(t * 40)) % 1300 - 110} {420 + (i * 397) % 1250} q34 -24 68 0 t68 0" stroke="#fff" stroke-width="9" fill="none" opacity=".6" stroke-linecap="round"/>' for i in range(9))
        s += flag(395, 1040, "us", .62, t, k=lk - e[1]) + flag(695, 1040, "uk", .62, t, True, k=lk - e[1] - .06)
        s += badge("SAN JUAN ISLAND, 1859", 540, 320, lk - e[0] + .2, size=60) + burst("BOTH CLAIM IT", 540, 1330, lk - e[1], 340, "#7a2be2", 76)
    elif n == "shot":
        k2 = lk - e[2]; s += MORN + fence(1420) + patch(430, 1010, 1540)
        s += person(215, 1565, 1.2, t, mood="shock" if lk < e[1] else "angry", arm="up" if lk < e[1] else "point", gun=None if lk < e[1] else "aim")
        if k2 <= 0:
            s += pig(730, 1548, 1.02, t, root=1.)
            for i in range(4): p = (t * 1.3 + i / 4) % 1; s += spud(900 + math.sin(i * 2.2) * 60 + p * 40, 1470 - math.sin(p * math.pi) * 150, 16, t * 300 + i * 80)
        else:
            s += puff(760, 1420, k2, 210)
            for i in range(6): p = cl(k2 * 4); s += spud(760 + (i - 2.5) * 70 * (1 + p * 1.6), 1300 - math.sin(p * math.pi * .8) * (260 + i % 3 * 80), 20, t * 300 + i * 60)
        s += badge("AMERICAN FARMER", 360, 800, lk - e[0], "#fff", 48) + badge("BRITISH PIG", 745, 1150, lk - e[1] if k2 <= 0 else 0, "#fff", 52) + burst("BANG!", 600, 900, k2, 370, "#ff5d5d", 170)
    elif n == "arrest":
        if lk < e[1]:
            s += EVE + person(240, 1565, 1.22, t, mood="shock", arm="up") + person(830, 1565, 1.22, t, kind="red", mood="angry", flip=True, arm="point" if lk > e[0] - .12 else "down")
            s += badge("THE BRITISH", 770, 690, lk - .04, "#fff", 52) + burst("ARREST HIM!", 540, 440, lk - e[0], 420, "#e23b3b", 98)
        else:
            k = (lk - e[1]) / (1 - e[1] + .3); s += MORN + flag(900, 1500, "us", 1.35, t, True, k=lk - e[2])
            for i in range(5): s += f'<rect x="{(i * 320 - t * 900) % 1500 - 200:.0f}" y="{1470 + i * 26}" width="150" height="10" rx="5" fill="#fff" opacity=".6"/>'
            for i in range(3): s += person(-520 + i * 250 + ease(k * 1.5) * 760, 1565 + (i % 2) * 14, 1.1, t + i * .13, kind="usa", mood="ok", walk=1 - ease(k * 1.5 - .5), arm="hold", gun="up")
            s += badge("U.S. ARMY LANDS", 540, 330, lk - e[2], size=72)
    elif n == "standoff":
        s += SHORE
        for i, (sx, sy, ss) in enumerate(((210, 900, .5), (560, 880, .5), (890, 905, .5), (330, 1065, .7), (780, 1075, .7))):
            k = lk - e[1] - i * .025
            if k > 0: s += ship(sx + (1 - ease(k / .14)) * 1100, sy, ss, t, i * 1.3)
        s += "".join(f'<path d="M{-140 + i * 240 - (t * 90 % 240):.0f} {1100 + (i % 2) * 110} q60 -34 120 0 t120 0" stroke="#bfe6ff" stroke-width="9" fill="none" stroke-linecap="round"/>' for i in range(7))
        s += cannon(120, 1410, 1.0) + cannon(960, 1410, 1.0, True) + flag(540, 1390, "us", .7, t)
        for i in range(7):
            k = lk - e[0] - i * .018
            if k > 0: s += person(110 + i * 143, 1545 + (i % 2) * 16, .6 * back(k / .1), t, kind="usa", mood="angry" if lk > e[1] else "ok", arm="hold", gun="up")
        s += badge("461 SOLDIERS", 540, 1180, (lk - e[0]) if lk < e[2] else 0, size=70) + badge("5 WARSHIPS", 540, 420, lk - e[1], "#fff", 84) + burst("VS", 540, 1180, lk - e[2], 210, "#7a2be2", 130)
    elif n == "admiral":
        no = lk > e[1]; s += DECK + person(420, 1565, 1.32, t, kind="admiral", mood="angry" if no else "sad", arm="stop" if no else "down")
        s += badge("BRITISH ADMIRAL", 500, 290, lk - e[0], size=70) + stamp("NO WAR", 520, 500, lk - e[1], -7, 150)
        k = lk - e[2]
        if k > 0: sc = back(k / .12); s += f'<g transform="translate(820,900) scale({sc:.3f})"><circle cx="-150" cy="170" r="20" fill="#fff" stroke="{NAVY}" stroke-width="7"/><circle cx="-110" cy="126" r="30" fill="#fff" stroke="{NAVY}" stroke-width="8"/><ellipse rx="190" ry="150" fill="#fff" stroke="{NAVY}" stroke-width="10"/>' + pig(-6, 104, .62, t, mood="happy") + '</g>'
    elif n == "end":
        if lk < SPLIT_END:
            won = lk - e[1]; s += MORN + flag(64, 1500, "us", 1.5, t) + (flag(1016, 1500, "uk", 1.5, t, True) if won <= .04 else "")
            s += person(420, 1565, 1.05, t, kind="usa", mood="grin", arm="wave") + person(670, 1565, 1.05, t, kind="red", mood="grin" if won <= 0 else "shock", flip=True, arm="wave" if won <= 0 else "down")
            s += badge("12 YEARS", 540, 330, lk - e[0], size=100) + stamp("U.S. WINS", 540, 590, won, -7, 128, BLUE) + badge("1872 ARBITRATION", 540, 780, won - .03, "#fff", 48)
        else:
            k = lk - SPLIT_END; s += rays(t) + pig(505, 1540 - abs(math.sin(t * 5)) * 10, 1.55, t, mood="ok" if lk < e[2] else "happy")
            s += badge("THE ONLY CASUALTY?", 540, 330, k + .02, "#fff", 62) + burst("THE PIG", 540, 720, lk - e[2], 330, "#ff5d5d", 128)
    elif n == "ask":
        s += MORN + flag(150, 1500, "us", 1.3, t) + flag(930, 1500, "uk", 1.3, t, True) + pig(505, 1560 - abs(math.sin(t * 6)) * 14, 1.42, t, mood="happy") + spud(250, 1520, 26, 20) + spud(820, 1530, 24, -30)
        sc = back((lk - e[0]) / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("WOULD YOU GO TO WAR", 0, -70, 72, "#fff", 20) + txt("OVER A PIG?", 0, 80, 120, "#ffd23f", 24) + '</g>'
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
# ---------- audio ----------
def tone(f, d, vol=.3, sq=True):
    n = int(d * SR); x = np.arange(n) / SR; w = np.sin(2 * np.pi * f * x) + ((.35 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x)) if sq else 0)
    return (w * np.minimum(1, x / .006) * np.exp(-x / (d * .5)) * vol).astype(np.float32)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(7)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def snare(d=.11, vol=.15): m = int(d * SR); return (rng.standard_normal(m) * np.exp(-np.arange(m) / (.03 * SR)) * vol).astype(np.float32)
    # fife-and-drum march in G major pentatonic, 112 bpm (different tempo/melody from earlier episodes)
    beat = 60 / 112; N = {"G": 392, "A": 440, "B": 493.9, "D": 587.3, "E": 659.3, "g": 784, "a": 880, "_": 0}
    mel = "G B D _ D E D B G _ A B D _ B A G B D g E _ D B A B A G D _ G _".split(); tt = 0; i = 0
    while tt < DUR:
        if i % 2 == 0: add(mix, tone(98 if (i // 4) % 2 == 0 else 73.4, beat * .7, .34, False), tt)
        else: add(mix, snare(), tt)
        if i % 4 == 3: add(mix, snare(.05, .09), tt + beat * .5); add(mix, snare(.05, .11), tt + beat * .75)
        for h in (0, .5):
            f = N[mel[(i * 2 + int(h * 2)) % len(mel)]]
            if f: add(mix, tone(f, beat * .46, .085, False) + tone(f * 2, beat * .46, .02, False), tt + h * beat)
        tt += beat; i += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.28 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (140 * np.exp(-x * 9) + 45) * x) * np.exp(-x * 13) * .75 + rng.standard_normal(m) * np.exp(-x * 45) * .22; add(sfx, th.astype(np.float32), it)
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
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
