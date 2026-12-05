#!/usr/bin/env python3
"""TH_20261205_S3 — Hedy Lamarr: movie star and inventor of frequency hopping (patent 1942). Usage: python3 TH_20261205_S3_hedy-lamarr.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261205_S3_hedy-lamarr"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",   "This movie star patented a secret radio trick. Your phone still uses it."),
 ("star",   "Hedy Lamarr was a Hollywood star, and an inventor."),
 ("war",    "In World War Two, enemies could jam radio-guided torpedoes."),
 ("idea",   "Her fix: make the signal hop between frequencies."),
 ("piano",  "Composer George Antheil synced the hops with player-piano rolls. 88 frequencies."),
 ("patent", "Patent granted, 1942. The Navy shelved it."),
 ("today",  "Today, Bluetooth hops frequencies many times a second."),
 ("share",  "Send this to someone who thinks actors can't invent."),
 ("ask",    "Star or inventor?"),
]
EV = {"hook": [.3, .62, .8], "star": [.08, .5, .78], "war": [.1, .55, .8], "idea": [.12, .42, .62, .82], "piano": [.08, .45, .82], "patent": [.1, .32, .78], "today": [.1, .42, .75], "share": [.1, .55], "ask": [.1]}
SAY = {"piano": "Composer George Ant-hile synced the hops with player piano rolls. Eighty-eight frequencies.",
       "patent": "Patent granted, nineteen forty-two. The Navy shelved it."}  # spoken form where the caption shows digits
SPLIT_PAT = .52  # navy half of the "patent" scene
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
# ---------- palette (new: teal / coral / cream "Hollywood 1940s") ----------
GOLD = "#ffd23f"; TEAL = "#1f8a8a"; CORAL = "#ff7a6b"; CREAM = "#fff4dc"
def stars(seed=3, n=26, col="#fff", o=.7):
    r = random.Random(seed); return "".join(f'<circle cx="{r.randint(-100, 1180)}" cy="{r.randint(-100, 900)}" r="{r.choice((4, 6, 8))}" fill="{col}" opacity="{o}"/>' for _ in range(n))
def spotlight():
    s = grad("#0d2f3f", "#1f6f78") + stars(5)
    s += "".join(f'<path d="M{x0} -200 L{x1 - 260} 1500 L{x1 + 260} 1500Z" fill="#fff6c9" opacity=".16"/>' for x0, x1 in ((80, 470), (1000, 610)))
    s += f'<ellipse cx="540" cy="1500" rx="520" ry="90" fill="#fff6c9" opacity=".28"/>'
    for sg in (1, -1):
        cx = 0 if sg == 1 else W
        s += f'<path d="M{cx - sg * 200} -200 L{cx + sg * 170} -200 Q{cx + sg * 110} 700 {cx + sg * 190} 1420 L{cx - sg * 200} 1420Z" fill="#c8323c" stroke="{NAVY}" stroke-width="9"/>'
        s += "".join(f'<path d="M{cx + sg * (40 + i * 44)} -200 Q{cx + sg * (20 + i * 40)} 700 {cx + sg * (60 + i * 42)} 1420" stroke="#9c2430" stroke-width="8" fill="none"/>' for i in range(3))
    s += f'<rect x="-200" y="1410" width="{W + 400}" height="900" fill="#7a3b2e"/><rect x="-200" y="1410" width="{W + 400}" height="16" fill="{NAVY}" opacity=".35"/>'
    s += "".join(f'<path d="M{-200 + i * 160} 1430 L{-260 + i * 190} 2000" stroke="#5e2c22" stroke-width="8"/>' for i in range(10))
    return s
SPOT = spotlight()
def camera(x, y, s=1.):
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M0 0 L-90 330 M0 0 L90 330 M0 0 V330" stroke="{NAVY}" stroke-width="14" stroke-linecap="round"/>'
    g += f'<rect x="-120" y="-150" width="240" height="150" rx="20" fill="#3a3f5c" stroke="{NAVY}" stroke-width="9"/><rect x="120" y="-118" width="80" height="86" rx="10" fill="#555b7d" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<circle cx="-50" cy="-210" r="62" fill="#555b7d" stroke="{NAVY}" stroke-width="9"/><circle cx="70" cy="-210" r="62" fill="#555b7d" stroke="{NAVY}" stroke-width="9"/><circle cx="-50" cy="-210" r="18" fill="{NAVY}"/><circle cx="70" cy="-210" r="18" fill="{NAVY}"/></g>'
    return g
def filmset():
    s = grad("#ff9eaa", "#ffd3a8") + stars(9, 18, "#fff", .5)
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#6b4a3f"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    s += f'<path d="M960 300 v260" stroke="{NAVY}" stroke-width="12"/><path d="M880 230 h160 l40 110 h-240Z" fill="#3a3f5c" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M820 340 L640 900 L1180 900 L1100 340Z" fill="#fff6c9" opacity=".25"/>'
    s += f'<path d="M960 560 L900 1400 M960 560 L1020 1400" stroke="{NAVY}" stroke-width="12"/>'
    return s + camera(880, 1080, .95)
FILMSET = filmset()
def clapper(x, y, k, s=1.):
    a = -28 * (1 - ease(cl(k / .08))) if k > 0 else -28
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-150" y="-20" width="300" height="200" rx="12" fill="#2a2a3a" stroke="{NAVY}" stroke-width="9"/>' + txt("TAKE 1", 0, 110, 56, "#fff", 0)
    g += f'<g transform="translate(-150,-20) rotate({a:.1f})"><rect x="0" y="-56" width="300" height="56" rx="8" fill="#fff" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<path d="M{30 + i * 62} -56 l34 56 h26 l-34 -56Z" fill="#2a2a3a"/>' for i in range(4)) + '</g></g>'
    return g
def sea(t):
    s = grad("#0f1f45", "#2a5f8f") + stars(11, 30, "#fff", .8) + '<circle cx="860" cy="330" r="90" fill="#fff3c4"/><circle cx="890" cy="310" r="80" fill="#2a4c7a" opacity=".0"/>'
    for i in range(5):
        y = 1120 + i * 140; ph = t * (40 + i * 12)
        pts = " ".join(f"{x},{y + 22 * math.sin((x + ph) / 70 + i)}" for x in range(-200, W + 220, 40))
        s += f'<polygon points="-200,{H + 300} {pts} {W + 220},{H + 300}" fill="{["#1d4a7a", "#245a8c", "#2b6a9e", "#3479ae", "#3d88bd"][i]}" stroke="{NAVY}" stroke-width="6"/>'
    return s
def ship(x, y, s=1., col="#8a93a8", flip=False):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({-s if flip else s},{s})"><path d="M-260 0 L260 0 L200 110 L-220 110Z" fill="{col}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    g += f'<rect x="-140" y="-110" width="220" height="110" rx="10" fill="#b8c0d0" stroke="{NAVY}" stroke-width="9"/><rect x="-60" y="-200" width="90" height="92" rx="8" fill="#b8c0d0" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<path d="M-15 -200 V-330" stroke="{NAVY}" stroke-width="10"/><circle cx="-15" cy="-338" r="14" fill="{CORAL}" stroke="{NAVY}" stroke-width="6"/>' + "".join(f'<circle cx="{-110 + i * 60}" cy="-56" r="16" fill="#ffe9a8" stroke="{NAVY}" stroke-width="5"/>' for i in range(4))
    return g + '</g>'
def torpedo(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s})"><rect x="-150" y="-34" width="280" height="68" rx="34" fill="#c4ccd8" stroke="{NAVY}" stroke-width="9"/><path d="M-150 -30 L-200 -64 L-190 0 L-200 64 L-150 30Z" fill="#8a93a8" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M20 -34 V-90" stroke="{NAVY}" stroke-width="8"/><circle cx="20" cy="-96" r="10" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/><rect x="60" y="-34" width="20" height="68" fill="{CORAL}"/></g>'
def arcs(x, y, t, col="#7ff0e0", n=3, rot=0, r0=40, sp=1.):
    s = f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot})">'
    for i in range(n):
        ph = ((t * 2.2 * sp + i / n) % 1); r = r0 + ph * 150
        s += f'<path d="M{r * math.cos(-.7):.0f} {r * math.sin(-.7):.0f} A{r:.0f} {r:.0f} 0 0 1 {r * math.cos(.7):.0f} {r * math.sin(.7):.0f}" stroke="{col}" stroke-width="14" fill="none" stroke-linecap="round" opacity="{1 - ph:.2f}"/>'
    return s + '</g>'
def zigzag(x0, y0, x1, y1, t, col="#ff5d5d"):
    n = 14; pts = []
    for i in range(n + 1):
        f = i / n; px = x0 + (x1 - x0) * f; py = y0 + (y1 - y0) * f + (38 if i % 2 else -38) * (1 + .4 * math.sin(t * 40 + i))
        pts.append(f"{px:.0f},{py:.0f}")
    p = " ".join(pts); return f'<polyline points="{p}" fill="none" stroke="{NAVY}" stroke-width="24" stroke-linejoin="round"/><polyline points="{p}" fill="none" stroke="{col}" stroke-width="12" stroke-linejoin="round"/>'
def lab():
    s = grad("#b9e4d0", "#eef8e4") + "".join(f'<path d="M{-200 + i * 90} -200 V1400" stroke="#a5d6c0" stroke-width="4"/>' for i in range(16))
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#4f7d6a"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    return s
LAB = lab()
FREQ_ROWS = 8
def chart(x, y, k, hops, t):
    if k <= 0: return ""
    sc = back(k / .12); w, h = 820, 620; g = f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="30" fill="#1b2c4f" stroke="{NAVY}" stroke-width="10"/>'
    rh = (h - 120) / (FREQ_ROWS - 1)
    for i in range(FREQ_ROWS): g += f'<path d="M{-w/2 + 90} {-h/2 + 60 + i * rh:.0f} H{w/2 - 40}" stroke="#2f4a7a" stroke-width="5"/>'
    g += txt("FREQ", -w/2 + 50, -h/2 + 52, 34, "#7ff0e0", 0)
    seq = [5, 1, 6, 2, 7, 0, 4, 3, 6, 1]; nh = max(0, min(len(seq) - 1, hops)); px = lambda j: -w/2 + 120 + j * 72
    pts = []
    for j in range(nh + 1):
        yy = -h/2 + 60 + seq[j] * rh; pts += [f"{px(j):.0f},{yy:.0f}", f"{px(j) + 60:.0f},{yy:.0f}"]
    g += f'<polyline points="{" ".join(pts)}" fill="none" stroke="{GOLD}" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/>'
    yy = -h/2 + 60 + seq[nh] * rh
    return g + f'<circle cx="{px(nh) + 60:.0f}" cy="{yy:.0f}" r="{24 + 4 * math.sin(t * 14):.0f}" fill="{CORAL}" stroke="#fff" stroke-width="6"/></g>'
def parlor():
    s = grad("#f7d9a6", "#fbecd0") + "".join(f'<rect x="{-200 + i * 120}" y="-200" width="60" height="1600" fill="#f2c98a" opacity=".55"/>' for i in range(12))
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#7a4b2f"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    s += f'<rect x="90" y="360" width="260" height="320" rx="14" fill="#fff" stroke="#a8703f" stroke-width="18"/>' + "".join(f'<path d="M{130 + i * 40} {600 - (i % 3) * 60} l20 -60" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>' for i in range(5))
    return s
PARLOR = parlor()
def piano(x, y, t, s=1.):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-300" y="-560" width="600" height="560" rx="22" fill="#6b3a24" stroke="{NAVY}" stroke-width="10"/>'
    g += f'<rect x="-230" y="-500" width="460" height="220" rx="10" fill="#fff8e6" stroke="{NAVY}" stroke-width="8"/>'
    off = (t * 120) % 60
    for r in range(6):
        for c in range(9):
            yy = -480 + ((r * 60 + off) % 220) - 10
            if -496 < yy < -290 and (r * 7 + c * 3) % 4 != 0: g += f'<rect x="{-210 + c * 48}" y="{yy:.0f}" width="22" height="14" rx="4" fill="{NAVY}"/>'
    g += f'<rect x="-330" y="-270" width="660" height="70" rx="10" fill="#fff" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<rect x="{-310 + i * 52}" y="-270" width="26" height="42" fill="{NAVY}"/>' for i in range(12) if i % 7 not in (2, 6))
    return g + f'<rect x="-300" y="-200" width="600" height="200" rx="14" fill="#5a2f1c" stroke="{NAVY}" stroke-width="10"/></g>'
def office():
    s = grad("#cfdcef", "#f1f5fb") + "".join(f'<rect x="{x}" y="380" width="220" height="300" rx="10" fill="#dce7f5" stroke="{NAVY}" stroke-width="8"/><path d="M{x + 110} 380 v300 M{x} 530 h220" stroke="{NAVY}" stroke-width="6"/>' for x in (80, 780))
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#556b8f"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    return s
OFFICE = office()
def patent_doc(x, y, k, rot=-4):
    if k <= 0: return ""
    sc = back(k / .14)
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><rect x="-270" y="-320" width="540" height="640" rx="12" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
    g += txt("U.S. PATENT", 0, -230, 58, NAVY, 0) + txt("2,292,387", 0, -150, 54, CORAL, 0) + f'<rect x="-230" y="-120" width="460" height="8" fill="{NAVY}"/>'
    g += txt("SECRET", 0, -50, 52, NAVY, 0) + txt("COMMUNICATION", 0, 10, 44, NAVY, 0) + txt("SYSTEM", 0, 70, 52, NAVY, 0)
    g += "".join(f'<rect x="-220" y="{110 + i * 34}" width="{440 - (i % 2) * 90}" height="12" rx="6" fill="#c9b994"/>' for i in range(5))
    return g + '</g>'
def cabinet(x, y, open_k):
    g = f'<g transform="translate({x},{y})"><rect x="-170" y="-640" width="340" height="640" rx="14" fill="#8a93a8" stroke="{NAVY}" stroke-width="10"/>'
    for i in range(3):
        dx = 70 * open_k if i == 0 else 0
        g += f'<rect x="{-145 + dx:.0f}" y="{-610 + i * 205}" width="290" height="180" rx="10" fill="#aab2c4" stroke="{NAVY}" stroke-width="8"/><rect x="{-40 + dx:.0f}" y="{-540 + i * 205}" width="80" height="22" rx="10" fill="{NAVY}"/>'
    return g + '</g>'
def park():
    s = grad("#7fd1f0", "#e2f7ff") + '<circle cx="190" cy="300" r="90" fill="#fff3a8"/>' + "".join(f'<rect x="{x}" y="{1400 - h}" width="150" height="{h}" rx="8" fill="{c}" stroke="{NAVY}" stroke-width="8"/>' for x, h, c in ((-40, 520, "#9ab8e8"), (130, 700, "#b7a6e0"), (300, 460, "#9ed0c0"), (650, 640, "#f4b6a0"), (820, 820, "#9ab8e8"), (990, 540, "#b7a6e0")))
    s += "".join(f'<rect x="{x + 30 + c * 60}" y="{1400 - h + 40 + r * 90}" width="30" height="50" fill="#e9f6ff"/>' for x, h, _ in ((-40, 520, 0), (130, 700, 0), (300, 460, 0), (650, 640, 0), (820, 820, 0), (990, 540, 0)) for r in range(h // 90 - 1) for c in range(2))
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#6cbf6a"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    return s
PARK = park()
def phone(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({s})"><rect x="-70" y="-130" width="140" height="260" rx="26" fill="#2a2a3a" stroke="{NAVY}" stroke-width="8"/><rect x="-56" y="-108" width="112" height="210" rx="12" fill="#7ff0e0"/><circle cx="0" cy="116" r="7" fill="#555"/></g>'
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "stop": (14, -130), "wave": (14, -150), "pose": (150, -30), "think": (14, -150)}
KINDS = {"hedy": ("#1fa6a0", "#1fa6a0"), "composer": ("#7a5236", "#3d3d55"), "navy": ("#23356e", "#23356e"), "modern": ("#ff8a4c", "#3d5a99"), "sailor": ("#f1ede0", "#23356e")}
def person(x, y, s=1., t=0., kind="hedy", mood="ok", walk=0., flip=False, arm="down", rot=0., blink=False):
    col, col2 = KINDS[kind]; woman = kind == "hedy"
    a = math.sin(t * 16) * 30 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    if woman: g += f'<ellipse cx="0" cy="-372" rx="128" ry="132" fill="#3b2418" stroke="{NAVY}" stroke-width="9"/><path d="M-120 -360 Q-150 -250 -96 -200 Q-60 -250 -70 -330Z M120 -360 Q150 -250 96 -200 Q60 -250 70 -330Z" fill="#3b2418" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    for sg in (1, -1):
        if woman: g += f'<g transform="translate({sg * 34},-30)"><rect x="-30" y="0" width="64" height="32" rx="14" fill="{CORAL}" stroke="{NAVY}" stroke-width="8"/></g>'
        else: g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})">'
    if woman:
        g += f'<path d="M-70 -170 L-126 -20 Q0 6 126 -20 L70 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-60 -120 L-40 -24 M0 -110 V-14 M60 -120 L40 -24" stroke="#168a85" stroke-width="7"/>'
        g += f'<rect x="-72" y="-300" width="144" height="150" rx="44" fill="{col}" stroke="{NAVY}" stroke-width="9"/><path d="M-40 -298 Q0 -250 40 -298" fill="{SKIN}" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-262" r="10" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>'
    else:
        g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
        if kind == "composer": g += f'<rect x="-40" y="-300" width="80" height="170" fill="#f1ede0" stroke="{NAVY}" stroke-width="7"/><path d="M-36 -290 L0 -274 L36 -290 L36 -258 L0 -274 L-36 -258Z" fill="{CORAL}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>'
        elif kind == "navy": g += ''.join(f'<circle cx="{bx}" cy="{-262 + i * 40}" r="9" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for i in range(4) for bx in (-24, 24)) + f'<path d="M-30 -300 L0 -250 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="6"/>'
        elif kind == "modern": g += f'<path d="M-50 -300 Q0 -250 50 -300" stroke="{NAVY}" stroke-width="7" fill="#e86f36"/><rect x="-46" y="-200" width="92" height="56" rx="16" fill="#e86f36" stroke="{NAVY}" stroke-width="6"/>'
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    sh = 74 if woman else 86; ac = SKIN if woman else col
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * sh},-270) rotate({ar:.1f})"><rect x="-17" y="-14" width="34" height="104" rx="17" fill="{ac}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if woman:
        g += f'<path d="M-96 -390 Q-90 -484 0 -478 Q90 -484 96 -390 Q60 -452 10 -430 Q-30 -462 -96 -390Z" fill="#3b2418" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
        g += f'<path d="M-82 -406 q-24 -8 -30 18" stroke="#5a3a26" stroke-width="7" fill="none"/><circle cx="-62" cy="-350" r="14" fill="#ff9aa2" opacity=".6"/><circle cx="66" cy="-350" r="14" fill="#ff9aa2" opacity=".6"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>'
    elif mood in ("grin", "wink"):
        le = f'<path d="M-46 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>' if mood == "grin" else f'<path d="M-46 -390 h32" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
        g += le + f'<path d="M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="{"#d7383b" if woman else "#fff"}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        if blink: g += f'<path d="M-42 -390 h24 M22 -390 h24" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
        else: g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/>'
        if woman: g += f'<path d="M-40 -400 l-14 -10 M44 -400 l14 -10" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>'
        g += f'<path d="M-26 {-338 if mood == "ok" else -326} q28 {24 if mood == "ok" else -16} 56 0" stroke="{"#d7383b" if woman else NAVY}" stroke-width="{11 if woman else 8}" fill="none" stroke-linecap="round"/>'
        if mood == "think": g += f'<path d="M-50 -428 L-14 -420 M58 -432 L20 -420" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
    if kind == "composer": g += f'<path d="M-90 -400 Q-80 -486 0 -482 Q84 -486 92 -404 Q40 -450 -90 -400Z" fill="#2a2a3a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><circle cx="-30" cy="-390" r="30" fill="none" stroke="{NAVY}" stroke-width="6"/><circle cx="34" cy="-390" r="30" fill="none" stroke="{NAVY}" stroke-width="6"/><path d="M0 -392 h4" stroke="{NAVY}" stroke-width="6"/>'
    elif kind == "navy": g += f'<ellipse cx="0" cy="-452" rx="112" ry="26" fill="#fff" stroke="{NAVY}" stroke-width="8"/><path d="M-96 -456 q0 -70 96 -70 q96 0 96 70Z" fill="#fff" stroke="{NAVY}" stroke-width="8"/><path d="M-100 -446 q100 34 200 0" stroke="#1d1d2b" stroke-width="16" fill="none"/><circle cx="0" cy="-482" r="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "modern": g += f'<path d="M-92 -396 Q-90 -482 0 -478 Q90 -482 92 -396 Q50 -440 -92 -396Z" fill="#5a3a26" stroke="{NAVY}" stroke-width="8"/>' + ''.join(f'<circle cx="{ex}" cy="-372" r="16" fill="#fff" stroke="{NAVY}" stroke-width="6"/>' for ex in (-94, 94))
    return g + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += SPOT + person(500, 1560 - abs(math.sin(t * 4)) * 6, 1.3, t, "hedy", "grin", arm="point")
        s += f'<g transform="translate(790,1250) rotate({-6 + 3 * math.sin(t * 3):.1f}) scale(.85)"><rect x="-150" y="-100" width="300" height="200" rx="14" fill="#2e6fd1" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<path d="M-120 {-60 + i * 40} h{240 - (i % 2) * 70}" stroke="#bfe0ff" stroke-width="7"/>' for i in range(4)) + '</g>'
        s += arcs(930, 1130, t, "#7ff0e0", 3, -40) + arcs(650, 1130, t, "#7ff0e0", 3, 220)
        s += txt("THIS MOVIE STAR", 540, 270, 104, "#fff", 22) + txt("PATENTED A SECRET", 540, 390, 84, "#fff", 20) + txt("RADIO TRICK", 540, 510, 110, GOLD, 24)
        s += burst("SECRET!", 830, 720, lk - e[0], 170, CORAL, 64, 8)
        k = lk - e[1]
        if k > 0: s += f'<g transform="translate(230,760) scale({back(k / .12):.3f})">' + phone(0, 0, .9, -10) + arcs(70, -60, t, GOLD, 2, -40, 30) + '</g>' + badge("YOUR PHONE", 230, 940, k, GOLD, 52)
    elif n == "star":
        s += FILMSET + person(330, 1560, 1.25, t, "hedy", "grin" if lk < e[1] else "ok", arm="pose" if lk < e[1] else "point")
        s += clapper(820, 560, lk - e[0], .9) + badge("HEDY LAMARR", 540, 280, lk - e[0], "#fff", 72)
        s += badge("HOLLYWOOD STAR", 400, 420, lk - e[0] - .08, GOLD, 56)
        k = lk - e[1]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(600,1250) rotate(-8) scale({sc * .8:.3f})"><rect x="-130" y="-90" width="260" height="180" rx="12" fill="#2e6fd1" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<circle cx="{-70 + i * 70}" cy="0" r="{22 + i * 6}" fill="none" stroke="#bfe0ff" stroke-width="7"/>' for i in range(3)) + '</g>'
        s += stamp("INVENTOR", 640, 800, lk - e[2], -10, 130, "#1f8a8a")
    elif n == "war":
        s += sea(t)
        s += ship(250, 1110, .9) + arcs(270, 770, t, "#7ff0e0", 3, -10)
        jam = lk > e[1]; tx = 300 + 560 * ease(cl(lk / .9)); ty = 1330 + (40 * math.sin(t * 9) if jam else 0)
        s += torpedo(tx, ty, .9, (14 * math.sin(t * 7) if jam else 0))
        if jam: s += ship(900, 1060, .55, "#6c7488", True) + zigzag(820, 840, 380, 760, t) + puff_static(600, 800, lk - e[1], t)
        s += badge("WORLD WAR II", 540, 300, lk - e[0], "#fff", 66) + stamp("JAMMED", 600, 560, lk - e[2], -9, 140)
    elif n == "idea":
        s += LAB + person(170, 1600, 1.05, t, "hedy", "think" if lk < e[0] else "grin", arm="point")
        hops = sum(1 for f in e if lk > f) * 2 + (1 if lk > e[0] + .1 else 0)
        s += chart(600, 960, lk - e[0] + .12, hops, t) + headline("HER FIX:", "HOP!", lk - .02, 380, "#fff", CORAL, 90, 104)
        for i, f in enumerate(e[1:]): s += badge("HOP!", 330 + i * 280, 1340, (lk - f) if lk - f < .3 else 0, GOLD, 66)
    elif n == "piano":
        s += PARLOR + piano(580, 1450, t, 1.0) + person(250, 1600, 1.05, t, "composer", "grin", arm="point" if lk > e[1] else "hold")
        s += badge("GEORGE ANTHEIL", 540, 280, lk - e[0], "#fff", 62) + badge("PLAYER-PIANO ROLLS", 580, 420, lk - e[1], GOLD, 52)
        s += burst("88", 830, 640, lk - e[2], 190, CORAL, 120, -8) + badge("FREQUENCIES", 760, 820, lk - e[2] - .03, "#fff", 50)
    elif n == "patent":
        if lk < SPLIT_PAT:
            s += OFFICE + patent_doc(540, 820, lk - e[0] + .05) + stamp("GRANTED 1942", 540, 1180, lk - e[1], -8, 86, "#2fa36a")
            s += person(150, 1640, .9, t, "hedy", "grin", arm="up") + person(930, 1640, .9, t, "composer", "grin", flip=True, arm="up")
        else:
            k = (lk - SPLIT_PAT) / (1 - SPLIT_PAT); s += OFFICE + cabinet(760, 1420, 1 - ease(cl(k * 3 - .9)))
            dx = 400 * ease(cl(k * 3)); s += patent_doc(int(380 + dx * .6), int(760 + dx * .3), 1, -4 + 8 * ease(cl(k * 3))) if k < .55 else ""
            s += person(330, 1600, 1.15, t, "navy", "ok", arm="hold" if k < .4 else "down")
            s += stamp("SHELVED", 560, 560, lk - e[2], -9, 140)
    elif n == "today":
        s += PARK + person(420, 1600, 1.15, t, "modern", "grin", arm="hold") + phone(560, 1170, .8, 8)
        cols = ["#7ff0e0", GOLD, CORAL, "#b7a6e0"]; ci = int(t * 6) % 4
        s += arcs(640, 1060, t, cols[ci], 3, -30, 50, 1.6) + arcs(330, 1180, t, cols[(ci + 2) % 4], 3, 200, 30, 1.6)
        s += badge("TODAY", 540, 290, lk - e[0], "#fff", 72) + badge("BLUETOOTH", 760, 520, lk - e[1], GOLD, 60) + badge("MANY TIMES A SECOND", 540, 700, lk - e[2], CORAL, 50, "#fff")
    elif n == "share":
        s += SPOT + person(540, 1600, 1.15, t, "hedy", "wink" if lk > e[1] else "grin", arm="point")
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 84, NAVY, 0) + txt("THINKS ACTORS", 0, 60, 84, CORAL, 0) + txt("CAN'T INVENT", 0, 170, 84, CORAL, 0) + '</g>'
        s += f'<g transform="translate({780 + 60 * math.sin(t * 3):.0f},{1010 - 30 * math.cos(t * 3):.0f}) rotate(-18)"><path d="M-80 0 L80 -50 L20 50Z" fill="#fff" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M80 -50 L-10 14 L20 50" fill="#dfe8f5" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/></g>' if k > .1 else ""
    elif n == "ask":
        s += SPOT + person(540, 1560, 1.3, t, "hedy", "grin", arm="up")
        k = lk - e[0]; sw = 6 * math.sin(t * 5)
        if k > 0:
            sc = back(k / .12)
            s += f'<g transform="translate(200,980) rotate({-8 + sw:.1f}) scale({sc:.3f})"><polygon points="' + " ".join(f"{math.cos(i * math.pi / 5 - math.pi / 2) * (130 if i % 2 == 0 else 56):.0f},{math.sin(i * math.pi / 5 - math.pi / 2) * (130 if i % 2 == 0 else 56):.0f}" for i in range(10)) + f'" fill="{GOLD}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/></g>'
            s += f'<g transform="translate(880,980) rotate({8 - sw:.1f}) scale({sc:.3f})"><circle cx="0" cy="-30" r="86" fill="#fff6a8" stroke="{NAVY}" stroke-width="9"/><rect x="-40" y="50" width="80" height="60" rx="10" fill="#8a93a8" stroke="{NAVY}" stroke-width="8"/><path d="M-26 -10 l14 -30 l12 30 l14 -30" stroke="{NAVY}" stroke-width="7" fill="none"/></g>'
            s += badge("STAR", 200, 1180, k, GOLD, 56) + badge("INVENTOR", 880, 1180, k, "#fff", 56)
        sc = back((lk - e[0]) / .12) * (1 + .03 * math.sin(t * 7)) if lk > e[0] else 0
        if sc: s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("STAR OR", 0, -60, 120, "#fff", 24) + txt("INVENTOR?", 0, 90, 124, GOLD, 24) + '</g>'
    return s
def puff_static(x, y, k, t):
    if k <= 0: return ""
    return "".join(f'<path d="M{x + 80 * math.cos(i * 1.3 + t * 3):.0f} {y + 60 * math.sin(i * 1.7 + t * 4):.0f} l18 -26 l14 26 l18 -26" stroke="#ffb3b3" stroke-width="7" fill="none" stroke-linecap="round"/>' for i in range(6))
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
    def vib(f, d, vol):  # vibraphone-ish: sine + tremolo, soft attack
        m = int(d * SR); x = np.arange(m) / SR
        return (np.sin(2 * np.pi * f * x) * (1 + .35 * np.sin(2 * np.pi * 5.5 * x)) * np.minimum(1, x / .01) * np.exp(-x / (d * .45)) * vol).astype(np.float32)
    # 1940s swing-ish groove in D major / B minor, 4/4 at 116 bpm, walking bass + vibes + offbeat hats (new tempo, meter, melody)
    beat = 60 / 116
    bass = [146.8, 164.8, 185, 196, 123.5, 138.6, 146.8, 164.8, 98, 110, 123.5, 130.8, 110, 123.5, 138.6, 110]
    mel = [587.3, 0, 740, 659.3, 587.3, 0, 493.9, 0, 659.3, 0, 587.3, 493.9, 440, 0, 0, 0, 392, 0, 493.9, 587.3, 659.3, 0, 587.3, 0, 554.4, 0, 659.3, 0, 587.3, 0, 0, 0]
    tt = 0; i = 0
    while tt < DUR:
        add(mix, tone(bass[i % 16], beat * .85, .3, False), tt)
        f = mel[(2 * i) % 32]
        if f: add(mix, vib(f, beat * 1.2, .1), tt)
        f2 = mel[(2 * i + 1) % 32]
        if f2: add(mix, vib(f2, beat * .7, .08), tt + beat * .62)
        m = int(.05 * SR); hat = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 90) * .07; add(mix, hat.astype(np.float32), tt + beat * .62)
        if i % 2 == 1: m = int(.12 * SR); sn = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 30) * .09; add(mix, sn.astype(np.float32), tt)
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
