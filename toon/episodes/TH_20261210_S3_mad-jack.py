#!/usr/bin/env python3
"""TH_20261210_S3 — Mad Jack Churchill: the WWII officer with a sword, longbow and bagpipes. Usage: python3 TH_20261210_S3_mad-jack.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261210_S3_mad-jack"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.08, "en-us"
LINES = [
 ("hook",    "He brought a sword to a gunfight."),
 ("setup",   "Meet Jack Churchill, a British officer in World War Two."),
 ("gear",    "He carried a longbow, arrows and a Scottish broadsword."),
 ("archer",  "He'd even shot for Britain at the 1939 World Archery Championships."),
 ("pipes",   "Landing in Norway in 1941, he played the bagpipes as the ramps went down."),
 ("capture", "In Italy, he and one corporal captured 42 German soldiers. With a sword."),
 ("end",     "He said an officer without his sword is improperly dressed."),
 ("share",   "Send this to someone who's always overprepared."),
 ("ask",     "Genius or madman?"),
]
EV = {"hook": [.15, .5, .8], "setup": [.08, .45, .75], "gear": [.12, .4, .7], "archer": [.08, .4, .7], "pipes": [.08, .4, .75], "capture": [.08, .35, .6, .85], "end": [.08, .5], "share": [.1, .6], "ask": [.1]}
SAY = {"archer": "He'd even shot for Britain at the nineteen thirty-nine World Archery Championships.",
       "pipes": "Landing in Norway in nineteen forty-one, he played the bagpipes as the ramps went down.",
       "capture": "In Italy, he and one corporal captured forty-two German soldiers. With a sword."}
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
# ---------- palette (new: "commando dawn" — slate sea / heather / tartan red / brass) ----------
GOLD = "#ffd23f"; KHAKI = "#a8925a"; FGREY = "#7d8a7a"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; HEATH = "#8e6fa8"; SEA = "#3d5f78"; TARTAN = "#b8323a"; STEEL = "#cfd8e3"; MOSS = "#5f7d4a"
def smoke(t, n=6, y0=1000):
    r = random.Random(7); s = ""
    for i in range(n):
        x = r.randint(0, 1080); ph = (t * .25 + i / n) % 1; rr = 60 + 90 * ph
        s += f'<circle cx="{x + 40 * ph:.0f}" cy="{y0 - 300 * ph:.0f}" r="{rr:.0f}" fill="#c9c3cf" opacity="{.45 * (1 - ph):.2f}"/>'
    return s
def hills(t, sky=("#f6b98a", "#8fb3cf")):
    s = grad(*sky) + f'<circle cx="860" cy="600" r="90" fill="#fff0c0" opacity=".9"/>' + smoke(t)
    s += f'<path d="M-200 1150 Q150 980 450 1110 Q750 960 1300 1120 V1420 H-200Z" fill="{HEATH}" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<path d="M-200 1300 Q400 1220 1300 1310 V2200 H-200Z" fill="{MOSS}" stroke="{NAVY}" stroke-width="8"/>'
    return s + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="16" fill="#4e6a3c"/>' for x, y, rx in ((160, 1480, 110), (640, 1560, 150), (950, 1470, 90), (380, 1720, 130)))
def sea(t):
    s = grad("#f2a77a", "#9cc0d8") + f'<circle cx="200" cy="560" r="80" fill="#fff0c0"/>'
    s += f'<path d="M-200 980 L120 820 L300 900 L520 760 L760 900 L1000 800 L1300 960 V1100 H-200Z" fill="#e8eef6" stroke="{NAVY}" stroke-width="8"/><path d="M120 820 L170 860 L230 850 L300 900 M520 760 L580 820 L640 800 M1000 800 L1050 850" stroke="{NAVY}" stroke-width="5" fill="none"/>'
    s += f'<rect x="-200" y="1060" width="{W + 400}" height="1200" fill="{SEA}"/>'
    s += "".join(f'<path d="M{x + 30 * math.sin(t * 2 + i):.0f} {y} q30 -18 60 0 q30 18 60 0" stroke="#9cc0d8" stroke-width="7" fill="none" stroke-linecap="round"/>' for i, (x, y) in enumerate(((80, 1150), (700, 1200), (380, 1300), (900, 1420), (120, 1600), (600, 1750))))
    return s
def sword(x, y, s=1., rot=0.):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s:.3f})"><path d="M-14 -40 L-10 -460 L0 -500 L10 -460 L14 -40Z" fill="{STEEL}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M0 -440 V-60" stroke="#9fb0c4" stroke-width="5"/>'
            f'<path d="M-60 -40 Q-70 30 0 44 Q70 30 60 -40Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><path d="M-40 -30 Q0 20 40 -30" stroke="#c99a00" stroke-width="5" fill="none"/><rect x="-11" y="40" width="22" height="70" rx="8" fill="#6b4328" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="118" r="16" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/></g>')
def bow(x, y, s=1., rot=0., draw=0.):
    pull = 40 + 80 * draw
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s:.3f})"><path d="M0 -260 Q120 0 0 260" fill="none" stroke="#8a5a2c" stroke-width="18" stroke-linecap="round"/><path d="M0 -260 Q120 0 0 260" fill="none" stroke="{NAVY}" stroke-width="4"/>'
            f'<path d="M0 -258 L{-pull:.0f} 0 L0 258" stroke="#fff" stroke-width="5" fill="none"/></g>')
def arrow(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s:.3f})"><path d="M-170 0 H150" stroke="#8a5a2c" stroke-width="10" stroke-linecap="round"/><path d="M150 -18 L190 0 L150 18Z" fill="{STEEL}" stroke="{NAVY}" stroke-width="5"/><path d="M-170 0 l-30 -24 h30 l26 24 l-26 24 h-30Z" fill="{TARTAN}" stroke="{NAVY}" stroke-width="5"/></g>'
def quiver(x, y, s=1., rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s:.3f})">' + "".join(f'<path d="M{dx} -150 V-230" stroke="#8a5a2c" stroke-width="9"/><path d="M{dx - 14} -230 h28 l-14 -36Z" fill="{TARTAN}" stroke="{NAVY}" stroke-width="4"/>' for dx in (-26, 0, 26)) + f'<rect x="-50" y="-160" width="100" height="300" rx="24" fill="#7a4a24" stroke="{NAVY}" stroke-width="8"/><path d="M-50 -100 H50 M-50 60 H50" stroke="{GOLD}" stroke-width="8"/></g>'
def pipes(x, y, s=1., t=0.):
    sq = 1 + .05 * math.sin(t * 8)
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    g += "".join(f'<path d="M{dx} -40 L{dx + 30} -330" stroke="{NAVY}" stroke-width="22" stroke-linecap="round"/><path d="M{dx} -40 L{dx + 30} -330" stroke="#3a2a1a" stroke-width="14" stroke-linecap="round"/><rect x="{dx + 14}" y="-350" width="34" height="26" rx="6" fill="{STEEL}" stroke="{NAVY}" stroke-width="5"/>' for dx in (-40, 10, 60))
    g += f'<ellipse cx="0" cy="0" rx="{110 * sq:.0f}" ry="{80 * sq:.0f}" fill="{TARTAN}" stroke="{NAVY}" stroke-width="8"/><path d="M-90 -30 H90 M-100 20 H100 M-40 -70 V70 M30 -75 V75" stroke="#1f5a3a" stroke-width="10" opacity=".8"/>'
    return g + f'<path d="M-20 70 L-40 260" stroke="#3a2a1a" stroke-width="20" stroke-linecap="round"/></g>'
def notes(x, y, t, n=4):
    s = ""
    for i in range(n):
        ph = (t * .6 + i / n) % 1; px = x + 120 * math.sin(ph * 6 + i); py = y - ph * 420
        s += f'<g transform="translate({px:.0f},{py:.0f})" opacity="{1 - ph:.2f}"><ellipse cx="0" cy="0" rx="22" ry="16" fill="{GOLD}" stroke="{NAVY}" stroke-width="5" transform="rotate(-20)"/><path d="M18 -6 V-80 l34 14" stroke="{NAVY}" stroke-width="7" fill="none"/></g>'
    return s
def boat(x, y, t, ramp=0.):
    bob = 10 * math.sin(t * 2.4)
    g = f'<g transform="translate({x:.0f},{y + bob:.0f})"><path d="M-380 -120 H300 L380 60 H-380Z" fill="#6a7a82" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-380" y="-160" width="160" height="60" rx="8" fill="#55656d" stroke="{NAVY}" stroke-width="7"/>'
    a = -80 + 80 * ease(ramp)
    g += f'<g transform="translate(300,-120) rotate({-a:.1f})"><rect x="0" y="-10" width="190" height="34" rx="6" fill="#7d8c94" stroke="{NAVY}" stroke-width="7"/></g>'
    return g + '</g>'
def target(x, y, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})">' + "".join(f'<circle r="{r}" fill="{c}" stroke="{NAVY}" stroke-width="6"/>' for r, c in ((180, "#fff"), (140, "#1b1f3b"), (100, "#3a8ad6"), (62, TARTAN), (26, GOLD))) + f'<path d="M-120 170 L-160 380 M120 170 L160 380" stroke="#6b4328" stroke-width="16"/></g>'
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
def card(lines_, k, y=620, w=940, h=560, cols=None):
    if k <= 0: return ""
    sc = back(k / .12); n = len(lines_); g = f'<g transform="translate(540,{y}) scale({sc:.3f})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
    for i, (tx, sz, c) in enumerate(lines_): g += txt(tx, 0, -h / 2 + 130 + i * (h - 170) / max(1, n - 1) if n > 1 else 0, sz, c, 0)
    return g + '</g>'
def counter(v, x, y, k, size=300):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate({x},{y}) scale({sc:.3f})">' + txt(str(v), 0, 0, size, GOLD, 34) + '</g>'
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "give": (14, -96), "wave": (14, -150), "shake": (14, -88), "climb": (150, -150)}
KINDS = {"jack": (KHAKI, "#8a7646", "cap_b"), "corp": ("#9a8a58", "#7d6e44", "helm"), "germ": (FGREY, "#5f6b5c", "cap_g")}
def person(x, y, s=1., t=0., kind="jack", mood="ok", walk=0., flip=False, arm="down", rot=0., arm2=None):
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
    if kind == "jack": g += f'<path d="M-50 -330 q50 -16 100 0" stroke="#6b4328" stroke-width="12" fill="none" stroke-linecap="round"/>'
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
    elif cap == "helm": g += f'<ellipse cx="0" cy="-440" rx="130" ry="26" fill="#6f6a48" stroke="{NAVY}" stroke-width="8"/><path d="M-84 -444 Q-84 -520 0 -522 Q84 -520 84 -444Z" fill="#7d7852" stroke="{NAVY}" stroke-width="8"/>'
    else: g += f'<path d="M-100 -432 Q-100 -510 0 -514 Q100 -510 100 -432Z" fill="#5a5a6a" stroke="{NAVY}" stroke-width="8"/><path d="M-104 -432 h208 q-10 24 -104 24 q-94 0 -104 -24Z" fill="#2a2a32" stroke="{NAVY}" stroke-width="7"/><path d="M-98 -452 h196" stroke="#c8323c" stroke-width="12"/>'
    return g + '</g></g>'
# ---------- scenes ----------
def hand(x, y, s, arm, side=1, flip=False):
    la, ra = ARMS[arm]; th = math.radians(ra if side == 1 else la); sx = 86 * side
    hx = sx - 98 * math.sin(th); hy = -266 + 98 * math.cos(th)
    return x + (-hx if flip else hx) * s, y + hy * s
def held_sword(x, y, s, arm="up", flip=False, rot=0.):
    hx, hy = hand(x, y, s, arm, 1, flip); return sword(hx, hy - 75 * s * .8, s * .8, rot)
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += hills(t) + held_sword(470, 1650, 1.25, "up", rot=6 * math.sin(t * 3)) + person(470, 1650, 1.25, t, "jack", "grin", arm="up")
        s += txt("HE BROUGHT", 540, 250, 104, "#fff", 22) + txt("A SWORD", 540, 395, 150, GOLD, 26) + txt("TO A GUNFIGHT", 540, 505, 84, "#fff", 20)
        s += burst("WWII?!", 840, 860, lk - e[0], 140, CORAL, 64, 10) + badge("TRUE STORY", 250, 760, lk - e[1], "#fff", 50)
    elif n == "setup":
        k = ease(cl(lk / .45)); x = 140 + 300 * k
        s += hills(t) + held_sword(x, 1650, 1.15, "up") + person(x, 1650, 1.15, t, "jack", "grin", walk=1 - k, arm="up")
        s += badge("JACK CHURCHILL", 540, 290, lk - e[0], "#fff", 72) + badge("BRITISH ARMY", 540, 430, lk - e[1], KHAKI, 58) + stamp("WWII", 830, 820, lk - e[2], -10, 130)
    elif n == "gear":
        s += grad("#2b2342", "#6a5488") + person(540, 1650, 1.0, t, "jack", "grin", arm="point")
        ks = [lk - e[i] for i in range(3)]
        if ks[0] > 0: s += bow(220, 680, .9 * back(ks[0] / .12), -8)
        if ks[1] > 0: s += quiver(540, 720, .95 * back(ks[1] / .12), 6)
        if ks[2] > 0: s += sword(850, 820, .82 * back(ks[2] / .12), 18)
        s += badge("LONGBOW", 220, 1030, ks[0], GOLD, 48) + badge("ARROWS", 540, 1030, ks[1], CREAM, 48) + badge("BROADSWORD", 830, 1030, ks[2], CORAL, 46, "#fff")
    elif n == "archer":
        s += hills(t, ("#fbd29a", "#a8c8e0")) + target(830, 1080, .75)
        hx, hy = hand(260, 1650, 1.05, "point", 1)
        k = cl((lk - e[1]) / .18); dr = 1 - ease(k) if lk > e[1] else ease(cl(lk / .3))
        s += person(260, 1650, 1.05, t, "jack", "ok" if k < 1 else "grin", arm="point") + bow(hx, hy, .55, 0, dr)
        ax = hx + (800 - hx) * ease(k); ay = hy + (1060 - hy) * ease(k)
        s += arrow(ax - 30, ay, .55, math.degrees(math.atan2(1060 - hy, 800 - hx)) * ease(k))
        s += headline("WORLD ARCHERY", "CHAMPIONSHIPS", lk - e[0], 330, "#fff", GOLD, 92, 92) + badge("1939", 300, 620, lk - e[2], "#fff", 66) + badge("FOR BRITAIN", 760, 620, lk - e[2] - .03, "#d7383b", 56, "#fff")
    elif n == "pipes":
        s += sea(t) + boat(470, 1380, t, cl((lk - e[1]) / .2))
        bob = 10 * math.sin(t * 2.4); px, py = 330, 1260 + bob
        s += person(px, py, .8, t, "jack", "sing", arm="hold") + pipes(px + 70, py - 170, .55, t) + notes(px + 120, py - 420, t, 5)
        s += badge("NORWAY, 1941", 540, 300, lk - e[0], "#fff", 66) + burst("PIPES!", 800, 760, lk - e[2], 150, CORAL, 66, -8)
    elif n == "capture":
        s += hills(t, ("#f3c48e", "#9dbbd2"))
        for i, gx in enumerate((570, 665, 760, 855, 950)): s += person(gx, 1640 + (i % 2) * 18, .68, t + i * .3, "germ", "shock", arm="up")
        s += person(395, 1660, .85, t + .4, "corp", "grin", arm="down") + held_sword(205, 1650, 1.0, "up") + person(205, 1650, 1.0, t, "jack", "grin", arm="up")
        v = int(round(42 * ease(cl((lk - e[0]) / (e[2] - e[0]))))) if lk > e[0] else 0
        s += counter(v, 540, 640, lk - e[0], 320) + stamp("PRISONERS", 540, 820, lk - e[2], -6, 100) + badge("+1 CORPORAL", 720, 1080, lk - e[1], KHAKI, 52) + badge("WITH A SWORD", 540, 330, lk - e[3], GOLD, 64)
    elif n == "end":
        s += grad("#231c33", "#55456e") + held_sword(540, 1650, 1.05, "hold") + person(540, 1650, 1.05, t, "jack", "grin", arm="hold")
        s += badge("HIS WORDS", 540, 250, lk - e[0], GOLD, 62)
        s += card([("“ANY OFFICER WHO GOES", 60, NAVY), ("INTO ACTION WITHOUT", 60, NAVY), ("HIS SWORD IS", 60, NAVY), ("IMPROPERLY DRESSED.”", 64, "#c8323c")], lk - e[0] - .04, 560, 960, 470)
    elif n == "share":
        s += hills(t) + person(250, 1650, .95, t, "jack", "grin", arm="point") + (quiver(860, 1420, .7, 8 * math.sin(t * 3)) if lk > e[0] + .1 else "")
        s += card([("SEND THIS TO", 84, NAVY), ("SOMEONE WHO'S", 84, NAVY), ("ALWAYS", 92, "#c8323c"), ("OVERPREPARED", 92, "#c8323c")], lk - e[0], 620)
    elif n == "ask":
        s += hills(t) + held_sword(540, 1650, 1.15, "up", rot=8 * math.sin(t * 4)) + person(540, 1650, 1.15, t, "jack", "grin", arm="up")
        k = lk - e[0]
        if k > 0:
            s += badge("GENIUS", 230, 1060, k, "#2fa36a", 60, "#fff") + badge("MADMAN", 850, 1060, k, "#e23b3b", 60, "#fff")
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,380) scale({sc:.3f})">' + txt("GENIUS OR", 0, -60, 120, "#fff", 24) + txt("MADMAN?", 0, 90, 132, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1941)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def chanter(f, d, vol):  # nasal reed: bright odd-heavy partials, fast attack, slight grace-note bend (new timbre)
        m = int(d * SR); x = np.arange(m) / SR; ff = f * (1 + .03 * np.exp(-x * 60))
        ph = 2 * np.pi * np.cumsum(ff) / SR
        w = sum(np.sin(ph * h) * a for h, a in ((1, 1), (2, .5), (3, .7), (4, .25), (5, .4), (7, .2)))
        return (w * np.minimum(1, x / .01) * np.minimum(1, (d - x) / .02).clip(0, 1) * vol).astype(np.float32)
    # A-Mixolydian pipe march in 2/4 at 112 bpm, A drone + snare rolls (original tune)
    beat = 60 / 112; e8 = beat / 2
    sc = {"G": 392, "A": 440, "B": 493.9, "C": 554.4, "D": 587.3, "E": 659.3, "F": 740, "g": 784, "a": 880}
    mel = [("A",2),("C",1),("E",1),("a",2),("E",2),("F",1),("E",1),("C",1),("A",1),("B",4),("A",2),("C",1),("E",1),("a",2),("g",1),("F",1),("E",1),("C",1),("B",1),("C",1),("A",4),
           ("E",2),("a",1),("g",1),("F",2),("D",2),("E",1),("C",1),("A",1),("C",1),("B",4),("C",1),("E",1),("a",1),("E",1),("F",1),("E",1),("C",1),("B",1),("A",2),("G",2),("A",4)]
    tt = .1
    while tt < DUR:
        for nm, ln in mel:
            if tt >= DUR: break
            add(mix, chanter(sc[nm], ln * e8 * .97, .05), tt); tt += ln * e8
    m = len(mix); x = np.arange(m) / SR
    drone = (np.sin(2 * np.pi * 110 * x) * .6 + np.sin(2 * np.pi * 220 * x) * .35 + np.sin(2 * np.pi * 330 * x) * .15) * .05
    mix += (drone * np.minimum(1, x / .3)).astype(np.float32)
    snare = [1, 0, 1, 1, 1, 0, 2, 0]; tt = .1; i = 0
    while tt < DUR:
        v = snare[i % 8]; mm = int(.12 * SR); xx = np.arange(mm) / SR
        if v: add(mix, (rng.standard_normal(mm) * np.exp(-xx * (40 if v == 1 else 18)) * (.08 if v == 1 else .12)).astype(np.float32), tt)
        if i % 4 == 0: add(mix, (np.sin(2 * np.pi * (80 * np.exp(-xx * 10) + 45) * xx) * np.exp(-xx * 16) * .3).astype(np.float32), tt)
        tt += e8; i += 1
    mix *= .55; sfx = np.zeros(n, np.float32)
    for it in IMP:
        mm = int(.24 * SR); xx = np.arange(mm) / SR; th = np.sin(2 * np.pi * (160 * np.exp(-xx * 10) + 50) * xx) * np.exp(-xx * 13) * .6 + rng.standard_normal(mm) * np.exp(-xx * 45) * .18; add(sfx, th.astype(np.float32), it)
    for l in lines[1:]:
        mm = int(.22 * SR); xq = np.arange(mm) / mm; wh = np.convolve(rng.standard_normal(mm), np.ones(12) / 12, "same") * np.sin(np.pi * xq) ** 2 * .45; add(sfx, wh.astype(np.float32), l["s0"] - .1)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .55 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .5; fo = int(.8 * SR); e = int(DUR * SR); out[e - fo:e] *= np.linspace(1, .3, fo); sf.write(f"{OUT}/audio.wav", out[:e], SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
