#!/usr/bin/env python3
"""TH_20261219_S4 — Sergeant Stubby, the stray dog who went to war with the 102nd Infantry (1917-1918).
Format lock v1 (classic Truetoon recipe of 5-10 Dec 2026, based on TH_20261207_S1_wojtek-bear). Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261219_S4_sergeant-stubby"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "This stray dog went to war. And came home a sergeant."),
 ("yale",    "Connecticut, 1917. A stray puppy wandered into an army camp at Yale."),
 ("smuggle", "A private hid him in a ship's coal bin, all the way to France."),
 ("salute",  "An officer caught them. So the dog raised a paw and saluted."),
 ("gas",     "He could smell gas early. One night, he barked the soldiers awake."),
 ("spy",     "He caught a German soldier by the legs and held on until help came."),
 ("rank",    "The story goes, they made him a sergeant."),
 ("pres",    "He survived 17 battles, then met three presidents."),
 ("share",   "Send this to someone whose dog thinks he's a soldier."),
 ("ask",     "Hero or good boy?"),
]
EV = {"hook": [.62, .9, .2], "yale": [.05, .52, .84], "smuggle": [.1, .5, .86], "salute": [.12, .6, .92], "gas": [.1, .52, .78], "spy": [.12, .5, .86], "rank": [.2, .62], "pres": [.1, .58], "share": [.1, .6], "ask": [.1]}
SAY = {"yale": "Connecticut, nineteen seventeen. A stray puppy wandered into an army camp at Yale.",
       "pres": "He survived seventeen battles, then met three presidents."}
SPLIT_SALUTE = .5
SHAKE = 9   # impact shake in px (was 26 in the bear episode; user 17 Dec: less shaking)
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2), k.tokenizer.phonemize(SAY.get(sc, tx), LANG))
    sys.exit()
lines = []; t = 0.08
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.16 if i < len(LINES) - 1 else 1.1)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
NAVY = "#1b1f3b"; SKIN = "#f2c9a0"; RED = "#d7383b"
try:
    from PIL import ImageFont
    _fp = subprocess.run(["fc-match", "-f", "%{file}", "Poppins:bold"], capture_output=True, text=True).stdout.strip(); _F = ImageFont.truetype(_fp, 92) if "Poppins" in _fp else None
except Exception: _F = None
def tw(w): return _F.getlength(w) if _F else len(w) * 92 * .655  # real glyph widths so caption words never touch
def fit(s, size, maxw=900):  # shrink a heading so it never leaves the safe area
    w = tw(s) * size / 92; return size if w <= maxw else int(size * maxw / w)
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
    w = tw(s) * size / 92 + 90; sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-58" width="{w:.0f}" height="104" rx="52" fill="{fill}" stroke="{NAVY}" stroke-width="9"/><text y="{size * .34 - 4:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{tc}">{s}</text></g>'
def stamp(s, x, y, k, rot=-12, size=150, col="#e23b3b"):
    if k <= 0: return ""
    sc = slam(k); w = tw(s) * size / 92 + 90
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})" opacity="{cl(k / .05):.2f}"><rect x="{-w/2:.0f}" y="{-size * .72:.0f}" width="{w:.0f}" height="{size * 1.3:.0f}" rx="24" fill="#fff" fill-opacity=".9" stroke="{col}" stroke-width="18"/><text y="{size * .3:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{s}</text></g>'
def burst(s, x, y, k, r=170, fill="#ff5d5d", size=88, rot=-8):
    if k <= 0: return ""
    sc = back(k / .1); pts = " ".join(f"{math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .74):.0f},{math.sin(i * math.pi / 9) * (r * .62 if i % 2 == 0 else r * .46):.0f}" for i in range(18))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="{size * .34:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#fff" stroke="{NAVY}" stroke-width="5" paint-order="stroke">{s}</text></g>'
def grad(c1, c2): return f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
# ---------- palette (new: WWI olive drab, muddy trench browns, night blue, brindle dog) ----------
GOLD = "#ffd23f"; OLIVE = "#7d7a45"; OLIVE2 = "#585632"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; MUD = "#8a6a48"; MUD2 = "#6b5034"
DOG = "#b98552"; DOG2 = "#f1dcc0"; DOGD = "#7a5232"; GREY = "#8a96a3"; GREY2 = "#64707d"; GAS = "#b5d86a"
def ground(col, y=1380, dots="#00000018"):
    s = f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="{col}"/><rect x="-200" y="{y}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".28"/>'
    return s + "".join(f'<ellipse cx="{(i * 233) % 1300 - 100}" cy="{y + 90 + (i % 3) * 120}" rx="70" ry="11" fill="{dots}"/>' for i in range(8))
def cloud(x, y, s=1., op=.9, col="#fff"): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity="{op}"><ellipse cx="0" cy="0" rx="120" ry="44" fill="{col}"/><ellipse cx="-60" cy="-30" rx="60" ry="40" fill="{col}"/><ellipse cx="40" cy="-40" rx="70" ry="48" fill="{col}"/></g>'
def tent(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-200 0 L0 -260 L200 0Z" fill="{OLIVE}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M0 -260 L-46 0 L46 0Z" fill="{OLIVE2}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M0 -260 v-40" stroke="{NAVY}" stroke-width="8"/></g>'
def camp(t, sky=("#9fd3ea", "#f1f2d6"), tents=((170, .8), (900, .95))):
    s = grad(*sky) + cloud(250 + 20 * math.sin(t * .5), 700, 1.) + cloud(860 - 16 * math.sin(t * .4), 900, .8)
    s += f'<path d="M-200 1180 Q200 1040 520 1150 Q820 1040 1300 1160 V1420 H-200Z" fill="#86b35e" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(tent(x, 1392, sc) for x, sc in tents)
    return s + ground("#c9b77c")
def bowl(t):  # stadium wall behind the training camp (Yale Bowl)
    s = grad("#a8daf0", "#f4f1d8") + cloud(230, 620, 1.) + cloud(880, 760, .8)
    s += f'<path d="M-200 1220 Q540 860 1300 1220 V1400 H-200Z" fill="#c9b08a" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<path d="M{-200 + i * 40} {1260 - 260 * math.sin(math.pi * (i * 40) / 1500):.0f} v10" stroke="{NAVY}" stroke-width="5" opacity=".35"/>' for i in range(38))
    s += "".join(f'<path d="M-200 {1240 - j * 60} Q540 {900 - j * 60} 1300 {1240 - j * 60}" stroke="{NAVY}" stroke-width="5" fill="none" opacity=".25"/>' for j in range(3))
    s += tent(180, 1392, .7) + tent(920, 1392, .8)
    return s + ground("#c9b77c")
def ship(x, y, t, s=1.):
    bob = 6 * math.sin(t * 2.2)
    g = f'<g transform="translate({x},{y + bob:.0f}) scale({s})"><path d="M-460 -170 L460 -170 L380 0 L-400 0Z" fill="#4f5a6e" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><rect x="-280" y="-300" width="460" height="130" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/>'
    g += "".join(f'<circle cx="{-230 + i * 80}" cy="-235" r="20" fill="#8fd0e8" stroke="{NAVY}" stroke-width="6"/>' for i in range(6))
    g += "".join(f'<rect x="{-150 + j * 150}" y="-440" width="80" height="140" fill="#2f3440" stroke="{NAVY}" stroke-width="9"/><rect x="{-150 + j * 150}" y="-440" width="80" height="30" fill="{CORAL}"/>' for j in range(2))
    g += "".join(f'<circle cx="{-110 - i * 50 - (t * 30 % 50):.0f}" cy="{-490 - i * 46}" r="{34 + i * 12}" fill="#7d7d86" opacity="{.8 - i * .2:.2f}"/>' for i in range(3))
    return g + '</g>'
def sea(t):
    s = grad("#8fc9e6", "#e3f1f4") + cloud(240, 600, .9) + cloud(900, 720, .7)
    s += f'<rect x="-200" y="1060" width="{W + 400}" height="420" fill="#3b7fb5" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{(i * 190 + t * 50) % 1400 - 160:.0f} {1110 + (i % 4) * 70} q30 -18 60 0 q30 18 60 0" stroke="#fff" stroke-width="7" fill="none" opacity=".7"/>' for i in range(10))
    return s
def coalbin(t, peek=1.):
    s = grad("#3a3036", "#1f1a1e") + f'<rect x="60" y="560" width="960" height="900" rx="30" fill="#4a3c36" stroke="{NAVY}" stroke-width="12"/>'
    s += "".join(f'<circle cx="{120 + (i * 97) % 840}" cy="{1180 + (i * 53) % 260}" r="{46 + (i * 17) % 30}" fill="#2a2a30" stroke="#15151a" stroke-width="6"/>' for i in range(26))
    s += f'<g transform="translate(0,{(1 - peek) * 260:.0f})">' + dogface(540, 1150, 1.3, t, "grin") + '</g>'
    s += "".join(f'<circle cx="{180 + (i * 131) % 760}" cy="{1250 + (i * 37) % 200}" r="{50 + (i * 13) % 26}" fill="#2a2a30" stroke="#15151a" stroke-width="6"/>' for i in range(14))
    return s
def trench(t, night=False):
    s = grad("#1d2a4a", "#3d4a6e") if night else grad("#b9c4cf", "#e7e0cc")
    if night: s += "".join(f'<circle cx="{(i * 211) % 1080}" cy="{300 + (i * 97) % 500}" r="5" fill="#fff" opacity=".7"/>' for i in range(14)) + f'<circle cx="860" cy="460" r="70" fill="#f4f1d0" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<path d="M-200 1100 Q300 1040 600 1090 Q900 1040 1300 1100 V1400 H-200Z" fill="{MUD2 if night else MUD}" stroke="{NAVY}" stroke-width="9"/>'
    s += "".join(f'<g transform="translate({60 + i * 250},1110)"><rect x="-80" y="-60" width="160" height="70" rx="26" fill="{"#8a7a5a" if not night else "#5e5340"}" stroke="{NAVY}" stroke-width="7"/></g>' for i in range(5))
    s += "".join(f'<path d="M{i * 160 - 40} 1000 l40 -60 l40 60" stroke="{NAVY}" stroke-width="5" fill="none" opacity=".5"/>' for i in range(8))
    return s + ground("#5a4330" if night else "#7d6040", 1390)
def gascloud(x, y, k, t):
    if k <= 0: return ""
    op = cl(k * 3) * .78
    return "".join(cloud(x + i * 170 + 30 * math.sin(t * 1.3 + i), y + (i % 2) * 70, 1.25, op, GAS) for i in range(4))
def whitehouse(t):
    s = grad("#9fd6ee", "#eef6e6") + cloud(220, 560, .9) + cloud(900, 660, .7)
    s += f'<g transform="translate(540,1240)"><rect x="-430" y="-330" width="860" height="330" fill="#fbfbf6" stroke="{NAVY}" stroke-width="10"/><path d="M-170 -330 Q0 -470 170 -330Z" fill="#fbfbf6" stroke="{NAVY}" stroke-width="10"/>'
    s += "".join(f'<rect x="{-150 + i * 70}" y="-330" width="26" height="330" fill="#fff" stroke="{NAVY}" stroke-width="6"/>' for i in range(5))
    s += "".join(f'<rect x="{x}" y="-250" width="56" height="90" rx="6" fill="#8fc0dc" stroke="{NAVY}" stroke-width="6"/><rect x="{x}" y="-120" width="56" height="90" rx="6" fill="#8fc0dc" stroke="{NAVY}" stroke-width="6"/>' for x in (-390, -300, 250, 340))
    s += '</g>' + f'<rect x="-200" y="1240" width="{W + 400}" height="160" fill="#7cc062" stroke="{NAVY}" stroke-width="8"/>'
    return s + ground("#d9cfb4")
def star(x, y, k, r=60, fill=GOLD):
    if k <= 0: return ""
    sc = back(k / .12); pts = " ".join(f"{math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .45):.0f},{-math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * .45):.0f}" for i in range(10))
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({sc:.3f}) rotate({10 * math.sin(k * 14):.0f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/></g>'
def chevron(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .14) * s
    g = f'<g transform="translate({x},{y}) scale({sc:.3f})"><circle r="330" fill="{CREAM}" stroke="{NAVY}" stroke-width="14"/><circle r="290" fill="none" stroke="{OLIVE}" stroke-width="12"/>'
    g += "".join(f'<path d="M-200 {-40 + j * 110} L0 {-170 + j * 110} L200 {-40 + j * 110}" stroke="{NAVY}" stroke-width="70" fill="none" stroke-linejoin="round"/><path d="M-200 {-40 + j * 110} L0 {-170 + j * 110} L200 {-40 + j * 110}" stroke="{GOLD}" stroke-width="46" fill="none" stroke-linejoin="round"/>' for j in range(3))
    return g + '</g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (-30, 30), "salute": (14, 160), "wave": (14, -150), "give": (14, -70), "sleep": (40, -40)}
def soldier(x, y, s=1., t=0., mood="ok", walk=0., flip=False, arm="down", rot=0., hair="#5a3a26", coat=None, helmet=True, rank=False):
    coat = coat or OLIVE; coat2 = GREY2 if coat == GREY else OLIVE2
    a = math.sin(t * 18) * 34 * walk; by = -abs(math.sin(t * 18)) * 14 * walk; la_, ra_ = ARMS[arm]
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-22" y="0" width="44" height="96" rx="16" fill="{coat2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="76" width="68" height="34" rx="14" fill="#3a2a22" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{coat}" stroke="{NAVY}" stroke-width="9"/><rect x="-82" y="-168" width="164" height="24" fill="#5a4a2a" stroke="{NAVY}" stroke-width="6"/>'
    g += "".join(f'<circle cx="0" cy="{-270 + j * 40}" r="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for j in range(3))
    if rank: g += f'<path d="M-70 -250 l20 -14 l20 14 M-70 -232 l20 -14 l20 14" stroke="{GOLD}" stroke-width="7" fill="none"/>'
    for sg, ar in ((-1, la_), (1, ra_)): g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-18" y="-14" width="36" height="104" rx="18" fill="{coat}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if mood == "shock": g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood == "grin": g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "sleep": g += f'<path d="M-46 -390 q16 10 32 0 M18 -390 q16 10 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><ellipse cx="2" cy="-336" rx="10" ry="8" fill="{NAVY}"/>'
    elif mood == "stern": g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-56 -424 L-10 -410 M60 -424 L16 -410" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><path d="M-24 -334 h50" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><path d="M-40 -352 q42 -16 84 0" stroke="#6a4a30" stroke-width="16" fill="none" stroke-linecap="round"/>'
    else: g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 -338 q28 24 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-92 -404 Q-88 -470 0 -470 Q88 -470 92 -404 Q0 -424 -92 -404Z" fill="{hair}" stroke="{NAVY}" stroke-width="8"/>'
    if helmet: g += f'<g transform="rotate(-6 0 -450)"><ellipse cx="0" cy="-440" rx="136" ry="26" fill="{coat2}" stroke="{NAVY}" stroke-width="8"/><path d="M-84 -446 Q-80 -530 0 -530 Q80 -530 84 -446Z" fill="{coat}" stroke="{NAVY}" stroke-width="8"/></g>'
    else: g += f'<g transform="rotate(-6 0 -460)"><rect x="-96" y="-500" width="192" height="50" rx="12" fill="{coat2}" stroke="{NAVY}" stroke-width="8"/><rect x="-110" y="-462" width="160" height="22" rx="10" fill="#3a2a22" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-476" r="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/></g>'
    if mood == "sleep": g += txt("Z", 120, -520, 70, "#fff", 10) + txt("z", 170, -600, 50, "#fff", 8)
    return g + '</g></g>'
def dogface(x, y, s=1., t=0., mood="ok", helmet=False, bark=False):
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})">'
    for sg in (-1, 1): g += f'<path d="M{sg * 70} -80 Q{sg * 150} -170 {sg * 120} -10Z" fill="{DOGD}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<ellipse cx="0" cy="0" rx="118" ry="104" fill="{DOG}" stroke="{NAVY}" stroke-width="10"/><path d="M-30 -96 Q0 -40 30 -96" fill="{DOG2}"/><ellipse cx="0" cy="44" rx="70" ry="52" fill="{DOG2}" stroke="{NAVY}" stroke-width="7"/><ellipse cx="0" cy="14" rx="28" ry="20" fill="{NAVY}"/>'
    if mood == "grin" or bark: g += f'<path d="M-46 -40 q16 -18 32 0 M18 -40 q16 -18 32 0" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    else: g += f'<circle cx="-40" cy="-34" r="13" fill="{NAVY}"/><circle cx="40" cy="-34" r="13" fill="{NAVY}"/><circle cx="-36" cy="-38" r="4" fill="#fff"/><circle cx="44" cy="-38" r="4" fill="#fff"/>'
    if bark: g += f'<path d="M-40 52 Q0 {120 + 10 * math.sin(t * 30):.0f} 40 52Z" fill="#c0392b" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "grin": g += f'<path d="M-30 50 q30 36 60 0Z" fill="#ff8aa0" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    else: g += f'<path d="M-24 58 q24 18 48 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if helmet: g += f'<g transform="rotate(-8 0 -100)"><ellipse cx="0" cy="-92" rx="140" ry="26" fill="{OLIVE2}" stroke="{NAVY}" stroke-width="8"/><path d="M-86 -98 Q-80 -180 0 -180 Q80 -180 86 -98Z" fill="{OLIVE}" stroke="{NAVY}" stroke-width="8"/></g>'
    return g + '</g>'
def dog(x, y, s=1., t=0., mood="ok", walk=0., flip=False, salute=0., helmet=False, bark=False, coat=False, medals=0, bite=False):
    a = math.sin(t * 16) * 22 * walk; by = -abs(math.sin(t * 16)) * 10 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    g += f'<path d="M-170 -250 q-60 -40 -40 -100" stroke="{NAVY}" stroke-width="30" fill="none" stroke-linecap="round"/><path d="M-170 -250 q-60 -40 -40 -100" stroke="{DOG}" stroke-width="16" fill="none" stroke-linecap="round" transform="rotate({12 * math.sin(t * 14):.0f} -170 -250)"/>'
    for i, lx in enumerate((-130, -60, 70, 140)):
        if lx == 140 and salute > 0: continue
        ang = (a if i % 2 == 0 else -a)
        g += f'<g transform="translate({lx},-150) rotate({ang:.1f})"><rect x="-24" y="0" width="48" height="150" rx="20" fill="{DOG}" stroke="{NAVY}" stroke-width="9"/><ellipse cx="6" cy="146" rx="36" ry="18" fill="{DOG2}" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><ellipse cx="0" cy="-210" rx="200" ry="104" fill="{DOG}" stroke="{NAVY}" stroke-width="10"/><ellipse cx="40" cy="-176" rx="120" ry="50" fill="{DOG2}"/>'
    g += "".join(f'<path d="M{-140 + i * 60} -290 q14 30 0 60" stroke="{DOGD}" stroke-width="9" fill="none" opacity=".7"/>' for i in range(4))
    if coat:
        g += f'<path d="M-130 -300 Q0 -330 130 -300 L120 -150 Q0 -130 -120 -150Z" fill="{OLIVE}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
        g += f'<path d="M-40 -270 l30 -22 l30 22 M-40 -240 l30 -22 l30 22 M-40 -210 l30 -22 l30 22" stroke="{GOLD}" stroke-width="10" fill="none"/>'
        g += "".join(f'<circle cx="{40 + j * 34}" cy="-196" r="15" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>' for j in range(medals))
    hx, hy = (190, -280) if not bite else (230, -170)
    g += dogface(hx, hy, .92, t, mood, helmet, bark)
    if salute > 0:
        ang = -40 - 90 * ease(salute)
        g += f'<g transform="translate(200,-220) rotate({ang:.1f})"><rect x="-24" y="0" width="48" height="120" rx="20" fill="{DOG}" stroke="{NAVY}" stroke-width="9"/><ellipse cx="0" cy="120" rx="34" ry="26" fill="{DOG2}" stroke="{NAVY}" stroke-width="8"/></g>'
    return g + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += camp(t) + soldier(170, 1565, .82, t, "grin" if lk > e[2] else "ok", arm="salute" if lk > e[2] else "down")
        s += dog(600, 1565, 1.15, t, "grin" if lk > e[2] else "ok", salute=cl((lk - e[2]) / .06), helmet=True, coat=lk > e[0], medals=3 if lk > e[0] else 0) + star(830, 1150, lk - e[1], 54)
        s += txt("THIS STRAY DOG", 540, 330, fit("THIS STRAY DOG", 118), GOLD, 24) + txt("WENT TO WAR", 540, 452, 104, "#fff", 22)
        s += stamp("SERGEANT", 540, 650, lk - e[0], -7, 100)
    elif n == "yale":
        s += bowl(t)
        dx = 1100 - 560 * ease(cl((lk - .02) / .45))
        s += soldier(220, 1565, .95, t, "shock" if lk > e[1] else "ok", arm="point") + soldier(420, 1575, .8, t, "grin" if lk > e[2] else "ok", arm="down", hair="#2c2018")
        s += dog(dx, 1585, .62, t, "grin" if lk > e[2] else "ok", walk=1 if lk < .47 else 0, flip=True)
        s += badge("CONNECTICUT, 1917", 540, 290, lk - e[0], "#fff", 64) + badge("A STRAY PUPPY", 540, 440, lk - e[1], GOLD, 58) + badge("YALE TRAINING CAMP", 540, 590, lk - e[2], CREAM, 44)
    elif n == "smuggle":
        if lk < .45:
            s += sea(t) + ship(560, 1250, t, 1.0) + badge("SHIPPING OUT TO FRANCE", 540, 300, lk - e[0], "#fff", 50)
        else:
            s += coalbin(t, ease(cl((lk - .47) / .12)))
            s += badge("HIDDEN IN THE", 540, 300, lk - e[1], "#fff", 64) + badge("COAL BIN", 540, 450, lk - e[1] - .02, GOLD, 92) + burst("SHHH!", 820, 760, lk - e[2], 150, CORAL, 70, 8)
    elif n == "salute":
        caught = lk < SPLIT_SALUTE
        s += camp(t, ("#cfd8e3", "#f3ead2"), tents=((900, .95),))
        s += soldier(260, 1565, 1.1, t, "stern" if caught else "shock" if lk < e[2] else "grin", arm="point" if caught else "down", helmet=False)
        sal = 0 if lk < e[1] else cl((lk - e[1]) / .14)
        s += dog(740, 1575, 1.0, t, "ok" if sal == 0 else "grin", salute=sal, helmet=True, flip=True)
        if caught: s += stamp("CAUGHT!", 540, 520, lk - e[0], -8, 140)
        else: s += burst("SALUTE!", 700, 760, lk - e[1] + .02, 210, CORAL, 74, -6) + stamp("HE STAYED", 540, 460, lk - e[2], -6, 96, "#2e7d4f")
    elif n == "gas":
        awake = lk > e[2]
        s += trench(t, True) + gascloud(-160 + 420 * ease(cl((lk - e[0]) / .7)), 980, lk - e[0], t)
        s += soldier(230, 1575, .95, t, "shock" if awake else "sleep", arm="up" if awake else "sleep", rot=0 if awake else -8) + soldier(460, 1585, .8, t, "shock" if awake else "sleep", arm="up" if awake else "sleep", hair="#2c2018", rot=0 if awake else 8)
        s += dog(810, 1585, .9, t, "ok", helmet=True, bark=lk > e[1], flip=True)
        s += badge("HE COULD SMELL GAS", 540, 300, lk - e[0], GAS, 56) + burst("WOOF!", 800, 960, lk - e[1], 170, CORAL, 84, 6) + burst("GAS!", 330, 860, lk - e[2], 150, "#7cc04a", 90, -8)
    elif n == "spy":
        fall = ease(cl((lk - e[1]) / .1)); held = lk > e[1]
        s += trench(t)
        s += soldier(640 + 30 * fall, 1565, 1.0, t, "shock", arm="up", coat=GREY, flip=True, rot=-60 * fall, hair="#c9a05a")
        s += dog(300 + 120 * ease(cl((lk - e[0]) / .3)), 1590, .85, t, "ok", walk=0 if held else 1, helmet=True, bite=held)
        s += badge("A GERMAN SOLDIER", 540, 300, lk - e[0], "#fff", 60) + stamp("GOT HIM!", 540, 560, lk - e[2], -8, 100)
    elif n == "rank":
        s += grad("#5d6037", "#2f331f") + chevron(540, 960, lk - e[0] + .14, 1.05)
        s += txt("THE STORY GOES", 540, 300, 78, "#fff", 18) + stamp("SERGEANT", 540, 1420, lk - e[1], -6, 100, "#2e7d4f")
    elif n == "pres":
        s += whitehouse(t) + dog(560, 1585, 1.0, t, "grin", coat=True, medals=4, helmet=False)
        s += badge("17 BATTLES", 540, 300, lk - e[0], CORAL, 80, "#fff") + badge("3 PRESIDENTS", 540, 470, lk - e[1], GOLD, 80)
    elif n == "share":
        s += camp(t, ("#ffd9a0", "#fff1d6"))
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-480" y="-300" width="960" height="580" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 80, NAVY, 0) + txt("SOMEONE WHOSE", 0, -60, 80, NAVY, 0) + txt("DOG THINKS HE'S", 0, 60, 78, RED, 0) + txt("A SOLDIER", 0, 180, 92, RED, 0) + '</g>'
        s += dog(540, 1585, .8, t, "grin", salute=1., helmet=True)
    elif n == "ask":
        s += camp(t) + dog(540, 1575, 1.15, t, "grin", salute=1., helmet=True, coat=True, medals=3)
        k = lk - e[0]
        if k > 0:
            s += badge("HERO", 290, 720, k, RED, 64, "#fff") + badge("GOOD BOY", 790, 720, k, GOLD, 60)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("HERO OR", 0, -60, 120, "#fff", 24) + txt("GOOD BOY?", 0, 90, 124, GOLD, 24) + '</g>'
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
        if 0 <= d < .35: a = SHAKE * math.exp(-d * 11); dx += a * math.sin(d * 95); dy += a * math.cos(d * 80); z += .05 * math.exp(-d * 12)
    slide = 0 if first else (1 - ease(tl / .14)) * 260
    fl = "" if first or tl > .1 else f'<rect width="{W}" height="{H}" fill="#fff" opacity="{.55 * (1 - tl / .1):.2f}"/>'
    bar = f'<rect x="0" y="0" width="{W * t / DUR:.0f}" height="12" fill="#ffd23f"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{NAVY}"/><g transform="translate({540 + dx + slide:.1f},{1000 + dy:.1f}) scale({z:.4f}) translate(-540,-1080)">{scene(l, t)}</g>{fl}{caption(l, t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def tone(f, d, vol=.3, sq=True):
    n = int(d * SR); x = np.arange(n) / SR; w = np.sin(2 * np.pi * f * x) + ((.35 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x)) if sq else 0)
    return (w * np.minimum(1, x / .006) * np.exp(-x / (d * .5)) * vol).astype(np.float32)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1917)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def piano(f, d, vol):  # bright plucked piano-ish tone with a little detune
        m = int(d * SR); x = np.arange(m) / SR
        w = np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * 2.003 * f * x) * np.exp(-x * 6) + .25 * np.sin(2 * np.pi * 3.01 * f * x) * np.exp(-x * 9)
        return (w * np.minimum(1, x / .004) * np.exp(-x * 4.5) * vol).astype(np.float32)
    def brush(d=.07, vol=.07):
        m = int(d * SR); x = np.arange(m) / SR; return (np.convolve(rng.standard_normal(m), np.ones(4) / 4, "same") * np.exp(-x * 30) * vol).astype(np.float32)
    # ragtime / stride feel in F major at 138 bpm: oom-pah stride bass, syncopated piano melody, brushes (new tempo, style, melody)
    beat = 60 / 138; e8 = beat / 2
    roots = [87.3, 87.3, 116.5, 87.3, 98.0, 130.8, 87.3, 130.8]
    chords = [(349.2, 440, 523.3), (349.2, 440, 523.3), (466.2, 587.3, 698.5), (349.2, 440, 523.3), (392, 493.9, 587.3), (392, 523.3, 659.3), (349.2, 440, 523.3), (392, 523.3, 659.3)]
    mel = [698.5, 0, 880, 784, 0, 698.5, 587.3, 0, 932.3, 880, 0, 784, 698.5, 0, 784, 880, 1046.5, 0, 987.8, 880, 0, 784, 659.3, 0, 784, 0, 698.5, 659.3, 698.5, 0, 0, 0]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 4) % 8
        if i % 2 == 0: add(mix, piano(roots[bar] * (1 if i % 4 == 0 else 1.5), beat * .9, .34), tt)
        else:
            for f in chords[bar]: add(mix, piano(f / 2, beat * .5, .07), tt)
        add(mix, brush(), tt + e8)
        for h in range(2):
            f = mel[(2 * i + h) % 32]
            if f: add(mix, piano(f, e8 * 1.6, .09), tt + h * e8 + (.03 if h else 0))
        tt += beat; i += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.2 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (150 * np.exp(-x * 10) + 60) * x) * np.exp(-x * 15) * .55 + rng.standard_normal(m) * np.exp(-x * 50) * .14; add(sfx, th.astype(np.float32), it)
    for l in lines[1:]:
        m = int(.22 * SR); x = np.arange(m) / m; wh = np.convolve(rng.standard_normal(m), np.ones(12) / 12, "same") * np.sin(np.pi * x) ** 2 * .45; add(sfx, wh.astype(np.float32), l["s0"] - .1)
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
