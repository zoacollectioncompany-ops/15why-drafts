#!/usr/bin/env python3
"""TH_20261208_S3 — Mansa Musa's gold and Cairo (1324). Usage: python3 TH_20261208_S3_mansa-musa.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261208_S3_mansa-musa"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.02, "en-us"
LINES = [
 ("hook",   "This king crashed gold's price. By giving it away."),
 ("who",    "Mansa Musa ruled the Mali Empire in West Africa."),
 ("trip",   "In 1324, he set off for Mecca with a huge caravan."),
 ("cairo",  "In Cairo, he handed out gold to official after official."),
 ("sultan", "Even the sultan of Egypt got a fortune in gold."),
 ("crash",  "So much gold flooded the city that its value fell."),
 ("years",  "Gold stayed cheap in Cairo for about twelve years."),
 ("share",  "Send this to someone who spends too much."),
 ("ask",    "Generous or reckless?"),
]
EV = {"hook": [.1, .45, .75], "who": [.08, .5, .8], "trip": [.06, .45, .8], "cairo": [.1, .45, .75], "sultan": [.1, .6], "crash": [.1, .5, .8], "years": [.1, .5, .85], "share": [.1, .6], "ask": [.1]}
SAY = {"who": "Mansa Moosa ruled the Mali Empire in West Africa.", "trip": "In thirteen twenty-four, he set off for Mecca with a huge caravan."}  # spoken form where the caption shows digits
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
# ---------- palette (new: saffron sand / Nile teal / terracotta "1324 Sahel to Cairo") ----------
GOLD = "#ffd23f"; SAND = "#f2c66d"; TERRA = "#c8643c"; NILE = "#2a9d8f"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; DEEP = "#7a3b5e"
DSKIN = "#8a5a3c"
def coin(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.3f})"><ellipse rx="40" ry="40" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><ellipse rx="24" ry="24" fill="none" stroke="#e0a800" stroke-width="6"/></g>'
def coin_fountain(x, y, t, k, n=14, spread=1.):
    if k <= 0: return ""
    s = ""
    for i in range(n):
        ph = (t * .9 + i / n) % 1; ang = -math.pi / 2 + (i % 7 - 3) * .28 * spread
        vx = math.cos(ang) * 520; vy = math.sin(ang) * 900
        px = x + vx * ph; py = y + vy * ph + 1300 * ph * ph
        s += coin(px, py, .75 * min(1, k * 6), ph * 720)
    return s
def domes(t, sky=("#ffb36b", "#ffe2b0")):
    s = grad(*sky) + f'<circle cx="840" cy="420" r="120" fill="#fff1c4" opacity=".9"/>'
    for x, w, h, c in ((-40, 260, 420, "#e8c48a"), (210, 220, 520, "#f0d49c"), (420, 300, 380, "#e2b878"), (700, 240, 480, "#f0d49c"), (930, 240, 400, "#e8c48a")):
        s += f'<rect x="{x}" y="{1400 - h}" width="{w}" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/>'
        s += f'<path d="M{x + 30} {1400 - h} Q{x + w / 2} {1400 - h - w * .7} {x + w - 30} {1400 - h}Z" fill="{NILE}" stroke="{NAVY}" stroke-width="8"/>' if w > 230 else f'<rect x="{x + w / 2 - 30}" y="{1400 - h - 240}" width="60" height="240" fill="{c}" stroke="{NAVY}" stroke-width="8"/><path d="M{x + w / 2 - 40} {1400 - h - 240} L{x + w / 2} {1400 - h - 330} L{x + w / 2 + 40} {1400 - h - 240}Z" fill="{NILE}" stroke="{NAVY}" stroke-width="7"/>'
        s += "".join(f'<path d="M{x + 40 + j * 70} {1400 - h + 120} v60 q0 -40 22 -40 q22 0 22 40 v-60" fill="#5a3b28" stroke="{NAVY}" stroke-width="5"/>' for j in range(max(1, int(w // 90))))
    return s + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#d9a85c"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
CAIRO = domes(0)
def sahel():
    s = grad("#7fc8e8", "#f6e0b0") + f'<circle cx="200" cy="360" r="100" fill="#fff1a8"/>'
    s += f'<path d="M-200 1250 Q300 1180 1300 1240 V1420 H-200Z" fill="#c9965a" stroke="{NAVY}" stroke-width="8"/>'
    g = f'<g transform="translate(560,1400)"><path d="M-380 0 V-380 L-300 -440 V-520 L-220 -440 L220 -440 L300 -520 V-440 L380 -380 V0Z" fill="#b8763f" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += f'<path d="M-90 0 V-560 L0 -660 L90 -560 V0Z" fill="#a8663a" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += "".join(f'<path d="M{x} {y} h-46" stroke="#6b4328" stroke-width="12" stroke-linecap="round"/>' for x, y in ((-90, -500), (-90, -380), (-90, -260), (-380, -300), (-380, -180)))
    g += "".join(f'<path d="M{x} {y} h46" stroke="#6b4328" stroke-width="12" stroke-linecap="round"/>' for x, y in ((90, -500), (90, -380), (90, -260), (380, -300), (380, -180)))
    g += f'<path d="M-40 0 v-120 q40 -50 80 0 v120Z" fill="#5a3b28" stroke="{NAVY}" stroke-width="7"/></g>'
    return s + g + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#d8a565"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
SAHEL = sahel()
def dunes(off):
    s = grad("#ffcf7a", "#ffefcf") + f'<circle cx="860" cy="380" r="110" fill="#fff6c9"/>'
    for i, (y, c) in enumerate(((1150, "#e8b25e"), (1280, "#dda24c"), (1400, "#d39440"))):
        pts = " ".join(f"{x},{y + 50 * math.sin((x + off * (i + 1) * .4) / 180 + i)}" for x in range(-200, W + 240, 40))
        s += f'<polygon points="-200,{H + 300} {pts} {W + 240},{H + 300}" fill="{c}" stroke="{NAVY}" stroke-width="7"/>'
    return s
def camel(x, y, t, s=1., load=True):
    b = math.sin(t * 9) * 18
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})">'
    for i, lx in enumerate((-90, -50, 60, 100)): g += f'<g transform="translate({lx},-170) rotate({b if i % 2 else -b:.0f})"><rect x="-12" y="0" width="24" height="170" rx="10" fill="#c99a5c" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<path d="M-150 -170 Q-150 -300 -60 -320 Q0 -380 60 -320 Q150 -300 150 -170Z" fill="#d9ad6c" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<path d="M140 -220 Q200 -300 190 -380 L250 -400 Q270 -380 240 -360 L220 -350 Q230 -280 170 -190Z" fill="#d9ad6c" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cx="232" cy="-382" r="7" fill="{NAVY}"/>'
    if load: g += f'<rect x="-80" y="-400" width="160" height="90" rx="20" fill="{TERRA}" stroke="{NAVY}" stroke-width="8"/>' + coin(-30, -400, .5) + coin(30, -410, .5)
    return g + '</g>'
def chest(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .12) * s
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="-150" y="-100" width="300" height="160" rx="16" fill="#8a5a3c" stroke="{NAVY}" stroke-width="10"/><path d="M-150 -100 Q0 -200 150 -100Z" fill="#a8703f" stroke="{NAVY}" stroke-width="10"/>' + coin(-70, -120, .8) + coin(0, -150, .8) + coin(70, -120, .8) + f'<rect x="-24" y="-60" width="48" height="56" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/></g>'
def board(x, y, k, crash, t):
    if k <= 0: return ""
    sc = back(k / .12)
    g = f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="-380" y="-260" width="760" height="520" rx="26" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>' + txt("GOLD VALUE", 0, -180, 60, NAVY, 0)
    pts = [(-300, -60), (-200, -80), (-100, -70)]
    c = ease(cl(crash))
    pts += [(-100 + 130 * c, -70 + 230 * c), (-100 + 330 * c, -70 + 250 * c)] if c > 0 else []
    g += f'<polyline points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in pts)}" fill="none" stroke="#e23b3b" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>'
    if c > .9: g += f'<path d="M{pts[-1][0]:.0f} {pts[-1][1]:.0f} l-50 -30 M{pts[-1][0]:.0f} {pts[-1][1]:.0f} l-20 -55" stroke="#e23b3b" stroke-width="18" stroke-linecap="round"/>'
    return g + '</g>'
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "give": (14, -96), "wave": (14, -150), "throw": (150, -60)}
KINDS = {"musa": ("#f6efe0", "#e0c88a", DSKIN), "emir": (NILE, "#1f6f66", "#c99a74"), "merchant": (TERRA, "#8a3f22", "#c99a74"), "sultan": ("#b8323c", "#7a1f28", "#d4a57c"), "traveler": ("#e8dcc0", "#b89f6a", "#6b4328")}
def person(x, y, s=1., t=0., kind="musa", mood="ok", walk=0., flip=False, arm="down", rot=0.):
    col, col2, skin = KINDS[kind]
    a = math.sin(t * 16) * 26 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-40) rotate({sg * a:.1f})"><rect x="-30" y="0" width="64" height="34" rx="14" fill="#6b4328" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><path d="M-84 -300 Q-96 -150 -110 -30 Q0 -10 110 -30 Q96 -150 84 -300Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M0 -300 V-30" stroke="{col2}" stroke-width="14"/><path d="M-100 -120 Q0 -100 100 -120" stroke="{col2}" stroke-width="12" fill="none"/>'
    if kind == "musa": g += f'<path d="M-60 -300 Q0 -250 60 -300" stroke="{GOLD}" stroke-width="16" fill="none"/>' + "".join(f'<circle cx="{-36 + i * 24}" cy="{-262 + abs(i - 1.5) * -6:.0f}" r="9" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for i in range(4))
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * 80},-270) rotate({ar:.1f})"><rect x="-22" y="-14" width="44" height="106" rx="20" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="98" r="22" fill="{skin}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{skin}" stroke="{NAVY}" stroke-width="9"/>'
    if kind in ("musa", "sultan", "emir"): g += f'<path d="M-70 -330 q70 70 140 0 q-10 50 -70 56 q-60 -6 -70 -56Z" fill="#2a1d18" stroke="{NAVY}" stroke-width="6"/>'
    ey = "#fff" if kind == "musa" else NAVY
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-338" rx="16" ry="20" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -350 q38 40 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-392" r="10" fill="{NAVY}"/><circle cx="34" cy="-392" r="10" fill="{NAVY}"/><path d="M-26 {-344 if mood == "ok" else -334} q28 {20 if mood == "ok" else -14} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if kind == "musa":
        g += f'<path d="M-80 -440 L-90 -540 L-45 -490 L0 -560 L45 -490 L90 -540 L80 -440Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-84" y="-450" width="168" height="26" rx="10" fill="#e0a800" stroke="{NAVY}" stroke-width="7"/>' + "".join(f'<circle cx="{cx}" cy="-437" r="8" fill="{c}" stroke="{NAVY}" stroke-width="4"/>' for cx, c in ((-40, "#e23b3b"), (0, NILE), (40, "#e23b3b")))
    elif kind in ("emir", "sultan", "merchant"):
        tc = {"emir": "#fff", "sultan": "#fff", "merchant": "#f2e2b8"}[kind]
        g += f'<path d="M-96 -420 Q-100 -520 0 -526 Q100 -520 96 -420 Q0 -450 -96 -420Z" fill="{tc}" stroke="{NAVY}" stroke-width="8"/><path d="M-90 -470 Q0 -440 90 -480 M-80 -500 Q0 -470 84 -506" stroke="#d8cfb8" stroke-width="7" fill="none"/>'
        if kind == "sultan": g += f'<circle cx="0" cy="-470" r="18" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/><path d="M0 -488 q18 -50 -6 -80" stroke="{TERRA}" stroke-width="10" fill="none" stroke-linecap="round"/>'
    elif kind == "traveler": g += f'<path d="M-96 -410 Q-100 -510 0 -516 Q100 -510 96 -410 Q0 -440 -96 -410Z" fill="#e8dcc0" stroke="{NAVY}" stroke-width="8"/>'
    return g + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += CAIRO + person(540, 1600, 1.3, t, "musa", "grin", arm="throw") + coin_fountain(820, 1200, t, lk - e[0] + .12, 12, .7)
        s += txt("THIS KING", 540, 290, 116, "#fff", 24) + txt("CRASHED", 540, 420, 116, "#ff5d5d", 24) + txt("GOLD'S PRICE", 540, 550, 112, GOLD, 24)
        s += stamp("BY GIVING IT AWAY", 540, 780, lk - e[1], -8, 70, "#2fa36a") + burst("FREE!", 860, 1000, lk - e[2], 130, CORAL, 64, 10)
    elif n == "who":
        s += SAHEL + person(250, 1620, 1.15, t, "musa", "ok", arm="wave")
        s += badge("MANSA MUSA", 540, 290, lk - e[0], "#fff", 76) + badge("MALI EMPIRE", 600, 520, lk - e[1], GOLD, 64) + badge("WEST AFRICA", 680, 680, lk - e[2], "#fff", 52)
    elif n == "trip":
        off = t * 200; s += dunes(off)
        for i in range(5): s += camel(980 - i * 270 + (t * 60) % 270, 1560 - (i % 2) * 30, t + i * .3, .62)
        s += person(540, 1640, .9, t, "musa", "grin", walk=.6, arm="point")
        s += badge("1324", 540, 290, lk - e[0], "#fff", 84) + badge("TO MECCA", 540, 450, lk - e[1], GOLD, 66) + stamp("HUGE CARAVAN", 540, 700, lk - e[2], -8, 96, TERRA)
    elif n == "cairo":
        s += CAIRO + person(250, 1620, 1.15, t, "musa", "grin", arm="give")
        for i, (px, kd) in enumerate(((620, "emir"), (880, "merchant"))): s += person(px, 1620, 1.0, t + i, kd, "shock" if lk > e[1] + i * .25 else "ok", flip=True, arm="up" if lk > e[1] + i * .25 else "hold")
        for i in range(3):
            k = lk - e[1] - i * .12
            if k > 0: s += coin(380 + 200 * ease(cl(k / .2)) + i * 120, 1240 - 160 * math.sin(math.pi * cl(k / .2)), .9, k * 400)
        s += badge("CAIRO", 540, 290, lk - e[0], "#fff", 80) + badge("GOLD FOR OFFICIALS", 540, 470, lk - e[2], GOLD, 54)
    elif n == "sultan":
        s += grad("#4a2f6b", "#8a4f7a") + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#5a2f3a"/>' + "".join(f'<rect x="{x}" y="420" width="90" height="980" fill="#e2b878" stroke="{NAVY}" stroke-width="8"/>' for x in (40, 950))
        s += f'<path d="M-200 420 Q540 200 1280 420" stroke="{GOLD}" stroke-width="20" fill="none"/>'
        s += person(720, 1620, 1.2, t, "sultan", "shock" if lk > e[1] else "ok", flip=True, arm="up" if lk > e[1] else "down") + person(220, 1620, 1.0, t, "musa", "grin", arm="give")
        s += chest(470, 1330, lk - e[0] + .05, .9) + badge("EVEN THE SULTAN!", 540, 420, lk - e[0], CORAL, 64, "#fff")
    elif n == "crash":
        s += CAIRO + coin_fountain(540, 300, t, 1, 18, 2.2) if lk > e[0] else CAIRO
        s += board(540, 900, lk - e[0] + .05, (lk - e[1]) / .3, t) + person(860, 1640, .95, t, "merchant", "shock", flip=True, arm="up")
        s += stamp("VALUE FELL", 500, 1290, lk - e[2], -8, 110)
    elif n == "years":
        s += CAIRO; k = lk - e[0]; yr = int(1 + 11 * ease(cl((lk - .05) / .7)))
        s += f'<g transform="translate(540,880) scale({back(k / .12) if k > 0 else 0:.3f})"><rect x="-220" y="-250" width="440" height="500" rx="26" fill="#fff" stroke="{NAVY}" stroke-width="10"/><rect x="-220" y="-250" width="440" height="120" rx="26" fill="{TERRA}" stroke="{NAVY}" stroke-width="10"/>' + txt("YEAR", 0, -168, 64, "#fff", 0) + txt(str(yr), 0, 120, 230, NAVY, 0) + '</g>'
        s += person(200, 1640, .9, t, "merchant", "grin", arm="hold") + badge("GOLD STAYED CHEAP", 540, 300, lk - e[1], GOLD, 56) + badge("ABOUT 12 YEARS", 540, 1300, lk - e[2], "#fff", 60)
    elif n == "share":
        s += CAIRO + person(250, 1640, .95, t, "musa", "grin", arm="point")
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 84, NAVY, 0) + txt("SPENDS", 0, 60, 92, "#c8323c", 0) + txt("TOO MUCH", 0, 170, 92, "#c8323c", 0) + '</g>'
        s += coin_fountain(800, 1300, t, 1 if k > .1 else 0, 8, .8)
    elif n == "ask":
        s += SAHEL + person(540, 1600, 1.3, t, "musa", "grin", arm="up")
        k = lk - e[0]
        if k > 0:
            s += badge("GENEROUS", 250, 1120, k, NILE, 56, "#fff") + badge("RECKLESS", 830, 1120, k, "#e23b3b", 56, "#fff")
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("GENEROUS OR", 0, -60, 112, "#fff", 24) + txt("RECKLESS?", 0, 90, 126, GOLD, 24) + '</g>'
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
    def oud(f, d, vol):  # plucked lute-ish: saw-like partials with quick decay and slight bend
        m = int(d * SR); x = np.arange(m) / SR; ff = f * (1 + .01 * np.exp(-x * 30))
        w = sum(np.sin(2 * np.pi * np.cumsum(ff) / SR * h) / h for h in range(1, 6))
        return (w * np.minimum(1, x / .004) * np.exp(-x * 5) * vol).astype(np.float32)
    # E Phrygian-dominant groove at 96 bpm, 4/4 with frame-drum pattern (doum . tek tek doum . tek .) (new mode, timbre, rhythm)
    beat = 60 / 96; e8 = beat / 2
    sc = [164.8, 174.6, 207.7, 220, 246.9, 261.6, 293.7, 329.6]
    mel = [7, 6, 5, 4, 5, 4, 2, 1, 0, 1, 2, 4, 2, 1, 0, -1, 4, 5, 7, 6, 5, 4, 5, 6, 7, -1, 6, 5, 4, 2, 1, 0]
    drum = [2, 0, 1, 1, 2, 0, 1, 0]
    tt = 0; i = 0
    while tt < DUR:
        d = drum[i % 8]; m = int(.18 * SR); xx = np.arange(m) / SR
        if d == 2: add(mix, (np.sin(2 * np.pi * (90 * np.exp(-xx * 8) + 50) * xx) * np.exp(-xx * 14) * .35).astype(np.float32), tt)
        elif d == 1: add(mix, (rng.standard_normal(m) * np.exp(-xx * 60) * .12).astype(np.float32), tt)
        k = mel[i % 32]
        if k >= 0: add(mix, oud(sc[k] * 2, e8 * 1.8, .07), tt)
        if i % 8 == 0: add(mix, tone(82.4, beat * 3.5, .16, False), tt)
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
