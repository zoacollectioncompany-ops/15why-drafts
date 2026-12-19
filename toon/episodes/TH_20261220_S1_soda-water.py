#!/usr/bin/env python3
"""TH_20261220_S1 — Joseph Priestley pours water back and forth above a fermenting beer vat next to his Leeds home and gets fizzy water
(soda water; 'Directions for Impregnating Water with Fixed Air', 1772). Format lock v1 (classic Truetoon recipe, based on TH_20261219_S4_sergeant-stubby).
Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261220_S1_soda-water"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",   "This man held water over a vat of beer. And invented fizzy water."),
 ("leeds",  "Leeds, England, 1767. Joseph Priestley moved in next to a brewery."),
 ("gas",    "He noticed an invisible gas rising off the beer. It put out candles."),
 ("pour",   "So he poured water between two glasses, right above the bubbling vat."),
 ("taste",  "A few minutes later, he took a sip. Fizzy!"),
 ("guide",  "He found a way to make it at home, and wrote a guide."),
 ("navy",   "The Royal Navy even put fizzy water machines on two warships."),
 ("medal",  "And he won the Royal Society's top medal."),
 ("share",  "Send this to someone who can't live without soda."),
 ("ask",    "Genius or lucky?"),
]
EV = {"hook": [.2, .55, .85], "leeds": [.05, .5, .8], "gas": [.1, .6], "pour": [.1, .55], "taste": [.1, .62], "guide": [.1, .6], "navy": [.1, .6], "medal": [.15, .5], "share": [.1], "ask": [.1]}
SAY = {"leeds": "Leeds, England, seventeen sixty-seven. Joseph Priestley moved in next to a brewery."}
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
# ---------- palette (new: warm Georgian brick, oak barrels, copper vat, amber beer, cool sea greens) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; BRICK = "#b5553c"; BRICK2 = "#8e3f2c"; OAK = "#b07a3e"; OAK2 = "#7d5228"
WHITE = "#f7f5ee"; BLUE = "#2f5fae"
COPPER = "#d98a4a"; COPPER2 = "#a8622e"; BEER = "#f0b23a"; FOAM = "#fff8e6"; TEAL = "#2f8f8a"; GAS = "#cfe9d6"; COAT = "#7a4a8c"
def ground(col, y=1380, dots="#00000018"):
    s = f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="{col}"/><rect x="-200" y="{y}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".28"/>'
    return s + "".join(f'<ellipse cx="{(i * 233) % 1300 - 100}" cy="{y + 90 + (i % 3) * 120}" rx="70" ry="11" fill="{dots}"/>' for i in range(8))
def cloud(x, y, s=1., op=.9, col="#fff"): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity="{op}"><ellipse cx="0" cy="0" rx="120" ry="44" fill="{col}"/><ellipse cx="-60" cy="-30" rx="60" ry="40" fill="{col}"/><ellipse cx="40" cy="-40" rx="70" ry="48" fill="{col}"/></g>'
def barrel(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-80 -200 Q-110 -100 -80 0 H80 Q110 -100 80 -200Z" fill="{OAK}" stroke="{NAVY}" stroke-width="8"/><path d="M-96 -150 H96 M-96 -50 H96" stroke="#555" stroke-width="12"/><ellipse cx="0" cy="-200" rx="80" ry="16" fill="{OAK2}" stroke="{NAVY}" stroke-width="6"/></g>'
def brewhall(t):  # inside the brewery
    s = grad("#5a3b2a", "#3a2519") + "".join(f'<rect x="{x}" y="-200" width="60" height="1600" fill="#4a3022" opacity=".6"/>' for x in range(-160, 1300, 220))
    s += "".join(f'<path d="M{x} 520 h130" stroke="#2a1a12" stroke-width="16"/>' for x in range(-100, 1200, 260)) + f'<rect x="-200" y="440" width="{W + 400}" height="40" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/>'
    s += f'<circle cx="540" cy="300" r="60" fill="#ffe7a0" opacity=".25"/>' + barrel(100, 1390, .9) + barrel(990, 1390, .9)
    return s + ground("#6b4a34", dots="#00000030")
def vat(x, y, t, s=1., gas=1.):
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-300 -420 L-260 0 H260 L300 -420Z" fill="{COPPER}" stroke="{NAVY}" stroke-width="11" stroke-linejoin="round"/>'
    g += "".join(f'<path d="M-290 {-330 + j * 120} H290" stroke="{COPPER2}" stroke-width="14"/>' for j in range(3)) + f'<ellipse cx="0" cy="-420" rx="300" ry="50" fill="{BEER}" stroke="{NAVY}" stroke-width="10"/><ellipse cx="0" cy="-424" rx="250" ry="34" fill="{FOAM}" opacity=".85"/>'
    g += "".join(f'<circle cx="{-220 + (k * 97) % 440}" cy="{-424 - ((t * 40 + k * 17) % 30):.0f}" r="{9 + k % 3 * 4}" fill="#fff" stroke="{NAVY}" stroke-width="3"/>' for k in range(9))
    if gas > 0:
        g += "".join(f'<path d="M{-200 + k * 100 + 20 * math.sin(t * 2 + k):.0f} {-480 - ((t * 70 + k * 60) % 300):.0f} q30 -40 0 -80 q-30 -40 0 -80" stroke="{GAS}" stroke-width="12" fill="none" stroke-linecap="round" stroke-dasharray="20 18" opacity="{.75 * gas:.2f}"/>' for k in range(5))
    return g + '</g>'
def candle(x, y, lit=1.):
    g = f'<g transform="translate({x},{y})"><rect x="-18" y="-90" width="36" height="90" rx="6" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/><rect x="-40" y="-6" width="80" height="16" rx="6" fill="#c9a24a" stroke="{NAVY}" stroke-width="5"/><path d="M0 -90 v-14" stroke="{NAVY}" stroke-width="4"/>'
    if lit > 0: g += f'<path d="M0 -150 Q22 -110 0 -100 Q-22 -110 0 -150Z" fill="#ffb02e" stroke="{NAVY}" stroke-width="4" transform="scale(1,{lit:.2f}) translate(0,{(1 - lit) * -100:.0f})"/>'
    else: g += "".join(f'<circle cx="{8 * math.sin(k)}" cy="{-120 - k * 30}" r="{10 + k * 4}" fill="#9aa0a8" opacity="{.6 - k * .15:.2f}"/>' for k in range(3))
    return g + '</g>'
def street(t):
    s = grad("#9fd6ee", "#f5eed6") + cloud(220, 560, .9) + cloud(900, 700, .7)
    s += f'<g transform="translate(260,1300)"><rect x="-230" y="-520" width="460" height="520" fill="{BRICK}" stroke="{NAVY}" stroke-width="10"/><path d="M-260 -520 L0 -660 L260 -520Z" fill="#5a3a3a" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    s += "".join(f'<rect x="{x}" y="{y}" width="90" height="120" fill="#bfe3f3" stroke="{NAVY}" stroke-width="7"/><path d="M{x + 45} {y} v120 M{x} {y + 60} h90" stroke="{NAVY}" stroke-width="4"/>' for x in (-170, 80) for y in (-460, -300)) + f'<rect x="-50" y="-170" width="100" height="170" fill="#2f5a46" stroke="{NAVY}" stroke-width="8"/></g>'
    s += f'<g transform="translate(800,1300)"><rect x="-260" y="-600" width="520" height="600" fill="{BRICK2}" stroke="{NAVY}" stroke-width="10"/><rect x="120" y="-800" width="80" height="220" fill="{BRICK}" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(f'<circle cx="{160 + 10 * math.sin(t + k)}" cy="{-840 - k * 60 - (t * 40 % 60):.0f}" r="{30 + k * 12}" fill="#e9e6e0" opacity="{.8 - k * .2:.2f}"/>' for k in range(3))
    s += f'<rect x="-210" y="-520" width="420" height="90" rx="12" fill="{CREAM}" stroke="{NAVY}" stroke-width="8"/>' + txt("BREWERY", 0, -456, 62, NAVY, 0) + f'<rect x="-120" y="-300" width="240" height="300" fill="{OAK2}" stroke="{NAVY}" stroke-width="8"/></g>'
    s += barrel(1000, 1400, .6) + barrel(620, 1400, .5)
    return s + ground("#b8a88a")
def study(t):
    s = grad("#e9d7b0", "#d6bd8a") + f'<rect x="640" y="420" width="300" height="360" fill="#bfe3f3" stroke="{NAVY}" stroke-width="10"/><path d="M790 420 v360 M640 600 h300" stroke="{NAVY}" stroke-width="7"/>'
    s += "".join(f'<rect x="{90 + i * 44}" y="{520 + (i % 3) * 8}" width="36" height="{180 - (i % 3) * 8}" fill="{c}" stroke="{NAVY}" stroke-width="5"/>' for i, c in enumerate(["#c8513d", "#2f8f8a", "#e0a83a", "#7a4a8c", "#3d6fb0", "#c8513d", "#5e9c43", "#e0a83a", "#2f5a46"]))
    s += f'<rect x="70" y="700" width="460" height="24" fill="{OAK2}" stroke="{NAVY}" stroke-width="6"/>'
    s += f'<rect x="80" y="1250" width="920" height="60" rx="10" fill="{OAK}" stroke="{NAVY}" stroke-width="9"/><rect x="140" y="1310" width="40" height="200" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/><rect x="900" y="1310" width="40" height="200" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/>'
    return s + ground("#8a6a48")
def pamphlet(x, y, k):
    if k <= 0: return ""
    sc = back(k / .14)
    g = f'<g transform="translate({x},{y}) rotate(-4) scale({sc:.3f})"><rect x="-230" y="-300" width="460" height="600" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/><rect x="-200" y="-270" width="400" height="540" fill="none" stroke="{OAK2}" stroke-width="5"/>'
    g += txt("DIRECTIONS", 0, -190, 46, NAVY, 0) + txt("FOR IMPREGNATING", 0, -130, 34, NAVY, 0) + txt("WATER WITH", 0, -78, 34, NAVY, 0) + txt("FIXED AIR", 0, -10, 58, "#c8513d", 0)
    g += f'<circle cx="0" cy="110" r="60" fill="#cfeaf7" stroke="{NAVY}" stroke-width="6"/>' + "".join(f'<circle cx="{-25 + (j * 23) % 50}" cy="{130 - j * 18}" r="8" fill="#fff" stroke="{NAVY}" stroke-width="3"/>' for j in range(4)) + txt("1772", 0, 240, 48, NAVY, 0)
    return g + '</g>'
def warship(x, y, t, s=1., ph=0.):
    bob = 8 * math.sin(t * 1.8 + ph); rk = 2 * math.sin(t * 1.4 + ph)
    g = f'<g transform="translate({x},{y + bob:.0f}) rotate({rk:.1f}) scale({s})"><path d="M-360 -120 L360 -150 L300 0 L-300 0Z" fill="#6b4226" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><path d="M-330 -90 H330" stroke="{GOLD}" stroke-width="12"/>'
    g += "".join(f'<rect x="{-260 + i * 70}" y="-72" width="34" height="26" fill="#2a1a12"/>' for i in range(8))
    for mx, mh in ((-140, 520), (90, 600)):
        g += f'<path d="M{mx} -130 V{-130 - mh}" stroke="{OAK2}" stroke-width="16"/>' + "".join(f'<path d="M{mx - 120 + j * 10} {-130 - mh + 60 + j * 160} Q{mx + 30} {-130 - mh + 120 + j * 160} {mx + 120 - j * 10} {-130 - mh + 60 + j * 160} V{-130 - mh + 190 + j * 160} H{mx - 120 + j * 10}Z" fill="#fbf6e8" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>' for j in range(3))
    g += f'<path d="M90 {-130 - 600} l60 16 l-60 16Z" fill="#c8323a" stroke="{NAVY}" stroke-width="4"/>'
    return g + '</g>'
def sea(t):
    s = grad("#8fc9e6", "#e3f1f4") + cloud(240, 520, .9) + cloud(900, 640, .7)
    s += f'<rect x="-200" y="1180" width="{W + 400}" height="400" fill="{TEAL}" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{(i * 190 + t * 50) % 1400 - 160:.0f} {1230 + (i % 4) * 70} q30 -18 60 0 q30 18 60 0" stroke="#fff" stroke-width="7" fill="none" opacity=".7"/>' for i in range(10))
    return s
def medal(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .14) * s
    g = f'<g transform="translate({x},{y}) scale({sc:.3f}) rotate({6 * math.sin(k * 10):.1f})"><path d="M-90 -420 L-30 -160 H30 L90 -420Z" fill="#c8323a" stroke="{NAVY}" stroke-width="9"/><path d="M-30 -420 V-160 M30 -420 V-160" stroke="#fff" stroke-width="10"/>'
    g += f'<circle cy="40" r="220" fill="{GOLD}" stroke="{NAVY}" stroke-width="14"/><circle cy="40" r="170" fill="none" stroke="#c99a1e" stroke-width="12"/>' + txt("COPLEY", 0, 30, 70, NAVY, 0) + txt("MEDAL", 0, 110, 70, NAVY, 0)
    return g + '</g>'
def fizz(x, y, k, n=14, spread=200):
    if k <= 0: return ""
    return "".join(f'<circle cx="{x + ((j * 53) % spread) - spread / 2:.0f}" cy="{y - (k * 900 + j * 37) % 500:.0f}" r="{8 + j % 4 * 5}" fill="#fff" stroke="{NAVY}" stroke-width="4" opacity=".9"/>' for j in range(n))
def bubble(s, x, y, k, size=64, fill="#fff"):
    if k <= 0: return ""
    sc = back(k / .12); w = tw(s) * size / 92 + 80
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-70" width="{w:.0f}" height="120" rx="60" fill="{fill}" stroke="{NAVY}" stroke-width="8"/><path d="M-30 46 L-60 110 L10 48Z" fill="{fill}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-40" y="36" width="60" height="16" fill="{fill}"/><text y="{size * .34 - 8:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{NAVY}">{s}</text></g>'
def glass(x, y, rot=0., fill=.6, bub=0, t=0.):
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f})"><path d="M-40 -70 L40 -70 L30 40 L-30 40Z" fill="#e6f5fc" fill-opacity=".85" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    if fill > 0: g += f'<path d="M{-40 + 10 * (1 - fill):.0f} {40 - 110 * fill:.0f} L{40 - 10 * (1 - fill):.0f} {40 - 110 * fill:.0f} L30 40 L-30 40Z" fill="#9fd3ee"/>'
    g += "".join(f'<circle cx="{(k * 17) % 50 - 25}" cy="{(30 - ((t * 60 + k * 23) % (100 * fill + 1))):.0f}" r="6" fill="#fff" stroke="{NAVY}" stroke-width="3"/>' for k in range(bub))
    return g + '</g>'
PRI = dict(hat="wig", coat=COAT, hair="#f4f1ea", legs="#2f2a3a", boots="#1e1a1c")
# ---------- characters ----------
ARMS = {"pour": (120, -120), "glass": (-60, 60), "drink": (14, 150), "medal": (14, -165), "down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (-30, 30), "wave": (14, -150), "give": (14, -70), "sign": (14, -60), "whip": (14, -130), "flail": (140, -40)}
def person(x, y, s=1., t=0., mood="ok", walk=0., flip=False, arm="down", rot=0., hair="#3a2518", coat=None, hat="wig", legs="#f3efe3", boots="#1e1a1c", sash=False, prop=None):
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
        if prop == "glass": g += f'<g transform="translate(0,118) rotate({-ar:.1f})"><path d="M-30 -50 L30 -50 L22 30 L-22 30Z" fill="#cfeaf7" fill-opacity=".8" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/><path d="M-26 -20 L26 -20 L22 30 L-22 30Z" fill="#9fd3ee"/></g>'
        if sg == 1 and prop == "cup": g += f'<g transform="translate(0,118) rotate({-ar:.1f})"><path d="M-30 -50 L30 -50 L22 30 L-22 30Z" fill="#cfeaf7" fill-opacity=".8" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/><path d="M-26 -20 L26 -20 L22 30 L-22 30Z" fill="#9fd3ee"/>' + "".join(f'<circle cx="{(k * 17) % 40 - 20}" cy="{(-30 - ((t * 60 + k * 23) % 70)):.0f}" r="6" fill="#fff" stroke="{NAVY}" stroke-width="3"/>' for k in range(5)) + '</g>'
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
    if hat == "wig": g += f'<path d="M-96 -400 Q-100 -490 0 -486 Q100 -490 96 -400 Q60 -440 0 -440 Q-60 -440 -96 -400Z" fill="#f4f1ea" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<circle cx="{sx * 102}" cy="{-392 + j * 40}" r="26" fill="#f4f1ea" stroke="{NAVY}" stroke-width="7"/>' for sx in (-1, 1) for j in range(2))
    elif hat == "bicorne": g += f'<g transform="rotate(-4 0 -460)"><path d="M-170 -440 Q-120 -560 0 -560 Q120 -560 170 -440 Q0 -490 -170 -440Z" fill="#1e1a1c" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cx="-60" cy="-500" r="22" fill="#2f5fae" stroke="#fff" stroke-width="8"/><circle cx="-60" cy="-500" r="7" fill="#d7383b"/></g>'
    elif hat == "plume": g += f'<g transform="rotate(-6 0 -460)"><path d="M-170 -440 Q-120 -550 0 -550 Q120 -550 170 -440 Q0 -490 -170 -440Z" fill="#1e1a1c" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-10 -550 q40 -80 100 -60 q-40 20 -60 70Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/></g>'
    elif hat == "farmer": g += f'<g transform="rotate(-4 0 -460)"><ellipse cx="0" cy="-450" rx="150" ry="26" fill="#e3c26e" stroke="{NAVY}" stroke-width="8"/><path d="M-80 -456 Q-76 -540 0 -540 Q76 -540 80 -456Z" fill="#e3c26e" stroke="{NAVY}" stroke-width="8"/><rect x="-80" y="-480" width="160" height="18" fill="#c8323a"/></g>'
    elif hat == "shako": g += f'<g transform="rotate(-4 0 -460)"><path d="M-76 -450 L-66 -580 H66 L76 -450Z" fill="#1e1a1c" stroke="{NAVY}" stroke-width="8"/><rect x="-80" y="-470" width="160" height="22" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/></g>'
    return g + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += brewhall(t) + vat(790, 1500, t, .75)
        s += person(360, 1570, 1.15, t, "grin" if lk > e[0] else "ok", arm="point", prop="cup", **PRI)
        s += fizz(590, 1120, lk - e[0], 10, 120)
        s += txt("HE HELD WATER", 540, 330, fit("HE HELD WATER", 112), "#fff", 24) + txt("OVER BEER", 540, 462, 124, GOLD, 24)
        s += burst("FIZZ!", 640, 880, lk - e[0], 150, CORAL, 84, -8) + stamp("SODA WATER", 700, 640 + 0 * lk, lk - e[1], 6, 74, "#2e7d4f")
    elif n == "leeds":
        walk = ease(cl(lk / .6))
        s += street(t) + person(-80 + 360 * walk, 1570, .85, t, "ok" if lk < e[2] else "grin", walk=1. if lk < .6 else 0, arm="down", **PRI)
        s += badge("LEEDS, 1767", 540, 300, lk - e[0], "#fff", 76) + badge("NEXT DOOR: A BREWERY", 540, 450, lk - e[1], GOLD, 52)
    elif n == "gas":
        out = lk > e[1]
        s += brewhall(t) + vat(640, 1400, t, .95, 1.) + candle(470, 1000 - 0, 0 if out else 1.)
        s += person(180, 1565, .95, t, "shock" if out else "ok", arm="point", flip=False, **PRI)
        s += badge("AN INVISIBLE GAS", 540, 300, lk - e[0], GAS, 60) + burst("POOF!", 600, 780, lk - e[1], 140, CORAL, 76, 8) + badge("CANDLE: OUT", 540, 450, lk - e[1], "#fff", 52)
    elif n == "pour":
        ph = (t * 1.6) % 2; up = ph < 1; k = ease(ph if up else ph - 1)
        s += brewhall(t) + person(560, 1200, 1.0, t, "grin", arm="pour", prop="glass", **PRI) + vat(560, 1500, t, 1.0, .9)
        s += (f'<path d="M{410 if up else 710} 850 Q560 700 {710 if up else 410} 850" stroke="#9fd3ee" stroke-width="18" fill="none" stroke-linecap="round" stroke-dasharray="{300 * k:.0f} 400" opacity=".9"/>' if .1 < k < .95 else "")
        s += badge("BACK AND FORTH", 540, 300, lk - e[0], "#fff", 62) + badge("ABOVE THE VAT", 540, 450, lk - e[1], GOLD, 62)
    elif n == "taste":
        sip = lk > e[1]
        s += brewhall(t) + vat(820, 1450, t, .8, .6) + person(420, 1560, 1.15, t, "grin" if sip else "ok", arm="drink" if lk > e[0] else "down", prop="cup", **PRI)
        if sip: s += fizz(470, 900, lk - e[1], 18, 260)
        s += badge("ONE SIP...", 540, 300, lk - e[0], "#fff", 66) + burst("FIZZY!", 760, 760, lk - e[1], 190, CORAL, 96, -6)
    elif n == "guide":
        s += study(t) + person(250, 1560, 1.0, t, "proud", arm="sign", prop="quill", **PRI) + pamphlet(700, 980, lk - e[0] + .14)
        s += badge("HE WROTE A GUIDE", 540, 300, lk - e[0], "#fff", 60) + stamp("1772", 820, 1420, lk - e[1], -8, 110, "#2e7d4f")
    elif n == "navy":
        s += sea(t) + warship(330, 1300, t, .62, 0) + warship(800, 1340, t, .72, 1.3)
        s += badge("THE ROYAL NAVY", 540, 300, lk - e[0], "#fff", 66) + badge("2 WARSHIPS", 540, 450, lk - e[1], GOLD, 72)
        s += glass(900, 1560, 0, .7, 6, t) + bubble("FIZZY WATER ON BOARD", 640, 1700 - 300, lk - e[1], 46)
    elif n == "medal":
        s += grad("#3e5ea0", "#1f2f5a") + "".join(f'<circle cx="{(i * 211) % 1080}" cy="{300 + (i * 97) % 1100}" r="6" fill="#fff" opacity=".5"/>' for i in range(16))
        s += medal(540, 1040, lk - e[0] + .14, 1.1) + txt("THE ROYAL SOCIETY'S", 540, 300, fit("THE ROYAL SOCIETY'S", 74), "#fff", 18) + txt("TOP MEDAL", 540, 410, 92, GOLD, 20)
        s += stamp("1773", 540, 1500, lk - e[1], -6, 100, "#2e7d4f")
    elif n == "share":
        s += street(t)
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-480" y="-300" width="960" height="580" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 80, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 80, NAVY, 0) + txt("CAN'T LIVE", 0, 60, 88, RED, 0) + txt("WITHOUT SODA", 0, 180, 88, RED, 0) + '</g>'
        s += glass(540, 1540, 0, .8, 8, t) + fizz(540, 1450, (t * .3) % 1 + .01, 8, 120)
    elif n == "ask":
        s += brewhall(t) + person(540, 1570, 1.1, t, "grin", arm="medal", prop="cup", **PRI)
        k = lk - e[0]
        if k > 0:
            s += badge("GENIUS", 270, 720, k, "#3d6fb0", 64, "#fff") + badge("LUCKY", 810, 720, k, GOLD, 64)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("GENIUS", 0, -60, 120, "#fff", 24) + txt("OR LUCKY?", 0, 90, 124, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1772)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def harp(f, d, vol):  # harpsichord-ish pluck: bright harmonics, fast decay
        m = int(d * SR); x = np.arange(m) / SR
        w = sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (3 + h * 1.6)) / h ** .8 for h in range(1, 8))
        return (w * np.minimum(1, x / .002) * vol).astype(np.float32)
    def cello(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; vib = np.sin(2 * np.pi * f * x + .4 * np.sin(2 * np.pi * 5 * x))
        return ((vib + .3 * np.sin(4 * np.pi * f * x)) * np.minimum(1, x / .04) * np.minimum(1, (d - x) / .06).clip(0, 1) * vol).astype(np.float32)
    # baroque minuet in D major, 3/4 at 126 bpm: harpsichord melody + broken chords, cello bass on beat 1 (new style/tempo/key/melody)
    beat = 60 / 126
    roots = [73.4, 110.0, 98.0, 110.0, 73.4, 82.4, 110.0, 73.4]
    chords = [(293.7, 370, 440), (277.2, 329.6, 440), (293.7, 392, 493.9), (277.2, 329.6, 440), (293.7, 370, 440), (329.6, 392, 493.9), (277.2, 329.6, 440), (293.7, 370, 440)]
    mel = [587.3, 440, 493.9, 554.4, 659.3, 554.4, 587.3, 493.9, 392, 440, 554.4, 0, 740, 659.3, 587.3, 659.3, 554.4, 493.9, 554.4, 659.3, 440, 587.3, 0, 0]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 3) % 8; b = i % 3
        if b == 0: add(mix, cello(roots[bar], beat * 2.7, .2), tt)
        add(mix, harp(chords[bar][b] / 2, beat * .9, .07), tt + beat / 2)
        f = mel[i % 24]
        if f: add(mix, harp(f, beat * 1.2, .13), tt)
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
