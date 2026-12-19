#!/usr/bin/env python3
"""TH_20261220_S3 — Cher Ami, the carrier pigeon who flew through gunfire with the Lost Battalion's 'stop the shelling' message (Argonne, October 1918).
Format lock v1 (classic Truetoon recipe, based on TH_20261219_S4_sergeant-stubby). Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261220_S3_cher-ami"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "This pigeon got shot. And still saved a trapped battalion."),
 ("forest",  "France, 1918. An American battalion was trapped in a forest, surrounded."),
 ("friendly","Then their own artillery started shelling them by mistake."),
 ("note",    "They sent their last pigeon, Cher Ami, with a note: stop it!"),
 ("fly",     "He flew straight through the gunfire. And got hit."),
 ("arrive",  "He made it anyway, with his leg almost shot off."),
 ("saved",   "His message helped save the battalion. France gave him a war medal."),
 ("museum",  "And you can still see him today, in the Smithsonian."),
 ("share",   "Send this to someone who never gives up."),
 ("ask",     "Bird or soldier?"),
]
EV = {"hook": [.2, .55, .85], "forest": [.05, .5, .8], "friendly": [.15, .6], "note": [.1, .55, .85], "fly": [.1, .7], "arrive": [.1, .6], "saved": [.1, .6], "museum": [.15, .6], "share": [.1], "ask": [.1]}
SAY = {"forest": "France, nineteen eighteen. An American battalion was trapped in a forest, surrounded.",
       "note": "They sent their last pigeon, Sher Ah-mee, with a note: stop it!"}
SHAKE = 9   # impact shake in px (user 17 Dec: less shaking)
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
# ---------- new for Cher Ami: forest, pigeon, shells as smoke puffs, HQ loft, museum case ----------
PIG = "#9aa6b8"; PIG2 = "#6f7c90"; NECK = "#5aa38c"; LEAF = "#5f8a3a"; LEAF2 = "#466b2a"; BARK = "#5a4330"
def forest(t, sky=("#b8c6c8", "#e6e0c8")):
    s = grad(*sky) + "".join(f'<g transform="translate({x},1380)"><rect x="-24" y="-760" width="48" height="760" fill="{BARK}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="-780" r="{150 + (x % 3) * 20}" fill="{LEAF if (x // 100) % 2 else LEAF2}" stroke="{NAVY}" stroke-width="9"/></g>' for x in (60, 330, 620, 900, 1150))
    s += f'<path d="M-200 1200 Q300 1120 600 1180 Q900 1110 1300 1190 V1400 H-200Z" fill="#7d8a52" stroke="{NAVY}" stroke-width="8"/>'
    return s + ground("#6e6440", 1380)
def puff(x, y, k, r=120):
    if k <= 0 or k > 1.2: return ""
    sc = ease(cl(k / .2)); op = cl(1.2 - k)
    return f'<g transform="translate({x},{y}) scale({sc:.2f})" opacity="{op:.2f}"><circle r="{r}" fill="#c9c4b8" stroke="{NAVY}" stroke-width="8"/><circle cx="{-r * .7:.0f}" cy="{r * .3:.0f}" r="{r * .7:.0f}" fill="#b5afa2" stroke="{NAVY}" stroke-width="7"/><circle cx="{r * .7:.0f}" cy="{r * .2:.0f}" r="{r * .75:.0f}" fill="#d8d3c6" stroke="{NAVY}" stroke-width="7"/></g>'
def pigeon(x, y, s=1., t=0., fly=0., mood="ok", flip=False, legs=2, capsule=True, medal=False):
    flap = math.sin(t * 22) * 50 * fly
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    g += f'<path d="M-150 -40 L-230 -10 L-220 -70Z" fill="{PIG2}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    if not fly:
        for i, lx in enumerate((-20, 30)[:legs]): g += f'<path d="M{lx} 40 v60 m-20 0 h40" stroke="#e07a5a" stroke-width="10" stroke-linecap="round"/>'
    else:
        if legs >= 1: g += f'<path d="M10 40 l-40 50" stroke="#e07a5a" stroke-width="10" stroke-linecap="round"/>'
    if capsule and legs >= 1: g += f'<rect x="{-6 if not fly else -40}" y="{70 if not fly else 62}" width="30" height="40" rx="10" fill="#d9a43a" stroke="{NAVY}" stroke-width="6"/>'
    g += f'<ellipse cx="0" cy="-20" rx="150" ry="80" fill="{PIG}" stroke="{NAVY}" stroke-width="9"/><ellipse cx="80" cy="-40" rx="70" ry="60" fill="{NECK}" opacity=".7"/>'
    g += f'<g transform="translate(-10,-50) rotate({-20 - flap:.0f})"><path d="M0 0 Q-60 -150 -170 -130 Q-120 -40 0 0Z" fill="{PIG2}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/></g>' if fly else f'<path d="M-90 -40 Q-10 -100 80 -30 Q0 20 -90 -40Z" fill="{PIG2}" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<circle cx="130" cy="-100" r="62" fill="{PIG}" stroke="{NAVY}" stroke-width="9"/><path d="M186 -104 L236 -90 L186 -78Z" fill="#3a3330" stroke="{NAVY}" stroke-width="5"/><circle cx="182" cy="-104" r="10" fill="#fff" stroke="{NAVY}" stroke-width="3"/>'
    if mood == "brave": g += f'<circle cx="146" cy="-114" r="11" fill="{NAVY}"/><path d="M118 -140 L166 -128" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
    elif mood == "hurt": g += f'<path d="M134 -124 l24 20 M158 -124 l-24 20" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>'
    else: g += f'<circle cx="146" cy="-112" r="12" fill="{NAVY}"/><circle cx="150" cy="-116" r="4" fill="#fff"/>'
    if medal: g += f'<path d="M60 -20 l-20 60 h40Z" fill="#2e7d4f" stroke="{NAVY}" stroke-width="5"/><circle cx="60" cy="56" r="26" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
    return g + '</g>'
def note(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .14) * s
    g = f'<g transform="translate({x},{y}) rotate(-3) scale({sc:.3f})"><rect x="-380" y="-200" width="760" height="400" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<path d="M-330 {-120 + i * 60} h660" stroke="#c9d6e8" stroke-width="5"/>' for i in range(5))
    g += txt("OUR OWN ARTILLERY", 0, -110, 52, NAVY, 0) + txt("IS DROPPING A BARRAGE", 0, -40, 46, NAVY, 0) + txt("DIRECTLY ON US.", 0, 30, 52, NAVY, 0) + txt("STOP IT!", 0, 130, 86, RED, 0)
    return g + '</g>'
def loft(t):
    s = grad("#a9d3ea", "#f1ecd6") + cloud(220, 560, .9) + cloud(900, 680, .7)
    s += f'<g transform="translate(540,1380)"><rect x="-300" y="-420" width="600" height="420" fill="#c9b08a" stroke="{NAVY}" stroke-width="10"/><path d="M-340 -420 L0 -600 L340 -420Z" fill="#8a3326" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    s += "".join(f'<rect x="{-240 + i * 130}" y="-340" width="90" height="70" fill="#3a2a22" stroke="{NAVY}" stroke-width="6"/>' for i in range(4)) + f'<rect x="-280" y="-250" width="560" height="20" fill="{OLIVE2}" stroke="{NAVY}" stroke-width="5"/></g>'
    return s + ground("#b9a77a")
def museum(t):
    s = grad("#2c3550", "#1a2034") + f'<circle cx="540" cy="200" r="380" fill="#fff6d0" opacity=".12"/>'
    s += f'<rect x="240" y="760" width="600" height="560" rx="12" fill="#cfe6f2" fill-opacity=".22" stroke="#cfe6f2" stroke-width="10"/><rect x="200" y="1320" width="680" height="200" fill="#6b5034" stroke="{NAVY}" stroke-width="10"/>'
    return s + ground("#3a3a48", 1520, "#00000030")
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += forest(t) + puff(860, 1120, lk - e[0] + .1, 130) + puff(200, 1180, lk - e[1], 110)
        s += soldier(200, 1575, .8, t, "grin" if lk > e[2] else "shock", arm="up") + soldier(880, 1580, .8, t, "grin" if lk > e[2] else "shock", arm="up", hair="#2c2018", flip=True)
        s += pigeon(540, 1180 + 20 * math.sin(t * 3), 1.15, t, 1., "brave", legs=1)
        s += txt("THIS PIGEON", 540, 330, 118, "#fff", 24) + txt("SAVED SOLDIERS", 540, 462, fit("SAVED SOLDIERS", 118), GOLD, 24)
        s += stamp("HERO", 540, 700, lk - e[2], -7, 110, "#2e7d4f")
    elif n == "forest":
        s += forest(t) + soldier(240, 1575, .9, t, "shock", arm="hold") + soldier(470, 1590, .8, t, "stern", arm="down", hair="#2c2018") + soldier(720, 1580, .85, t, "shock", arm="point", flip=True, hair="#7a4a2a")
        s += badge("FRANCE, 1918", 540, 300, lk - e[0], "#fff", 76) + badge("TRAPPED IN A FOREST", 540, 450, lk - e[1], GOLD, 56) + stamp("SURROUNDED", 540, 680, lk - e[2], -6, 100)
    elif n == "friendly":
        s += forest(t, ("#c9b8a8", "#ead9c0")) + puff(300, 1100, lk - e[0], 140) + puff(780, 1060, lk - e[1], 130) + puff(560, 1200, (lk - e[1] - .2), 110)
        s += soldier(300, 1575, .9, t, "shock", arm="up") + soldier(760, 1585, .9, t, "shock", arm="up", hair="#2c2018", flip=True)
        s += badge("THEIR OWN ARTILLERY", 540, 300, lk - e[0], "#fff", 56) + stamp("BY MISTAKE!", 540, 520, lk - e[1], -7, 100)
    elif n == "note":
        if lk < e[1]:
            s += forest(t) + soldier(330, 1575, 1.05, t, "stern", arm="give") + pigeon(700, 1500, .8, t, 0., "brave")
            s += badge("THE LAST PIGEON", 540, 300, lk - e[0], "#fff", 64) + badge("CHER AMI", 540, 450, lk - e[0] - .05, GOLD, 80)
        else:
            s += grad("#e9d9b0", "#d2bd8a") + note(540, 1000, lk - e[1] + .14, 1.15) + stamp("SEND IT!", 540, 1450, lk - e[2], -6, 100)
    elif n == "fly":
        p = ease(cl(lk / .9)); hit = lk > e[1]
        s += grad("#9fb4c8", "#e8dcc4") + cloud(200 + 60 * math.sin(t), 600, 1.2, .8) + cloud(860, 820, 1., .7)
        s += "".join(f'<path d="M{(i * 230 + t * 900) % 1500 - 200:.0f} {500 + (i * 173) % 800} l120 -14" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".7"/>' for i in range(8))
        s += puff(250, 1300, (lk * 2) % 1.2, 120) + puff(820, 1400, (lk * 2 + .6) % 1.2, 110)
        s += pigeon(160 + 760 * p, 1000 - 120 * math.sin(p * 3), 1.0, t, 1., "hurt" if hit else "brave", legs=1 if hit else 2)
        s += badge("THROUGH THE GUNFIRE", 540, 300, lk - e[0], "#fff", 56) + burst("HIT!", 640, 760, lk - e[1], 150, CORAL, 90, 8)
    elif n == "arrive":
        s += loft(t) + pigeon(560, 1460, 1.05, t, 0., "hurt", legs=1) + soldier(860, 1580, .95, t, "shock", arm="point", flip=True, helmet=False)
        s += badge("HE MADE IT", 540, 300, lk - e[0], "#fff", 72) + badge("LEG ALMOST SHOT OFF", 540, 450, lk - e[1], CORAL, 52, "#fff")
    elif n == "saved":
        s += forest(t, ("#bfe3f1", "#f7f0d0")) + soldier(220, 1575, .85, t, "grin", arm="up") + soldier(860, 1580, .85, t, "grin", arm="up", hair="#2c2018", flip=True)
        s += pigeon(540, 1440, 1.0, t, 0., "brave", legs=1, capsule=False, medal=lk > e[1])
        s += stamp("SAVED!", 540, 380, lk - e[0], -7, 130, "#2e7d4f") + badge("A FRENCH WAR MEDAL", 540, 620, lk - e[1], GOLD, 56)
    elif n == "museum":
        s += museum(t) + pigeon(540, 1150, .95, t, 0., "brave", legs=1, capsule=False, medal=True)
        s += txt("YOU CAN STILL", 540, 300, 80, "#fff", 18) + txt("SEE HIM TODAY", 540, 410, 92, GOLD, 20) + badge("THE SMITHSONIAN", 540, 1640 - 140, lk - e[1], "#fff", 62)
    elif n == "share":
        s += loft(t)
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-480" y="-300" width="960" height="580" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 80, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 80, NAVY, 0) + txt("NEVER", 0, 60, 92, RED, 0) + txt("GIVES UP", 0, 180, 92, RED, 0) + '</g>'
        s += pigeon(540, 1460, .8, t, 0., "brave", legs=1, capsule=False, medal=True)
    elif n == "ask":
        s += forest(t, ("#bfe3f1", "#f7f0d0")) + pigeon(540, 1440, 1.1, t, 0., "brave", legs=1, capsule=False, medal=True)
        k = lk - e[0]
        if k > 0:
            s += badge("BIRD", 290, 720, k, "#3d6fb0", 70, "#fff") + badge("SOLDIER", 790, 720, k, OLIVE, 64, "#fff")
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("BIRD OR", 0, -60, 120, "#fff", 24) + txt("SOLDIER?", 0, 90, 124, GOLD, 24) + '</g>'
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
    fl = ""  # no white flash on cuts (user 17 Dec: no flashes)
    bar = f'<rect x="0" y="0" width="{W * t / DUR:.0f}" height="12" fill="#ffd23f"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{NAVY}"/><g transform="translate({540 + dx + slide:.1f},{1000 + dy:.1f}) scale({z:.4f}) translate(-540,-1080)">{scene(l, t)}</g>{fl}{caption(l, t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def tone(f, d, vol=.3, sq=True):
    n = int(d * SR); x = np.arange(n) / SR; w = np.sin(2 * np.pi * f * x) + ((.35 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x)) if sq else 0)
    return (w * np.minimum(1, x / .006) * np.exp(-x / (d * .5)) * vol).astype(np.float32)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1918)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def brass(f, d, vol):  # warm brass-like tone: saw-ish harmonics with a soft attack
        m = int(d * SR); x = np.arange(m) / SR
        w = sum(np.sin(2 * np.pi * f * h * x) / h for h in range(1, 7))
        return (w * np.minimum(1, x / .025) * np.minimum(1, (d - x) / .04).clip(0, 1) * vol).astype(np.float32)
    def snare(d=.12, vol=.1):
        m = int(d * SR); x = np.arange(m) / SR; return (rng.standard_normal(m) * np.exp(-x * 30) * vol).astype(np.float32)
    def bass(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; return ((np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.minimum(1, x / .01) * np.exp(-x * 4) * vol).astype(np.float32)
    # military march in B-flat at 112 bpm: bass drum + tuba on 1 and 3, snare rolls on 4, brass fanfare melody (new style/tempo/key/melody)
    beat = 60 / 112
    roots = [116.5, 116.5, 87.3, 116.5, 77.8, 116.5, 87.3, 116.5]
    mel = [(466.2, 1), (587.3, .5), (698.5, .5), (932.3, 1.5), (698.5, .5), (784, 1), (698.5, .5), (622.3, .5), (587.3, 2), (523.3, 1), (587.3, .5), (622.3, .5), (698.5, 1.5), (587.3, .5), (466.2, 2), (0, 1)]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 4) % 8; b = i % 4
        if b in (0, 2): add(mix, bass(roots[bar] * (1 if b == 0 else 1.5), beat * .8, .4), tt)
        add(mix, snare(.08, .05), tt + beat / 2)
        if b == 3:
            for r in range(4): add(mix, snare(.06, .06), tt + r * beat / 4)
        tt += beat; i += 1
    mt = 0; mi = 0
    while mt < DUR:
        f, d = mel[mi % len(mel)]
        if f: add(mix, brass(f / 2, d * beat * .9, .07), mt)
        mt += d * beat; mi += 1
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
