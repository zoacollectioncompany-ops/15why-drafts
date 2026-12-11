#!/usr/bin/env python3
"""TH_20261211_S1 — George Pullman lifts the Tremont House hotel with the guests inside (Chicago, 1861).
story_standard_v4: hook = person + odd act + object, "You see," twice, answer at the end, no CTA / question / loop.
Usage: python3 TH_20261211_S1_hotel-lift.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261211_S1_hotel-lift"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.34, "en-us"; SPD = {}
# (scene, beat, caption text)
LINES = [
 ("hook",    "hook",       "He lifted a six-story hotel into the air with the guests still inside."),
 ("doubt",   "doubt",      "It sounds like a tall tale. But it happened, in Chicago, in 1861."),
 ("swamp",   "stakes",     "You see, Chicago was built on marshy ground, barely above Lake Michigan. Water had nowhere to drain, so the streets turned into swamps."),
 ("plan",    "stakes",     "In 1856, the city picked a wild fix. Build new sewers above the ground, then raise the streets over them."),
 ("buried",  "escalation", "But higher streets would leave every building half-buried. So the buildings had to go up too."),
 ("pullman", "escalation", "Enter George Pullman, a young cabinet maker with a talent for lifting buildings. Later, he got rich building railroad sleeping cars."),
 ("block",   "escalation", "First, he helped raise an entire block of shops more than four feet, while the stores stayed open."),
 ("tremont", "turn",       "Then came the prestigious Tremont House. Six stories tall. With the guests still in their rooms."),
 ("screws",  "reveal",     "You see, the trick was not strength. It was timing. Workers set 5,000 jackscrews under the hotel, and 500 men took their places."),
 ("turn",    "reveal",     "On a signal, every man gave his screws a small turn, all at once. The hotel rose a fraction of an inch. Then again. And again."),
 ("payoff",  "payoff",     "Days later, the Tremont House stood six feet higher. One guest reportedly noticed only one thing. Every day, the front steps got steeper."),
]
EV = {"hook": [.1, .55], "doubt": [.05, .42, .78], "swamp": [.1, .34, .62, .86], "plan": [.05, .34, .62, .88], "buried": [.06, .36, .62],
      "pullman": [.04, .2, .36, .62], "block": [.06, .5, .78], "tremont": [.06, .45, .7], "screws": [.1, .3, .5, .8],
      "turn": [.05, .2, .52, .8, .93], "payoff": [.08, .4, .68, .94]}
SAY = {"doubt": "It sounds like a tall tale. But it happened, in Chicago, in eighteen sixty-one.",
       "plan": "In eighteen fifty-six, the city picked a wild fix. Build new sewers above the ground, then raise the streets over them.",
       "screws": "You see, the trick was not strength. It was timing. Workers set five thousand jackscrews under the hotel, and five hundred men took their places."}
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, bt, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPD.get(sc, SPEED), lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.0
for i, (sc, bt, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 100):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, beat=bt, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.07 if i < len(LINES) - 1 else .78)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
NAVY = "#1b1f3b"; SKIN = "#f2c9a0"; RED = "#d7383b"
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def slam(k): return 0 if k <= 0 else (3.2 - 2.2 * ease(k / .09))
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
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})" opacity="{cl(k / .05):.2f}"><rect x="{-w/2:.0f}" y="{-size * .72:.0f}" width="{w:.0f}" height="{size * 1.3:.0f}" rx="24" fill="#fff" fill-opacity=".9" stroke="{col}" stroke-width="18"/><text y="{size * .3:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{s}</text></g>'
def burst(s, x, y, k, r=170, fill="#ff5d5d", size=88, rot=-8):
    if k <= 0: return ""
    sc = back(k / .1); pts = " ".join(f"{math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .74):.0f},{math.sin(i * math.pi / 9) * (r * .62 if i % 2 == 0 else r * .46):.0f}" for i in range(18))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="{size * .34:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#fff" stroke="{NAVY}" stroke-width="5" paint-order="stroke">{s}</text></g>'
def grad(c1, c2): return f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
# ---------- palette (new: "Chicago 1861" — prairie-sky teal, hotel cream, brick, brass, mud, timber) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; HCREAM = "#f3dfb2"; BRICK = "#c4563a"; BRICK2 = "#a8442c"; MUD = "#7a5236"; MUD2 = "#5f3f29"; LAKE = "#3f8fb0"; TIMBER = "#c08a4e"; STEEL = "#8f95a8"; TEAL = "#1f8a8a"; GLASS = "#bfe6f2"
def cloud(x, y, s=1.): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity=".92"><circle cx="-70" cy="10" r="50" fill="#fff"/><circle cx="0" cy="-20" r="72" fill="#fff"/><circle cx="80" cy="12" r="54" fill="#fff"/><rect x="-110" y="14" width="230" height="50" rx="25" fill="#fff"/></g>'
def sky(t, c1="#6fc3d4", c2="#f7e8c3"): return grad(c1, c2) + cloud((t * 22 + 150) % 1500 - 200, 640, 1.) + cloud((t * 14 + 800) % 1500 - 200, 820, .7)
def mud(G, t, col=MUD, col2=MUD2):
    s = f'<rect x="-200" y="{G}" width="{W + 400}" height="1200" fill="{col}"/><rect x="-200" y="{G}" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    for i in range(9):
        x = (i * 263) % 1180 - 50; y = G + 70 + (i * 97) % 420; w = 70 + (i % 3) * 36
        s += f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w * .22:.0f}" fill="{col2}"/><path d="M{x - w * .5:.0f} {y - 4} q{w * .25:.0f} {-8 + 4 * math.sin(t * 3 + i):.0f} {w * .5:.0f} 0" stroke="#a9805e" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return s
def planks(G, col="#c9a26a"):
    return f'<rect x="-200" y="{G}" width="{W + 400}" height="1200" fill="{col}"/><rect x="-200" y="{G}" width="{W + 400}" height="26" fill="#e0bd86" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{-100 + i * 240 + (j % 2) * 120} {G + 110 + j * 96} h190" stroke="#a9824d" stroke-width="7" stroke-linecap="round"/>' for i in range(6) for j in range(5))
def row_houses(yb, seed=3, n=9, hmin=150, hmax=270, op=1.):
    r = random.Random(seed); s = f'<g opacity="{op}">'
    for i in range(n):
        w = 1280 / n; x = -100 + i * w; h = r.randint(hmin, hmax); c = ["#b9774a", "#8f5b3f", "#6f8a9a", "#c79a5a", "#9a4f3f"][i % 5]
        s += f'<rect x="{x:.0f}" y="{yb - h}" width="{w - 8:.0f}" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/><rect x="{x - 6:.0f}" y="{yb - h - 34}" width="{w + 4:.0f}" height="38" fill="{c}" stroke="{NAVY}" stroke-width="8"/>'
        s += f'<rect x="{x + w * .5 - 22:.0f}" y="{yb - 78}" width="44" height="78" fill="#3d2a20" stroke="{NAVY}" stroke-width="6"/><rect x="{x + 14:.0f}" y="{yb - h + 30}" width="34" height="44" rx="5" fill="{GLASS}" stroke="{NAVY}" stroke-width="5"/><rect x="{x + w - 58:.0f}" y="{yb - h + 30}" width="34" height="44" rx="5" fill="{GLASS}" stroke="{NAVY}" stroke-width="5"/>'
    return s + '</g>'
GW = {(0, 1), (1, 5), (2, 2), (3, 4), (4, 0), (2, 6), (0, 4), (4, 3)}
def hotel(x, yb, s, t, guests=1., flag=True):
    g = f'<g transform="translate({x:.1f},{yb:.1f}) scale({s})"><rect x="-380" y="-820" width="760" height="820" fill="{HCREAM}" stroke="{NAVY}" stroke-width="10"/>'
    g += "".join(f'<path d="M-380 {-232 - r * 100} H380" stroke="#d9c08a" stroke-width="8"/>' for r in range(1, 6))
    g += f'<rect x="-380" y="-150" width="760" height="150" fill="{BRICK}" stroke="{NAVY}" stroke-width="10"/><rect x="-404" y="-868" width="808" height="52" rx="8" fill="{BRICK}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<rect x="{-390 + i * 56}" y="-816" width="28" height="18" fill="{BRICK2}" stroke="{NAVY}" stroke-width="5"/>' for i in range(14))
    for r in range(5):
        for c in range(7):
            wx = -348 + c * 106; wy = -398 - r * 100
            g += f'<rect x="{wx}" y="{wy}" width="60" height="68" rx="8" fill="{GLASS}" stroke="{NAVY}" stroke-width="6"/>'
            if guests > 0 and (r, c) in GW:
                k = back(cl((guests - ((r * 7 + c) % 5) * .03) / .1)); bob = 3 * math.sin(t * 5 + r + c)
                g += f'<g transform="translate({wx + 30},{wy + 68}) scale({k:.3f})"><rect x="-20" y="-22" width="40" height="22" rx="8" fill="{["#8a4f9e", "#3f7a5a", "#c8323c"][(r + c) % 3]}"/><circle cx="0" cy="{-38 + bob:.1f}" r="19" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/></g><path d="M{wx} {wy + 34} h60" stroke="{NAVY}" stroke-width="4" opacity=".5"/>'
    g += "".join(f'<rect x="{wx}" y="-122" width="74" height="86" rx="8" fill="{GLASS}" stroke="{NAVY}" stroke-width="6"/>' for wx in (-330, -220, 146, 256))
    g += f'<path d="M-58 0 V-88 Q0 -150 58 -88 V0Z" fill="#4a2f22" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><circle cx="34" cy="-52" r="7" fill="{GOLD}"/>'
    g += f'<rect x="-236" y="-234" width="472" height="66" rx="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/><text x="0" y="-184" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="46" fill="{NAVY}">TREMONT HOUSE</text>'
    if flag: g += f'<path d="M0 -868 V-984" stroke="{NAVY}" stroke-width="9"/><path d="M0 -984 q40 {-14 + 8 * math.sin(t * 6):.0f} 86 0 v48 q-46 {14 - 8 * math.sin(t * 6):.0f} -86 0Z" fill="{RED}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    return g + '</g>'
def jack(x, yg, h, ang=0., s=1.):
    h = max(h, 6); top = yg - 36 * s - h; hy = yg - 36 * s - min(h * .5, 26 * s); hw = 64 * s * math.cos(ang)
    o = f'<rect x="{x - 11 * s:.1f}" y="{top:.1f}" width="{22 * s:.1f}" height="{h:.1f}" fill="#d5d8e2" stroke="{NAVY}" stroke-width="{max(4, 5 * s):.0f}"/>'
    o += "".join(f'<path d="M{x - 11 * s:.1f} {top + 6 * s + j * 13 * s:.1f} l{22 * s:.1f} {8 * s:.1f}" stroke="{STEEL}" stroke-width="{max(3, 3.5 * s):.1f}"/>' for j in range(int(max(0, h - 10 * s) // (13 * s))))
    o += f'<path d="M{x - 44 * s:.1f} {yg} L{x - 24 * s:.1f} {yg - 36 * s:.1f} L{x + 24 * s:.1f} {yg - 36 * s:.1f} L{x + 44 * s:.1f} {yg}Z" fill="{STEEL}" stroke="{NAVY}" stroke-width="{max(5, 6 * s):.0f}" stroke-linejoin="round"/>'
    o += f'<rect x="{x - 30 * s:.1f}" y="{top - 12 * s:.1f}" width="{60 * s:.1f}" height="{14 * s:.1f}" rx="4" fill="{STEEL}" stroke="{NAVY}" stroke-width="{max(4, 5 * s):.0f}"/>'
    o += f'<path d="M{x - hw:.1f} {hy:.1f} H{x + hw:.1f}" stroke="{NAVY}" stroke-width="{16 * s:.0f}" stroke-linecap="round"/><path d="M{x - hw:.1f} {hy:.1f} H{x + hw:.1f}" stroke="{GOLD}" stroke-width="{8 * s:.0f}" stroke-linecap="round"/>'
    return o
def beam(x0, x1, y, th=34): return f'<rect x="{x0}" y="{y:.1f}" width="{x1 - x0}" height="{th}" rx="6" fill="{TIMBER}" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{x0 + 40 + i * 110} {y + th * .5:.1f} h60" stroke="#9a6a36" stroke-width="5" stroke-linecap="round"/>' for i in range(int((x1 - x0 - 60) // 110)))
def arrow_up(x, y, s=1., col=GOLD, bob=0.): return f'<path transform="translate({x},{y + bob:.1f}) scale({s})" d="M0 -110 L74 -20 H32 V110 H-32 V-20 H-74Z" fill="{col}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
def ruler(x, G, hpx, lift, lab=""):
    s = f'<rect x="{x - 22}" y="{G - hpx}" width="44" height="{hpx}" fill="#fff8d6" stroke="{NAVY}" stroke-width="7"/>' + "".join(f'<path d="M{x - 22} {G - j * 22} h{26 if j % 2 == 0 else 14}" stroke="{NAVY}" stroke-width="5"/>' for j in range(1, int(hpx // 22)))
    return s + f'<path d="M{x + 30} {G - lift:.1f} l44 -24 v48Z" fill="{RED}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
def shop(x, yb, w, h, col, t=0., label="SHOP", open_k=0.):
    s = f'<g transform="translate({x:.1f},{yb:.1f})"><rect x="{-w / 2}" y="{-h}" width="{w}" height="{h}" fill="{col}" stroke="{NAVY}" stroke-width="9"/><rect x="{-w / 2 - 10}" y="{-h - 56}" width="{w + 20}" height="60" rx="8" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    s += f'<text x="0" y="{-h - 14}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="34" fill="{CREAM}">{label}</text>'
    s += f'<rect x="-30" y="-118" width="60" height="118" fill="#3d2a20" stroke="{NAVY}" stroke-width="7"/>' + "".join(f'<rect x="{sx}" y="-128" width="{w * .22:.0f}" height="80" rx="6" fill="{GLASS}" stroke="{NAVY}" stroke-width="6"/>' for sx in (-w * .42, w * .2))
    s += "".join(f'<rect x="{sx}" y="{-h + 30}" width="{w * .22:.0f}" height="70" rx="6" fill="{GLASS}" stroke="{NAVY}" stroke-width="6"/>' for sx in (-w * .42, -w * .11, w * .2))
    if open_k > 0: s += f'<g transform="translate(0,-150) rotate({6 * math.sin(t * 9):.1f}) scale({back(open_k / .1):.3f})"><rect x="-48" y="-22" width="96" height="44" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/><text y="12" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="30" fill="{NAVY}">OPEN</text></g>'
    return s + '</g>'
def cabinet(x, y, k):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})"><rect x="-80" y="-220" width="160" height="220" rx="8" fill="#a86a3a" stroke="{NAVY}" stroke-width="9"/><path d="M0 -220 V0 M-80 -110 H80" stroke="{NAVY}" stroke-width="7"/><circle cx="-14" cy="-160" r="8" fill="{GOLD}"/><circle cx="14" cy="-160" r="8" fill="{GOLD}"/><circle cx="-14" cy="-56" r="8" fill="{GOLD}"/><circle cx="14" cy="-56" r="8" fill="{GOLD}"/></g>'
def minilift(x, y, k, t):
    if k <= 0: return ""
    up = 26 + 16 * math.sin(t * 4)
    return f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})">' + jack(-46, 0, up, t * 4, .8) + jack(46, 0, up, t * 4 + 1, .8) + f'<g transform="translate(0,{-up - 40:.1f})"><rect x="-80" y="-110" width="160" height="110" fill="{HCREAM}" stroke="{NAVY}" stroke-width="8"/><path d="M-96 -110 L0 -180 L96 -110Z" fill="{BRICK}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-18" y="-60" width="36" height="60" fill="#4a2f22" stroke="{NAVY}" stroke-width="5"/></g></g>'
def sleeper(x, y, t):
    s = f'<g transform="translate({x:.1f},{y})"><rect x="-290" y="-250" width="580" height="34" rx="14" fill="#2b2f45" stroke="{NAVY}" stroke-width="8"/><rect x="-270" y="-220" width="540" height="170" rx="16" fill="#2f7a55" stroke="{NAVY}" stroke-width="9"/>'
    s += "".join(f'<rect x="{-244 + i * 84}" y="-196" width="56" height="62" rx="8" fill="#ffe9a8" stroke="{NAVY}" stroke-width="6"/>' for i in range(6))
    s += f'<text x="0" y="-78" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="36" fill="{GOLD}">SLEEPING CAR</text>'
    s += "".join(f'<g transform="translate({wx},-28) rotate({t * 220:.0f})"><circle r="34" fill="#3d3d55" stroke="{NAVY}" stroke-width="8"/><path d="M-34 0 H34 M0 -34 V34" stroke="{STEEL}" stroke-width="5"/></g>' for wx in (-200, -120, 120, 200))
    return s + f'</g><path d="M-200 {y + 10} H1300" stroke="{NAVY}" stroke-width="10"/>'
# ---------- characters (1860s gents + workers; thick outline, round head — same family as person()) ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "hips": (38, -38), "wave": (14, -150), "both": (50, -62)}
KINDS = {"pull": ("#2f5f8f", "#2b2f45", "#4a2f1e", "hat"), "mp1": ("#7a2f3a", "#3d3d55", "#b9b9c4", "hat"), "mp2": ("#3f7a5a", "#3d3d55", "#5a3a26", "hat"), "guest": ("#8a4f9e", "#3d3d55", "#5a3a26", "hat"),
         "work": ("#d99a4e", "#4a4a5e", "#2a1d18", "cap"), "work2": ("#c9603f", "#4a4a5e", "#2a1d18", "cap")}
def gent(x, y, s=1., t=0., kind="pull", mood="ok", flip=False, arm="down", rot=0., prop=None):
    col, col2, hair, hd = KINDS[kind]; cap = hd == "cap"
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110)"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    if not cap: g += f'<path d="M-82 -170 L-100 -44 L-22 -62 L0 -120 L22 -62 L100 -44 L82 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if cap: g += f'<path d="M-44 -296 V-150 M44 -296 V-150" stroke="#6b4a2a" stroke-width="12"/>'
    else: g += f'<path d="M-40 -300 L0 -190 L40 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-30 -282 L0 -268 L30 -282 L30 -252 L0 -266 L-30 -252Z" fill="{"#c8323c" if kind == "pull" else "#2a2f4a"}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' + "".join(f'<circle cx="0" cy="{-170 + i * 30}" r="7" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(2))
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    def one(sg, ar): return f'<g transform="translate({sg * 86},-270) rotate({ar:.1f})"><rect x="-17" y="-14" width="34" height="104" rx="17" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += one(-1, la) + one(1, ra)
    if prop == "case": g += f'<g transform="translate(-112,-150)"><path d="M-20 -52 q20 -26 40 0" stroke="{NAVY}" stroke-width="8" fill="none"/><rect x="-52" y="-50" width="104" height="80" rx="10" fill="#a86a3a" stroke="{NAVY}" stroke-width="8"/><path d="M-52 -14 H52" stroke="{NAVY}" stroke-width="6"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if not cap: g += "".join(f'<ellipse cx="{sg * 80}" cy="-348" rx="24" ry="44" fill="{hair}" stroke="{NAVY}" stroke-width="7"/>' for sg in (-1, 1))
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-322" rx="18" ry="22" fill="{NAVY}"/>'
    elif mood == "ugh":
        g += f'<path d="M-50 -408 L-22 -392 L-50 -376 M54 -408 L26 -392 L54 -376" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M-22 -318 q24 -16 48 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -338 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "smirk":
        g += f'<path d="M-52 -410 L-14 -400 M56 -416 L20 -398" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><circle cx="-30" cy="-384" r="9" fill="{NAVY}"/><circle cx="34" cy="-384" r="9" fill="{NAVY}"/><path d="M-20 -326 q30 10 52 -12" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-332 if mood == "ok" else -320} q28 {24 if mood == "ok" else -16} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if not cap: g += f'<path d="M2 -352 q-26 -22 -50 4 q26 16 50 2 q24 14 50 -2 q-24 -26 -50 -4Z" fill="{hair}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    if cap: g += f'<path d="M-98 -400 Q-96 -470 0 -474 Q96 -470 98 -400Z" fill="#6b5a3a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-40 -404 H130" stroke="{NAVY}" stroke-width="14" stroke-linecap="round"/>'
    else: g += f'<rect x="-80" y="-626" width="160" height="176" rx="12" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/><rect x="-80" y="-500" width="160" height="30" fill="{GOLD if kind == "pull" else "#8a93a8"}" stroke="{NAVY}" stroke-width="6"/><ellipse cx="0" cy="-455" rx="126" ry="24" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        G = 1400; lift = 72 + 44 * ease(lk * 1.1); yb = G - lift - 34
        s += sky(t) + mud(G, t) + "".join(jack(x, G, lift - 48, t * 5 + i) for i, x in enumerate(range(190, 900, 116))) + beam(150, 930, yb) + hotel(540, yb, .9, t, 1., False)
        s += arrow_up(92, 1000, .8, GOLD, 12 * math.sin(t * 7)) + arrow_up(988, 1000, .8, GOLD, 12 * math.sin(t * 7 + 1))
        s += gent(905, 1545, .8, t, "pull", "grin", flip=True, arm="up") + gent(160, 1545, .7, t, "work", "ok", arm="hold")
        s += txt("HE LIFTED", 540, 248, 108, "#fff", 24) + txt("A 6-STORY HOTEL", 540, 352, 84, GOLD, 22) + txt("WITH GUESTS INSIDE", 540, 440, 70, "#fff", 20)
        s += burst("UP!", 175, 870, lk - e[0], 120, RED, 80, -8) + stamp("TRUE STORY", 540, 960, lk - e[1], -6, 70, "#e23b3b")
    elif n == "doubt":
        k1 = lk - e[1]
        s += sky(t, "#8ad0c4", "#fbe9bf") + row_houses(1250, 4) + mud(1250, t)
        s += gent(290, 1540, 1., t, "mp1", "smirk" if k1 < 0 else "shock", arm="hips") + gent(790, 1540, 1., t, "mp2", "grin" if k1 < 0 else "shock", flip=True, arm="point")
        s += badge("A TALL TALE?", 540, 300, lk - e[0], "#fff", 76) + stamp("IT HAPPENED", 540, 560, k1, -6, 104, "#e23b3b") + badge("CHICAGO, 1861", 540, 790, lk - e[2], GOLD, 70)
    elif n == "swamp":
        k2 = lk - e[2]; sink = 70 * ease(cl(lk * 1.2))
        s += sky(t, "#7fb7c9", "#dfe8d0") + f'<rect x="-200" y="790" width="{W + 400}" height="230" fill="{LAKE}"/>' + "".join(f'<path d="M{(i * 190 + t * 40) % 1400 - 150:.0f} {822 + (i % 3) * 30} q26 -12 52 0 q26 12 52 0" stroke="#9fd0e4" stroke-width="7" fill="none" stroke-linecap="round"/>' for i in range(9))
        s += f'<rect x="-200" y="1008" width="{W + 400}" height="40" fill="#8a9a52" stroke="{NAVY}" stroke-width="7"/>' + row_houses(1040, 7, 9, 60, 110) + mud(1040, t)
        if lk > e[1]: s += f'<path d="M-200 1004 H1300" stroke="#fff" stroke-width="7" stroke-dasharray="26 18"/>'
        s += f'<g transform="translate(250,{1420 + sink * .5:.0f}) rotate(14)"><circle r="120" fill="none" stroke="#6b4a2a" stroke-width="26"/><circle r="120" fill="none" stroke="{NAVY}" stroke-width="6"/>' + "".join(f'<path d="M0 0 L{120 * math.cos(i * math.pi / 4):.0f} {120 * math.sin(i * math.pi / 4):.0f}" stroke="#6b4a2a" stroke-width="14"/>' for i in range(8)) + f'<circle r="24" fill="#6b4a2a" stroke="{NAVY}" stroke-width="6"/></g>'
        s += gent(800, 1500 + sink, .95, t, "mp2", "ugh", arm="up", rot=3 * math.sin(t * 5))
        s += f'<rect x="-200" y="1425" width="{W + 400}" height="900" fill="{MUD}"/>' + "".join(f'<ellipse cx="{cx}" cy="1428" rx="{150 + 10 * math.sin(t * 4 + cx)}" ry="26" fill="{MUD2}" stroke="#a9805e" stroke-width="6"/>' for cx in (250, 800))
        if k2 > 0: s += "".join(f'<path d="M{(i * 137) % 1080} {((i * 211 + t * 1500) % 900) + 150:.0f} l-10 44" stroke="#cfeaf5" stroke-width="7" stroke-linecap="round"/>' for i in range(22))
        s += badge("MARSHY GROUND", 540, 300, lk - e[0], "#fff", 70) + (txt("LAKE MICHIGAN", 540, 868, 46, "#fff", 12) if lk > e[1] else "") + badge("BARELY ABOVE THE LAKE", 540, 480, lk - e[1], GOLD, 50)
        s += badge("NOWHERE TO DRAIN", 540, 660, k2, "#e9f6ff", 56) + stamp("SWAMP STREETS", 385, 1215, lk - e[3], -6, 62, "#7a4a22")
    elif n == "plan":
        k1 = lk - e[1]; k2 = lk - e[2]; hf = 290 * ease(k2 / .2)
        s += grad("#215a86", "#163a5c") + "".join(f'<path d="M{i * 90} -200 V2200 M-200 {i * 90} H1300" stroke="#3f7fb0" stroke-width="3" opacity=".5"/>' for i in range(25))
        s += f'<rect x="-200" y="1300" width="{W + 400}" height="1000" fill="{MUD2}"/><path d="M-200 1300 H1300" stroke="{CREAM}" stroke-width="8"/>'
        s += f'<g transform="translate(900,1300)"><rect x="-90" y="-200" width="180" height="200" fill="{HCREAM}" stroke="{NAVY}" stroke-width="9"/><path d="M-110 -200 L0 -290 L110 -200Z" fill="{BRICK}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-24" y="-90" width="48" height="90" fill="#4a2f22" stroke="{NAVY}" stroke-width="6"/></g>'
        if k2 > 0:
            s += f'<rect x="-200" y="{1300 - hf:.0f}" width="930" height="{hf:.0f}" fill="#a07a52" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<circle cx="{(i * 173) % 700}" cy="{1290 - (i * 67) % max(20, int(hf)):.0f}" r="7" fill="#7d5c3c"/>' for i in range(16) if hf > 40)
            s += f'<rect x="-200" y="{1300 - hf - 24:.0f}" width="940" height="30" rx="6" fill="#e0bd86" stroke="{NAVY}" stroke-width="8"/>' + arrow_up(120, 1300 - hf - 190, .8, GOLD, 10 * math.sin(t * 7))
            if k2 > .16: s += txt("NEW STREET", 560, 1300 - hf - 50, 54, GOLD, 14)
        if k1 > 0: s += f'<g transform="translate(430,1212) scale({back(k1 / .12):.3f})"><circle r="84" fill="#20303f" stroke="{BRICK}" stroke-width="30"/><circle r="100" fill="none" stroke="{NAVY}" stroke-width="8"/><circle r="68" fill="none" stroke="{NAVY}" stroke-width="6"/><path d="M-60 34 q30 -14 60 0 q30 14 60 0 v20 q-60 34 -120 0Z" fill="{LAKE}"/></g>'
        s += gent(250, 1300 - hf - (24 if k2 > 0 else 0), .62, t, "mp1", "ok" if k2 < 0 else "grin", arm="point" if k2 < 0 else "up")
        s += txt("OLD GROUND", 905, 1375, 40, CREAM, 10)
        s += badge("CITY PLAN, 1856", 540, 300, lk - e[0], "#fff", 70) + badge("1. SEWERS ABOVE GROUND", 540, 520, k1, "#e9f6ff", 50) + badge("2. RAISE THE STREETS", 540, 680, k2, GOLD, 52) + stamp("A WILD FIX", 600, 830, lk - e[3], -6, 84, "#e23b3b")
    elif n == "buried":
        k1 = lk - e[1]; k2 = lk - e[2]; lift = 270 * ease(k2 / .22); yb = 1420 - lift
        s += sky(t, "#79c7d8", "#f7e8c3") + f'<rect x="230" y="1420" width="620" height="900" fill="{MUD2}"/>'
        if lift > 60: s += "".join(jack(x, 1420, lift - 48 - 30, t * 6 + x, 1.) for x in (390, 540, 690)) + beam(300, 780, yb, 30)
        s += shop(540, yb, 440, 430, "#d98f4e", t, "GENERAL STORE") + gent(540, yb, .58, t, "mp1", "shock" if k2 < .1 else "grin", arm="up" if k2 < .1 else "wave")
        for x0 in (-200, 830): s += f'<rect x="{x0}" y="1150" width="450" height="1200" fill="#a07a52" stroke="{NAVY}" stroke-width="9"/><rect x="{x0 - 6}" y="1128" width="462" height="34" rx="6" fill="#e0bd86" stroke="{NAVY}" stroke-width="8"/>'
        s += gent(120, 1128, .5, t, "work", "ok", arm="point") + gent(970, 1128, .5, t, "guest", "ok", flip=True, arm="hips")
        s += badge("HIGHER STREETS", 540, 280, lk - e[0], "#fff", 70) + (stamp("HALF-BURIED", 540, 700, k1, -6, 100, "#e23b3b") if k2 < 0 else "") + badge("BUILDINGS GO UP TOO", 540, 440, k2, GOLD, 56)
        if k2 > 0: s += arrow_up(330, 860 - lift * .3, .7, GOLD, 10 * math.sin(t * 8)) + arrow_up(750, 860 - lift * .3, .7, GOLD, 10 * math.sin(t * 8 + 1))
    elif n == "pullman":
        k3 = lk - e[3]
        s += grad("#f7cf7a", "#f0a35c") + "".join(f'<path d="M{i * 180 - 100} -200 V1400" stroke="#e8b866" stroke-width="10" opacity=".6"/>' for i in range(8)) + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#8a5a3c"/><rect x="-200" y="1400" width="{W + 400}" height="18" fill="{NAVY}" opacity=".3"/>'
        if k3 > 0: s += sleeper(700 - (1 - ease(k3 / .16)) * 1300, 1392, t)
        else: s += cabinet(170, 1400, lk - e[1]) + minilift(915, 1400, lk - e[2], t)
        s += gent(540 - 285 * ease(k3 / .1), 1520, 1.22 - .2 * ease(k3 / .1), t, "pull", "grin", arm="up" if e[2] < lk < e[3] else ("point" if k3 > 0 else "hips"))
        s += badge("GEORGE PULLMAN", 540, 290, lk - e[0], "#fff", 70)
        if k3 > 0: s += badge("LATER: SLEEPING CARS", 540, 450, k3, "#e9f6ff", 54)
        else: s += badge("CABINET MAKER", 290, 450, lk - e[1], CREAM, 46) + badge("BUILDING LIFTER", 780, 570, lk - e[2], GOLD, 46)
    elif n == "block":
        G = 1400; lift = 60 + 150 * ease((lk - e[0]) / (e[1] - e[0] + .05)); yb = G - lift - 30
        s += sky(t, "#6fc3d4", "#fbe9bf") + mud(G, t) + "".join(jack(x, G, lift - 48, t * 6 + i, .9) for i, x in enumerate(range(110, 1000, 96))) + beam(60, 1020, yb, 30)
        for i, (c, lab) in enumerate((("#d98f4e", "HATS"), ("#6f9fb8", "BOOKS"), ("#c9603f", "BAKERY"), ("#7fa86a", "TAILOR"))): s += shop(180 + i * 240, yb, 228, 330 + (i % 2) * 40, c, t, lab, lk - e[2])
        s += gent(150, 1545, .52, t, "work", "grin", arm="up") + gent(900, 1545, .52, t, "work2", "grin", flip=True, arm="up")
        s += badge("LAKE STREET, 1860", 540, 290, lk - e[0], "#fff", 66) + stamp("4+ FEET UP", 540, 520, lk - e[1], -6, 104, "#e23b3b") + badge("STORES STAYED OPEN", 540, 720, lk - e[2], GOLD, 54)
    elif n == "tremont":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#ff9f5a", "#ffe3a6") + f'<circle cx="880" cy="560" r="120" fill="#fff1b8" opacity=".8"/>' + planks(1420) + hotel(540, 1420, 1.06, t, k2 if k2 > 0 else 0)
        for r in range(6):
            kk = k1 - r * .035
            if kk > 0: s += f'<g transform="translate(90,{1420 - 80 - r * 118}) scale({back(kk / .08):.3f})"><circle r="44" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/><text y="22" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="60" fill="{NAVY}">{r + 1}</text></g>'
        s += badge("THE TREMONT HOUSE", 540, 250, lk - e[0], "#fff", 60) + stamp("6 STORIES", 560, 880, k1, -6, 96, "#e23b3b") + badge("GUESTS STILL INSIDE", 560, 1075, k2, GOLD, 52)
    elif n == "screws":
        k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#4a3328", "#2a1c15") + f'<rect x="-200" y="-200" width="{W + 400}" height="640" fill="{HCREAM}"/><rect x="-200" y="440" width="{W + 400}" height="130" fill="{BRICK}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<path d="M{-100 + i * 150 + (j % 2) * 75} {440 + j * 43} v43" stroke="{BRICK2}" stroke-width="6"/>' for i in range(10) for j in range(3)) + "".join(f'<path d="M-200 {483 + j * 43} H1300" stroke="{BRICK2}" stroke-width="6"/>' for j in range(2))
        s += beam(-100, 1180, 570, 56) + f'<rect x="-200" y="1380" width="{W + 400}" height="900" fill="#5f432f"/><rect x="-200" y="1380" width="{W + 400}" height="16" fill="{NAVY}" opacity=".4"/>'
        s += "".join(f'<circle cx="{x}" cy="1000" r="230" fill="#ffd27a" opacity="{.10 + .03 * math.sin(t * 8 + x):.2f}"/>' for x in (240, 840))
        s += "".join(jack(x, 1380, 1380 - 626 - 48 * 2.2, t * 2.5 + i * .8, 2.2) for i, x in enumerate((140, 340, 540, 740, 940)))
        if k3 > 0: s += "".join(gent(x, 1530 + (1 - ease((k3 - i * .012) / .08)) * 600, .6, t, "work" if i % 2 == 0 else "work2", "ok", flip=i % 2 == 1, arm="hold") for i, x in enumerate((240, 440, 640, 840)))
        if lk < e[2]:
            s += badge("NOT STRENGTH", 540, 800, 1, "#fff", 84) + (f'<path d="M150 790 H930" stroke="{RED}" stroke-width="18" stroke-linecap="round"/>' if lk > e[0] else "") + stamp("TIMING", 540, 1010, lk - e[1], -6, 150, TEAL)
        else:
            num = 5000 if k2 > .1 else int(5000 * ease(k2 / .1) / 100) * 100
            s += txt(f"{num:,}", 540, 870, 220, GOLD, 30) + badge("JACKSCREWS", 540, 1000, k2, "#fff", 70) + badge("500 MEN", 540, 1160, k3, GOLD, 76)
    elif n == "turn":
        G = 1400; pulses = e[1:]; pk = sum(ease((lk - p) / .045) for p in pulses); lift = 62 + 22 * pk; yb = G - lift - 30
        hop = sum(math.exp(-((lk - p) / .03) ** 2) for p in pulses if lk > p)
        s += sky(t, "#6fc3d4", "#f7e8c3") + mud(G, t) + "".join(jack(x, G, lift - 48, pk * math.pi / 2 + .5, 1.) for x in range(320, 800, 110)) + beam(280, 800, yb, 30) + hotel(540, yb, .72, t, 1.)
        s += ruler(232, G, 240, lift)
        s += gent(952, 1420, .6, t, "pull", "grin", flip=True, arm="up")
        s += "".join(gent(x, 1548 - 14 * hop, .5, t, "work" if i % 2 == 0 else "work2", "ok", flip=i > 2, arm="both", rot=-4 * hop * (1 if i <= 2 else -1)) for i, x in enumerate((130, 335, 540, 745, 950)))
        s += (burst("TWEET!", 850, 800, lk - e[0], 140, RED, 60, 8) if lk < e[1] + .12 else "") + badge("ONE SMALL TURN", 540, 290, lk - e[1], "#fff", 66) + badge("A FRACTION OF AN INCH", 540, 450, lk - e[2], GOLD, 50)
        s += burst("AGAIN!", 200, 640, lk - e[3], 150, TEAL, 64, -8) + burst("AND AGAIN!", 850, 660, lk - e[4], 180, "#e23b3b", 50, 8)
    elif n == "payoff":
        G = 1450; k2 = lk - e[2]
        if k2 < 0: F = 250.
        else: F = 52 + 198 * sum(ease((k2 - j * .065) / .03) for j in range(4)) / 4
        yb = G - F; ns = max(1, int(round(F / 31)))
        s += sky(t, "#7fcadb", "#fdeec9") + planks(G) + f'<rect x="112" y="{yb:.0f}" width="856" height="{F + 6:.0f}" fill="{BRICK2}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<path d="M112 {yb + 40 + j * 44:.0f} H968" stroke="#8a3622" stroke-width="6"/>' for j in range(int(F // 44)))
        s += hotel(540, yb, 1.12, t, 1., False)
        sh = F / ns
        for j in range(ns): s += f'<rect x="{540 - 96 - (ns - 1 - j) * 22}" y="{G - (j + 1) * sh:.1f}" width="{192 + (ns - 1 - j) * 44}" height="{sh + 2:.1f}" fill="#e9dcc0" stroke="{NAVY}" stroke-width="7"/>'
        if k2 < 0: s += f'<path d="M1012 {yb:.0f} V{G}" stroke="{NAVY}" stroke-width="16" stroke-linecap="round"/><path d="M1012 {yb:.0f} V{G}" stroke="{GOLD}" stroke-width="8" stroke-linecap="round"/><path d="M990 {yb + 30:.0f} L1012 {yb - 6:.0f} L1034 {yb + 30:.0f} M990 {G - 30} L1012 {G + 6} L1034 {G - 30}" stroke="{GOLD}" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        k1 = lk - e[1]
        if k1 > 0: s += gent(215 + (1 - ease(k1 / .08)) * -500, 1548, .78, t, "guest", "shock" if (k2 > .1 or -.1 < k2 < 0) else "ok", arm="point", prop="case")
        s += stamp("6 FEET HIGHER", 540, 385, lk - e[0] if k2 < 0 else 0, -5, 92, "#e23b3b")
        if 0 < k1 and k2 < 0: s += badge("ONE GUEST REPORTEDLY NOTICED...", 540, 560, k1, CREAM, 40)
        s += badge("EVERY DAY...", 540, 300, k2, "#fff", 76) + burst("STEEPER!", 800, 520, lk - e[3], 200, "#e23b3b", 70, 8)
    return s
try:
    from PIL import ImageFont
    _fp = subprocess.run(["fc-match", "-f", "%{file}", "Poppins:bold"], capture_output=True, text=True).stdout.strip(); _F = ImageFont.truetype(_fp, 92) if "Poppins" in _fp else None
except Exception: _F = None
def tw(w): return _F.getlength(w) if _F else len(w) * 92 * .655
def wlen(w): return 20 if w[0].isdigit() else len(w)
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
            return f'<g transform="translate(540,1660) scale({sc * min(1, 960 / totw):.3f})">{o}</g>'
        acc += n
    return ""
def frame_svg(t):
    l = cur(t); tl = t - l["s0"]; first = l["s0"] == 0
    z = 1.04 + (0 if first else .16 * (1 - ease(tl / .16))) + .05 * (tl / (l["s1"] - l["s0"]))
    dx = dy = 0.
    for it in IMP:
        d = t - it
        if 0 <= d < .35: a = 22 * math.exp(-d * 11); dx += a * math.sin(d * 95); dy += a * math.cos(d * 80); z += .04 * math.exp(-d * 12)
    slide = 0 if first else (1 - ease(tl / .14)) * 260
    fl = "" if first or tl > .1 else f'<rect width="{W}" height="{H}" fill="#fff" opacity="{.55 * (1 - tl / .1):.2f}"/>'
    bar = f'<rect x="0" y="0" width="{W * t / DUR:.0f}" height="12" fill="#ffd23f"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{NAVY}"/><g transform="translate({540 + dx + slide:.1f},{1000 + dy:.1f}) scale({z:.4f}) translate(-540,-1080)">{scene(l, t)}</g>{fl}{caption(l, t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def tone(f, d, vol=.3, sq=True):
    n = int(d * SR); x = np.arange(n) / SR; w = np.sin(2 * np.pi * f * x) + ((.35 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x)) if sq else 0)
    return (w * np.minimum(1, x / .006) * np.exp(-x / (d * .5)) * vol).astype(np.float32)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1861)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def bass(f, d, vol):  # plucked upright bass
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) + .12 * np.sin(6 * np.pi * f * x)
        return (w * np.minimum(1, x / .008) * np.exp(-x * 6) * vol).astype(np.float32)
    def banjo(f, d, vol):  # bright pluck with fast decay
        m = int(d * SR); x = np.arange(m) / SR; w = sum(np.sin(2 * np.pi * f * h * x) / h ** 1.1 for h in range(1, 7))
        return (w * np.minimum(1, x / .003) * np.exp(-x * 11) * vol).astype(np.float32)
    # prairie work-waltz: D major, 3/4 at 138 bpm, plucked bass + banjo (new key / meter / timbre vs the last episodes)
    beat = 60 / 138
    prog = [(73.4, (293.7, 370.0, 440.0)), (98.0, (293.7, 392.0, 493.9)), (73.4, (293.7, 370.0, 440.0)), (110.0, (277.2, 329.6, 440.0))]
    mel = [587.3, 0, 740.0, 659.3, 587.3, 0, 493.9, 0, 587.3, 493.9, 392.0, 0, 440.0, 0, 587.3, 0, 740.0, 880.0, 740.0, 0, 659.3, 0, 554.4, 440.0]
    gain_from = lines[8]["s0"]; tt = 0; b = 0
    while tt < DUR:
        root, ch = prog[(b // 3) % 4]; pos = b % 3; g = 1.0 + .45 * cl((tt - gain_from) / 1.5)
        if pos == 0: add(mix, bass(root, beat * 1.4, .3 * g), tt)
        else:
            for f in ch: add(mix, banjo(f, beat * .5, .03 * g), tt)
        for j in range(2):
            f = mel[(b * 2 + j) % len(mel)]
            if f: add(mix, banjo(f, beat * .5, .07 * g), tt + j * beat / 2)
        tt += beat; b += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.26 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (170 * np.exp(-x * 10) + 50) * x) * np.exp(-x * 13) * .7 + rng.standard_normal(m) * np.exp(-x * 45) * .2; add(sfx, th.astype(np.float32), it)
    tl_ = [l for l in lines if l["scene"] == "turn"][0]
    for p in EV["turn"][1:]:  # ratchet clicks on every synchronized turn
        for c in range(4):
            m = int(.03 * SR); ck = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 220) * .5; add(sfx, ck.astype(np.float32), tl_["start"] + p * (tl_["end"] - tl_["start"]) + c * .045)
    for l in lines[1:]:
        m = int(.22 * SR); x = np.arange(m) / m; wh = np.convolve(rng.standard_normal(m), np.ones(12) / 12, "same") * np.sin(np.pi * x) ** 2 * .5; add(sfx, wh.astype(np.float32), l["s0"] - .1)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .5 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .55; out = np.tanh(out * 1.5) * .8  # gentle soft-limit so the mix reaches -14 LUFS without clipping
    e = int(DUR * SR); fo = int(.5 * SR); out[e - fo:e] *= np.linspace(1, .4, fo); sf.write(f"{OUT}/audio.wav", out[:e], SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    if "--audio" in sys.argv: build_audio(); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
