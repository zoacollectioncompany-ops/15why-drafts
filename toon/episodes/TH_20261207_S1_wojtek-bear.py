#!/usr/bin/env python3
"""TH_20261207_S1 — Wojtek, the bear who went to war with the Polish army (1942-1947). Usage: python3 TH_20261207_S1_wojtek-bear.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261207_S1_wojtek-bear"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "This bear went to war with the Polish army. And got promoted."),
 ("cub",     "Iran, 1942. Polish soldiers traded canned beef for an orphaned bear cub."),
 ("grow",    "They named him Wojtek. He wrestled the soldiers and, they say, loved beer."),
 ("enlist",  "The army banned pets. So, reportedly, he was enlisted as a private."),
 ("cassino", "At Monte Cassino, witnesses say he carried crates of ammunition."),
 ("badge",   "His unit's badge became a bear holding a shell. He made corporal."),
 ("zoo",     "After the war, he retired to Edinburgh Zoo."),
 ("share",   "Send this to someone who would adopt a bear."),
 ("ask",     "Soldier or mascot?"),
]
EV = {"hook": [.74, .92], "cub": [.05, .5, .86], "grow": [.14, .42, .84], "enlist": [.16, .5, .88], "cassino": [.14, .5, .82], "badge": [.26, .6, .8], "zoo": [.12, .66], "share": [.1, .6], "ask": [.1]}
SAY = {"cub": "Iran, nineteen forty-two. Polish soldiers traded canned beef for an orphaned bear cub.",
       "grow": "They named him Voytek. He wrestled the soldiers and, they say, loved beer.",
       "cassino": "At Montay Cassino, witnesses say he carried crates of ammunition.",
       "zoo": "After the war, he retired to Edinburgh Zoo."}  # spoken form where the caption shows digits / Polish spelling
SPLIT_GROW = .62    # beer half of the "grow" scene
SPLIT_ENLIST = .36  # enlisted half of the "enlist" scene
SPLIT_BADGE = .71   # corporal half of the "badge" scene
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
# ---------- palette (new: army khaki / forest green / warm fur brown, Polish red-white accents) ----------
GOLD = "#ffd23f"; KHAKI = "#9a9d5c"; KHAKI2 = "#6e7340"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; SAND = "#e8c98f"; FUR = "#a06a3a"; FUR2 = "#e0b782"; WOOD = "#b98a52"
def ground(col, y=1380, dots="#00000018"):
    s = f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="{col}"/><rect x="-200" y="{y}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".28"/>'
    return s + "".join(f'<ellipse cx="{(i * 233) % 1300 - 100}" cy="{y + 90 + (i % 3) * 120}" rx="70" ry="11" fill="{dots}"/>' for i in range(8))
def cloud(x, y, s=1., op=.9): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity="{op}"><ellipse cx="0" cy="0" rx="120" ry="44" fill="#fff"/><ellipse cx="-60" cy="-30" rx="60" ry="40" fill="#fff"/><ellipse cx="40" cy="-40" rx="70" ry="48" fill="#fff"/></g>'
def tent(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-200 0 L0 -260 L200 0Z" fill="{KHAKI}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M0 -260 L-46 0 L46 0Z" fill="{KHAKI2}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M0 -260 v-40" stroke="{NAVY}" stroke-width="8"/></g>'
def flag(x, y, t, s=1.):
    wv = 10 * math.sin(t * 5)
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-8" y="-560" width="16" height="560" fill="#7a5a3a" stroke="{NAVY}" stroke-width="6"/><path d="M8 -550 Q90 {-570 + wv:.0f} 190 -550 V-490 Q90 {-510 + wv:.0f} 8 -490Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M8 -490 Q90 {-510 + wv:.0f} 190 -490 V-430 Q90 {-450 + wv:.0f} 8 -430Z" fill="{RED}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/></g>'
def camp(t, sky=("#8fd0e8", "#eef5d6"), tents=((170, .8), (900, .95))):
    s = grad(*sky) + cloud(250 + 20 * math.sin(t * .5), 700, 1.) + cloud(860 - 16 * math.sin(t * .4), 900, .8)
    s += f'<path d="M-200 1180 Q200 1040 520 1150 Q820 1040 1300 1160 V1420 H-200Z" fill="#7fae5a" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(tent(x, 1392, sc) for x, sc in tents)
    return s + ground("#cdbb7c")
def mountains(t):
    s = grad("#f7a35c", "#fde3b8") + f'<circle cx="900" cy="480" r="80" fill="#ffe08a" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<path d="M-200 1400 L80 900 L260 1130 L470 820 L700 1180 L900 960 L1300 1400Z" fill="#b48bb5" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M400 912 L470 820 L536 918 L486 890 L452 930Z M40 968 L80 900 L128 962 L84 944Z" fill="#fff" opacity=".85"/>'
    s += f'<path d="M-200 1400 Q150 1200 420 1320 Q760 1210 1300 1330 V1420 H-200Z" fill="#c98a5e" stroke="{NAVY}" stroke-width="8"/>'
    return s + ground(SAND)
def ship(x, y, t, s=1.):
    bob = 6 * math.sin(t * 2.2)
    g = f'<g transform="translate({x},{y + bob:.0f}) scale({s})"><path d="M-420 -150 L420 -150 L350 0 L-360 0Z" fill="#5d6a80" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><rect x="-250" y="-270" width="420" height="120" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/>'
    g += "".join(f'<circle cx="{-200 + i * 80}" cy="-210" r="20" fill="#8fd0e8" stroke="{NAVY}" stroke-width="6"/>' for i in range(5))
    g += f'<rect x="-80" y="-400" width="90" height="130" fill="{RED}" stroke="{NAVY}" stroke-width="9"/><rect x="-80" y="-400" width="90" height="34" fill="{NAVY}"/>'
    g += "".join(f'<circle cx="{-40 - i * 50 - (t * 30 % 50):.0f}" cy="{-450 - i * 46}" r="{34 + i * 12}" fill="#fff" opacity="{.8 - i * .2:.2f}"/>' for i in range(3))
    return g + '</g>'
def dock(t):
    s = grad("#9fd6ee", "#e3f3f4") + cloud(240, 640, .9) + cloud(900, 760, .7)
    s += f'<rect x="-200" y="1180" width="{W + 400}" height="260" fill="#3f8fc4" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{(i * 190 + t * 40) % 1400 - 160:.0f} {1230 + (i % 3) * 50} q30 -18 60 0 q30 18 60 0" stroke="#fff" stroke-width="7" fill="none" opacity=".7"/>' for i in range(8))
    s += ship(640, 1330, t, .95)
    s += ground("#b9a587") + "".join(f'<rect x="{80 + i * 310}" y="1350" width="50" height="70" rx="10" fill="#6b5a44" stroke="{NAVY}" stroke-width="7"/>' for i in range(4))
    return s
def noticeboard(x, y, k=1.):
    return f'<g transform="translate({x},{y})"><rect x="-90" y="-420" width="18" height="420" fill="#7a5a3a" stroke="{NAVY}" stroke-width="6"/><rect x="72" y="-420" width="18" height="420" fill="#7a5a3a" stroke="{NAVY}" stroke-width="6"/><rect x="-170" y="-560" width="340" height="250" rx="14" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>' + txt("ARMY", 0, -470, 62, NAVY, 0) + txt("RULES", 0, -390, 62, NAVY, 0) + '</g>'
def hill(t):
    s = grad("#b7c6d8", "#ece6d2") + cloud(200, 620, 1., .8) + cloud(880, 720, .8, .8)
    s += f'<path d="M-200 1420 Q200 1180 520 860 Q700 760 860 900 Q1100 1160 1300 1420Z" fill="#7d936a" stroke="{NAVY}" stroke-width="9"/>'
    s += f'<g transform="translate(680,800)"><rect x="-170" y="-150" width="340" height="170" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/><rect x="-200" y="-190" width="90" height="210" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/><path d="M-210 -190 L-155 -250 L-100 -190Z" fill="#c9764f" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>' + "".join(f'<rect x="{-80 + i * 62}" y="-110" width="30" height="60" rx="14" fill="{NAVY}" opacity=".75"/>' for i in range(4)) + '</g>'
    s += "".join(f'<circle cx="{150 + i * 250 + 12 * math.sin(t * 1.5 + i):.0f}" cy="{1080 - (i % 2) * 90 - (t * 16 % 40):.0f}" r="{54 + (i % 2) * 18}" fill="#efe9dc" opacity=".75"/>' for i in range(4))
    s += f'<path d="M-200 1420 Q300 1300 620 1370 Q900 1310 1300 1380 V1440 H-200Z" fill="#8fa06f" stroke="{NAVY}" stroke-width="8"/>'
    return s + ground("#b3a67e")
def truck(x, y, s=1.):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-260" y="-300" width="330" height="220" rx="16" fill="{KHAKI2}" stroke="{NAVY}" stroke-width="10"/><path d="M70 -240 h110 l70 80 v80 h-180Z" fill="{KHAKI}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><path d="M100 -212 h66 l44 52 h-110Z" fill="#bfe6f5" stroke="{NAVY}" stroke-width="6"/>'
    return g + "".join(f'<circle cx="{cx}" cy="-66" r="66" fill="#2c2c36" stroke="{NAVY}" stroke-width="9"/><circle cx="{cx}" cy="-66" r="24" fill="#9a9a9a" stroke="{NAVY}" stroke-width="6"/>' for cx in (-160, 150)) + '</g>'
def crate(x, y, s=1., rot=0, label=True):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({s})"><rect x="-120" y="-150" width="240" height="150" rx="10" fill="#7f8a4a" stroke="{NAVY}" stroke-width="9"/><path d="M-120 -112 h240 M-120 -30 h240" stroke="{NAVY}" stroke-width="5" opacity=".5"/>' + (txt("AMMO", 0, -52, 52, CREAM, 0) if label else "") + '</g>'
def shell(x, y, s=1., rot=0):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({s})"><path d="M-46 110 V-60 Q-46 -150 0 -200 Q46 -150 46 -60 V110Z" fill="#e3b04b" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-46 -60 Q-46 -150 0 -200 Q46 -150 46 -60Z" fill="#8f97a3" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-52" y="70" width="104" height="40" rx="6" fill="#b9892f" stroke="{NAVY}" stroke-width="8"/></g>'
def can(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .12) * s
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="-56" y="-76" width="112" height="152" rx="14" fill="#c9ccd4" stroke="{NAVY}" stroke-width="8"/><rect x="-56" y="-40" width="112" height="80" fill="{RED}" stroke="{NAVY}" stroke-width="6"/>' + txt("BEEF", 0, 16, 40, "#fff", 0) + '</g>'
def bottle(x, y, s=1., rot=0):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({s})"><path d="M-18 -150 h36 v60 q34 24 34 70 v110 q0 16 -16 16 h-72 q-16 0 -16 -16 v-110 q0 -46 34 -70Z" fill="#8a5a22" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-40" y="-10" width="80" height="60" rx="6" fill="{CREAM}" stroke="{NAVY}" stroke-width="5"/><rect x="-22" y="-166" width="44" height="22" rx="6" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/></g>'
def star(x, y, k, r=60, fill=GOLD):
    if k <= 0: return ""
    sc = back(k / .12); pts = " ".join(f"{math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .45):.0f},{-math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * .45):.0f}" for i in range(10))
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({sc:.3f}) rotate({10 * math.sin(k * 14):.0f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/></g>'
def zoo(t):
    s = grad("#9fdcf2", "#e9f8dc") + cloud(260, 640, 1.) + cloud(880, 820, .8)
    s += f'<path d="M-200 1420 Q250 1120 620 1240 Q900 1140 1300 1300 V1440 H-200Z" fill="#6fb65c" stroke="{NAVY}" stroke-width="8"/>'
    for tx_, ty in ((120, 1230), (960, 1250)): s += f'<g transform="translate({tx_},{ty})"><rect x="-18" y="0" width="36" height="170" fill="#7a4b2f" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-60" r="120" fill="#3f8f4a" stroke="{NAVY}" stroke-width="9"/></g>'
    s += f'<path d="M560 1400 Q580 1130 760 1110 Q950 1120 1000 1400Z" fill="#a9a59c" stroke="{NAVY}" stroke-width="9"/><path d="M700 1400 Q710 1250 790 1245 Q870 1250 880 1400Z" fill="#3b3b48" stroke="{NAVY}" stroke-width="8"/>'
    return s + ground("#8cc66a", dots="#ffffff30")
def zoosign(x, y, k):
    if k <= 0: return ""
    sc = back(k / .12)
    return f'<g transform="translate({x},{y})"><rect x="-14" y="-330" width="28" height="330" fill="#7a5a3a" stroke="{NAVY}" stroke-width="7"/><g transform="translate(0,-400) scale({sc:.3f}) rotate(-3)"><rect x="-215" y="-110" width="430" height="220" rx="20" fill="{WOOD}" stroke="{NAVY}" stroke-width="10"/>' + txt("EDINBURGH", 0, -14, 62, CREAM, 10) + txt("ZOO", 0, 76, 82, GOLD, 12) + '</g></g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (-30, 30), "lean": (-100, -80), "wave": (14, -150), "give": (14, -70)}
def soldier(x, y, s=1., t=0., mood="ok", walk=0., flip=False, arm="down", rot=0., hair="#5a3a26"):
    a = math.sin(t * 18) * 34 * walk; by = -abs(math.sin(t * 18)) * 14 * walk; la_, ra_ = ARMS[arm]
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-22" y="0" width="44" height="96" rx="16" fill="{KHAKI2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="76" width="68" height="34" rx="14" fill="#3a2a22" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{KHAKI}" stroke="{NAVY}" stroke-width="9"/><path d="M-30 -300 L0 -252 L30 -300Z" fill="{KHAKI2}" stroke="{NAVY}" stroke-width="6"/><rect x="-82" y="-168" width="164" height="24" fill="#5a4a2a" stroke="{NAVY}" stroke-width="6"/><rect x="-16" y="-172" width="32" height="32" rx="6" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>'
    g += "".join(f'<rect x="{px}" y="-240" width="44" height="40" rx="8" fill="{KHAKI}" stroke="{NAVY}" stroke-width="5"/>' for px in (-62, 18))
    for sg, ar in ((-1, la_), (1, ra_)): g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-18" y="-14" width="36" height="104" rx="18" fill="{KHAKI}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if mood == "shock": g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood == "grin": g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else: g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-338 if mood == "ok" else -326} q28 {24 if mood == "ok" else -16} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M-92 -404 Q-88 -470 0 -470 Q88 -470 92 -404 Q0 -424 -92 -404Z" fill="{hair}" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<g transform="rotate(-8 0 -460)"><ellipse cx="6" cy="-462" rx="104" ry="34" fill="{KHAKI2}" stroke="{NAVY}" stroke-width="8"/><circle cx="-52" cy="-462" r="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/></g>'
    return g + '</g></g>'
BARMS = {"down": (12, -12), "up": (155, -155), "salute": (12, 172), "hold": (-24, 24), "wave": (12, -150), "push": (-78, -72), "drink": (12, -140), "sad": (4, -4)}
def bear(x, y, s=1., t=0., mood="ok", arm="down", walk=0., flip=False, rot=0., cap=False, cub=False, carry=None):
    a = math.sin(t * 13) * 20 * walk; by = -abs(math.sin(t * 13)) * 12 * walk; la_, ra_ = BARMS[arm]; hs = 1.22 if cub else 1.
    if arm == "wave": ra_ = -150 + 16 * math.sin(t * 9)
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 64},-124) rotate({sg * a:.1f})"><rect x="-46" y="0" width="92" height="104" rx="36" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/><ellipse cx="{sg * 8}" cy="100" rx="60" ry="24" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><ellipse cx="0" cy="-262" rx="152" ry="170" fill="{FUR}" stroke="{NAVY}" stroke-width="10"/><ellipse cx="0" cy="-236" rx="96" ry="112" fill="{FUR2}"/>'
    g += f'<g transform="translate(0,-400) scale({hs}) translate(0,400)">'
    for sg in (-1, 1): g += f'<circle cx="{sg * 92}" cy="-580" r="44" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/><circle cx="{sg * 92}" cy="-580" r="20" fill="{FUR2}"/>'
    g += f'<circle cx="0" cy="-486" r="122" fill="{FUR}" stroke="{NAVY}" stroke-width="10"/><ellipse cx="0" cy="-448" rx="66" ry="50" fill="{FUR2}" stroke="{NAVY}" stroke-width="7"/><ellipse cx="0" cy="-474" rx="26" ry="17" fill="{NAVY}"/>'
    if mood == "grin": g += f'<path d="M-50 -520 q16 -18 32 0 M18 -520 q16 -18 32 0" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M-30 -446 q30 40 60 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "sad": g += f'<circle cx="-46" cy="-512" r="12" fill="{NAVY}"/><circle cx="46" cy="-512" r="12" fill="{NAVY}"/><path d="M-70 -548 L-30 -536 M70 -548 L30 -536" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><path d="M-22 -424 q22 -18 44 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    else: g += f'<circle cx="-46" cy="-512" r="12" fill="{NAVY}"/><circle cx="46" cy="-512" r="12" fill="{NAVY}"/><path d="M-24 -440 q24 22 48 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if cap: g += f'<g transform="rotate(-8 0 -590)"><ellipse cx="4" cy="-596" rx="112" ry="36" fill="{KHAKI2}" stroke="{NAVY}" stroke-width="9"/><circle cx="-58" cy="-596" r="13" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/></g>'
    g += '</g>'
    if carry == "shell": g += shell(0, -250, .95, 24)
    for sg, ar in ((-1, la_), (1, ra_)):
        g += f'<g transform="translate({sg * 130},-350) rotate({ar:.1f})"><rect x="-36" y="-22" width="72" height="170" rx="36" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/><circle cx="0" cy="150" r="42" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/>'
        if carry == "bottle" and sg == 1: g += bottle(0, 150, .8, 140)
        g += '</g>'
    if carry == "crate": g += crate(0, -200, .95) + "".join(f'<circle cx="{sg * 104}" cy="-214" r="40" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/>' for sg in (-1, 1))
    return g + '</g></g>'
def emblem(x, y, k, s=1.):
    if k <= 0: return ""
    sc = back(k / .14) * s
    rays = "".join(f'<path d="M0 0 L{math.cos(i * math.pi / 8 + k) * 620:.0f} {math.sin(i * math.pi / 8 + k) * 620:.0f} L{math.cos(i * math.pi / 8 + .2 + k) * 620:.0f} {math.sin(i * math.pi / 8 + .2 + k) * 620:.0f}Z" fill="#fff" opacity=".1"/>' for i in range(16))
    return f'<g transform="translate({x},{y})">{rays}<g transform="scale({sc:.3f})"><circle r="350" fill="{CREAM}" stroke="{NAVY}" stroke-width="14"/><circle r="306" fill="none" stroke="{KHAKI2}" stroke-width="14"/>' + bear(0, 250, .78, 0, "ok", arm="hold", carry="shell") + '</g></g>'
def idcard(x, y, k):
    if k <= 0: return ""
    sc = back(k / .12)
    g = f'<g transform="translate({x},{y}) scale({sc * .9:.3f}) rotate(5)"><rect x="-230" y="-150" width="460" height="300" rx="22" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/><rect x="-204" y="-124" width="150" height="180" rx="10" fill="#cfe6f0" stroke="{NAVY}" stroke-width="6"/>'
    g += f'<circle cx="-129" cy="-26" r="52" fill="{FUR}" stroke="{NAVY}" stroke-width="6"/><circle cx="-168" cy="-70" r="18" fill="{FUR}" stroke="{NAVY}" stroke-width="5"/><circle cx="-90" cy="-70" r="18" fill="{FUR}" stroke="{NAVY}" stroke-width="5"/><ellipse cx="-129" cy="-10" rx="26" ry="20" fill="{FUR2}"/><circle cx="-129" cy="-20" r="8" fill="{NAVY}"/><circle cx="-150" cy="-40" r="6" fill="{NAVY}"/><circle cx="-108" cy="-40" r="6" fill="{NAVY}"/>'
    g += txt("PRIVATE", 90, -60, 50, NAVY, 0) + txt("WOJTEK", 90, 10, 54, RED, 0) + f'<path d="M-200 96 h400 M-200 124 h260" stroke="{NAVY}" stroke-width="8" opacity=".35"/>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += camp(t) + flag(150, 1565, t, 1.05)
        s += bear(560, 1565, 1.2, t, "grin" if lk > e[0] else "ok", arm="salute", cap=True) + star(660, 1290, lk - e[1], 54)
        s += txt("THIS BEAR", 540, 330, 132, GOLD, 26) + txt("WENT TO WAR", 540, 452, 100, "#fff", 22) + txt("WITH THE POLISH ARMY", 540, 548, 66, "#fff", 18)
        s += stamp("PROMOTED", 540, 716, lk - e[0], -7, 104)
    elif n == "cub":
        s += mountains(t)
        got = lk > e[2]
        s += soldier(290, 1565, 1.08, t, "grin", arm="give") + bear(770, 1565 - (26 * abs(math.sin(t * 9)) if got else 0), .62, t, "grin" if got else "ok", arm="up" if got else "down", cub=True, flip=True)
        s += badge("IRAN, 1942", 540, 290, lk - e[0], "#fff", 76)
        for i in range(3): s += can(400 + i * 140, 620, lk - e[1] - i * .04, .95)
        s += badge("CANNED BEEF", 540, 800, lk - e[1], GOLD, 54) + badge("ORPHANED CUB", 740, 1050, lk - e[2], CREAM, 44)
    elif n == "grow":
        if lk < SPLIT_GROW:
            sw = 26 * math.sin(t * 7); s += camp(t, tents=((900, .95),))
            s += soldier(740 + sw, 1565, 1.08, t, "grin", flip=True, arm="lean", walk=.5, rot=-6) + bear(400 + sw, 1565, 1.02, t, "grin", arm="push", walk=.3)
            s += badge("WOJTEK", 540, 300, lk - e[0], "#fff", 84) + burst("WRESTLING", 620, 600, lk - e[1], 250, CORAL, 62, -6)
        else:
            s += camp(t, ("#ffd9a0", "#fff1d6"), tents=((900, .9),))
            s += soldier(160, 1575, .8, t, "grin", arm="up") + bear(520, 1565, 1.12, t, "grin", arm="drink", carry="bottle")
            s += badge("WOJTEK", 540, 300, 1, "#fff", 84) + badge("LOVED BEER", 540, 470, lk - e[2], GOLD, 64) + badge("THEY SAY", 540, 620, lk - e[2] - .03, CREAM, 40)
    elif n == "enlist":
        if lk < SPLIT_ENLIST:
            s += dock(t) + noticeboard(240, 1565) + bear(700, 1565, 1.08, t, "sad", arm="sad")
            s += stamp("NO PETS", 540, 640, lk - e[0], -8, 140)
        else:
            s += dock(t) + bear(330, 1565, 1.05, t, "grin", arm="salute", cap=True)
            s += badge("ENLISTED", 540, 300, lk - e[1], GOLD, 84) + badge("REPORTEDLY", 540, 450, lk - e[1] - .03, CREAM, 42) + idcard(735, 880, lk - e[2])
    elif n == "cassino":
        bx = 330 + 310 * ease(cl((lk - .05) / (e[2] - .05))); done = lk > e[2]
        s += hill(t) + truck(170, 1565, .9) + crate(930, 1565, .8) + (crate(930, 1445, .8) if done else "")
        s += bear(bx, 1565, .98, t, "grin" if done else "ok", arm="up" if done else "hold", walk=0 if done else .9, carry=None if done else "crate")
        s += badge("MONTE CASSINO, 1944", 540, 290, lk - e[0], "#fff", 56) + badge("WITNESSES SAY", 540, 430, lk - e[1], CREAM, 42) + burst("+1", 930, 1215, lk - e[2], 120, CORAL, 84, 0)
    elif n == "badge":
        if lk < SPLIT_BADGE:
            s += grad("#59603a", "#2f351f") + emblem(540, 1010, lk - e[0] + .14, 1.05)
            s += txt("HIS UNIT'S", 540, 320, 96, "#fff", 22) + txt("NEW BADGE", 540, 440, 110, GOLD, 24)
            s += badge("A BEAR + A SHELL", 540, 1490, lk - e[1], GOLD, 56)
        else:
            s += camp(t, ("#a8dcf0", "#f2f6d8")) + flag(790, 1565, t, 1.0)
            s += bear(480, 1565, 1.18, t, "grin", arm="salute", cap=True) + star(578, 1295, lk - e[2] - .02, 54)
            s += stamp("CORPORAL", 540, 520, lk - e[2], -7, 124, "#2e7d4f")
    elif n == "zoo":
        s += zoo(t) + zoosign(290, 1565, lk - e[1])
        s += bear(730, 1565, 1.08, t, "grin", arm="wave")
        s += badge("AFTER THE WAR", 540, 290, lk - e[0], "#fff", 70) + badge("FROM 1947", 790, 760, lk - e[1] - .05, GOLD, 50)
    elif n == "share":
        s += camp(t, ("#ffd9a0", "#fff1d6"))
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,640) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 84, NAVY, 0) + txt("WOULD ADOPT", 0, 60, 84, RED, 0) + txt("A BEAR", 0, 172, 96, RED, 0) + '</g>'
        s += bear(540, 1575, .66, t, "grin", arm="wave", cub=True)
    elif n == "ask":
        s += camp(t) + flag(150, 1565, t, 1.05) + bear(560, 1565, 1.2, t, "ok", arm="salute", cap=True)
        k = lk - e[0]
        if k > 0:
            s += badge("SOLDIER", 290, 700, k, RED, 56, "#fff") + badge("MASCOT", 800, 700, k, GOLD, 56)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("SOLDIER OR", 0, -60, 116, "#fff", 24) + txt("MASCOT?", 0, 90, 130, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(57)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def fife(f, d, vol):  # breathy whistle: sine + light vibrato + a little air noise
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x + .5 * np.sin(2 * np.pi * 6 * x)) + .12 * np.sin(4 * np.pi * f * x)
        return ((w + rng.standard_normal(m) * .05) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .04) * vol).astype(np.float32)
    def snare(d=.09, vol=.12):
        m = int(d * SR); x = np.arange(m) / SR; return (rng.standard_normal(m) * np.exp(-x * 38) * vol).astype(np.float32)
    # marching-band feel in D major, 4/4 at 116 bpm: bass root/fifth, snare offbeats + roll, fife melody (new tempo, style, melody)
    beat = 60 / 116; e8 = beat / 2
    roots = [73.4, 73.4, 98.0, 110.0, 73.4, 123.5, 98.0, 110.0]
    chords = [(293.7, 370, 440), (293.7, 370, 440), (392, 493.9, 587.3), (440, 554.4, 659.3), (293.7, 370, 440), (246.9, 293.7, 370), (392, 493.9, 587.3), (440, 554.4, 659.3)]
    mel = [880, 0, 880, 740, 880, 0, 1174.7, 0, 987.8, 0, 987.8, 784, 880, 740, 659.3, 0, 880, 0, 880, 740, 987.8, 0, 880, 740, 784, 0, 987.8, 880, 740, 659.3, 587.3, 0]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 2) % 8
        add(mix, tone(roots[bar] * (1 if i % 2 == 0 else 1.5), beat * .8, .3, False), tt)
        if i % 2 == 1:
            for f in chords[bar]: add(mix, tone(f, beat * .4, .04, True), tt)
        add(mix, snare(), tt + e8)
        if i % 4 == 3: add(mix, snare(.05, .08), tt + e8 * 1.5); add(mix, snare(.05, .08), tt + e8 * 1.75)
        for h in range(2):
            f = mel[(2 * i + h) % 32]
            if f: add(mix, fife(f, e8 * .95, .05), tt + h * e8)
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
