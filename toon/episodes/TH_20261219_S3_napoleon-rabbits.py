#!/usr/bin/env python3
"""TH_20261219_S3 — Napoleon vs the rabbits: a celebration rabbit hunt after Tilsit (July 1807) goes wrong when tame rabbits charge the emperor
(as told in General Thiébault's memoirs). Format lock v1 (classic Truetoon recipe, based on TH_20261219_S4_sergeant-stubby).
Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261219_S3_napoleon-rabbits"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "Napoleon beat whole armies. Then he lost a battle to rabbits."),
 ("tilsit",  "July 1807. To celebrate peace, his chief of staff planned a rabbit hunt."),
 ("buy",     "His men bought hundreds of rabbits from local farmers. Tame ones."),
 ("release", "The cages opened. And the rabbits didn't run away."),
 ("charge",  "They charged straight at the emperor. Maybe they thought he had dinner."),
 ("legs",    "They swarmed his legs. Whips and sticks couldn't stop them."),
 ("retreat", "Napoleon ran for his carriage. Some tried to jump in after him."),
 ("source",  "At least, that's how one of his generals told it."),
 ("share",   "Send this to someone who'd lose a fight to a bunny."),
 ("ask",     "Who won: Napoleon or the rabbits?"),
]
EV = {"hook": [.2, .55, .85], "tilsit": [.05, .45, .8], "buy": [.1, .5, .85], "release": [.1, .55], "charge": [.1, .6], "legs": [.1, .5, .8], "retreat": [.1, .6], "source": [.15, .6], "share": [.1], "ask": [.1]}
SAY = {"tilsit": "July, eighteen-oh-seven. To celebrate peace, his chief of staff planned a rabbit hunt."}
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
# ---------- palette (new: imperial blue, summer meadow greens, warm farm browns, white/grey rabbits) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; BLUE = "#2f5fae"; BLUE2 = "#1f437f"; WHITE = "#f7f5ee"
GRASS = "#7fc25a"; GRASS2 = "#5e9c43"; WOOD = "#a8743f"; WOOD2 = "#7a5230"; BUN = ["#f4efe6", "#c9bfb2", "#a88f74", "#e8dccb"]; PINK = "#ff9fb2"
def ground(col, y=1380, dots="#00000018"):
    s = f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="{col}"/><rect x="-200" y="{y}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".28"/>'
    return s + "".join(f'<ellipse cx="{(i * 233) % 1300 - 100}" cy="{y + 90 + (i % 3) * 120}" rx="70" ry="11" fill="{dots}"/>' for i in range(8))
def cloud(x, y, s=1., op=.9, col="#fff"): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity="{op}"><ellipse cx="0" cy="0" rx="120" ry="44" fill="{col}"/><ellipse cx="-60" cy="-30" rx="60" ry="40" fill="{col}"/><ellipse cx="40" cy="-40" rx="70" ry="48" fill="{col}"/></g>'
def tree(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-22" y="-180" width="44" height="180" fill="{WOOD2}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="-250" r="120" fill="{GRASS2}" stroke="{NAVY}" stroke-width="9"/><circle cx="-70" cy="-200" r="70" fill="{GRASS2}" stroke="{NAVY}" stroke-width="8"/><circle cx="74" cy="-196" r="66" fill="{GRASS2}" stroke="{NAVY}" stroke-width="8"/></g>'
def meadow(t, sky=("#8fd0f0", "#f4f6d8"), trees=((140, .9), (960, 1.))):
    s = grad(*sky) + cloud(250 + 20 * math.sin(t * .5), 650, 1.) + cloud(860 - 16 * math.sin(t * .4), 860, .8)
    s += f'<path d="M-200 1200 Q250 1060 560 1160 Q860 1070 1300 1180 V1420 H-200Z" fill="{GRASS}" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(tree(x, 1300, sc) for x, sc in trees)
    return s + ground("#a9d877", dots="#2e6b2a22")
def tentroom(t):  # imperial tent interior
    s = grad("#f3e2b8", "#e2c98f") + "".join(f'<path d="M{x} -200 L{x + 60} 1400" stroke="#d4b36e" stroke-width="40" opacity=".5"/>' for x in range(-200, 1300, 180))
    s += f'<path d="M-200 300 Q540 120 1300 300" stroke="{BLUE}" stroke-width="40" fill="none"/>' + "".join(f'<circle cx="{x}" cy="{300 - 180 * math.sin(math.pi * (x + 200) / 1500):.0f}" r="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>' for x in range(-100, 1300, 150))
    s += f'<rect x="120" y="1260" width="840" height="60" rx="10" fill="{WOOD}" stroke="{NAVY}" stroke-width="9"/><rect x="170" y="1320" width="40" height="200" fill="{WOOD2}" stroke="{NAVY}" stroke-width="7"/><rect x="870" y="1320" width="40" height="200" fill="{WOOD2}" stroke="{NAVY}" stroke-width="7"/>'
    return s + ground("#c7a66a")
def farm(t):
    s = grad("#9fd9f2", "#fbf1d0") + cloud(230, 600, .9) + cloud(900, 700, .7)
    s += f'<path d="M-200 1220 Q540 1100 1300 1220 V1420 H-200Z" fill="{GRASS}" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<g transform="translate(830,1250)"><rect x="-200" y="-300" width="400" height="300" fill="#c8513d" stroke="{NAVY}" stroke-width="10"/><path d="M-240 -300 L0 -470 L240 -300Z" fill="#8a3326" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><rect x="-70" y="-170" width="140" height="170" fill="#6b2a1f" stroke="{NAVY}" stroke-width="8"/><path d="M-70 -170 L70 0 M70 -170 L-70 0" stroke="{CREAM}" stroke-width="8"/></g>'
    s += "".join(f'<rect x="{x}" y="1330" width="16" height="110" fill="{CREAM}" stroke="{NAVY}" stroke-width="5"/>' for x in range(-20, 560, 70)) + f'<rect x="-40" y="1350" width="620" height="18" fill="{CREAM}" stroke="{NAVY}" stroke-width="5"/><rect x="-40" y="1400" width="620" height="18" fill="{CREAM}" stroke="{NAVY}" stroke-width="5"/>'
    return s + ground("#b9cf7c", dots="#2e6b2a22")
def cage(x, y, s=1., open_=0.):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})"><rect x="-110" y="-150" width="220" height="150" rx="10" fill="{WOOD}" fill-opacity=".35" stroke="{NAVY}" stroke-width="9"/>'
    g += "".join(f'<path d="M{-80 + i * 40} -150 V0" stroke="{WOOD2}" stroke-width="8"/>' for i in range(5))
    g += f'<g transform="rotate({-100 * ease(open_):.0f} -110 -150)"><rect x="-110" y="-170" width="220" height="24" rx="8" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/></g>'
    return g + '</g>'
def carriage(x, y, t, s=1.):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s})"><path d="M-240 -380 Q-250 -120 -200 -110 H200 Q250 -120 240 -380 Q0 -440 -240 -380Z" fill="{BLUE2}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += f'<rect x="-150" y="-340" width="120" height="120" rx="14" fill="#a9d7ef" stroke="{NAVY}" stroke-width="8"/><rect x="40" y="-340" width="120" height="200" rx="14" fill="{BLUE}" stroke="{NAVY}" stroke-width="8"/><circle cx="140" cy="-240" r="10" fill="{GOLD}"/>'
    g += f'<path d="M-250 -380 H250" stroke="{GOLD}" stroke-width="14"/><rect x="40" y="-110" width="120" height="22" fill="{WOOD2}" stroke="{NAVY}" stroke-width="6"/>'
    for wx, r in ((-170, 90), (170, 90)):
        g += f'<g transform="translate({wx},-60) rotate({t * 120 % 360:.0f})"><circle r="{r}" fill="none" stroke="{NAVY}" stroke-width="22"/><circle r="{r}" fill="none" stroke="#e0a83a" stroke-width="12"/>' + "".join(f'<path d="M0 0 L{r * math.cos(k * math.pi / 4):.0f} {r * math.sin(k * math.pi / 4):.0f}" stroke="{NAVY}" stroke-width="7"/>' for k in range(8)) + '<circle r="18" fill="#e0a83a" stroke="#1b1f3b" stroke-width="6"/></g>'
    return g + '</g>'
def book(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .14) * s
    g = f'<g transform="translate({x},{y}) scale({sc:.3f})"><path d="M0 -260 Q-200 -310 -420 -260 V240 Q-200 190 0 240Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="12" stroke-linejoin="round"/><path d="M0 -260 Q200 -310 420 -260 V240 Q200 190 0 240Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="12" stroke-linejoin="round"/>'
    g += "".join(f'<path d="M{-370 + (j % 2) * 0} {-180 + i * 56} h{300 - (i % 3) * 40}" stroke="#9a8f80" stroke-width="10" stroke-linecap="round"/>' for i in range(7) for j in range(1))
    g += "".join(f'<path d="M60 {-180 + i * 56} h{300 - (i % 2) * 70}" stroke="#9a8f80" stroke-width="10" stroke-linecap="round"/>' for i in range(4))
    g += rabbit(230, 180, .55, 0., hop=0)
    return g + '</g>'
def scroll(x, y, k, signed=0.):
    if k <= 0: return ""
    sc = back(k / .14)
    g = f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="-260" y="-170" width="520" height="300" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/><rect x="-290" y="-190" width="580" height="40" rx="20" fill="#e7d3a8" stroke="{NAVY}" stroke-width="8"/><rect x="-290" y="110" width="580" height="40" rx="20" fill="#e7d3a8" stroke="{NAVY}" stroke-width="8"/>'
    g += txt("PEACE TREATY", 0, -80, 56, NAVY, 0) + "".join(f'<path d="M-200 {-20 + i * 34} h400" stroke="#b5a990" stroke-width="8" stroke-linecap="round"/>' for i in range(3))
    if signed > 0: g += f'<path d="M-60 100 q30 -40 60 0 t60 0 t60 -10" stroke="{BLUE2}" stroke-width="8" fill="none" stroke-dasharray="400" stroke-dashoffset="{400 * (1 - ease(signed)):.0f}"/>'
    return g + '</g>'
def bubble(s, x, y, k, size=64, fill="#fff"):
    if k <= 0: return ""
    sc = back(k / .12); w = tw(s) * size / 92 + 80
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-70" width="{w:.0f}" height="120" rx="60" fill="{fill}" stroke="{NAVY}" stroke-width="8"/><path d="M-30 46 L-60 110 L10 48Z" fill="{fill}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-40" y="36" width="60" height="16" fill="{fill}"/><text y="{size * .34 - 8:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{NAVY}">{s}</text></g>'
def swish(x, y, k, rot=0):
    if k <= 0 or k > .5: return ""
    return f'<g transform="translate({x},{y}) rotate({rot})" opacity="{1 - k * 2:.2f}"><path d="M-120 0 Q0 -90 120 0" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round"/><path d="M-90 30 Q0 -40 90 30" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/></g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (-30, 30), "wave": (14, -150), "give": (14, -70), "sign": (14, -60), "whip": (14, -130), "flail": (140, -40)}
def person(x, y, s=1., t=0., mood="ok", walk=0., flip=False, arm="down", rot=0., hair="#3a2518", coat=None, hat="bicorne", legs="#f3efe3", boots="#1e1a1c", sash=False, prop=None):
    coat = coat or BLUE; a = math.sin(t * 18) * 34 * walk; by = -abs(math.sin(t * 18)) * 14 * walk; la_, ra_ = ARMS[arm]
    if arm == "flail": la_ += 30 * math.sin(t * 20); ra_ += 30 * math.sin(t * 20 + 1)
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-22" y="0" width="44" height="70" rx="16" fill="{legs}" stroke="{NAVY}" stroke-width="8"/><rect x="-26" y="52" width="56" height="58" rx="14" fill="{boots}" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><path d="M-84 -300 h168 v170 l26 40 h-80 l-30 -40 h-40 l-30 40 h-40 l26 -40Z" fill="{coat}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-36 -300 h72 v170 h-72Z" fill="{WHITE}" stroke="{NAVY}" stroke-width="7"/>'
    g += "".join(f'<circle cx="{sx}" cy="{-270 + j * 40}" r="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for j in range(3) for sx in (-52, 52))
    g += f'<rect x="-90" y="-312" width="180" height="30" rx="12" fill="#c8323a" stroke="{NAVY}" stroke-width="7"/>'
    if sash: g += f'<path d="M-80 -290 L80 -150" stroke="#c8323a" stroke-width="26"/>'
    for sg, ar in ((-1, la_), (1, ra_)):
        g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-18" y="-14" width="36" height="104" rx="18" fill="{coat}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/>'
        if sg == 1 and prop == "whip": g += f'<path d="M0 100 L0 220 Q60 300 20 360" stroke="{WOOD2}" stroke-width="9" fill="none" stroke-linecap="round"/>'
        if sg == 1 and prop == "quill": g += f'<path d="M0 100 L-30 220" stroke="#fff" stroke-width="16" stroke-linecap="round"/><path d="M0 100 L-30 220" stroke="{NAVY}" stroke-width="4"/>'
        if sg == 1 and prop == "musket": g += f'<rect x="-10" y="40" width="20" height="300" rx="6" fill="{WOOD2}" stroke="{NAVY}" stroke-width="6"/>'
        g += '</g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if mood == "shock": g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood == "grin": g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "proud": g += f'<path d="M-46 -392 h30 M18 -392 h30" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><path d="M-20 -340 q22 14 44 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    elif mood == "stern": g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-56 -424 L-10 -410 M60 -424 L16 -410" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><path d="M-24 -334 h50" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
    else: g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 -338 q28 24 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-92 -404 Q-88 -470 0 -470 Q88 -470 92 -404 Q0 -424 -92 -404Z" fill="{hair}" stroke="{NAVY}" stroke-width="8"/><path d="M-6 -462 q-30 30 6 50" stroke="{hair}" stroke-width="14" fill="none" stroke-linecap="round"/>'
    if hat == "bicorne": g += f'<g transform="rotate(-4 0 -460)"><path d="M-170 -440 Q-120 -560 0 -560 Q120 -560 170 -440 Q0 -490 -170 -440Z" fill="#1e1a1c" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cx="-60" cy="-500" r="22" fill="#2f5fae" stroke="#fff" stroke-width="8"/><circle cx="-60" cy="-500" r="7" fill="#d7383b"/></g>'
    elif hat == "plume": g += f'<g transform="rotate(-6 0 -460)"><path d="M-170 -440 Q-120 -550 0 -550 Q120 -550 170 -440 Q0 -490 -170 -440Z" fill="#1e1a1c" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-10 -550 q40 -80 100 -60 q-40 20 -60 70Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/></g>'
    elif hat == "farmer": g += f'<g transform="rotate(-4 0 -460)"><ellipse cx="0" cy="-450" rx="150" ry="26" fill="#e3c26e" stroke="{NAVY}" stroke-width="8"/><path d="M-80 -456 Q-76 -540 0 -540 Q76 -540 80 -456Z" fill="#e3c26e" stroke="{NAVY}" stroke-width="8"/><rect x="-80" y="-480" width="160" height="18" fill="#c8323a"/></g>'
    elif hat == "shako": g += f'<g transform="rotate(-4 0 -460)"><path d="M-76 -450 L-66 -580 H66 L76 -450Z" fill="#1e1a1c" stroke="{NAVY}" stroke-width="8"/><rect x="-80" y="-470" width="160" height="22" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/></g>'
    return g + '</g></g>'
def rabbit(x, y, s=1., t=0., hop=1., col=None, flip=False, mood="ok", seed=0):
    col = col or BUN[seed % 4]; ph = t * 9 + seed * 1.7; hy = -abs(math.sin(ph)) * 40 * hop; tilt = 8 * math.sin(ph) * hop
    g = f'<g transform="translate({x:.1f},{y + hy:.1f}) rotate({tilt:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    g += f'<ellipse cx="-70" cy="-60" rx="34" ry="30" fill="#fff" stroke="{NAVY}" stroke-width="7"/><ellipse cx="0" cy="-70" rx="90" ry="66" fill="{col}" stroke="{NAVY}" stroke-width="8"/><ellipse cx="40" cy="-10" rx="34" ry="14" fill="{col}" stroke="{NAVY}" stroke-width="7"/><ellipse cx="-40" cy="-8" rx="40" ry="14" fill="{col}" stroke="{NAVY}" stroke-width="7"/>'
    ea = 6 * math.sin(ph * 1.3)
    for ex, r0 in ((50, -14 + ea), (92, 10 - ea)): g += f'<g transform="translate({ex},-180) rotate({r0:.1f})"><ellipse cx="0" cy="-60" rx="22" ry="70" fill="{col}" stroke="{NAVY}" stroke-width="7"/><ellipse cx="0" cy="-56" rx="10" ry="48" fill="{PINK}"/></g>'
    g += f'<circle cx="72" cy="-140" r="58" fill="{col}" stroke="{NAVY}" stroke-width="8"/>'
    if mood == "mad": g += f'<circle cx="62" cy="-150" r="9" fill="{NAVY}"/><circle cx="100" cy="-150" r="9" fill="{NAVY}"/><path d="M44 -176 L74 -164 M118 -176 L90 -164" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>'
    else: g += f'<circle cx="62" cy="-150" r="10" fill="{NAVY}"/><circle cx="100" cy="-150" r="10" fill="{NAVY}"/><circle cx="65" cy="-154" r="3.5" fill="#fff"/><circle cx="103" cy="-154" r="3.5" fill="#fff"/>'
    g += f'<ellipse cx="88" cy="-124" rx="11" ry="8" fill="{PINK}" stroke="{NAVY}" stroke-width="4"/><path d="M80 -112 q8 10 16 0" stroke="{NAVY}" stroke-width="5" fill="none"/><rect x="80" y="-112" width="16" height="14" rx="3" fill="#fff" stroke="{NAVY}" stroke-width="4"/>'
    return g + '</g>'
def horde(cx, cy, n, t, spread=420, s=.55, flip=False, hop=1., mood="ok", seed0=0, depth=140):
    out = []
    for i in range(n):
        r = random.Random(seed0 * 100 + i); x = cx + (r.random() - .5) * spread; y = cy + (r.random() - .5) * depth
        out.append((y, rabbit(x, y, s * (.85 + .3 * (y - cy + depth) / (2 * depth)), t, hop, flip=flip, mood=mood, seed=i + seed0)))
    return "".join(o for _, o in sorted(out))
NAP = dict(hat="bicorne", coat="#2a4f96")
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += meadow(t) + person(330, 1570, 1.1, t, "shock", arm="flail", rot=-6 * math.sin(t * 6), **NAP)
        s += horde(720, 1560, 6, t, 520, .6, flip=True, mood="mad", seed0=1) + horde(260, 1650, 3, t, 360, .55, flip=False, mood="mad", seed0=7, depth=40)
        s += txt("NAPOLEON LOST", 540, 330, fit("NAPOLEON LOST", 112), "#fff", 24) + txt("TO RABBITS", 540, 462, 124, GOLD, 24)
        s += stamp("RETREAT!", 540, 760, lk - e[0], -7, 96) + bubble("SACRÉ BLEU!", 330, 920, lk - e[1], 52)
    elif n == "tilsit":
        s += tentroom(t)
        if lk < e[1]:
            s += person(330, 1560, 1.0, t, "proud", arm="sign", prop="quill", **NAP) + scroll(640, 1100, lk - e[0] + .14, cl((lk - .15) / .25))
            s += badge("JULY 1807", 540, 300, lk - e[0], "#fff", 76) + badge("PEACE TREATY", 540, 450, lk - e[0] - .06, GOLD, 64)
        else:
            s += person(300, 1560, .95, t, "proud", arm="down", **NAP) + person(760, 1565, 1.0, t, "grin", arm="point", hat="plume", coat=BLUE2, sash=True, hair="#6b4a2e", flip=True)
            s += badge("HIS CHIEF OF STAFF", 540, 300, lk - e[1], "#fff", 56) + bubble("RABBIT HUNT!", 700, 820, lk - e[2], 66, CREAM)
    elif n == "buy":
        s += farm(t) + cage(250, 1500, 1.0) + cage(250, 1350, .9) + cage(470, 1500, .9)
        s += person(760, 1570, 1.0, t, "grin", arm="give", hat="farmer", coat="#8a6a48", legs="#6b5034", boots="#3a2a22", hair="#8a5a2a", flip=True)
        s += rabbit(640, 1370, .5, t, .4, seed=2) + horde(360, 1480, 3, t, 260, .32, hop=.3, seed0=3, depth=20)
        s += badge("HUNDREDS OF RABBITS", 540, 300, lk - e[0], "#fff", 56) + badge("FROM LOCAL FARMS", 540, 440, lk - e[1], CREAM, 52) + stamp("TAME!", 540, 680, lk - e[2], -8, 130)
    elif n == "release":
        op = cl((lk - e[0]) / .2); out = ease(cl((lk - e[0] - .05) / .4))
        s += meadow(t, trees=((980, 1.),)) + "".join(cage(x, 1520, .8, op) for x in (560, 760, 960))
        s += person(150, 1565, .9, t, "proud", arm="hold", hat="shako", coat=BLUE2, prop="musket") + person(330, 1575, .8, t, "ok", arm="hold", hat="shako", coat=BLUE2, prop="musket", hair="#6a4a30")
        s += horde(760, 1640 - 120 * out, int(2 + 6 * out), t, 520, .5, flip=True, hop=0.3 + .5 * out, seed0=11, depth=60)
        s += badge("THE CAGES OPENED", 540, 300, lk - e[0], "#fff", 60) + burst("?!", 760, 760, lk - e[1], 130, CORAL, 100, 6) + badge("THEY DIDN'T RUN", 540, 450, lk - e[1], GOLD, 60)
    elif n == "charge":
        adv = ease(cl((lk - e[0]) / .7))
        s += meadow(t, ("#b9e2f5", "#f9eccb")) + person(230, 1560, .95, t, "shock", arm="up", **NAP)
        s += horde(860 - 330 * adv, 1600, 10, t * 1.4, 560, .55, flip=True, mood="mad", seed0=21, depth=120)
        s += stamp("CHARGE!", 540, 380, lk - e[0], -8, 130) + bubble("DINNER?", 820, 900, lk - e[1], 66)
    elif n == "legs":
        sw = (t * 2.4) % 1
        s += meadow(t, ("#bfe3f1", "#f7f0d0"), trees=((120, .8),)) + person(540, 1540, 1.25, t, "shock", arm="whip", prop="whip", rot=8 * math.sin(t * 5), **NAP)
        s += horde(540, 1620, 9, t * 1.5, 520, .5, flip=False, mood="mad", seed0=31, depth=90) + horde(540, 1700, 4, t * 1.5, 640, .55, flip=True, mood="mad", seed0=41, depth=30)
        s += swish(780, 1120, sw if lk > e[1] else 0, 20) + badge("WHIPS. STICKS.", 540, 300, lk - e[1], "#fff", 64) + stamp("NO USE!", 540, 520, lk - e[2], -7, 120)
    elif n == "retreat":
        run = ease(cl(lk / .8))
        s += meadow(t, ("#ffd59e", "#fff0d4"), trees=((140, .8),)) + carriage(810, 1580, t * .2 * (lk > .7), 1.0)
        s += person(260 + 330 * run, 1570, .85, t, "shock", walk=1., arm="up", flip=False, **NAP)
        s += horde(120 + 330 * run, 1640, 6, t * 1.5, 380, .45, mood="mad", seed0=51, depth=60)
        if lk > e[1]: s += rabbit(860, 1500, .42, t, .8, seed=3, mood="mad") + rabbit(760, 1470, .4, t + .3, .8, seed=1, mood="mad")
        s += stamp("RETREAT!", 540, 380, lk - e[0], -8, 130) + bubble("HOP IN?", 880, 860, lk - e[1], 60)
    elif n == "source":
        s += grad("#3e5ea0", "#1f2f5a") + book(540, 1050, lk - e[0] + .14, 1.05)
        s += txt("ACCORDING TO", 540, 290, 72, "#fff", 18) + txt("A GENERAL'S MEMOIR", 540, 390, fit("A GENERAL'S MEMOIR", 80), GOLD, 18) + stamp("TRUE?", 540, 1480, lk - e[1], -6, 100, "#2e7d4f")
    elif n == "share":
        s += meadow(t, ("#ffd9a0", "#fff1d6"))
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-480" y="-300" width="960" height="580" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 80, NAVY, 0) + txt("SOMEONE WHO'D", 0, -60, 80, NAVY, 0) + txt("LOSE A FIGHT", 0, 60, 84, RED, 0) + txt("TO A BUNNY", 0, 180, 92, RED, 0) + '</g>'
        s += rabbit(540, 1580, .9, t, .6, mood="mad", seed=0)
    elif n == "ask":
        s += meadow(t) + person(280, 1560, .9, t, "stern", arm="down", **NAP) + rabbit(800, 1590, .9, t, .5, flip=True, mood="mad", seed=1)
        k = lk - e[0]
        if k > 0:
            s += badge("NAPOLEON", 290, 720, k, BLUE, 60, "#fff") + badge("RABBITS", 790, 720, k, GOLD, 64)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("WHO", 0, -60, 120, "#fff", 24) + txt("WON?", 0, 90, 124, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1807)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def reed(f, d, vol):  # accordion-like reed: odd+even harmonics with slow bellows tremolo
        m = int(d * SR); x = np.arange(m) / SR; trem = 1 + .12 * np.sin(2 * np.pi * 5.5 * x)
        w = sum(np.sin(2 * np.pi * f * h * x * (1.0015 if h % 2 else 1)) / h ** 1.1 for h in range(1, 7))
        env = np.minimum(1, x / .015) * np.minimum(1, (d - x) / .03).clip(0, 1)
        return (w * trem * env * vol).astype(np.float32)
    def tuba(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR
        w = np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) + .15 * np.sin(6 * np.pi * f * x)
        return (w * np.minimum(1, x / .01) * np.exp(-x * 5) * vol).astype(np.float32)
    def snare(d=.09, vol=.08):
        m = int(d * SR); x = np.arange(m) / SR; return (rng.standard_normal(m) * np.exp(-x * 38) * vol).astype(np.float32)
    # polka-galop in G major at 152 bpm: oom-pah tuba + accordion chords on the off-beat, bouncy accordion tune, snare (new style/tempo/key/melody)
    beat = 60 / 152; e8 = beat / 2
    roots = [98.0, 73.4, 98.0, 73.4, 130.8, 98.0, 73.4, 98.0]
    chords = [(392, 493.9, 587.3), (370, 440, 587.3), (392, 493.9, 587.3), (370, 440, 587.3), (392, 523.3, 659.3), (392, 493.9, 587.3), (370, 440, 523.3), (392, 493.9, 587.3)]
    mel = [587.3, 659.3, 740, 784, 880, 0, 784, 0, 740, 659.3, 587.3, 659.3, 740, 0, 587.3, 0, 784, 880, 987.8, 880, 784, 0, 659.3, 0, 740, 784, 880, 740, 784, 0, 0, 0]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 2) % 8
        if i % 2 == 0: add(mix, tuba(roots[bar], beat * .8, .42), tt)
        else: add(mix, tuba(roots[bar] * 1.5, beat * .8, .3), tt)
        for f in chords[bar]: add(mix, reed(f / 2, e8 * .7, .025), tt + e8)
        add(mix, snare(), tt + e8)
        for h in range(2):
            f = mel[(2 * i + h) % 32]
            if f: add(mix, reed(f, e8 * .9, .05), tt + h * e8)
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
