#!/usr/bin/env python3
"""TH_20261221_S3 — The Great Hanoi Rat Hunt (1902): French officials pay one cent per rat tail, and people cut tails off live rats and start rat farms.
Format lock v1 (classic Truetoon recipe, based on TH_20261219_S4_sergeant-stubby). Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261221_S3_rat-tails"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "They paid people for rat tails. So people started farming rats."),
 ("sewer",   "Hanoi, 1902. The French rulers built new sewers. And the rats loved them."),
 ("plague",  "Officials feared the rats would bring the plague."),
 ("offer",   "So they made an offer: bring us a rat's tail, get one cent."),
 ("pour",    "Tails poured in. Over twenty thousand rats in one day."),
 ("odd",     "Then officials noticed rats running around with no tails."),
 ("trick",   "People cut off the tails and let the rats go, to make more rats."),
 ("farms",   "Some even ran rat farms outside the city. The bounty was scrapped."),
 ("share",   "Send this to someone who always finds a loophole."),
 ("ask",     "Clever or cheating?"),
]
EV = {"hook": [.2, .55, .85], "sewer": [.05, .5, .8], "plague": [.12, .6], "offer": [.1, .55, .85], "pour": [.1, .55], "odd": [.12, .6], "trick": [.1, .55], "farms": [.1, .65], "share": [.1], "ask": [.1]}
SAY = {"sewer": "Hanoi, nineteen oh two. The French rulers built new sewers. And the rats loved them."}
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
# ---------- palette (new: colonial ochre facades, jade shutters, sewer greys, terracotta, rat greys) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; WHITE = "#f7f5ee"; BLUE = "#2f5fae"; OAK = "#b07a3e"; OAK2 = "#7d5228"
FACADE = "#f0c75e"; FACADE2 = "#d9a83e"; JADE = "#2f8f74"; TERRA = "#c8603c"; SEWER = "#5d6a72"; SEWER2 = "#3e4950"; RAT = "#8f8a96"; RAT2 = "#6c6774"; TAILC = "#e7a3a8"
def ground(col, y=1380, dots="#00000018"):
    s = f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="{col}"/><rect x="-200" y="{y}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".28"/>'
    return s + "".join(f'<ellipse cx="{(i * 233) % 1300 - 100}" cy="{y + 90 + (i % 3) * 120}" rx="70" ry="11" fill="{dots}"/>' for i in range(8))
def cloud(x, y, s=1., op=.9, col="#fff"): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity="{op}"><ellipse cx="0" cy="0" rx="120" ry="44" fill="{col}"/><ellipse cx="-60" cy="-30" rx="60" ry="40" fill="{col}"/><ellipse cx="40" cy="-40" rx="70" ry="48" fill="{col}"/></g>'
def building(x, w, h, col):
    g = f'<g transform="translate({x},1300)"><rect x="{-w/2}" y="{-h}" width="{w}" height="{h}" fill="{col}" stroke="{NAVY}" stroke-width="9"/><rect x="{-w/2 - 14}" y="{-h - 26}" width="{w + 28}" height="30" fill="{TERRA}" stroke="{NAVY}" stroke-width="7"/>'
    for r in range(int(h // 200)):
        for c in range(int(w // 120)):
            xx = -w / 2 + 30 + c * 120; yy = -h + 50 + r * 200
            g += f'<rect x="{xx:.0f}" y="{yy}" width="70" height="120" fill="#3a3a44" stroke="{NAVY}" stroke-width="6"/><rect x="{xx - 26:.0f}" y="{yy}" width="26" height="120" fill="{JADE}" stroke="{NAVY}" stroke-width="5"/><rect x="{xx + 70:.0f}" y="{yy}" width="26" height="120" fill="{JADE}" stroke="{NAVY}" stroke-width="5"/>'
    return g + '</g>'
def street(t, sky=("#9fd6ee", "#f8eed2")):
    s = grad(*sky) + cloud(230, 520, .9) + cloud(880, 640, .7)
    s += building(170, 380, 720, FACADE) + building(560, 360, 620, "#f2dca0") + building(930, 380, 760, FACADE2)
    s += "".join(f'<g transform="translate({x},1250)"><rect x="-8" y="-260" width="16" height="260" fill="#2f3440"/><circle cy="-270" r="24" fill="#ffe7a0" stroke="{NAVY}" stroke-width="6"/></g>' for x in (370, 760))
    return s + ground("#c9b28a")
def manhole(x, y, k=0.):
    return f'<g transform="translate({x},{y})"><ellipse rx="130" ry="36" fill="{SEWER2}" stroke="{NAVY}" stroke-width="8"/><ellipse rx="96" ry="24" fill="#22282c"/></g>'
def sewer(t):
    s = grad("#4a5258", "#2c3236") + "".join(f'<path d="M{-200 + i * 160} 300 v1100" stroke="#3a4146" stroke-width="10"/>' for i in range(10))
    s += f'<path d="M-200 520 Q540 220 1300 520" stroke="{SEWER}" stroke-width="60" fill="none"/><path d="M-200 520 Q540 220 1300 520" stroke="{NAVY}" stroke-width="8" fill="none"/>'
    s += f'<rect x="-200" y="1260" width="{W + 400}" height="160" fill="#4f6b6a" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{(i * 170 + t * 60) % 1400 - 160:.0f} {1310 + (i % 3) * 40} q30 -14 60 0" stroke="#9fc2bd" stroke-width="6" fill="none"/>' for i in range(9))
    return s + ground("#5d6a72", 1420, "#00000030")
def office(t):
    s = grad("#f3e2b8", "#e5cf98") + f'<rect x="640" y="400" width="320" height="420" fill="#bfe3f3" stroke="{NAVY}" stroke-width="10"/><path d="M800 400 v420 M640 610 h320" stroke="{NAVY}" stroke-width="7"/><rect x="620" y="400" width="30" height="420" fill="{JADE}" stroke="{NAVY}" stroke-width="5"/><rect x="950" y="400" width="30" height="420" fill="{JADE}" stroke="{NAVY}" stroke-width="5"/>'
    s += f'<rect x="80" y="1250" width="920" height="60" rx="10" fill="{OAK}" stroke="{NAVY}" stroke-width="9"/><rect x="140" y="1310" width="40" height="200" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/><rect x="900" y="1310" width="40" height="200" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/>'
    return s + ground("#a8814e")
def village(t):
    s = grad("#bfe7f2", "#fbf1d2") + cloud(240, 560, .9) + cloud(880, 700, .7)
    s += f'<path d="M-200 1180 Q300 1080 600 1150 Q900 1080 1300 1170 V1400 H-200Z" fill="#8cc45e" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(f'<g transform="translate({x},1300)"><rect x="-150" y="-220" width="300" height="220" fill="#d9b47a" stroke="{NAVY}" stroke-width="9"/><path d="M-200 -220 L0 -380 L200 -220Z" fill="#b88a3a" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/></g>' for x in (180, 900))
    return s + ground("#b9a26a")
def rat(x, y, s=1., t=0., run=1., flip=False, tail=True, mood="ok", seed=0):
    ph = t * 14 + seed * 1.3; bob = -abs(math.sin(ph)) * 14 * run
    g = f'<g transform="translate({x:.1f},{y + bob:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    if tail: g += f'<path d="M-110 -40 Q-200 {-60 + 30 * math.sin(ph):.0f} -250 -10" stroke="{NAVY}" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M-110 -40 Q-200 {-60 + 30 * math.sin(ph):.0f} -250 -10" stroke="{TAILC}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    else: g += f'<circle cx="-112" cy="-44" r="10" fill="{TAILC}" stroke="{NAVY}" stroke-width="4"/>'
    for lx in (-60, 40): g += f'<ellipse cx="{lx + 10 * math.sin(ph + lx) * run:.0f}" cy="0" rx="26" ry="12" fill="{TAILC}" stroke="{NAVY}" stroke-width="5"/>'
    g += f'<ellipse cx="0" cy="-60" rx="120" ry="66" fill="{RAT}" stroke="{NAVY}" stroke-width="8"/><ellipse cx="20" cy="-40" rx="70" ry="30" fill="#b7b2bd" opacity=".7"/>'
    g += f'<path d="M80 -100 Q170 -96 190 -54 Q140 -30 80 -30Z" fill="{RAT}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><circle cx="192" cy="-56" r="11" fill="{TAILC}" stroke="{NAVY}" stroke-width="4"/>'
    g += f'<circle cx="80" cy="-118" r="34" fill="{TAILC}" stroke="{NAVY}" stroke-width="7"/><circle cx="80" cy="-118" r="18" fill="#f4c6ca"/>'
    if mood == "sly": g += f'<path d="M124 -86 q12 -8 24 0" stroke="{NAVY}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    else: g += f'<circle cx="136" cy="-80" r="9" fill="{NAVY}"/><circle cx="139" cy="-83" r="3" fill="#fff"/>'
    g += f'<path d="M180 -54 l40 -10 M180 -50 l40 6" stroke="{NAVY}" stroke-width="3"/>'
    return g + '</g>'
def ratpack(cx, cy, n, t, spread=500, s=.45, flip=False, tail=True, seed0=0, depth=80, run=1.):
    out = []
    for i in range(n):
        r = random.Random(seed0 * 100 + i); x = cx + (r.random() - .5) * spread; y = cy + (r.random() - .5) * depth
        out.append((y, rat(x, y, s, t, run, flip, tail, seed=i + seed0)))
    return "".join(o for _, o in sorted(out))
def tailpile(x, y, k, n=10):
    if k <= 0: return ""
    m = int(n * cl(k * 1.5)) + 1
    return f'<g transform="translate({x},{y})"><ellipse cx="0" cy="40" rx="200" ry="40" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/>' + "".join(f'<path d="M{-160 + (j * 37) % 320} {30 - (j % 4) * 14} q{40 - (j % 3) * 30} -60 {80 - (j * 13) % 60} -{20 + (j % 5) * 12}" stroke="{TAILC}" stroke-width="10" fill="none" stroke-linecap="round"/>' for j in range(m)) + '</g>'
def cagebox(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><rect x="-120" y="-160" width="240" height="160" rx="8" fill="#c9a26a" fill-opacity=".35" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{-90 + i * 45} -160 V0" stroke="{OAK2}" stroke-width="7"/>' for i in range(5)) + '</g>'
def counter(x, y, k, v):
    if k <= 0: return ""
    sc = back(k / .14)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="-330" y="-110" width="660" height="200" rx="24" fill="{NAVY}" stroke="#fff" stroke-width="8"/>' + txt(f"{v:,}", 0, 40, 120, GOLD, 0) + txt("RATS IN ONE DAY", 0, 130, 44, "#fff", 10) + '</g>'
def bubble(s, x, y, k, size=64, fill="#fff"):
    if k <= 0: return ""
    sc = back(k / .12); w = tw(s) * size / 92 + 80
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-70" width="{w:.0f}" height="120" rx="60" fill="{fill}" stroke="{NAVY}" stroke-width="8"/><path d="M-30 46 L-60 110 L10 48Z" fill="{fill}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-40" y="36" width="60" height="16" fill="{fill}"/><text y="{size * .34 - 8:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{NAVY}">{s}</text></g>'
OFC = dict(hat="pith", coat="#efe9da", hair="#6b4a30", legs="#efe9da", boots="#5a3a2a")
LOC = dict(hat="conical", coat="#4f7fa8", hair="#1e1a1c", legs="#2f3440", boots="#3a2a22")
LOC2 = dict(hat="conical", coat="#a8564f", hair="#1e1a1c", legs="#2f3440", boots="#3a2a22")
# ---------- characters ----------
ARMS = {"paint": (14, -120), "pour": (120, -120), "glass": (-60, 60), "drink": (14, 150), "medal": (14, -165), "down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (-30, 30), "wave": (14, -150), "give": (14, -70), "sign": (14, -60), "whip": (14, -130), "flail": (140, -40)}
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
        if sg == 1 and prop == "brush": g += f'<path d="M0 100 L40 240" stroke="{OAK2}" stroke-width="12" stroke-linecap="round"/><path d="M40 240 l10 30" stroke="#d7383b" stroke-width="16" stroke-linecap="round"/>'
        if sg == 1 and prop == "pad": g += f'<rect x="-40" y="70" width="80" height="100" rx="6" fill="#fff" stroke="{NAVY}" stroke-width="6"/>'
        if sg == 1 and prop == "glassmag": g += f'<path d="M0 100 L30 170" stroke="{OAK2}" stroke-width="12"/><circle cx="44" cy="210" r="44" fill="#cfeaf7" fill-opacity=".7" stroke="{NAVY}" stroke-width="9"/>'
        if sg == 1 and prop == "tail": g += f'<path d="M0 110 q40 60 10 120 q-30 50 20 90" stroke="#d99aa0" stroke-width="10" fill="none" stroke-linecap="round"/>'
        if sg == 1 and prop == "coin": g += f'<circle cx="0" cy="130" r="30" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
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
    elif hat == "beret": g += f'<g transform="rotate(-12 0 -460)"><ellipse cx="10" cy="-468" rx="112" ry="40" fill="#2b2b38" stroke="{NAVY}" stroke-width="8"/><circle cx="10" cy="-512" r="10" fill="#2b2b38" stroke="{NAVY}" stroke-width="5"/></g>' + f'<path d="M-40 -350 q20 -14 40 0 q20 -14 40 0" stroke="#3a2518" stroke-width="12" fill="none" stroke-linecap="round"/>'
    elif hat == "cap": g += f'<g transform="rotate(-4 0 -460)"><path d="M-110 -470 Q-100 -560 0 -560 Q100 -560 110 -470Z" fill="{coat}" stroke="{NAVY}" stroke-width="8"/><rect x="-96" y="-480" width="192" height="26" fill="#3a3a44" stroke="{NAVY}" stroke-width="6"/><path d="M-90 -456 Q0 -420 90 -456" stroke="#1e1a1c" stroke-width="16" fill="none"/><circle cx="0" cy="-500" r="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/></g>'
    elif hat == "fedora": g += f'<g transform="rotate(-4 0 -460)"><ellipse cx="0" cy="-452" rx="140" ry="24" fill="#3a3330" stroke="{NAVY}" stroke-width="8"/><path d="M-84 -456 Q-80 -550 0 -540 Q80 -550 84 -456Z" fill="#3a3330" stroke="{NAVY}" stroke-width="8"/><rect x="-84" y="-484" width="168" height="16" fill="#c8323a"/></g>'
    elif hat == "bobby": g += f'<g transform="rotate(-4 0 -460)"><path d="M-90 -440 Q-90 -600 0 -610 Q90 -600 90 -440Z" fill="#1f2a4a" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="-520" r="20" fill="#c9ced8" stroke="{NAVY}" stroke-width="5"/></g>'
    elif hat == "pith": g += f'<g transform="rotate(-4 0 -460)"><ellipse cx="0" cy="-448" rx="150" ry="28" fill="#f1ead2" stroke="{NAVY}" stroke-width="8"/><path d="M-96 -452 Q-90 -570 0 -572 Q90 -570 96 -452Z" fill="#f1ead2" stroke="{NAVY}" stroke-width="8"/><rect x="-96" y="-476" width="192" height="16" fill="#c9b98a"/></g>'
    elif hat == "conical": g += f'<g transform="rotate(-3 0 -460)"><path d="M-170 -440 L0 -600 L170 -440 Q0 -420 -170 -440Z" fill="#e8cf86" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-90 -480 L0 -560 M90 -480 L0 -560" stroke="#c9ad5a" stroke-width="5"/></g>'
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
        s += village(t) + cagebox(800, 1440, 1.5) + ratpack(800, 1400, 3, t, 220, .38, seed0=2, depth=20, run=.3) + ratpack(780, 1640, 3, t, 360, .55, flip=True, seed0=4, depth=40, run=.6)
        s += person(330, 1580, 1.15, t, "grin", arm="give", prop="tail", **LOC)
        s += txt("THEY PAID", 540, 330, 118, "#fff", 24) + txt("FOR RAT TAILS", 540, 462, fit("FOR RAT TAILS", 120), GOLD, 24)
        s += stamp("RAT FARM", 700, 760, lk - e[0], -7, 100) + burst("1 CENT!", 300, 900, lk - e[1], 150, CORAL, 70, -8)
    elif n == "sewer":
        if lk < e[1]:
            s += street(t) + manhole(540, 1500) + person(260, 1580, .95, t, "proud", arm="point", **OFC)
            s += badge("HANOI, 1902", 540, 300, lk - e[0], "#fff", 76) + badge("NEW SEWERS", 540, 450, lk - e[0] - .05, GOLD, 70)
        else:
            s += sewer(t) + ratpack(540, 1380, 9, t, 900, .42, seed0=5, depth=80) + bubble("PARADISE!", 700, 900, lk - e[2], 64)
            s += badge("THE RATS LOVED THEM", 540, 300, lk - e[1], "#fff", 56)
    elif n == "plague":
        s += office(t) + person(330, 1570, 1.05, t, "shock", arm="up", **OFC) + rat(800, 1560, .7, t, 0, True, seed=1)
        s += badge("OFFICIALS FEARED", 540, 300, lk - e[0], "#fff", 64) + stamp("PLAGUE!", 540, 560, lk - e[1], -8, 130)
    elif n == "offer":
        s += street(t) + person(300, 1580, 1.0, t, "proud", arm="give", prop="coin", **OFC) + person(800, 1590, .95, t, "grin" if lk > e[2] else "ok", arm="give", prop="tail", flip=True, **LOC)
        s += badge("BRING US A TAIL", 540, 300, lk - e[0], "#fff", 64) + burst("1 CENT", 540, 700, lk - e[1], 170, GOLD, 80, -6)
    elif n == "pour":
        s += office(t) + tailpile(540, 1240, lk - e[0], 26) + person(200, 1580, .9, t, "shock", arm="up", **OFC)
        s += counter(540, 640, lk - e[1], int(20000 * ease(cl((lk - e[1]) / .3)))) + badge("OVER", 540, 420, lk - e[1], "#fff", 64)
    elif n == "odd":
        s += street(t, ("#ffd9a0", "#fff1d6")) + person(250, 1580, 1.0, t, "shock", arm="point", **OFC)
        s += ratpack(760, 1560, 4, t, 420, .5, flip=True, tail=False, seed0=9, depth=60) + badge("NO TAILS?!", 540, 300, lk - e[0], CORAL, 80, "#fff") + burst("?!", 780, 1100, lk - e[1], 120, GOLD, 90, 8)
    elif n == "trick":
        go = ease(cl((lk - e[1]) / .4))
        s += village(t) + person(300, 1580, 1.0, t, "grin", arm="give", prop="tail", **LOC2)
        s += rat(600 + 420 * go, 1560, .6, t, 1. if lk > e[1] else 0, False, tail=False, mood="sly", seed=3)
        s += badge("SNIP THE TAIL", 540, 300, lk - e[0], "#fff", 64) + badge("LET IT GO", 540, 450, lk - e[1], GOLD, 66) + bubble("MAKE MORE RATS!", 640, 900, lk - e[1] - .1, 52)
    elif n == "farms":
        s += village(t) + "".join(cagebox(x, y, sc) for x, y, sc in ((260, 1450, 1.4), (800, 1450, 1.4)))
        s += ratpack(260, 1410, 3, t, 200, .4, seed0=12, depth=20, run=.3) + ratpack(800, 1410, 3, t, 200, .4, seed0=15, depth=20, run=.3) + ratpack(540, 1640, 4, t, 700, .5, seed0=18, depth=40)
        s += badge("RAT FARMS", 540, 300, lk - e[0], CORAL, 80, "#fff") + stamp("BOUNTY SCRAPPED", 540, 640, lk - e[1], -6, 62)
    elif n == "share":
        s += street(t)
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-480" y="-300" width="960" height="580" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 80, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 80, NAVY, 0) + txt("ALWAYS FINDS", 0, 60, 88, RED, 0) + txt("A LOOPHOLE", 0, 180, 92, RED, 0) + '</g>'
        s += rat(540, 1580, .8, t, .2, False, tail=False, mood="sly")
    elif n == "ask":
        s += village(t) + person(300, 1580, 1.05, t, "grin", arm="give", prop="tail", **LOC) + rat(800, 1570, .75, t, .2, True, tail=False, mood="sly", seed=2)
        k = lk - e[0]
        if k > 0:
            s += badge("CLEVER", 280, 720, k, "#2e7d4f", 64, "#fff") + badge("CHEATING", 800, 720, k, CORAL, 60, "#fff")
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("CLEVER OR", 0, -60, 120, "#fff", 24) + txt("CHEATING?", 0, 90, 124, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1902)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def twang(f, d, vol):  # surf guitar: bright pluck with spring-reverb style repeats and vibrato
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * f * x + .15 * np.sin(2 * np.pi * 6 * x)
        w = np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)
        w = np.tanh(1.8 * w) * np.exp(-x * 5) * np.minimum(1, x / .003)
        out = w.copy()
        for dly, g_ in ((.09, .35), (.18, .18)):
            k = int(dly * SR); out[k:] += w[:-k] * g_
        return (out * vol).astype(np.float32)
    def kick(vol=.4):
        m = int(.18 * SR); x = np.arange(m) / SR; return (np.sin(2 * np.pi * (110 * np.exp(-x * 25) + 45) * x) * np.exp(-x * 18) * vol).astype(np.float32)
    def hat(vol=.035):
        m = int(.04 * SR); x = np.arange(m) / SR; return (rng.standard_normal(m) * np.exp(-x * 120) * vol).astype(np.float32)
    # surf rock in E minor at 156 bpm: driving 8th-note bass, kick/hat, tremolo-picked twangy guitar riff (new style/tempo/key/melody)
    beat = 60 / 156; e8 = beat / 2
    roots = [82.4, 82.4, 98.0, 110.0, 82.4, 82.4, 123.5, 110.0]
    riff = [329.6, 0, 392, 329.6, 293.7, 329.6, 0, 246.9, 329.6, 392, 440, 392, 329.6, 0, 293.7, 0]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 4) % 8
        for h in range(2):
            add(mix, twang(roots[bar], e8 * .9, .1), tt + h * e8)
            f = riff[(2 * i + h) % 16]
            if f: add(mix, twang(f, e8 * 1.4, .055), tt + h * e8)
        add(mix, kick(), tt) if i % 2 == 0 else add(mix, hat(.06), tt)
        add(mix, hat(), tt + e8)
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
