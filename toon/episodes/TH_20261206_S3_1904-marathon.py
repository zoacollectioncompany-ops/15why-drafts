#!/usr/bin/env python3
"""TH_20261206_S3 — The 1904 Olympic marathon chaos (St. Louis). Usage: python3 TH_20261206_S3_1904-marathon.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261206_S3_1904-marathon"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.12, "en-us"
LINES = [
 ("hook",   "This man finished an Olympic marathon first. He took a car."),
 ("setup",  "St. Louis, 1904. About ninety degrees, and one water stop."),
 ("lorz",   "Fred Lorz got cramps, rode in a car for miles, then ran in first."),
 ("caught", "He was caught and disqualified."),
 ("hicks",  "The real winner, Thomas Hicks, was fed strychnine, egg whites and brandy."),
 ("carry",  "His trainers practically carried him over the line."),
 ("chaos",  "Another runner got cramps from apples. One was chased off course by a dog."),
 ("share",  "Send this to someone who always takes shortcuts."),
 ("ask",    "Cheater or genius?"),
]
EV = {"hook": [.62, .8], "setup": [.06, .45, .75], "lorz": [.1, .3, .75], "caught": [.1, .6], "hicks": [.1, .5, .72, .9], "carry": [.12, .7], "chaos": [.1, .3, .62, .85], "share": [.1, .6], "ask": [.1]}
SAY = {"setup": "Saint Lewis, nineteen oh four. About ninety degrees, and one water stop."}  # spoken form where the caption shows digits
SPLIT_LORZ = .62  # finish-line half of the "lorz" scene
SPLIT_CHAOS = .50  # dog half of the "chaos" scene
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
# ---------- palette (new: dusty ochre / olive / pale sky "1904 country road") ----------
GOLD = "#ffd23f"; OCHRE = "#e0a84f"; OLIVE = "#7a8a3a"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; DUST = "#e9cf9a"
def sun(x, y, r=120, t=0.):
    rays = "".join(f'<path d="M{x + math.cos(i * math.pi / 6 + t * .4) * (r + 20):.0f} {y + math.sin(i * math.pi / 6 + t * .4) * (r + 20):.0f} L{x + math.cos(i * math.pi / 6 + t * .4) * (r + 70):.0f} {y + math.sin(i * math.pi / 6 + t * .4) * (r + 70):.0f}" stroke="#ffb43a" stroke-width="16" stroke-linecap="round"/>' for i in range(12))
    return rays + f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffd84a" stroke="{NAVY}" stroke-width="9"/>'
def road(t, off=0., sky=("#9fd3e8", "#f6e3b4"), sunny=True):
    s = grad(*sky) + (sun(950, 650, 78, t) if sunny else "")
    s += f'<path d="M-200 1100 Q150 930 420 1060 Q700 940 1000 1070 Q1150 1000 1300 1080 V1420 H-200Z" fill="{OLIVE}" stroke="{NAVY}" stroke-width="8"/>'
    for i in range(7):
        x = (i * 260 - off * .5) % 1560 - 240
        s += f'<g transform="translate({x:.0f},1300)"><rect x="-14" y="-40" width="28" height="80" fill="#7a4b2f" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-100" r="80" fill="#5f7a2c" stroke="{NAVY}" stroke-width="8"/></g>'
    s += f'<rect x="-200" y="1380" width="{W + 400}" height="900" fill="{DUST}"/><rect x="-200" y="1380" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    s += "".join(f'<ellipse cx="{(i * 230 - off * 1.4) % 1500 - 200:.0f}" cy="{1460 + (i % 3) * 110}" rx="70" ry="12" fill="#d6b67c"/>' for i in range(9))
    return s
def dust(x, y, t, k=1., n=6):
    return "".join(f'<circle cx="{x - i * 60 - (t * 90 % 60):.0f}" cy="{y - (i % 2) * 30 - i * 8:.0f}" r="{30 + i * 12}" fill="#efdcb2" opacity="{max(0, .8 - i * .12) * k:.2f}"/>' for i in range(n))
def car(x, y, t, s=1., driver=True, rider=None):
    sp = t * 9
    def wheel(cx):
        return f'<g transform="translate({cx},0) rotate({sp * 57:.0f})"><circle r="78" fill="#3a2a22" stroke="{NAVY}" stroke-width="9"/><circle r="60" fill="#f4e2b8" stroke="{NAVY}" stroke-width="6"/>' + "".join(f'<path d="M0 0 L{60 * math.cos(i * math.pi / 4):.0f} {60 * math.sin(i * math.pi / 4):.0f}" stroke="{NAVY}" stroke-width="6"/>' for i in range(8)) + f'<circle r="14" fill="{NAVY}"/></g>'
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    if rider: g += rider
    if driver: g += f'<g transform="translate(70,-150)"><circle cx="0" cy="-90" r="56" fill="{SKIN}" stroke="{NAVY}" stroke-width="8"/><path d="M-58 -110 q58 -60 116 0Z" fill="#5a4636" stroke="{NAVY}" stroke-width="7"/><rect x="-46" y="-104" width="92" height="30" rx="14" fill="#9fd3e8" stroke="{NAVY}" stroke-width="6"/><rect x="-60" y="-40" width="120" height="70" rx="20" fill="#b9935f" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<path d="M-300 -60 L-300 -170 Q-300 -190 -280 -190 L80 -190 L140 -110 L300 -100 L300 -20 L-300 -20Z" fill="#c8323c" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += f'<path d="M40 -190 L-10 -280" stroke="{NAVY}" stroke-width="10"/><circle cx="-10" cy="-284" r="20" fill="none" stroke="{NAVY}" stroke-width="9"/><circle cx="290" cy="-70" r="18" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
    return g + wheel(-190) + wheel(190) + '</g>'
def banner(x, y, text="FINISH", tape=0.):
    g = f'<g transform="translate({x},{y})"><path d="M-380 0 V-760 M380 0 V-760" stroke="{NAVY}" stroke-width="18"/><rect x="-400" y="-840" width="800" height="120" rx="14" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>' + txt(text, 0, -756, 82, "#c8323c", 0)
    if tape < 1: g += f'<path d="M-380 -260 Q0 {-240 + 60 * tape:.0f} 380 -260" stroke="#fff" stroke-width="16" fill="none"/><path d="M-380 -260 Q0 {-240 + 60 * tape:.0f} 380 -260" stroke="#c8323c" stroke-width="6" stroke-dasharray="30 24" fill="none"/>'
    return g + '</g>'
def thermo(x, y, k):
    lvl = 380 * ease(cl(k))
    return f'<g transform="translate({x},{y})"><rect x="-44" y="-460" width="88" height="460" rx="44" fill="#fff" stroke="{NAVY}" stroke-width="10"/><circle cx="0" cy="20" r="80" fill="#e23b3b" stroke="{NAVY}" stroke-width="10"/><rect x="-22" y="{-lvl:.0f}" width="44" height="{lvl + 20:.0f}" rx="22" fill="#e23b3b"/>' + "".join(f'<path d="M44 {-80 - i * 70} h30" stroke="{NAVY}" stroke-width="7"/>' for i in range(5)) + '</g>'
def barrel(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-100 0 Q-120 -130 -100 -260 L100 -260 Q120 -130 100 0Z" fill="#a8703f" stroke="{NAVY}" stroke-width="9"/><path d="M-112 -70 h224 M-112 -190 h224" stroke="{NAVY}" stroke-width="10"/><ellipse cx="0" cy="-260" rx="100" ry="24" fill="#7fc8f8" stroke="{NAVY}" stroke-width="8"/></g>'
def apple(x, y, s=1., rot=0, bad=False):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({s})"><circle cx="-22" cy="0" r="46" fill="{"#9a8a3a" if bad else "#e23b3b"}" stroke="{NAVY}" stroke-width="7"/><circle cx="22" cy="0" r="46" fill="{"#9a8a3a" if bad else "#e23b3b"}" stroke="{NAVY}" stroke-width="7"/><path d="M0 -40 q6 -30 20 -40" stroke="{NAVY}" stroke-width="8" fill="none"/><path d="M8 -60 q40 -30 60 0 q-34 18 -60 0Z" fill="#5f9a2c" stroke="{NAVY}" stroke-width="6"/></g>'
def dog(x, y, t, s=1., flip=False):
    b = math.sin(t * 18) * 26
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({-s if flip else s},{s})">'
    for i, lx in enumerate((-90, -50, 60, 100)): g += f'<g transform="translate({lx},-80) rotate({b if i % 2 else -b:.0f})"><rect x="-14" y="0" width="28" height="80" rx="12" fill="#8a5a3c" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<ellipse cx="0" cy="-120" rx="150" ry="70" fill="#a8703f" stroke="{NAVY}" stroke-width="9"/><path d="M-140 -140 q-60 -40 -50 -100" stroke="{NAVY}" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M-140 -140 q-60 -40 -50 -100" stroke="#a8703f" stroke-width="12" fill="none" stroke-linecap="round"/>'
    g += f'<circle cx="150" cy="-190" r="68" fill="#a8703f" stroke="{NAVY}" stroke-width="9"/><ellipse cx="215" cy="-170" rx="44" ry="30" fill="#c98e55" stroke="{NAVY}" stroke-width="7"/><circle cx="252" cy="-178" r="12" fill="{NAVY}"/><circle cx="160" cy="-210" r="10" fill="{NAVY}"/>'
    return g + f'<path d="M110 -246 q-30 -70 30 -60Z" fill="#6b4328" stroke="{NAVY}" stroke-width="7"/><path d="M196 -142 q20 18 44 4" stroke="{NAVY}" stroke-width="6" fill="#fff"/></g>'
def item(kind, x, y, k):
    if k <= 0: return ""
    sc = back(k / .12); g = f'<g transform="translate({x},{y}) scale({sc:.3f})">'
    if kind == "vial": g += f'<rect x="-34" y="-110" width="68" height="40" rx="8" fill="#a8703f" stroke="{NAVY}" stroke-width="7"/><path d="M-50 -70 h100 v150 q0 30 -30 30 h-40 q-30 0 -30 -30Z" fill="#c9e7d8" stroke="{NAVY}" stroke-width="8"/><rect x="-40" y="-20" width="80" height="60" fill="#fff" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "egg": g += f'<ellipse cx="0" cy="0" rx="66" ry="86" fill="#fff8ea" stroke="{NAVY}" stroke-width="8"/><ellipse cx="-18" cy="-24" rx="14" ry="22" fill="#fff" opacity=".9"/>'
    elif kind == "brandy": g += f'<path d="M-24 -130 h48 v50 q50 30 50 90 v80 q0 20 -20 20 h-108 q-20 0 -20 -20 v-80 q0 -60 50 -90Z" fill="#b5652a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-46" y="-6" width="92" height="66" rx="8" fill="{CREAM}" stroke="{NAVY}" stroke-width="5"/>'
    return g + '</g>'
def medal(x, y, k):
    if k <= 0: return ""
    sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f}) rotate({8 * math.sin(k * 20):.0f})"><path d="M-50 -170 L-20 -40 M50 -170 L20 -40" stroke="#2e4f9e" stroke-width="26"/><circle cx="0" cy="20" r="80" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/>' + txt("1", 0, 52, 90, NAVY, 0) + '</g>'
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "run": (40, -40), "cramp": (60, -60), "lean": (120, -120), "wave": (14, -150)}
KINDS = {"lorz": ("#ffffff", "#2a2a3a", "#2e4f9e", "31"), "hicks": ("#ffffff", "#2a2a3a", "#c8323c", "20"), "felix": ("#f1ede0", "#6b4a2f", "#7a8a3a", ""), "len": ("#ffffff", "#2a2a3a", "#e0a84f", "35"),
         "trainer": ("#6b4a2f", "#3d3d55", None, ""), "official": ("#2a2a3a", "#2a2a3a", None, "")}
def person(x, y, s=1., t=0., kind="lorz", mood="ok", walk=0., flip=False, arm="down", rot=0., sweat=False):
    col, col2, acc, num = KINDS[kind]; runner = acc is not None
    a = math.sin(t * 18) * 34 * walk; by = -abs(math.sin(t * 18)) * 14 * walk
    if arm == "run": la_, ra_ = 40 + a * 1.4, -40 + a * 1.4
    else: la_, ra_ = ARMS[arm]
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1):
        legc = SKIN if runner and kind != "felix" else col2
        g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-22" y="0" width="44" height="96" rx="16" fill="{legc}" stroke="{NAVY}" stroke-width="8"/>' + (f'<rect x="-26" y="-4" width="52" height="44" rx="10" fill="{col2}" stroke="{NAVY}" stroke-width="7"/>' if runner and kind != "felix" else "") + f'<rect x="-30" y="80" width="68" height="34" rx="14" fill="{"#f1ede0" if runner else "#222"}" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if runner and kind != "felix":
        g += f'<path d="M-82 -230 H82" stroke="{acc}" stroke-width="18"/>'
        if num: g += f'<rect x="-50" y="-206" width="100" height="78" rx="8" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/>' + txt(num, 0, -150, 52, NAVY, 0)
    elif kind == "felix": g += f'<path d="M-30 -300 L0 -250 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/>' + ''.join(f'<circle cx="0" cy="{-230 + i * 40}" r="8" fill="#6b4a2f"/>' for i in range(3))
    elif kind == "trainer": g += f'<path d="M-30 -300 L0 -240 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/><rect x="-14" y="-246" width="28" height="110" fill="{OLIVE}" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "official": g += f'<path d="M-30 -300 L0 -240 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/><circle cx="-40" cy="-200" r="16" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>'
    arc_ = SKIN if runner and kind != "felix" else col
    for sg, ar in ((-1, la_), (1, ra_)): g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-18" y="-14" width="36" height="104" rx="18" fill="{arc_}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "dizzy":
        g += ''.join(f'<path d="M{ex - 16} -406 l32 32 M{ex + 16} -406 l-32 32" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>' for ex in (-30, 34)) + f'<path d="M-30 -330 q15 -14 30 0 q15 14 30 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-338 if mood == "ok" else -326} q28 {24 if mood == "ok" else -16} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
        if mood == "angry": g += f'<path d="M-56 -424 L-14 -406 M60 -424 L18 -406" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    if kind == "lorz": g += f'<path d="M-92 -400 Q-88 -486 0 -482 Q88 -486 92 -400 Q30 -440 -92 -400Z" fill="#c98e3c" stroke="{NAVY}" stroke-width="8"/>'
    elif kind == "hicks": g += f'<path d="M-92 -400 Q-88 -486 0 -482 Q88 -486 92 -400 Q-30 -446 -92 -400Z" fill="#3b2a20" stroke="{NAVY}" stroke-width="8"/><path d="M-40 -350 q40 20 80 0" stroke="#3b2a20" stroke-width="12" fill="none" stroke-linecap="round"/>'
    elif kind == "felix": g += f'<ellipse cx="0" cy="-450" rx="130" ry="26" fill="#d9b77a" stroke="{NAVY}" stroke-width="8"/><path d="M-80 -456 q0 -80 80 -80 q80 0 80 80Z" fill="#d9b77a" stroke="{NAVY}" stroke-width="8"/><path d="M-80 -470 h160" stroke="#8a5a3c" stroke-width="12"/>'
    elif kind == "len": g += f'<path d="M-92 -404 Q-88 -480 0 -478 Q88 -480 92 -404 Q0 -430 -92 -404Z" fill="#1d1d2b" stroke="{NAVY}" stroke-width="8"/>'
    elif kind == "trainer": g += f'<path d="M-98 -430 q0 -66 98 -66 q98 0 98 66Z" fill="#8a7a5a" stroke="{NAVY}" stroke-width="8"/><path d="M60 -440 h70" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/><path d="M-40 -350 q40 20 80 0" stroke="#5a3a26" stroke-width="12" fill="none" stroke-linecap="round"/>'
    elif kind == "official": g += f'<ellipse cx="0" cy="-450" rx="112" ry="20" fill="#232338" stroke="{NAVY}" stroke-width="8"/><path d="M-70 -452 q0 -86 70 -86 q70 0 70 86Z" fill="#232338" stroke="{NAVY}" stroke-width="8"/><path d="M-40 -350 q40 20 80 0" stroke="#3b2a20" stroke-width="12" fill="none" stroke-linecap="round"/>'
    if sweat: g += "".join(f'<path d="M{sx} {-470 + ((t * 120 + i * 40) % 90):.0f} q-14 26 0 34 q14 -8 0 -34Z" fill="#7fc8f8" stroke="{NAVY}" stroke-width="4"/>' for i, sx in enumerate((-110, 110, 96)))
    return g + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += road(t, t * 300)
        rider = person(-170, -40, .62, t, "lorz", "grin", arm="wave")
        s += dust(250, 1500, t) + car(560, 1500 + 6 * math.sin(t * 20), t, 1.0, True, rider)
        s += txt("HE FINISHED FIRST", 540, 310, 92, "#fff", 22) + txt("IN AN OLYMPIC MARATHON", 540, 420, 70, "#fff", 18) + txt("BY CAR", 540, 560, 130, GOLD, 26)
        s += burst("1ST!", 860, 760, lk - e[0], 150, CORAL, 84, 8) + badge("NOT ON FOOT", 260, 760, lk - e[1], "#fff", 50)
    elif n == "setup":
        s += road(t, 0, ("#ffd27a", "#ffe9bf")) + thermo(890, 1180, (lk - e[1]) / .3 if lk > e[1] else 0) + barrel(200, 1430, .9)
        for i, px in enumerate((420, 600)): s += person(px, 1600, .8, t + i, ("hicks", "len")[i], "sad", walk=.7, arm="run", sweat=True)
        s += dust(700, 1560, t, .6)
        s += badge("ST. LOUIS, 1904", 540, 290, lk - e[0], "#fff", 64) + burst("~90°F", 840, 620, lk - e[1] - .05, 160, "#e23b3b", 74, 6) + badge("1 WATER STOP", 310, 980, lk - e[2], GOLD, 50)
    elif n == "lorz":
        if lk < SPLIT_LORZ:
            k = lk / SPLIT_LORZ; ride = lk > e[1]
            s += road(t, t * (320 if ride else 60))
            if not ride: s += person(470, 1600, 1.15, t, "lorz", "sad", arm="cramp", walk=.2) + burst("CRAMPS", 760, 760, lk - e[0], 150, "#e23b3b", 66, -6)
            else:
                rider = person(-170, -40, .62, t, "lorz", "grin", arm="wave"); s += dust(250, 1500, t) + car(560, 1500 + 6 * math.sin(t * 20), t, 1.0, True, rider)
                s += badge("FOR MILES", 540, 760, lk - e[1], GOLD, 64)
            s += badge("FRED LORZ", 540, 290, lk - e[0] + .08, "#fff", 72)
        else:
            k = (lk - SPLIT_LORZ) / (1 - SPLIT_LORZ); s += road(t, t * 120)
            s += banner(540, 1560, "FINISH", ease(cl((lk - e[2]) / .1)))
            s += person(540, 1600, 1.1, t, "lorz", "grin", walk=.6 if lk < e[2] else 0, arm="run" if lk < e[2] else "up")
            s += burst("1ST!", 820, 560, lk - e[2], 150, CORAL, 84, 8) + badge("FRED LORZ", 540, 290, 1, "#fff", 72)
    elif n == "caught":
        s += road(t, 0) + banner(540, 1560, "FINISH", 1)
        s += person(420, 1600, 1.1, t, "lorz", "shock" if lk > e[1] else "grin", arm="up" if lk < e[1] else "down")
        s += person(830, 1600, 1.1, t, "official", "angry", flip=True, arm="point")
        s += badge("CAUGHT", 540, 300, lk - e[0], "#fff", 72) + stamp("DISQUALIFIED", 540, 760, lk - e[1], -9, 96)
    elif n == "hicks":
        s += road(t, t * 80, ("#a6d8e6", "#f6e3b4"))
        s += person(400, 1600, 1.1, t, "hicks", "sad", walk=.35, arm="run", sweat=True) + person(820, 1600, 1.0, t, "trainer", "ok", flip=True, arm="hold")
        s += badge("THOMAS HICKS", 540, 290, lk - e[0], "#fff", 70)
        for i, (kd, lb) in enumerate((("vial", "STRYCHNINE"), ("egg", "EGG WHITES"), ("brandy", "BRANDY"))):
            x = 200 + i * 340; s += item(kd, x, 600, lk - e[i + 1]) + badge(lb, x, 790, lk - e[i + 1], (CORAL, CREAM, GOLD)[i], 36, "#fff" if i == 0 else NAVY)
    elif n == "carry":
        s += road(t, t * 60) + banner(540, 1560, "FINISH", ease(cl((lk - e[1]) / .12)))
        lift = 30 + 10 * math.sin(t * 6); legs = 1.0
        s += person(310, 1600, 1.05, t, "trainer", "angry", arm="lean", walk=.4) + person(770, 1600, 1.05, t, "trainer", "angry", flip=True, arm="lean", walk=.4)
        s += person(540, 1600 - lift, 1.05, t, "hicks", "dizzy", walk=legs, arm="up", sweat=True)
        s += badge("CARRIED", 540, 300, lk - e[0], "#fff", 76) + medal(880, 560, lk - e[1]) + badge("WINNER", 540, 470, lk - e[1] - .04, GOLD, 60)
    elif n == "chaos":
        if lk < SPLIT_CHAOS:
            s += road(t, 0, ("#bfe3c8", "#f6e3b4"))
            for i, (ax, ay) in enumerate(((150, 1150), (300, 1060), (900, 1120))): s += f'<g transform="translate({ax},{ay})"><rect x="-16" y="0" width="32" height="200" fill="#7a4b2f" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-30" r="110" fill="#5f9a2c" stroke="{NAVY}" stroke-width="8"/>' + apple(-40, -40, .35) + apple(40, 0, .35) + '</g>'
            cr = lk > e[1]
            s += person(560, 1600, 1.15, t, "felix", "sad" if cr else "grin", arm="cramp" if cr else "hold") + apple(690, 1290, .6, 10, cr)
            s += badge("APPLES", 540, 300, lk - e[0], "#fff", 72) + burst("CRAMPS", 780, 620, lk - e[1], 150, "#e23b3b", 66, -6)
        else:
            k = (lk - SPLIT_CHAOS) / (1 - SPLIT_CHAOS); s += road(t, t * 260)
            s += person(720, 1600, 1.0, t, "len", "shock", walk=1., arm="run", rot=-4) + dog(300 + 30 * math.sin(t * 4), 1600, t, .9)
            s += badge("CHASED", 540, 300, lk - e[2], "#fff", 72) + badge("A MILE OFF COURSE", 540, 480, lk - e[3], GOLD, 52)
    elif n == "share":
        s += road(t, 0)
        s += person(270, 1620, .95, t, "lorz", "grin", arm="point")
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 84, NAVY, 0) + txt("ALWAYS TAKES", 0, 60, 84, "#c8323c", 0) + txt("SHORTCUTS", 0, 170, 90, "#c8323c", 0) + '</g>'
        s += car(800, 1520, t, .6) if k > .1 else ""
    elif n == "ask":
        s += road(t, 0, ("#9fd3e8", "#f6e3b4")) + person(540, 1580, 1.3, t, "lorz", "grin", arm="up")
        k = lk - e[0]
        if k > 0:
            sw = 6 * math.sin(t * 5); s += badge("CHEATER", 275, 1120, k, "#e23b3b", 56, "#fff") + badge("GENIUS", 820, 1120, k, GOLD, 56)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("CHEATER OR", 0, -60, 116, "#fff", 24) + txt("GENIUS?", 0, 90, 130, GOLD, 24) + '</g>'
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
    def honky(f, d, vol):  # detuned "tack piano": two slightly detuned partial-rich tones
        return tone(f, d, vol, True) + tone(f * 1.006, d, vol * .7, True)
    # ragtime-style stride ("oom-pah") in F major, 2/4 feel at 100 bpm, eighth-note syncopated melody (new tempo, style, melody)
    beat = 60 / 100; e8 = beat / 2
    roots = [87.3, 87.3, 116.5, 87.3, 98, 130.8, 87.3, 130.8]; chords = [(349.2, 440, 523.3), (349.2, 440, 523.3), (349.2, 466.2, 587.3), (349.2, 440, 523.3), (392, 466.2, 587.3), (392, 523.3, 659.3), (349.2, 440, 523.3), (392, 466.2, 659.3)]
    mel = [698.5, 0, 880, 784, 0, 698.5, 587.3, 0, 523.3, 587.3, 0, 698.5, 784, 0, 0, 0, 932.3, 0, 880, 784, 0, 698.5, 784, 0, 659.3, 0, 784, 698.5, 0, 0, 0, 0]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 2) % 8
        if i % 2 == 0: add(mix, tone(roots[bar], beat * .8, .3, False), tt)
        else:
            for f in chords[bar]: add(mix, tone(f, beat * .45, .05, True), tt)
        for h in range(2):
            f = mel[(2 * i + h) % 32]
            if f: add(mix, honky(f, e8 * 1.3, .06), tt + h * e8)
        tt += beat; i += 1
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
