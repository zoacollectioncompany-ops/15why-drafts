#!/usr/bin/env python3
"""TH_20261209_S1 — Zheng Yi Sao (Ching Shih), the pirate queen who beat China's navy and retired pardoned (1807-1810).
Usage: python3 TH_20261209_S1_pirate-queen.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261209_S1_pirate-queen"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.04, "en-us"
SPD = {"hook": 1.3}; GAP = {"who": .5}  # extra beat after "who" so the NEW BOSS stamp can be read
LINES = [
 ("hook",  "This pirate queen beat China's navy."),
 ("who",   "In 1807, her pirate husband died. She took over his fleet."),
 ("size",  "Reports say she led 70,000 pirates on over 1,000 ships."),
 ("rules", "Her rules were strict: all loot was counted, then shared."),
 ("navy",  "The emperor's navy came for her. She beat it. More than once."),
 ("deal",  "In 1810, she traded her fleet for a pardon."),
 ("end",   "She kept her fortune, reportedly ran a gambling house, and lived to 69."),
 ("share", "Send this to someone who's secretly the boss."),
 ("ask",   "Criminal or queen?"),
]
EV = {"hook": [.12, .5, .85], "who": [.05, .68, .74, .82], "size": [.1, .62, .82], "rules": [.08, .3, .55, .85], "navy": [.08, .5, .64, .84],
      "deal": [.06, .5, .72], "end": [.08, .4, .72], "share": [.1, .6], "ask": [.1]}
SAY = {"who": "In eighteen oh seven, her pirate husband died. She took over his fleet.",
       "size": "Reports say she led seventy thousand pirates, on over a thousand ships.",
       "deal": "In eighteen ten, she traded her fleet for a pardon.",
       "end": "She kept her fortune, reportedly ran a gambling house, and lived to sixty-nine."}  # spoken form where the caption shows digits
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
# ---------- palette (new: jade sea / vermilion sails / lacquer red + gold, "South China Sea 1807") ----------
GOLD = "#ffd23f"; RED = "#e2402f"; JADE = "#2fa58c"; CREAM = "#fff4dc"; WOOD = "#8a5a3c"; DWOOD = "#5a3b28"; INK = "#1c1820"; BLUE = "#3a5fc0"
DAY = dict(sky=("#a6e3dc", "#fdf3cf"), cols=("#2fb0be", "#1f93a8", "#167a90"), sun="#fff6c9")
DUSK = dict(sky=("#ff8f5c", "#ffd98f"), cols=("#2a8fa3", "#1d7489", "#155c70"), sun="#fff0b3")
NIGHT = dict(sky=("#1d2456", "#5d4596"), cols=("#2b4496", "#21367c", "#182a63"), sun="#e9ecff")
def coin(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.3f})"><ellipse rx="40" ry="40" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><rect x="-13" y="-13" width="26" height="26" fill="none" stroke="#e0a800" stroke-width="6"/></g>'
def sea(t, sky, cols, sun, hy=1060, mid="", sunx=830):
    s = grad(*sky) + f'<circle cx="{sunx}" cy="400" r="120" fill="{sun}" opacity=".95"/>'
    for i, c in enumerate(cols):
        y = hy + i * 130
        pts = " ".join(f"{x},{y + 22 * math.sin(x / 110 + t * (2.2 + i * .7) + i * 1.7):.0f}" for x in range(-200, W + 240, 40))
        s += f'<polygon points="-200,{H + 300} {pts} {W + 240},{H + 300}" fill="{c}" stroke="{NAVY}" stroke-width="7"/>'
        if i == 0: s += mid
    return s
def junk(x, y, s=1., t=0., sail=RED, ph=0., flag=None, flip=False, rot=0.):
    bob = math.sin(t * 2.2 + ph) * 10; r = math.sin(t * 1.7 + ph) * 2.5 + rot
    g = f'<g transform="translate({x:.0f},{y + bob:.0f}) rotate({r:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for mx, mh, sw_ in ((-120, 300, 150), (30, 400, 210), (170, 250, 120)):
        g += f'<rect x="{mx - 7}" y="{-mh - 60}" width="14" height="{mh + 20}" fill="{DWOOD}" stroke="{NAVY}" stroke-width="5"/>'
        g += f'<path d="M{mx - sw_ / 2:.0f} {-mh - 30} Q{mx} {-mh - 62} {mx + sw_ / 2:.0f} {-mh - 30} L{mx + sw_ / 2 + 14:.0f} -92 Q{mx} -72 {mx - sw_ / 2 - 6:.0f} -92Z" fill="{sail}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
        for j in range(1, 5):
            yy = -mh - 30 + j * (mh - 62) / 5; g += f'<path d="M{mx - sw_ / 2 - 2:.0f} {yy:.0f} Q{mx} {yy - 14:.0f} {mx + sw_ / 2 + 6:.0f} {yy:.0f}" stroke="{NAVY}" stroke-width="5" fill="none" opacity=".5"/>'
    if flag: g += f'<path d="M37 -470 l96 24 l-96 28Z" fill="{flag}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    g += f'<path d="M-270 -78 Q-244 -104 -204 -62 L214 -62 Q252 -132 296 -150 L274 -18 Q252 44 192 44 L-172 44 Q-236 32 -270 -78Z" fill="{WOOD}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M-236 -18 L270 -18" stroke="{DWOOD}" stroke-width="10"/>' + "".join(f'<circle cx="{cx}" cy="12" r="11" fill="{INK}"/>' for cx in (-150, -60, 30, 120))
    return g + '</g>'
def deck(y=1400):
    s = f'<rect x="-200" y="{y - 120}" width="{W + 400}" height="26" rx="10" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(f'<rect x="{x}" y="{y - 100}" width="26" height="104" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/>' for x in range(-160, W + 200, 190))
    s += f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="#b5804a"/><rect x="-200" y="{y}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".35"/>'
    return s + "".join(f'<rect x="-200" y="{y + 90 + i * 110}" width="{W + 400}" height="7" fill="{DWOOD}" opacity=".45"/>' for i in range(5))
def chest(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .12) * s
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="-150" y="-100" width="300" height="160" rx="16" fill="{WOOD}" stroke="{NAVY}" stroke-width="10"/><path d="M-150 -100 Q0 -200 150 -100Z" fill="#a8703f" stroke="{NAVY}" stroke-width="10"/>' + coin(-70, -120, .8) + coin(0, -150, .8) + coin(70, -120, .8) + f'<rect x="-24" y="-60" width="48" height="56" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/></g>'
def scroll(x, y, k, w=660, h=640):
    if k <= 0: return ""
    sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/><rect x="{-w / 2 - 30}" y="{-h / 2 - 34}" width="{w + 60}" height="56" rx="28" fill="{RED}" stroke="{NAVY}" stroke-width="9"/><rect x="{-w / 2 - 30}" y="{h / 2 - 22}" width="{w + 60}" height="56" rx="28" fill="{RED}" stroke="{NAVY}" stroke-width="9"/></g>'
def lantern(x, y, t, ph=0., s=1.):
    r = math.sin(t * 2 + ph) * 5
    return f'<g transform="translate({x},{y}) rotate({r:.1f}) scale({s})"><path d="M0 -200 V-80" stroke="{NAVY}" stroke-width="7"/><ellipse cy="0" rx="78" ry="92" fill="{RED}" stroke="{NAVY}" stroke-width="9"/><path d="M-34 -84 Q-60 0 -34 84 M34 -84 Q60 0 34 84 M0 -92 V92" stroke="#b02a1e" stroke-width="7" fill="none"/><rect x="-40" y="-104" width="80" height="26" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><rect x="-40" y="78" width="80" height="26" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><path d="M0 104 v60" stroke="{GOLD}" stroke-width="10" stroke-linecap="round"/><ellipse cy="0" rx="120" ry="130" fill="#ffd98f" opacity=".18"/></g>'
def die(x, y, rot, n=5):
    pip = {1: [(0, 0)], 5: [(-18, -18), (18, -18), (0, 0), (-18, 18), (18, 18)], 6: [(-18, -20), (18, -20), (-18, 0), (18, 0), (-18, 20), (18, 20)]}[n]
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"><rect x="-42" y="-42" width="84" height="84" rx="16" fill="#fff" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<circle cx="{a}" cy="{b}" r="8" fill="{RED if n == 1 else NAVY}"/>' for a, b in pip) + '</g>'
# ---------- characters (same Truetoon build: thick navy outline, flat colour, big round head) ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "give": (14, -96), "wave": (14, -150), "hips": (48, -48)}
KINDS = {"queen": (RED, GOLD), "pirate": (JADE, "#1f6f66"), "pirate2": ("#e8a23a", "#b5771c"), "official": (BLUE, "#213a80")}
def person(x, y, s=1., t=0., kind="queen", mood="ok", walk=0., flip=False, arm="down", rot=0.):
    col, col2 = KINDS[kind]; skin = SKIN
    a = math.sin(t * 16) * 26 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y - 40:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'  # -40: feet stay clear of the caption band
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-40) rotate({sg * a:.1f})"><rect x="-30" y="0" width="64" height="34" rx="14" fill="{INK}" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><path d="M-84 -300 Q-96 -150 -110 -30 Q0 -10 110 -30 Q96 -150 84 -300Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M-60 -296 L10 -200 L-20 -32" stroke="{col2}" stroke-width="14" fill="none" stroke-linejoin="round"/><path d="M-100 -150 Q0 -128 100 -150" stroke="{col2 if kind != "queen" else INK}" stroke-width="20" fill="none"/>'
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * 80},-270) rotate({ar:.1f})"><rect x="-22" y="-14" width="44" height="106" rx="20" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="98" r="22" fill="{skin}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{skin}" stroke="{NAVY}" stroke-width="9"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-382" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-380" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-328" rx="16" ry="20" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -382 q16 -18 32 0 M18 -382 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 40 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-382" r="10" fill="{NAVY}"/><circle cx="34" cy="-382" r="10" fill="{NAVY}"/><path d="M-26 {-338 if mood == "ok" else -328} q28 {20 if mood == "ok" else -14} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if kind == "queen":  # swept-up hair, bun, gold hairpin
        g += f'<path d="M-94 -396 Q-104 -486 0 -484 Q104 -486 94 -396 Q56 -446 0 -446 Q-56 -446 -94 -396Z" fill="{INK}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><circle cx="0" cy="-506" r="44" fill="{INK}" stroke="{NAVY}" stroke-width="7"/>'
        g += f'<path d="M-70 -536 L74 -478" stroke="{GOLD}" stroke-width="12" stroke-linecap="round"/><circle cx="-70" cy="-536" r="14" fill="{RED}" stroke="{NAVY}" stroke-width="5"/>'
    elif kind in ("pirate", "pirate2"):  # head wrap with side knot
        bc = RED if kind == "pirate" else JADE
        g += f'<path d="M-94 -396 Q-104 -486 0 -484 Q104 -486 94 -396 Q0 -440 -94 -396Z" fill="{bc}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M92 -420 l46 -22 l-8 40 l34 14 l-60 4Z" fill="{bc}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif kind == "official":  # round court hat: dark brim, red crown, gold bead
        g += f'<path d="M-112 -428 Q0 -470 112 -428 Q0 -400 -112 -428Z" fill="{INK}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-76 -440 Q0 -560 76 -440 Q0 -462 -76 -440Z" fill="{RED}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><circle cx="0" cy="-512" r="15" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
    return g + '</g></g>'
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
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += sea(t, mid=junk(800, 1150, .82, t, RED, 0, GOLD) + junk(150, 1100, .4, t, RED, 2), **DUSK) + deck()
        s += person(330, 1610, 1.3, t, "queen", "grin", arm="point")
        s += txt("THIS PIRATE QUEEN", 540, 290, fit("THIS PIRATE QUEEN", 100, 940), "#fff", 24) + txt("BEAT", 540, 425, 128, "#ff5340", 24) + txt("CHINA'S NAVY", 540, 560, fit("CHINA'S NAVY", 124, 940), GOLD, 24)
        s += burst("BOOM!", 850, 1010, lk - e[0], 135, "#ff7a3d", 62, 10) + stamp("TRUE STORY", 620, 730, lk - e[1], -8, 84, "#2fa36a")
        if lk > e[2]: s += "".join(coin(560 + i * 90, 1330 - 120 * abs(math.sin((lk - e[2]) * 9 + i)), .7, t * 300 + i * 40) for i in range(3))
    elif n == "who":
        s += sea(t, mid=junk(790, 1140, .7, t, RED, 1, GOLD), **DAY) + deck()
        up = lk > e[3]
        s += person(250, 1610, 1.2, t, "queen", "grin" if up else "ok", arm="up" if up else "hips")
        s += person(650, 1620, .92, t + 1, "pirate", "grin" if up else "ok", flip=True, arm="up" if up else "down") + person(900, 1620, .92, t + 2, "pirate2", "grin" if up else "ok", flip=True, arm="up" if up else "down")
        s += badge("1807", 540, 290, lk - e[0], "#fff", 84) + badge("CHING SHIH", 540, 440, lk - e[1], GOLD, 76) + badge("ALSO KNOWN AS ZHENG YI SAO", 540, 570, lk - e[2], "#fff", 40)
        s += stamp("NEW BOSS", 560, 800, lk - e[3], -8, 120, RED)
    elif n == "size":
        s += sea(t, hy=980, **DAY)
        for i in range(3):
            for j in range(5): s += junk(((j * 330 + t * 46 * (1 + i) + i * 140) % 1650) - 280, 1090 + i * 200, .34 + i * .2, t, RED, j * 1.3 + i, GOLD if (i + j) % 2 else None)
        nn = int(70000 * ease(cl((lk - e[0]) / .3))) // 1000 * 1000
        k = lk - e[0]
        if k > 0: s += f'<g transform="translate(540,400) scale({back(k / .12):.3f})">' + txt(f"{nn:,}", 0, 0, 210, GOLD, 30) + txt("PIRATES", 0, 130, 100, "#fff", 22) + '</g>'
        s += badge("OVER 1,000 SHIPS", 540, 720, lk - e[1], RED, 64, "#fff") + badge("REPORTED ESTIMATES", 540, 850, lk - e[2], "#fff", 38)
    elif n == "rules":
        s += grad("#6b4530", "#4a2e20") + "".join(f'<rect x="-200" y="{320 + i * 180}" width="{W + 400}" height="8" fill="{INK}" opacity=".3"/>' for i in range(6)) + lantern(120, 420, t, 0, .8) + lantern(960, 420, t, 2, .8) + deck()
        s += scroll(600, 860, lk - e[0] + .06, 620, 600)
        if lk > e[0]: s += txt("HER RULES", 600, 700, 84, RED, 0)
        if lk > e[2]: s += txt("1. COUNT ALL LOOT", 600, 860, fit("1. COUNT ALL LOOT", 60, 540), NAVY, 0)
        if lk > e[3]: s += txt("2. THEN SHARE IT", 600, 980, fit("2. THEN SHARE IT", 60, 540), NAVY, 0)
        s += person(170, 1610, 1.1, t, "queen", "ok", arm="point") + chest(820, 1500, lk - e[2] + .1, .8)
        s += stamp("STRICT", 380, 350, lk - e[1], -10, 110, RED)
    elif n == "navy":
        k1 = lk - e[1]; away = ease(cl(k1 / .3)) if k1 > 0 else 0
        mid = junk(120, 1120, .45, t, RED, 0, flip=True) + junk(990 + 320 * away, 1110, .45, t, BLUE, 2, flip=away > .1)
        s += sea(t, mid=mid, sunx=540, **NIGHT) + junk(230, 1380, 1., t, RED, 1, GOLD, flip=True)
        s += junk(1320 - 450 * ease(cl(lk / .35)) + 640 * away, 1390, .95, t, BLUE, 3, "#fff" if away > .1 else GOLD, flip=away > .1, rot=-6 * away)
        s += badge("THE EMPEROR'S NAVY", 540, 290, lk - e[0], BLUE, 60, "#fff")
        s += burst("BOOM!", 548, 1160, k1, 150, "#ff7a3d", 70, -6) if 0 < k1 < .22 else ""
        s += stamp("SHE WON", 540, 600, lk - e[2], -8, 150, "#2fa36a") + badge("MORE THAN ONCE", 540, 820, lk - e[3], GOLD, 64)
    elif n == "deal":
        s += grad("#2f8f7c", "#1c5c52") + "".join(f'<rect x="{x}" y="380" width="110" height="1030" fill="{RED}" stroke="{NAVY}" stroke-width="9"/><rect x="{x - 16}" y="380" width="142" height="46" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>' for x in (10, 960))
        s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#d9b678"/><rect x="-200" y="1400" width="{W + 400}" height="14" fill="{NAVY}" opacity=".35"/>'
        k = lk - e[1]; mv = ease(cl(k / .25)) if k > 0 else 0
        s += person(250, 1610, 1.15, t, "queen", "grin" if lk > e[2] else "ok", arm="give") + person(830, 1610, 1.15, t, "official", "ok", flip=True, arm="give")
        s += junk(420 + 110 * mv, 1290, .22, t, RED, 0, GOLD)
        if k > 0: s += f'<g transform="translate({690 - 110 * mv:.0f},1250) rotate(-6) scale({back(k / .12):.3f})"><rect x="-95" y="-62" width="190" height="124" rx="10" fill="{CREAM}" stroke="{NAVY}" stroke-width="8"/>' + txt("PARDON", 0, 14, 40, RED, 0) + '</g>'
        s += badge("1810", 540, 290, lk - e[0], "#fff", 84) + badge("HER FLEET FOR A PARDON", 540, 440, k, GOLD, 56) + stamp("PARDONED", 540, 760, lk - e[2], -8, 130, "#2fa36a")
    elif n == "end":
        s += grad("#5a1f3a", "#a8433f") + lantern(150, 640, t, 0) + lantern(930, 640, t, 2)
        s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#6b2f2a"/>' + person(540, 1500, 1.25, t, "queen", "grin", arm="up" if lk > e[2] else "hips")
        s += f'<rect x="120" y="1380" width="840" height="60" rx="16" fill="{WOOD}" stroke="{NAVY}" stroke-width="9"/><rect x="180" y="1440" width="40" height="260" fill="{DWOOD}" stroke="{NAVY}" stroke-width="8"/><rect x="860" y="1440" width="40" height="260" fill="{DWOOD}" stroke="{NAVY}" stroke-width="8"/>'
        s += "".join(coin(220 + i * 62, 1350 - (i % 2) * 14, .6) for i in range(4))
        if lk > e[1]: j = cl((lk - e[1]) / .15); s += die(700 + 40 * j, 1330 - 150 * math.sin(math.pi * j), 360 * j, 6) + die(830 + 20 * j, 1332 - 110 * math.sin(math.pi * j), -300 * j + 12, 5)
        s += badge("KEPT HER FORTUNE", 540, 290, lk - e[0], GOLD, 62) + badge("GAMBLING HOUSE (REPORTEDLY)", 540, 430, lk - e[1], "#fff", 46) + stamp("LIVED TO 69", 540, 740, lk - e[2], -8, 110, "#2fa36a")
    elif n == "share":
        s += sea(t, mid=junk(840, 1150, .6, t, RED, 1, GOLD), **DAY) + deck() + person(170, 1600, .85, t, "queen", "grin", arm="point")
        s += card(lk - e[0], [("SEND THIS TO", NAVY, 84), ("SOMEONE WHO'S", NAVY, 84), ("SECRETLY", "#c8323c", 96), ("THE BOSS", "#c8323c", 96)])
        if lk > e[1]: s += "".join(coin(700 + i * 110, 1330 - 110 * abs(math.sin(t * 6 + i)), .75, t * 200) for i in range(3))
    elif n == "ask":
        s += sea(t, mid=junk(800, 1150, .82, t, RED, 0, GOLD) + junk(150, 1100, .4, t, RED, 2), **DUSK) + deck()
        s += person(540, 1610, 1.3, t, "queen", "grin", arm="up")
        k = lk - e[0]
        if k > 0:
            s += badge("CRIMINAL", 230, 940, k, "#e23b3b", 54, "#fff") + badge("QUEEN", 850, 940, k, GOLD, 58)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("CRIMINAL OR", 0, -60, 112, "#fff", 24) + txt("QUEEN?", 0, 90, 140, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(97)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def zither(f, d, vol):  # bright plucked string: fast-decaying upper partials, tiny downward bend
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .012 * np.exp(-x * 18))) / SR
        w = sum(np.sin(ph * h) / h ** 1.2 * np.exp(-x * (3 + h * 1.6)) for h in range(1, 8))
        return (w * np.minimum(1, x / .003) * vol).astype(np.float32)
    # D major pentatonic sea tune, 2/4 at 132 bpm: zither melody, woodblock off-beats, low drum on 1, gong every 8 bars (new scale, timbre, rhythm)
    beat = 60 / 132; e8 = beat / 2
    sc = [293.7, 329.6, 370., 440., 493.9, 587.3, 659.3, 740.]
    mel = [5, 4, 3, 4, 5, -1, 7, 5, 4, 3, 2, 3, 4, -1, 2, 0, 2, 3, 4, 5, 7, -1, 5, 4, 3, 4, 3, 2, 0, -1, 0, -1]
    tt = 0; i = 0
    while tt < DUR:
        m = int(.16 * SR); xx = np.arange(m) / SR
        if i % 4 == 0: add(mix, (np.sin(2 * np.pi * (80 * np.exp(-xx * 9) + 55) * xx) * np.exp(-xx * 15) * .34).astype(np.float32), tt)
        if i % 4 in (1, 3): add(mix, (np.sin(2 * np.pi * (1250 if i % 8 < 4 else 980) * xx) * np.exp(-xx * 70) * .1).astype(np.float32), tt)
        k = mel[i % 32]
        if k >= 0: add(mix, zither(sc[k], e8 * 2.4, .1), tt)
        if i % 8 == 0: add(mix, zither(73.4 if (i // 8) % 2 == 0 else 110., beat * 3, .2), tt)
        if i % 32 == 0:
            m2 = int(1.6 * SR); x2 = np.arange(m2) / SR; add(mix, (sum(np.sin(2 * np.pi * f * x2) for f in (98, 147.5, 201, 262.7)) * np.exp(-x2 * 2.4) * np.minimum(1, x2 / .01) * .045).astype(np.float32), tt)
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
