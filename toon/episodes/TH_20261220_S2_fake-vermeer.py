#!/usr/bin/env python3
"""TH_20261220_S2 — Han van Meegeren sells a fake Vermeer that ends up with Hermann Göring, is charged as a collaborator after the war,
and proves he is only a forger by painting a new 'Vermeer' under official watch (1945-1947). Format lock v1 (classic Truetoon recipe,
pattern_of TH_20261208_S2_eiffel-v2 'This Man Paid for the Eiffel Tower', con man). Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261220_S2_fake-vermeer"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",    "This man sold a fake painting to a top Nazi. Then he had to prove it was fake."),
 ("painter", "Han van Meegeren, a Dutch painter, faked the old master Vermeer."),
 ("sale",    "During the war, one of his fakes was sold to Hermann Goering. For a fortune."),
 ("traced",  "After the war, the Dutch traced it back to him."),
 ("arrest",  "Selling a national treasure to the Nazis? That could mean death."),
 ("confess", "So he confessed. It's not a Vermeer. I painted it!"),
 ("paint",   "Nobody believed him. So he painted a new one, while officials watched."),
 ("result",  "The treason charge was dropped. He got one year, for fraud."),
 ("share",   "Send this to someone who's a little too good at faking it."),
 ("ask",     "Hero or crook?"),
]
EV = {"hook": [.2, .55, .85], "painter": [.05, .5], "sale": [.08, .5, .82], "traced": [.1, .6], "arrest": [.1, .6], "confess": [.15, .6], "paint": [.1, .5, .85], "result": [.1, .6], "share": [.1], "ask": [.1]}
SAY = {"painter": "Han van Meegeren, a Dutch painter, faked the old master, Vermeer."}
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
# ---------- palette (new: Dutch delft blue + ochre gallery, dark wood studio, grey courtroom, gold frames) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; WHITE = "#f7f5ee"; BLUE = "#2f5fae"; OAK = "#b07a3e"; OAK2 = "#7d5228"
DELFT = "#2f5fa8"; OCHRE = "#e0b35a"; SMOCK = "#5f8f7a"; GREYU = "#8a93a0"; GREYU2 = "#6b7480"; FRAME = "#d9a43a"; FRAME2 = "#a8741e"
def ground(col, y=1380, dots="#00000018"):
    s = f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="{col}"/><rect x="-200" y="{y}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".28"/>'
    return s + "".join(f'<ellipse cx="{(i * 233) % 1300 - 100}" cy="{y + 90 + (i % 3) * 120}" rx="70" ry="11" fill="{dots}"/>' for i in range(8))
def painting(x, y, s=1., k=1., reveal=1., label=None):
    if k <= 0: return ""
    sc = back(k / .14) * s
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({sc:.3f})"><rect x="-190" y="-240" width="380" height="480" rx="10" fill="{FRAME}" stroke="{NAVY}" stroke-width="10"/><rect x="-150" y="-200" width="300" height="400" fill="#3b3326" stroke="{FRAME2}" stroke-width="8"/>'
    g += f'<clipPath id="cp{int(x)}{int(y)}"><rect x="-150" y="{200 - 400 * reveal:.0f}" width="300" height="{400 * reveal:.0f}"/></clipPath><g clip-path="url(#cp{int(x)}{int(y)})">'
    g += f'<rect x="-150" y="-200" width="300" height="400" fill="#5a4a32"/><rect x="40" y="-180" width="90" height="140" fill="#c9d6c0" opacity=".6"/>'
    g += f'<path d="M-90 200 Q-100 20 0 10 Q100 20 90 200Z" fill="{OCHRE}" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-50" r="52" fill="#f2d2b0" stroke="{NAVY}" stroke-width="6"/><path d="M-56 -60 Q-60 -130 0 -126 Q60 -130 56 -60 Q40 -100 0 -100 Q-40 -100 -56 -60Z" fill="{DELFT}" stroke="{NAVY}" stroke-width="6"/><circle cx="-18" cy="-50" r="6" fill="{NAVY}"/><circle cx="18" cy="-50" r="6" fill="{NAVY}"/><path d="M-12 -24 q12 8 24 0" stroke="{NAVY}" stroke-width="5" fill="none"/>'
    g += '</g>'
    if label: g += f'<rect x="-120" y="250" width="240" height="64" rx="10" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/>' + txt(label, 0, 296, 40, NAVY, 0)
    return g + '</g>'
def easel(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M-120 0 L-30 -620 M120 0 L30 -620 M0 0 L0 -560" stroke="{OAK2}" stroke-width="20" stroke-linecap="round"/><rect x="-170" y="-170" width="340" height="24" fill="{OAK}" stroke="{NAVY}" stroke-width="6"/></g>'
def studio(t):
    s = grad("#6b5236", "#4a3824") + f'<rect x="620" y="360" width="360" height="460" fill="#cfe4ea" stroke="{NAVY}" stroke-width="10"/><path d="M800 360 v460 M620 590 h360" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<path d="M620 360 L980 360 L980 820 Z" fill="#fff" opacity=".18"/>' + "".join(f'<rect x="{60 + i * 70}" y="{1180 - (i % 2) * 30}" width="54" height="{90 + (i % 2) * 30}" rx="8" fill="{c}" stroke="{NAVY}" stroke-width="5"/>' for i, c in enumerate([DELFT, OCHRE, "#c8513d"]))
    return s + ground("#8a6a48")
def gallery(t, wall="#efe3c4"):
    s = grad(wall, "#e0cfa4") + f'<rect x="-200" y="1240" width="{W + 400}" height="40" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/>'
    s += "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{FRAME}" stroke="{NAVY}" stroke-width="7"/><rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" fill="{c}"/>' for x, y, w, h, c in ((40, 520, 220, 280, "#7a8f6a"), (830, 480, 210, 300, "#8a6a8f")))
    return s + ground("#a8814e", 1280)
def court(t):
    s = grad("#c9cfd8", "#e9ecef") + "".join(f'<rect x="{x}" y="300" width="80" height="980" fill="#dde1e6" stroke="{NAVY}" stroke-width="6" opacity=".9"/>' for x in (60, 940))
    s += f'<rect x="230" y="1020" width="620" height="260" fill="{OAK}" stroke="{NAVY}" stroke-width="10"/><rect x="200" y="1000" width="680" height="40" fill="{OAK2}" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<circle cx="540" cy="560" r="110" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/><path d="M480 560 h120 M540 500 v120" stroke="{NAVY}" stroke-width="10"/><path d="M490 600 l50 -80 l50 80" stroke="{NAVY}" stroke-width="7" fill="none"/>'
    return s + ground("#9a8a74", 1280)
def gavel(x, y, k):
    a = -40 + 40 * ease(cl(k / .08)) if k > 0 else -40
    return f'<g transform="translate({x},{y}) rotate({a:.0f})"><rect x="-14" y="0" width="28" height="170" rx="10" fill="{OAK2}" stroke="{NAVY}" stroke-width="7"/><rect x="-70" y="-50" width="140" height="70" rx="16" fill="{OAK}" stroke="{NAVY}" stroke-width="8"/></g>'
def bubble(s, x, y, k, size=64, fill="#fff"):
    if k <= 0: return ""
    sc = back(k / .12); w = tw(s) * size / 92 + 80
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-70" width="{w:.0f}" height="120" rx="60" fill="{fill}" stroke="{NAVY}" stroke-width="8"/><path d="M-30 46 L-60 110 L10 48Z" fill="{fill}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-40" y="36" width="60" height="16" fill="{fill}"/><text y="{size * .34 - 8:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{NAVY}">{s}</text></g>'
def coins(x, y, k):
    if k <= 0: return ""
    return "".join(f'<g transform="translate({x + (j * 61) % 260 - 130},{y - ease(cl(k * 2.5 - j * .08)) * (160 + (j * 37) % 120):.0f})"><ellipse rx="34" ry="34" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/><text y="12" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="34" fill="{NAVY}">ƒ</text></g>' for j in range(7))
HAN = dict(hat="beret", coat=SMOCK, hair="#3a2518", legs="#3a3330", boots="#1e1a1c")
OFF = dict(hat="cap", coat=GREYU, hair="#6b4a30", legs=GREYU2, boots="#1e1a1c")
POL = dict(hat="bobby", coat="#1f2a4a", hair="#2c2018", legs="#1f2a4a", boots="#1e1a1c")
SUIT = dict(hat="fedora", coat="#3a3330", hair="#2c2018", legs="#3a3330", boots="#1e1a1c")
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
        s += gallery(t) + painting(540, 1030, .95)
        s += person(230, 1570, 1.05, t, "grin", arm="point", **HAN) + person(850, 1580, 1.15, t, "proud" if lk < e[1] else "shock", arm="down", flip=True, **OFF)
        s += txt("HE FOOLED", 540, 330, 118, "#fff", 24) + txt("THE NAZIS", 540, 462, 124, GOLD, 24)
        s += stamp("FAKE!", 540, 1080, lk - e[0], -10, 150) + bubble("WUNDERBAR!", 820, 840, lk + .2 if lk < e[1] else 0, 54)
    elif n == "painter":
        s += studio(t) + easel(640, 1500, 1.0) + painting(640, 1130, .8, 1, cl(lk / .6 + .25))
        s += person(270, 1570, 1.05, t, "grin", arm="paint", prop="brush", **HAN)
        s += badge("HAN VAN MEEGEREN", 540, 300, lk - e[0], "#fff", 60) + badge("FAKE VERMEERS", 540, 450, lk - e[1], GOLD, 66)
    elif n == "sale":
        s += gallery(t, "#e6d2d2") + painting(540, 1000, .85)
        s += person(200, 1570, .95, t, "ok", arm="give", **SUIT) + person(850, 1580, 1.2, t, "grin" if lk > e[1] else "ok", arm="hold", flip=True, **OFF)
        s += badge("WORLD WAR TWO", 540, 300, lk - e[0], "#fff", 64) + badge("SOLD TO GOERING", 540, 450, lk - e[1], GOLD, 64) + coins(540, 1500, lk - e[2]) + burst("A FORTUNE!", 540, 700, lk - e[2], 210, CORAL, 70, -6)
    elif n == "traced":
        s += gallery(t) + painting(700, 1000, .85)
        s += person(330, 1570, 1.05, t, "stern", arm="point", prop="glassmag", **SUIT)
        s += badge("AFTER THE WAR", 540, 300, lk - e[0], "#fff", 66) + stamp("TRACED!", 540, 1500, lk - e[1], -8, 120)
    elif n == "arrest":
        s += studio(t) + person(330, 1570, 1.0, t, "shock", arm="up", **HAN) + person(800, 1575, 1.1, t, "stern", arm="point", flip=True, **POL)
        s += badge("A NATIONAL TREASURE", 540, 300, lk - e[0], "#fff", 56) + badge("SOLD TO THE NAZIS?", 540, 450, lk - e[0] - .05, CREAM, 56) + stamp("DEATH PENALTY", 540, 720, lk - e[1], -6, 84)
    elif n == "confess":
        s += studio(t) + easel(720, 1500, 1.0) + painting(720, 1130, .8)
        s += person(300, 1570, 1.05, t, "grin", arm="point", **HAN)
        s += stamp("NOT A VERMEER", 540, 420, lk - e[0], -6, 80) + bubble("I PAINTED IT!", 330, 860, lk - e[1], 64)
    elif n == "paint":
        s += studio(t) + easel(470, 1500, .95) + painting(470, 1140, .78, 1, cl((lk - .05) / .85))
        s += person(170, 1570, .95, t, "proud", arm="paint", prop="brush", **HAN)
        s += person(760, 1575, .9, t, "stern", arm="hold", prop="pad", flip=True, **SUIT) + person(960, 1590, .85, t, "shock" if lk > e[2] else "stern", arm="hold", prop="pad", flip=True, **SUIT)
        s += badge("PROVE IT", 540, 300, lk - e[0], "#fff", 72) + badge("OFFICIALS WATCHED", 540, 450, lk - e[1], GOLD, 60) + burst("WOW!", 860, 820, lk - e[2], 150, CORAL, 80, 8)
    elif n == "result":
        s += court(t) + gavel(800, 900, lk - e[0]) + person(300, 1570, 1.0, t, "grin" if lk > e[1] else "ok", arm="down", **HAN)
        s += stamp("NOT TREASON", 540, 360, lk - e[0], -6, 96, "#2e7d4f") + badge("1 YEAR FOR FRAUD", 540, 1460, lk - e[1], GOLD, 64)
    elif n == "share":
        s += gallery(t)
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-480" y="-300" width="960" height="580" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 80, NAVY, 0) + txt("SOMEONE WHO'S", 0, -60, 80, NAVY, 0) + txt("TOO GOOD AT", 0, 60, 88, RED, 0) + txt("FAKING IT", 0, 180, 92, RED, 0) + '</g>'
        s += person(540, 1580, .85, t, "grin", arm="paint", prop="brush", **HAN)
    elif n == "ask":
        s += gallery(t) + painting(760, 1040, .7) + person(330, 1570, 1.05, t, "grin", arm="point", **HAN)
        k = lk - e[0]
        if k > 0:
            s += badge("HERO", 290, 720, k, "#2e7d4f", 64, "#fff") + badge("CROOK", 790, 720, k, CORAL, 64, "#fff")
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("HERO OR", 0, -60, 120, "#fff", 24) + txt("CROOK?", 0, 90, 124, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1947)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def bando(f, d, vol):  # bandoneon-like reed with a short swell
        m = int(d * SR); x = np.arange(m) / SR
        w = sum(np.sin(2 * np.pi * f * h * x * (1.002 if h % 2 else 1)) / h ** 1.2 for h in range(1, 6))
        env = np.minimum(1, x / .03) * np.minimum(1, (d - x) / .04).clip(0, 1) * (1 + .3 * np.sin(np.pi * x / d))
        return (w * env * vol).astype(np.float32)
    def pluck(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR
        return ((np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x)) * np.minimum(1, x / .003) * np.exp(-x * 7) * vol).astype(np.float32)
    # tango in A minor at 116 bpm: habanera bass (dotted 8th, 16th, two 8ths), staccato piano chords on 2 and 4, bandoneon melody (new style/tempo/key/melody)
    beat = 60 / 116; bar_ = beat * 4
    roots = [110.0, 110.0, 82.4, 82.4, 146.8, 110.0, 82.4, 110.0]
    chords = [(440, 523.3, 659.3), (440, 523.3, 659.3), (415.3, 493.9, 659.3), (415.3, 493.9, 587.3), (440, 587.3, 698.5), (440, 523.3, 659.3), (415.3, 493.9, 587.3), (440, 523.3, 659.3)]
    mel = [(880, 1.5), (784, .5), (698.5, 1), (659.3, 1), (622.3, 1.5), (659.3, .5), (493.9, 2), (587.3, 1), (659.3, .5), (698.5, .5), (659.3, 1), (587.3, 1), (523.3, 1.5), (493.9, .5), (440, 2)]
    tt = 0; b = 0; mi = 0; mt = 0
    while tt < DUR:
        r = roots[b % 8]
        for off, mult in ((0, 1), (.75, 1), (1, 1.5), (1.5, 1)): add(mix, pluck(r * mult, beat * .6, .38), tt + off * beat * 2 / 2)
        for off in (1, 3):
            for f in chords[b % 8]: add(mix, pluck(f / 2, beat * .25, .06), tt + off * beat)
        tt += bar_; b += 1
    while mt < DUR:
        f, d = mel[mi % len(mel)]; add(mix, bando(f / 2, d * beat * .95, .09), mt); mt += d * beat; mi += 1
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
