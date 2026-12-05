#!/usr/bin/env python3
"""TH_20261205_S2 — Emperor Norton of San Francisco (1859). Usage: python3 TH_20261205_S2_emperor-norton.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261205_S2_emperor-norton"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "A broke man declared himself Emperor of America."),
 ("rice",    "San Francisco, 1859. Joshua Norton had lost his fortune on a rice gamble."),
 ("paper",   "On September seventeenth, he walked into a newspaper office. The paper printed his proclamation."),
 ("decree",  "It named him Emperor of these United States. He then ordered Congress abolished."),
 ("ignored", "Congress ignored him. But San Francisco played along."),
 ("bond",    "Merchants honored his fifty-cent imperial bonds."),
 ("end",     "He reigned for twenty-one years. Estimates say ten thousand or more people came to his funeral."),
 ("ask",     "Would you have bowed?"),
]
EV = {"hook": [.42, .62, .84], "rice": [.05, .5, .8], "paper": [.05, .3, .62], "decree": [.1, .52, .8], "ignored": [.1, .5, .8], "bond": [.1, .45, .8], "end": [.1, .4, .62], "ask": [.1]}
SAY = {"rice": "San Francisco, eighteen fifty-nine. Joshua Norton had lost his fortune on a rice gamble."}  # spoken form where the caption shows digits
SPLIT_END = .34  # funeral half of the "end" scene starts here (share of the line)
SPLIT_IGN = .40  # street half of the "ignored" scene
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
# ---------- backgrounds ----------
GOLD = "#ffd23f"
def cloudy(c="#fff", o=.55): return f'<g fill="{c}" opacity="{o}"><ellipse cx="200" cy="420" rx="170" ry="40"/><ellipse cx="300" cy="392" rx="100" ry="42"/><ellipse cx="840" cy="560" rx="190" ry="38"/><ellipse cx="930" cy="534" rx="96" ry="40"/></g>'
HCOL = ["#e8a0a0", "#f4d58d", "#9ed0c0", "#b7a6e0", "#f2b68a"]; RCOL = ["#a8506a", "#b9803a", "#4f8f80", "#7a64b0", "#b9603a"]
def house(x, y, w, h, i):
    c, r = HCOL[i % 5], RCOL[i % 5]; s = f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<path d="M{x - 14} {y - h} L{x + w / 2} {y - h - 90} L{x + w + 14} {y - h}Z" fill="{r}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    for r_ in range(2 + (i % 2)):
        for c_ in range(2): s += f'<rect x="{x + 30 + c_ * (w - 120)}" y="{y - h + 36 + r_ * 112}" width="60" height="78" rx="10" fill="#ffe9a8" stroke="{NAVY}" stroke-width="6"/><path d="M{x + 60 + c_ * (w - 120)} {y - h + 36 + r_ * 112} v78 M{x + 30 + c_ * (w - 120)} {y - h + 75 + r_ * 112} h60" stroke="{NAVY}" stroke-width="4"/>'
    return s + f'<rect x="{x + w / 2 - 28}" y="{y - 120}" width="56" height="120" rx="10" fill="#6b4a2f" stroke="{NAVY}" stroke-width="7"/>'
def street(off=0., sky=("#5b3f8c", "#ffb36b")):
    s = grad(*sky) + '<circle cx="800" cy="820" r="130" fill="#ffe3a3"/>' + cloudy("#ffd7e8", .5)
    s += f'<path d="M-200 1010 Q60 780 330 960 Q560 840 820 980 Q1010 880 1300 1010 V1420 H-200Z" fill="#7d5ba6" opacity=".85"/>'
    k0 = int(off // 270)
    for j in range(-1, 6):
        i = j + k0; x = j * 270 - (off % 270); h = 330 + (i * 53 % 4) * 40; s += house(round(x), 1412, 246, h, i % 5)
    s += f'<rect x="-200" y="1404" width="{W + 400}" height="900" fill="#a8896b"/><rect x="-200" y="1404" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    s += "".join(f'<path d="M{-100 + ((i * 190 - off * 1.4) % 1400):.0f} {1480 + (i % 3) * 90} h90" stroke="#8a6c50" stroke-width="10" stroke-linecap="round"/>' for i in range(8))
    return s
STREET = street(); NIGHT = street(0, ("#262449", "#7a5aa0"))
def warehouse():
    s = grad("#d9b77a", "#f1dcaa") + f'<rect x="-200" y="1380" width="{W + 400}" height="900" fill="#8a5a3c"/><rect x="-200" y="1380" width="{W + 400}" height="14" fill="{NAVY}" opacity=".3"/>'
    s += "".join(f'<rect x="-200" y="{1420 + i * 110}" width="{W + 400}" height="8" fill="#6b4328"/>' for i in range(5))
    s += "".join(f'<rect x="{x}" y="{y}" width="190" height="190" rx="10" fill="#b98d54" stroke="{NAVY}" stroke-width="8"/><path d="M{x} {y} L{x + 190} {y + 190} M{x + 190} {y} L{x} {y + 190}" stroke="#8a6a3c" stroke-width="7"/>' for x, y in ((-30, 900), (150, 900), (60, 710)))
    s += f'<rect x="760" y="460" width="260" height="250" rx="14" fill="#7fc8f8" stroke="{NAVY}" stroke-width="9"/><path d="M890 460 V710 M760 585 H1020" stroke="{NAVY}" stroke-width="8"/>'
    return s
WARE = warehouse()
def office():
    s = grad("#8c6a4b", "#c79c6a") + f'<rect x="-200" y="1380" width="{W + 400}" height="900" fill="#5a3b28"/><rect x="-200" y="1380" width="{W + 400}" height="14" fill="{NAVY}" opacity=".35"/>'
    s += "".join(f'<rect x="-200" y="{1420 + i * 110}" width="{W + 400}" height="8" fill="#432b1c"/>' for i in range(5))
    s += f'<rect x="90" y="470" width="300" height="400" rx="18" fill="#2c3466" stroke="{NAVY}" stroke-width="10"/><circle cx="240" cy="560" r="46" fill="#ffe9a8"/><path d="M90 670 h300 M240 470 v400" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<path d="M720 250 v120" stroke="{NAVY}" stroke-width="7"/><path d="M660 370 h120 l24 60 h-168Z" fill="#ffd23f" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    s += f'<rect x="640" y="1180" width="360" height="210" rx="14" fill="#7a5236" stroke="{NAVY}" stroke-width="9"/><rect x="620" y="1150" width="400" height="42" rx="12" fill="#a8703f" stroke="{NAVY}" stroke-width="9"/>'
    s += "".join(f'<rect x="{690 + i * 10}" y="{1110 - i * 22}" width="170" height="40" rx="5" fill="#fff8e6" stroke="{NAVY}" stroke-width="6"/>' for i in range(3))
    return s
OFFICE = office()
def shop():
    s = grad("#ffe6a8", "#ffcf8a") + "".join(f'<rect x="-200" y="{500 + i * 190}" width="{W + 400}" height="18" fill="#a8703f" stroke="{NAVY}" stroke-width="6"/>' for i in range(3))
    for i in range(3):
        for j in range(9): s += f'<rect x="{-20 + j * 130}" y="{412 + i * 190}" width="{70 + (j * i) % 3 * 12}" height="{88 - (j % 2) * 24}" rx="12" fill="{["#e8a0a0", "#9ed0c0", "#b7a6e0", "#f4d58d"][(i + j) % 4]}" stroke="{NAVY}" stroke-width="6"/>'
    s += "".join(f'<rect x="{-20 + i * 140}" y="170" width="70" height="200" fill="{"#e23b3b" if i % 2 == 0 else "#fff"}"/>' for i in range(9))
    s += f'<rect x="-200" y="150" width="{W + 400}" height="24" fill="{NAVY}" opacity=".25"/><rect x="-200" y="1380" width="{W + 400}" height="900" fill="#8a5a3c"/>'
    return s
SHOPBG = shop()
def counter():
    return f'<rect x="-100" y="1290" width="{W + 200}" height="260" rx="14" fill="#a8703f" stroke="{NAVY}" stroke-width="10"/><rect x="-120" y="1262" width="{W + 240}" height="44" rx="14" fill="#c98e55" stroke="{NAVY}" stroke-width="10"/>'
def capitol(x, y, k=1.):
    g = f'<g transform="translate({x},{y}) scale({k})"><rect x="-420" y="-110" width="840" height="110" fill="#e9e3d4" stroke="{NAVY}" stroke-width="9"/><rect x="-370" y="-170" width="740" height="64" fill="#f4efe2" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<rect x="-330" y="-480" width="660" height="316" fill="#f7f2e6" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<rect x="{-300 + i * 120}" y="-460" width="52" height="290" rx="8" fill="#fff" stroke="{NAVY}" stroke-width="7"/>' for i in range(6))
    g += f'<path d="M-370 -480 L0 -620 L370 -480Z" fill="#efe9da" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-170" y="-690" width="340" height="80" fill="#e9e3d4" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<path d="M-160 -690 Q0 -950 160 -690Z" fill="#cfd8e6" stroke="{NAVY}" stroke-width="9"/><path d="M0 -900 V-1010" stroke="{NAVY}" stroke-width="9"/><path d="M0 -1010 h90 v50 h-90Z" fill="{RED}" stroke="{NAVY}" stroke-width="6"/>'
    return g + '</g>'
def sack(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.3f})"><path d="M-80 0 Q-96 -90 -70 -150 L-30 -166 L-34 -190 L34 -190 L30 -166 L70 -150 Q96 -90 80 0Z" fill="#e3c88e" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-36 -176 h72" stroke="#a8703f" stroke-width="10"/>' + txt("RICE", 0, -62, 46, NAVY, 0) + '</g>'
def crown(x, y, s=1.):
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})"><path d="M-64 0 L-76 -76 L-38 -44 L0 -100 L38 -44 L76 -76 L64 0Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-66" y="-8" width="132" height="22" rx="8" fill="#e0a800" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-102" r="11" fill="#e23b3b" stroke="{NAVY}" stroke-width="5"/><circle cx="-76" cy="-78" r="9" fill="#2e4f9e" stroke="{NAVY}" stroke-width="5"/><circle cx="76" cy="-78" r="9" fill="#2e4f9e" stroke="{NAVY}" stroke-width="5"/></g>'
def paper(x, y, k=1., rot=-4, big=True):
    if k <= 0: return ""
    sc = back(k / .14)
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><rect x="-250" y="-290" width="500" height="580" rx="10" fill="#fff8e6" stroke="{NAVY}" stroke-width="10"/><rect x="-220" y="-262" width="440" height="70" fill="none"/>'
    g += txt("THE BULLETIN", 0, -212, 46, NAVY, 0) + f'<rect x="-220" y="-190" width="440" height="8" fill="{NAVY}"/>' + txt("PROCLAMATION", 0, -110, 52, RED, 0) + f'<rect x="-220" y="-86" width="440" height="6" fill="{NAVY}"/>'
    g += "".join(f'<rect x="-220" y="{-58 + i * 36}" width="{440 - (i % 3) * 60}" height="12" rx="6" fill="#b9aa8a"/>' for i in range(10))
    return g + '</g>'
def bond(x, y, k=1., rot=-5):
    if k <= 0: return ""
    sc = back(k / .14)
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><rect x="-290" y="-170" width="580" height="340" rx="16" fill="#fff4cf" stroke="{NAVY}" stroke-width="10"/><rect x="-262" y="-142" width="524" height="284" rx="10" fill="none" stroke="#c9773c" stroke-width="8" stroke-dasharray="3 12" stroke-linecap="round"/>'
    return g + txt("IMPERIAL BOND", 0, -50, 60, NAVY, 0) + txt("50 CENTS", 0, 60, 84, RED, 0) + f'<circle cx="-200" cy="90" r="34" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><circle cx="200" cy="90" r="34" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/></g>'
def coins(x, y, n):
    return "".join(f'<ellipse cx="{x}" cy="{y - i * 18}" rx="46" ry="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>' for i in range(n))
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "stop": (14, -130), "wave": (14, -150)}
KINDS = {"norton": ("#2f56b8", "#f1ede0"), "civil": ("#8a5a3c", "#3d3d55"), "gent": ("#4e7d6a", "#3d3d55"), "shop": ("#f1ede0", "#6b4a2f"), "mourner": ("#2a2a3a", "#1d1d2b"), "senator": ("#7a64b0", "#3d3d55")}
def person(x, y, s=1., t=0., kind="norton", mood="ok", walk=0., flip=False, arm="down", rot=0., crown_off=None):
    col, col2 = KINDS[kind]; beard = kind in ("norton", "civil")
    a = math.sin(t * 16) * 30 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if kind == "norton": g += ''.join(f'<circle cx="{bx}" cy="{-262 + i * 40}" r="9" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for i in range(4) for bx in (-24, 24)) + f'<path d="M-70 -292 L70 -150" stroke="#e23b3b" stroke-width="16" stroke-linecap="round"/>'
    elif kind == "civil": g += f'<path d="M-30 -300 L0 -240 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-210" r="8" fill="{GOLD}"/><circle cx="0" cy="-170" r="8" fill="{GOLD}"/>'
    elif kind == "gent": g += f'<rect x="-40" y="-300" width="80" height="170" fill="#f1ede0" stroke="{NAVY}" stroke-width="7"/><path d="M-12 -296 L0 -264 L12 -296Z" fill="{RED}" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "shop": g += f'<rect x="-62" y="-236" width="124" height="130" rx="14" fill="#c9773c" stroke="{NAVY}" stroke-width="8"/>'
    elif kind == "senator": g += f'<path d="M-30 -300 L0 -240 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/><rect x="-16" y="-240" width="32" height="130" fill="#3d3d55" stroke="{NAVY}" stroke-width="5"/>'
    else: g += f'<path d="M-30 -300 L0 -250 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/>'
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-19" y="-16" width="38" height="108" rx="19" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="98" r="23" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    if kind == "norton": g += ''.join(f'<g transform="translate({sx},-292)"><rect x="-44" y="-16" width="88" height="34" rx="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><path d="M-30 18 v16 M-10 18 v18 M10 18 v18 M30 18 v16" stroke="#e0a800" stroke-width="8" stroke-linecap="round"/></g>' for sx in (-84, 84))
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if beard: g += f'<path d="M-84 -366 q0 96 84 96 q84 0 84 -96 q-84 46 -168 0Z" fill="#d6cfc4" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-338 if mood == "ok" else -326} q28 {24 if mood == "ok" else -16} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
        if mood == "angry": g += f'<path d="M-56 -424 L-14 -406 M60 -424 L18 -406" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    if kind in ("gent", "shop", "senator"): g += f'<path d="M-40 -354 q40 -22 80 0" stroke="#4a3322" stroke-width="12" fill="none" stroke-linecap="round"/>'
    if kind == "norton":
        g += f'<ellipse cx="0" cy="-446" rx="140" ry="22" fill="#1f3a8a" stroke="{NAVY}" stroke-width="8"/><path d="M-92 -448 q0 -62 18 -78 h148 q18 16 18 78Z" fill="#2f56b8" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-90 -466 h180" stroke="{GOLD}" stroke-width="16"/>'
        g += f'<path d="M62 -516 q86 -46 74 -170" stroke="{NAVY}" stroke-width="22" fill="none" stroke-linecap="round"/><path d="M62 -516 q86 -46 74 -170" stroke="#2fb67a" stroke-width="12" fill="none" stroke-linecap="round"/><circle cx="136" cy="-690" r="14" fill="#e23b3b" stroke="{NAVY}" stroke-width="5"/>'
        if crown_off is not None: g += crown(0, -528 - crown_off, .95)
    elif kind == "civil": g += f'<ellipse cx="0" cy="-446" rx="132" ry="22" fill="#2a2a3a" stroke="{NAVY}" stroke-width="8"/><rect x="-78" y="-570" width="156" height="126" rx="14" fill="#2a2a3a" stroke="{NAVY}" stroke-width="8"/><path d="M-78 -480 h156" stroke="{RED}" stroke-width="16"/>'
    elif kind in ("gent", "mourner", "senator"): g += f'<ellipse cx="0" cy="-446" rx="120" ry="20" fill="#232338" stroke="{NAVY}" stroke-width="8"/><rect x="-70" y="-566" width="140" height="124" rx="12" fill="#232338" stroke="{NAVY}" stroke-width="8"/><path d="M-70 -478 h140" stroke="{"#7a64b0" if kind == "mourner" else GOLD}" stroke-width="14"/>'
    else: g += f'<ellipse cx="0" cy="-456" rx="104" ry="34" fill="#fff" stroke="{NAVY}" stroke-width="8"/><path d="M-76 -466 q0 -92 76 -92 q76 0 76 92Z" fill="#fff" stroke="{NAVY}" stroke-width="8"/>'
    return g + '</g></g>'
def crowd(t, k, rows=((330, 1530, .56), (520, 1470, .5))):
    s = ""; n = 0
    for xs, y, sc in ((x, y, sc) for _, y, sc in rows for x in range(40, 1060, 118) if abs(x - 540) > 190):
        n += 1
        if k * 22 < n % 22 + 1 and k < 1: continue
        s += person(xs + (n % 3) * 14, y - (n % 2) * 40, sc, t + n * .1, kind="mourner", mood="sad", arm="down", rot=(n % 3 - 1) * 2)
    return s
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
        s += STREET
        kc = (lk - (e[0] - .16)) / .16; co = None if kc <= 0 else 640 * (1 - ease(kc)) + 10 * math.sin(t * 9) * (1 if kc >= 1 else 0)
        s += person(540, 1565 - abs(math.sin(t * 5)) * 8, 1.3, t, "norton", "grin", arm="up", crown_off=co)
        s += txt("A BROKE MAN", 540, 290, 108, "#fff", 22) + txt("DECLARED HIMSELF", 540, 410, 84, GOLD, 22)
        s += burst("EMPEROR?!", 540, 640, lk - e[0], 320, "#ff5d5d", 82) + badge("BROKE", 215, 1060, lk - e[1], "#fff", 54) + badge("OF AMERICA", 800, 1060, lk - e[2], GOLD, 54)
    elif n == "rice":
        s += WARE
        for i, (sx, sy) in enumerate(((760, 1540), (930, 1540), (845, 1368), (760, 1196), (930, 1196)) if False else ((690, 1540), (870, 1540), (780, 1372), (960, 1372), (870, 1204), (690, 1204))):
            k = lk - e[1] - i * .028
            if k > 0: s += sack(sx, sy - (1 - ease(k / .1)) * 900, 1.0, (i % 3 - 1) * 4 if k > .1 else k * 90)
        s += person(250, 1565, 1.25, t, "civil", "shock" if lk < e[1] + .12 else "sad", arm="up" if lk < e[1] + .12 else "down")
        k = lk - e[1]; ch = cl(k / .3) if k > 0 else 0
        s += badge("SAN FRANCISCO, 1859", 540, 300, lk - e[0], size=58)
        if k > 0:
            sc = back(k / .12); pts = " ".join(f"{-240 + i * 80:.0f},{-70 + (i * 40 if i < 3 else 120 + (i - 3) * 22 + (i % 2) * 18):.0f}" for i in range(7))
            s += f'<g transform="translate(540,640) scale({sc:.3f})"><rect x="-300" y="-180" width="600" height="360" rx="26" fill="#fff" stroke="{NAVY}" stroke-width="10"/>' + txt("RICE PRICE", 0, -120, 48, NAVY, 0) + f'<polyline points="{pts}" fill="none" stroke="#e23b3b" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1000" stroke-dashoffset="{1000 * (1 - ch):.0f}"/></g>'
        s += stamp("BROKE", 540, 960, lk - e[2], -9, 150)
    elif n == "paper":
        s += OFFICE
        wk = cl((lk - .08) / .34); nx = -200 + ease(wk) * 480
        s += paper(540, 700, lk - e[2], -4)
        s += person(nx, 1565, 1.15, t, "norton", "ok", walk=1 - ease(wk * 1.5 - .5) if wk < 1 else 0, arm="stop" if wk >= 1 else "down")
        s += person(900, 1565, 1.15, t, "senator", "shock" if lk > e[1] else "ok", flip=True, arm="down") if True else ""
        s += badge("SEPT 17, 1859", 540, 300, lk - e[0], size=68) + stamp("PRINTED", 560, 830, lk - e[2] - .1, -8, 104, "#e23b3b")
    elif n == "decree":
        s += street(0, ("#3f4a8a", "#ffb87a")) + capitol(640, 1410, .98)
        s += person(250, 1565, 1.3, t, "norton", "grin", arm="point" if lk > e[1] - .06 else "up")
        s += burst("EMPEROR!", 540, 410, lk - e[0], 300, "#e23b3b", 96) + badge("CONGRESS", 700, 700, lk - e[1], "#fff", 60) + stamp("ABOLISHED", 690, 960, lk - e[2], -9, 96)
    elif n == "ignored":
        if lk < SPLIT_IGN:
            s += street(0, ("#3f4a8a", "#ffb87a")) + capitol(540, 1410, .98)
            for i in range(5): s += person(120 + i * 210 - ease(cl(lk * 2.2)) * 0, 1565, .58, t + i * .2, "senator", "ok", walk=.6, arm="hold", flip=i % 2 == 1)
            s += stamp("IGNORED", 540, 560, lk - e[0], -8, 150) + badge("BUSINESS AS USUAL", 540, 330, lk - e[0] - .03, "#fff", 52)
        else:
            k = lk - SPLIT_IGN; s += street(t * 90)
            s += person(540, 1565, 1.3, t, "norton", "grin", arm="wave")
            for i, (px, fl) in enumerate(((175, False), (905, True))): s += person(px, 1565, .95, t + i, "gent", "grin", flip=fl, arm="wave", rot=(6 if i == 0 else -6) * math.sin(t * 3 + i))
            s += badge("THE CITY", 380, 420, k - .02, "#fff", 62) + badge("PLAYED ALONG", 620, 560, k - .12, GOLD, 62)
    elif n == "bond":
        s += SHOPBG + person(800, 1530, 1.2, t, "shop", "grin", flip=True, arm="hold" if lk < e[1] else "up") + person(240, 1530, 1.2, t, "norton", "ok", arm="up" if lk > e[0] else "down") + counter()
        s += coins(930, 1296, 5 if lk > e[1] else 2) + bond(540, 570, lk - e[0], -5)
        s += stamp("ACCEPTED", 540, 1440, lk - e[1], -8, 118, "#2fa36a")
    elif n == "end":
        if lk < SPLIT_END:
            k = lk / SPLIT_END; yr = int(1859 + 21 * ease(cl(k * 1.4 - .1))); s += street(t * 120, ("#3f4a8a", "#ffb87a"))
            s += person(540, 1565, 1.15, t, "norton", "ok", walk=1., arm="wave")
            s += txt(str(yr), 540, 420, 190, GOLD, 26) + badge("21 YEARS ON THE THRONE", 540, 700, lk - e[0], "#fff", 50)
        else:
            k = (lk - SPLIT_END) / (1 - SPLIT_END); s += NIGHT
            s += f'<rect x="430" y="1320" width="220" height="230" rx="16" fill="#6b4a2f" stroke="{NAVY}" stroke-width="9"/><rect x="370" y="1250" width="340" height="96" rx="34" fill="#7a2be2" stroke="{NAVY}" stroke-width="9"/>' + crown(540, 1240, 1.9)
            s += crowd(t, ease(k * 2.2))
            s += badge("10,000+ PEOPLE", 540, 330, k - .05, "#fff", 78) + badge("AT HIS FUNERAL", 540, 520, k - .15, GOLD, 64)
    elif n == "ask":
        s += STREET + person(540, 1565, 1.45, t, "norton", "grin", arm="wave", crown_off=0)
        for i, (px, fl) in enumerate(((140, False), (940, True))): s += person(px, 1565, 1.0, t, "gent", "grin", flip=fl, rot=(14 if i == 0 else -14) * ease(cl((lk - e[0]) / .3)))
        sc = back((lk - e[0]) / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,330) scale({sc:.3f})">' + txt("WOULD YOU", 0, -60, 110, "#fff", 22) + txt("HAVE BOWED?", 0, 90, 118, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(23)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def pluck(f, d, vol): return tone(f, d, vol, False) + np.pad(tone(f * 3, d, vol * .25, False), (0, 0))
    # music-box waltz in A minor / C major, 3/4 at 152 bpm (different tempo, meter and melody from earlier episodes)
    beat = 60 / 152; N = {"A": 440, "B": 493.9, "C": 523.3, "D": 587.3, "E": 659.3, "F": 698.5, "G": 784, "a": 880, "_": 0}
    mel = "E _ C  E _ A  a _ G  E _ C  D _ B  D _ G  F _ A  C _ F  E _ G  C _ E  D _ B  E _ A".split()
    roots = [110, 87.3, 130.8, 82.4]; chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (164.8, 207.7, 246.9)]
    tt = 0; i = 0
    while tt < DUR:
        bar = i // 3; b = i % 3; ci = (bar // 2) % 4
        if b == 0: add(mix, tone(roots[ci], beat * .9, .32, False), tt)
        else:
            for f in chords[ci]: add(mix, tone(f, beat * .5, .06, False), tt)
        f = N[mel[i % len(mel)]]
        if f: add(mix, pluck(f, beat * .8, .09), tt)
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
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
