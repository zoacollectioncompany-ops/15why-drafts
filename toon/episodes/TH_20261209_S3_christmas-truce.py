#!/usr/bin/env python3
"""TH_20261209_S3 — The Christmas Truce of 1914. Usage: python3 TH_20261209_S3_christmas-truce.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261209_S3_christmas-truce"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.1, "en-us"
LINES = [
 ("hook",   "Enemies swapped gifts mid-war."),
 ("setup",  "Christmas, 1914. British and German troops faced each other across muddy trenches."),
 ("carols", "On Christmas Eve, German troops sang carols and lit up small trees."),
 ("meet",   "Then men from both sides climbed out and met in the middle."),
 ("gifts",  "They shook hands and swapped cigarettes, food and buttons."),
 ("ball",   "In some spots, they even kicked a football around."),
 ("end",    "Commanders banned it. It never happened on that scale again."),
 ("share",  "Send this to someone who needs a truce."),
 ("ask",    "Brave or reckless?"),
]
EV = {"hook": [.12, .5, .8], "setup": [.06, .4, .75], "carols": [.08, .4, .72], "meet": [.08, .45, .8], "gifts": [.08, .4, .62, .82], "ball": [.1, .45, .8], "end": [.08, .5, .8], "share": [.1, .6], "ask": [.1]}
SAY = {"setup": "Christmas, nineteen fourteen. British and German troops faced each other across muddy trenches."}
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
# ---------- palette (new: frost night / khaki / field grey / lantern gold "1914 winter front") ----------
GOLD = "#ffd23f"; FROST = "#e8f1ff"; KHAKI = "#a8925a"; FGREY = "#7d8a7a"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; MUD = "#6b4e3a"; PINE = "#2f6b4a"
def stars(seed=3, n=30, o=.8):
    r = random.Random(seed); return "".join(f'<circle cx="{r.randint(-100, 1180)}" cy="{r.randint(-100, 950)}" r="{r.choice((4, 6, 8))}" fill="#fff" opacity="{o}"/>' for _ in range(n))
def snow(t, n=40):
    r = random.Random(11); s = ""
    for i in range(n):
        x = r.randint(-100, 1180) + 26 * math.sin(t * 1.7 + i); y = (r.randint(0, 2000) + t * 120) % 2100 - 100
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice((6, 9, 12))}" fill="#fff" opacity=".85"/>'
    return s
def post(x, y):
    return f'<g transform="translate({x},{y})"><rect x="-10" y="-170" width="20" height="170" fill="#5a4030" stroke="{NAVY}" stroke-width="6"/><path d="M-90 -140 L90 -150 M-90 -80 L90 -90" stroke="#4a4a52" stroke-width="5" stroke-dasharray="10 8"/></g>'
def field(t, sky=("#0f1a3d", "#34507e")):
    s = grad(*sky) + stars() + '<circle cx="985" cy="420" r="50" fill="#fff6d0"/><circle cx="850" cy="285" r="70" fill="#2a3f6b" opacity=".0"/>'
    s += f'<path d="M-200 1180 Q300 1110 700 1170 Q1000 1120 1300 1180 V1420 H-200Z" fill="#3a4a6a" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="{FROST}"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".25"/>'
    s += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="18" fill="#c9d6ea"/>' for x, y, rx in ((150, 1500, 120), (620, 1560, 160), (930, 1480, 100), (380, 1700, 140)))
    return s + post(80, 1420) + post(1000, 1420) + snow(t)
def trenches(t):
    s = grad("#13204a", "#3a5486") + stars(5) + f'<rect x="-200" y="1160" width="{W + 400}" height="1000" fill="{MUD}"/>'
    s += f'<path d="M-200 1160 Q0 1120 160 1160 L160 1600 L-200 1600Z" fill="#4a3424" stroke="{NAVY}" stroke-width="8"/><path d="M1280 1160 Q1080 1120 920 1160 L920 1600 L1280 1600Z" fill="#4a3424" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(f'<rect x="{x}" y="1130" width="90" height="40" rx="14" fill="#c9b07a" stroke="{NAVY}" stroke-width="6"/>' for x in (-60, 40, 940, 1040))
    s += f'<path d="M160 1160 Q540 1110 920 1160" fill="none" stroke="{FROST}" stroke-width="40"/>' + post(400, 1150) + post(680, 1150)
    return s + snow(t, 26)
def tree(x, y, s=1., t=0., lit=1.):
    g = f'<g transform="translate({x},{y}) scale({s})"><rect x="-12" y="-40" width="24" height="40" fill="#6b4328" stroke="{NAVY}" stroke-width="6"/>'
    g += f'<path d="M0 -240 L80 -40 L-80 -40Z" fill="{PINE}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M0 -300 L60 -150 L-60 -150Z" fill="{PINE}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    if lit > 0: g += "".join(f'<circle cx="{cx}" cy="{cy}" r="{9 + 3 * math.sin(t * 6 + i)}" fill="{GOLD}" opacity="{lit:.2f}" stroke="{NAVY}" stroke-width="3"/>' for i, (cx, cy) in enumerate(((-30, -80), (30, -110), (0, -170), (-20, -210), (25, -60))))
    return g + f'<path d="M0 -320 l10 20 h22 l-18 14 l7 22 l-21 -13 l-21 13 l7 -22 l-18 -14 h22Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/></g>'
def lantern(x, y, t):
    fl = .8 + .2 * math.sin(t * 11 + x)
    return f'<g transform="translate({x},{y})"><path d="M0 -140 V-60" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-30" r="{70 * fl:.0f}" fill="{GOLD}" opacity=".25"/><rect x="-24" y="-64" width="48" height="64" rx="8" fill="#ffe08a" stroke="{NAVY}" stroke-width="6"/></g>'
def notes(x, y, t, n=4):
    s = ""
    for i in range(n):
        ph = (t * .6 + i / n) % 1; px = x + 120 * math.sin(ph * 6 + i) ; py = y - ph * 420
        s += f'<g transform="translate({px:.0f},{py:.0f})" opacity="{1 - ph:.2f}"><ellipse cx="0" cy="0" rx="22" ry="16" fill="{GOLD}" stroke="{NAVY}" stroke-width="5" transform="rotate(-20)"/><path d="M18 -6 V-80 l34 14" stroke="{NAVY}" stroke-width="7" fill="none"/></g>'
    return s
def gift(x, y, s=1., rot=0., col=CORAL):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.3f})"><rect x="-70" y="-60" width="140" height="120" rx="12" fill="{col}" stroke="{NAVY}" stroke-width="8"/><path d="M0 -60 V60 M-70 0 H70" stroke="{GOLD}" stroke-width="14"/><path d="M0 -60 q-50 -50 -50 -10 q30 10 50 10 q20 0 50 -10 q0 -40 -50 10Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/></g>'
def item(kind, x, y, k):
    if k <= 0: return ""
    sc = back(k / .12); g = f'<g transform="translate({x},{y}) scale({sc:.3f})">'
    if kind == "cig": g += f'<rect x="-70" y="-90" width="140" height="180" rx="12" fill="#e8dcc0" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<rect x="{-50 + i * 34}" y="-130" width="26" height="60" rx="6" fill="#fff" stroke="{NAVY}" stroke-width="5"/>' for i in range(4)) + f'<rect x="-70" y="-20" width="140" height="44" fill="{CORAL}"/>'
    elif kind == "tin": g += f'<ellipse cx="0" cy="-60" rx="80" ry="24" fill="#c9ced8" stroke="{NAVY}" stroke-width="7"/><path d="M-80 -60 V60 Q0 90 80 60 V-60" fill="#aeb4c0" stroke="{NAVY}" stroke-width="7"/><rect x="-80" y="-20" width="160" height="50" fill="{CORAL}" opacity=".85"/>'
    elif kind == "btn": g += "".join(f'<g transform="translate({bx},{by})"><circle r="40" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><circle r="22" fill="none" stroke="#c99a00" stroke-width="5"/><circle cx="-8" cy="-6" r="4" fill="{NAVY}"/><circle cx="8" cy="6" r="4" fill="{NAVY}"/></g>' for bx, by in ((-50, 0), (40, -30), (30, 50)))
    return g + '</g>'
def ball(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s})"><circle r="56" fill="#b5652a" stroke="{NAVY}" stroke-width="8"/><path d="M-56 0 H56 M0 -56 V56 M-40 -40 Q0 0 -40 40 M40 -40 Q0 0 40 40" stroke="#7a3f18" stroke-width="5" fill="none"/></g>'
def order(x, y, k):
    if k <= 0: return ""
    sc = back(k / .14)
    return f'<g transform="translate({x},{y}) rotate(-5) scale({sc:.3f})"><rect x="-260" y="-200" width="520" height="400" rx="12" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>' + txt("ORDER", 0, -110, 70, NAVY, 0) + txt("NO MORE", 0, 0, 58, "#c8323c", 0) + txt("TRUCES", 0, 70, 58, "#c8323c", 0) + "".join(f'<rect x="-200" y="{110 + i * 28}" width="{400 - i * 80}" height="10" rx="5" fill="#c9b994"/>' for i in range(2)) + '</g>'
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "give": (14, -96), "wave": (14, -150), "shake": (14, -88), "climb": (150, -150)}
KINDS = {"brit": (KHAKI, "#8a7646", "cap_b"), "germ": (FGREY, "#5f6b5c", "cap_g"), "officer": ("#5a5a6a", "#3d3d4a", "cap_o")}
def person(x, y, s=1., t=0., kind="brit", mood="ok", walk=0., flip=False, arm="down", rot=0., arm2=None):
    col, col2, cap = KINDS[kind]
    a = math.sin(t * 16) * 28 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-26" y="40" width="52" height="40" rx="8" fill="#8a7a5a" stroke="{NAVY}" stroke-width="6"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#2a2a2a" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<path d="M-82 -150 H82" stroke="#5a4030" stroke-width="16"/>' + "".join(f'<circle cx="0" cy="{-270 + i * 40}" r="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for i in range(3))
    g += f'<rect x="-70" y="-270" width="44" height="34" rx="6" fill="{col2}" stroke="{NAVY}" stroke-width="5"/><rect x="26" y="-270" width="44" height="34" rx="6" fill="{col2}" stroke="{NAVY}" stroke-width="5"/>'
    la, ra = ARMS[arm]
    if arm2: la = ARMS[arm2][0]
    if arm == "wave": ra += math.sin(t * 11) * 20
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-19" y="-16" width="38" height="108" rx="19" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="98" r="23" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if kind == "brit": g += f'<path d="M-50 -330 q50 -16 100 0" stroke="#6b4328" stroke-width="12" fill="none" stroke-linecap="round"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-322" rx="16" ry="20" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -320 q38 40 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "sing":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><ellipse cx="2" cy="-318" rx="20" ry="{16 + 8 * math.sin(t * 9):.0f}" fill="{NAVY}"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-318 if mood == "ok" else -308} q28 {20 if mood == "ok" else -14} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
        if mood == "angry": g += f'<path d="M-56 -424 L-14 -406 M60 -424 L18 -406" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    if cap == "cap_b": g += f'<path d="M-96 -430 Q-96 -500 0 -504 Q96 -500 96 -430Z" fill="{KHAKI}" stroke="{NAVY}" stroke-width="8"/><path d="M-100 -430 h200 q-10 22 -100 22 q-90 0 -100 -22Z" fill="#5a4030" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-466" r="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>'
    elif cap == "cap_g": g += f'<rect x="-92" y="-490" width="184" height="66" rx="20" fill="{FGREY}" stroke="{NAVY}" stroke-width="8"/><rect x="-92" y="-452" width="184" height="22" fill="#c8323c" stroke="{NAVY}" stroke-width="5"/><circle cx="0" cy="-472" r="9" fill="#fff" stroke="{NAVY}" stroke-width="4"/>'
    else: g += f'<path d="M-100 -432 Q-100 -510 0 -514 Q100 -510 100 -432Z" fill="#5a5a6a" stroke="{NAVY}" stroke-width="8"/><path d="M-104 -432 h208 q-10 24 -104 24 q-94 0 -104 -24Z" fill="#2a2a32" stroke="{NAVY}" stroke-width="7"/><path d="M-98 -452 h196" stroke="#c8323c" stroke-width="12"/>'
    return g + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += field(t) + person(300, 1640, 1.2, t, "brit", "grin", arm="give") + person(780, 1640, 1.2, t, "germ", "grin", flip=True, arm="give")
        s += gift(540, 1240 - 12 * abs(math.sin(t * 4)), 1.0, 6 * math.sin(t * 3))
        s += txt("ENEMIES SWAPPED", 540, 290, 98, "#fff", 22) + txt("GIFTS", 540, 420, 140, GOLD, 26) + txt("MID-WAR", 540, 545, 84, "#fff", 20)
        s += burst("WAR?!", 860, 780, lk - e[0], 130, CORAL, 62, 10) + badge("WORLD WAR I", 260, 780, lk - e[1], "#fff", 50) + gift(200, 1000, .55 * min(1, max(0, (lk - e[2]) * 8)), -12, PINE)
    elif n == "setup":
        s += trenches(t)
        for i, (px, kd) in enumerate(((170, "brit"), (910, "germ"))): s += person(px, 1560, .8, t + i, kd, "ok", flip=i == 1, arm="down")
        s += badge("CHRISTMAS 1914", 540, 290, lk - e[0], "#fff", 66) + badge("BRITISH", 240, 900, lk - e[1], KHAKI, 54) + badge("GERMAN", 840, 900, lk - e[1] + .02, FGREY, 54, "#fff") + stamp("TRENCHES", 540, 640, lk - e[2], -8, 110, MUD)
    elif n == "carols":
        s += grad("#13204a", "#3a5486") + stars(8) + f'<rect x="-200" y="1250" width="{W + 400}" height="900" fill="#4a3424"/><path d="M-200 1250 Q540 1200 1280 1250" stroke="{FROST}" stroke-width="44" fill="none"/>'
        s += "".join(tree(x, 1240, .8, t, 1 if lk > e[1] + i * .05 else 0) for i, x in enumerate((140, 940))) + lantern(330, 1240, t) + lantern(760, 1240, t)
        for i, px in enumerate((400, 680)): s += person(px, 1700, 1.0, t + i * .4, "germ", "sing", arm="hold", flip=i == 1)
        s += notes(540, 1000, t, 5) + badge("CHRISTMAS EVE", 540, 290, lk - e[0], "#fff", 66) + badge("CAROLS", 300, 560, lk - e[1], GOLD, 60) + badge("SMALL TREES", 780, 680, lk - e[2], "#9ed0a0", 52)
    elif n == "meet":
        s += field(t, ("#1a2a5a", "#5a76a8")); k = ease(cl((lk - .05) / .7))
        s += person(140 + 250 * k, 1640, 1.05, t, "brit", "grin" if lk > e[1] else "ok", walk=1 - k * .8, arm="wave") + person(940 - 250 * k, 1640, 1.05, t + .5, "germ", "grin" if lk > e[1] else "ok", walk=1 - k * .8, flip=True, arm="wave")
        s += badge("BOTH SIDES", 540, 290, lk - e[0], "#fff", 70) + stamp("NO MAN'S LAND", 540, 620, lk - e[2], -8, 100, "#2fa36a")
    elif n == "gifts":
        s += field(t, ("#1a2a5a", "#5a76a8")) + person(380, 1640, 1.15, t, "brit", "grin", arm="shake") + person(700, 1640, 1.15, t, "germ", "grin", flip=True, arm="shake")
        s += f'<circle cx="540" cy="{1265 + 8 * math.sin(t * 14):.0f}" r="34" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/>'
        s += badge("HANDSHAKE", 540, 290, lk - e[0], "#fff", 70)
        for i, (kd, lb) in enumerate((("cig", "CIGARETTES"), ("tin", "FOOD"), ("btn", "BUTTONS"))):
            x = 230 + i * 310; s += item(kd, x, 620, lk - e[i + 1]) + badge(lb, x, 820, lk - e[i + 1], (CORAL, CREAM, GOLD)[i], 42, "#fff" if i == 0 else NAVY)
    elif n == "ball":
        s += field(t, ("#22356a", "#6a86b8"))
        ph = (t * 1.1) % 2; bx = 320 + 440 * (ph if ph < 1 else 2 - ph); by = 1500 - 420 * math.sin(math.pi * (ph % 1))
        s += person(220, 1640, 1.05, t, "brit", "grin", arm="up", walk=.4) + person(860, 1640, 1.05, t, "germ", "grin", flip=True, arm="up", walk=.4) + ball(bx, by, 1.0, t * 300)
        s += badge("IN SOME SPOTS", 540, 290, lk - e[0], "#fff", 66) + burst("FOOTBALL!", 540, 620, lk - e[1], 230, CORAL, 74, -6)
    elif n == "end":
        s += grad("#2a2a3a", "#5a5a72") + f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#4a4a5a"/>' + person(250, 1640, 1.15, t, "officer", "angry", arm="point")
        s += order(700, 900, lk - e[0]) + stamp("BANNED", 680, 560, lk - e[1], -9, 130) + badge("NEVER AGAIN", 700, 1260, lk - e[2], GOLD, 62) + badge("ON THAT SCALE", 700, 1390, lk - e[2] - .03, "#fff", 50)
    elif n == "share":
        s += field(t) + person(250, 1640, .95, t, "brit", "grin", arm="point")
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 84, NAVY, 0) + txt("NEEDS", 0, 60, 92, "#c8323c", 0) + txt("A TRUCE", 0, 170, 96, "#c8323c", 0) + '</g>'
        s += gift(820, 1300, .9, 8 * math.sin(t * 3)) if k > .1 else ""
    elif n == "ask":
        s += field(t) + person(330, 1640, 1.15, t, "brit", "grin", arm="shake") + person(750, 1640, 1.15, t, "germ", "grin", flip=True, arm="shake")
        k = lk - e[0]
        if k > 0:
            s += badge("BRAVE", 270, 1060, k, "#2fa36a", 60, "#fff") + badge("RECKLESS", 820, 1060, k, "#e23b3b", 60, "#fff")
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("BRAVE OR", 0, -60, 120, "#fff", 24) + txt("RECKLESS?", 0, 90, 128, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1914)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def organ(f, d, vol):  # soft reed-organ: odd/even sine partials, slow attack, gentle vibrato (new timbre)
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.2 * x))) / SR
        w = np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph) + .12 * np.sin(4 * ph)
        env = np.minimum(1, x / .06) * np.minimum(1, (d - x) / .08).clip(0, 1)
        return (w * env * vol).astype(np.float32)
    def bell(f, vol):
        m = int(1.6 * SR); x = np.arange(m) / SR
        w = np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 3)
        return (w * np.exp(-x * 2.2) * vol).astype(np.float32)
    # Silent Night (Gruber 1818, public domain, sung in the 1914 truce) in 6/8, eighth = .26 s, organ + bell accents
    N = {"C4": 261.6, "D4": 293.7, "E4": 329.6, "F4": 349.2, "G4": 392, "A4": 440, "B4": 493.9, "C5": 523.3, "D5": 587.3, "E5": 659.3, "F5": 698.5}
    mel = [("G4",3),("A4",1),("G4",2),("E4",6),("G4",3),("A4",1),("G4",2),("E4",6),("D5",4),("D5",2),("B4",6),("C5",4),("C5",2),("G4",6),
           ("A4",4),("A4",2),("C5",3),("B4",1),("A4",2),("G4",3),("A4",1),("G4",2),("E4",6),("A4",4),("A4",2),("C5",3),("B4",1),("A4",2),
           ("G4",3),("A4",1),("G4",2),("E4",6),("D5",4),("D5",2),("F5",3),("D5",1),("B4",2),("C5",6),("E5",6),("C5",3),("G4",1),("E4",2),("G4",3),("F4",1),("D4",2),("C4",12)]
    roots = [130.8, 130.8, 130.8, 130.8, 98, 98, 130.8, 130.8, 174.6, 174.6, 130.8, 130.8, 174.6, 174.6, 130.8, 130.8, 98, 98, 130.8, 130.8, 130.8, 98, 130.8, 130.8]
    e8 = .26; tt = .2
    while tt < DUR:
        t0 = tt
        for k, (nm, ln) in enumerate(mel):
            if tt >= DUR: break
            add(mix, organ(N[nm], ln * e8 * .98, .075), tt)
            if ln >= 6: add(mix, bell(N[nm] * 2, .03), tt)
            tt += ln * e8
        for b, r in enumerate(roots):
            at = t0 + b * 6 * e8
            if at < DUR: add(mix, organ(r, 6 * e8, .06), at); add(mix, organ(r * 1.5, 6 * e8, .03), at)
        tt = t0 + len(roots) * 6 * e8
    # faint wind bed
    wind = np.convolve(rng.standard_normal(n), np.ones(400) / 400, "same").astype(np.float32) * .25
    mix = mix * .5 + wind * (.6 + .4 * np.sin(np.arange(n) / SR * .7)).astype(np.float32)
    sfx = np.zeros(n, np.float32)
    for it in IMP:
        add(sfx, bell(880, .25), it)
    for l in lines[1:]:
        m = int(.22 * SR); x = np.arange(m) / m; wh = np.convolve(rng.standard_normal(m), np.ones(12) / 12, "same") * np.sin(np.pi * x) ** 2 * .45; add(sfx, wh.astype(np.float32), l["s0"] - .1)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .5 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .5; fo = int(.8 * SR); e = int(DUR * SR); out[e - fo:e] *= np.linspace(1, .3, fo); sf.write(f"{OUT}/audio.wav", out[:e], SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
