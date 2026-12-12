#!/usr/bin/env python3
"""TH_20261212_S1 — Elisha Otis has the only rope holding his platform cut in front of a crowd (New York Crystal Palace, 1854).
story_standard_v4: hook = person + odd act + object, "You see," twice, answer at the end, no CTA / question / loop.
Usage: python3 TH_20261212_S1_cut-rope.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261212_S1_cut-rope"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.34, "en-us"; SPD = {}
# (scene, beat, caption text)
LINES = [
 ("hook",   "hook",       "He rode a platform high above a crowd, then ordered its only rope cut."),
 ("doubt",  "doubt",      "The crowd below gasped. It looked like madness."),
 ("fear",   "stakes",     "You see, in the 1850s, nobody trusted a hoist. Factories lifted goods on platforms hung from a single rope. And when that rope snapped, everything crashed to the floor."),
 ("otis",   "stakes",     "Elisha Otis was a mechanic at a bed factory in Yonkers, New York. He wanted a hoist his workers could trust."),
 ("nosale", "escalation", "So he built a safety brake, and in 1853 he started selling elevators. Almost nobody bought one."),
 ("fair",   "escalation", "Then, in 1854, he took his machine to the Crystal Palace fair in New York City. The showman P.T. Barnum was there to work the crowd."),
 ("axe",    "escalation", "Otis rode his open platform high above their heads. Then an assistant swung an axe at the rope."),
 ("drop",   "turn",       "The rope snapped. The platform dropped. A few inches. And stopped."),
 ("safe",   "turn",       "\"All safe, gentlemen,\" he called. \"All safe.\""),
 ("spring", "reveal",     "You see, on top of the platform sat an old wagon spring. The pull of the rope held it back. When the rope went slack, the spring snapped open, and jammed into toothed rails on both sides of the shaft."),
 ("orders", "payoff",     "Now the orders came. Fifteen elevators the next year. Then, in 1857, his first passenger elevator opened in a five-story New York store."),
 ("sky",    "payoff",     "That brake made the passenger elevator possible. And the passenger elevator let cities grow straight up."),
]
EV = {"hook": [.12, .6], "doubt": [.05, .5], "fear": [.06, .2, .4, .56, .78, .88], "otis": [.04, .2, .4, .7], "nosale": [.05, .4, .76, .9],
      "fair": [.06, .3, .64, .82], "axe": [.3, .45, .8, .93], "drop": [.05, .3, .62, .85], "safe": [.05, .6],
      "spring": [.08, .32, .52, .65, .8, .92], "orders": [.04, .22, .45, .6, .82], "sky": [.05, .28, .5, .9]}
SAY = {"fear": "You see, in the eighteen fifties, nobody trusted a hoist. Factories lifted goods on platforms hung from a single rope. And when that rope snapped, everything crashed to the floor.",
       "nosale": "So he built a safety brake, and in eighteen fifty-three he started selling elevators. Almost nobody bought one.",
       "fair": "Then, in eighteen fifty-four, he took his machine to the Crystal Palace fair in New York City. The showman P. T. Barnum was there to work the crowd.",
       "safe": "All safe, gentlemen, he called. All safe.",
       "orders": "Now the orders came. Fifteen elevators the next year. Then, in eighteen fifty-seven, his first passenger elevator opened in a five-story New York store."}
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
# ---------- palette (new: "Crystal Palace 1854" — glass aqua, iron teal, timber, crimson, gold) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; GLASS = "#c9efe9"; GLASS2 = "#8fcfcb"; IRON = "#2c5d63"; WOOD = "#c08a4e"; WOOD2 = "#9a6a36"; STEEL = "#aeb6c6"; BRICK = "#a8523a"; BRICK2 = "#8a4030"; FLOOR = "#d9b98a"; TEAL = "#1f8a8a"
def cloud(x, y, s=1.): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity=".92"><circle cx="-70" cy="10" r="50" fill="#fff"/><circle cx="0" cy="-20" r="72" fill="#fff"/><circle cx="80" cy="12" r="54" fill="#fff"/><rect x="-110" y="14" width="230" height="50" rx="25" fill="#fff"/></g>'
def arrow_up(x, y, s=1., col=GOLD, bob=0.): return f'<path transform="translate({x},{y + bob:.1f}) scale({s})" d="M0 -110 L74 -20 H32 V110 H-32 V-20 H-74Z" fill="{col}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
def floor(G, col=FLOOR): return f'<rect x="-200" y="{G}" width="{W + 400}" height="1000" fill="{col}"/><rect x="-200" y="{G}" width="{W + 400}" height="18" fill="{NAVY}" opacity=".3"/>'
def hall(t, G=1500):
    s = grad("#c9efe9", "#fdf3d7")
    s += "".join(f'<path d="M{i * 135 - 60} -200 V{G}" stroke="{GLASS2}" stroke-width="5" opacity=".55"/>' for i in range(10)) + "".join(f'<path d="M-200 {j * 150 - 100} H1300" stroke="{GLASS2}" stroke-width="5" opacity=".55"/>' for j in range(11))
    s += "".join(f'<path d="M{540 - r} 980 A{r} {r} 0 0 1 {540 + r} 980" stroke="{IRON}" stroke-width="16" fill="none" opacity=".3"/>' for r in (480, 650, 820))
    return s + floor(G)
def rope(x0, y0, x1, y1): return f'<path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}" stroke="{NAVY}" stroke-width="16" stroke-linecap="round"/><path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}" stroke="#ecd9a8" stroke-width="8" stroke-linecap="round" stroke-dasharray="14 6"/>'
def shaft(x, y0, y1, hw=215, teeth=True):
    s = ""
    for sg in (-1, 1):
        px = x + sg * hw; fc = px - sg * 22
        if teeth: s += "".join(f'<path d="M{fc} {y} h{-sg * 30} L{fc} {y + 34}Z" fill="{WOOD2}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' for y in range(y0 + 40, y1 - 30, 46))
        s += f'<rect x="{px - 24}" y="{y0}" width="48" height="{y1 - y0}" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/>'
    return s + f'<rect x="{x - hw - 50}" y="{y0 - 46}" width="{2 * hw + 100}" height="52" rx="8" fill="{WOOD}" stroke="{NAVY}" stroke-width="9"/><circle cx="{x}" cy="{y0 + 14}" r="30" fill="{STEEL}" stroke="{NAVY}" stroke-width="8"/><circle cx="{x}" cy="{y0 + 14}" r="8" fill="{NAVY}"/>'
def crate(x, y, w, h, col="#d9a35c", rot=0.): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})"><rect x="{-w / 2}" y="{-h}" width="{w}" height="{h}" rx="5" fill="{col}" stroke="{NAVY}" stroke-width="7"/><path d="M{-w / 2} {-h} L{w / 2} 0 M{w / 2} {-h} L{-w / 2} 0" stroke="{WOOD2}" stroke-width="6"/></g>'
def barrel(x, y, rot=0.): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})"><rect x="-30" y="-82" width="60" height="82" rx="18" fill="#a86a3a" stroke="{NAVY}" stroke-width="7"/><path d="M-30 -58 H30 M-30 -24 H30" stroke="{NAVY}" stroke-width="5"/></g>'
def plat(x, py, t, spring=0., w=290, fh=330, load=True):
    s = "".join(f'<rect x="{x + sg * (w / 2 - 16) - 10:.0f}" y="{py - fh}" width="20" height="{fh}" fill="{WOOD2}" stroke="{NAVY}" stroke-width="7"/>' for sg in (-1, 1))
    s += f'<rect x="{x - w / 2}" y="{py - fh - 12:.0f}" width="{w}" height="26" rx="5" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/>'
    if load: s += crate(x - 86, py, 84, 84) + crate(x - 92, py - 84, 60, 56, "#e8bd7a") + barrel(x - 14, py)
    s += f'<rect x="{x - w / 2 - 8}" y="{py:.0f}" width="{w + 16}" height="34" rx="6" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/>'
    hs = 120 + 72 * spring; rise = 56 * (1 - spring); sb = py - fh - 18; d = f'M{x - hs:.1f} {sb:.1f} Q{x} {sb - 2 * rise:.1f} {x + hs:.1f} {sb:.1f}'
    return s + f'<path d="{d}" stroke="{NAVY}" stroke-width="24" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{STEEL}" stroke-width="11" fill="none" stroke-linecap="round"/>'
def rig(t, py, y0, y1, spring=0., cut=0., mood="ok", arm="down", hat=(0, 0, 0), teeth=True, load=True, otis=True, osc=.42, x=540):
    sb = py - 330 - 18; rise = 56 * (1 - spring); s = shaft(x, y0, y1, 215, teeth)
    if cut <= 0: s += rope(x, y0 + 40, x, sb - rise)
    else:
        sw = 30 * math.sin(t * 8); s += f'<path d="M{x} {y0 + 40} q{sw / 2:.1f} 36 {sw:.1f} 74" stroke="{NAVY}" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M{x} {y0 + 40} q{sw / 2:.1f} 36 {sw:.1f} 74" stroke="#ecd9a8" stroke-width="8" fill="none" stroke-linecap="round"/>'
        s += f'<path d="M{x} {sb - rise:.1f} q46 -54 84 -4 q18 24 40 4" stroke="{NAVY}" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M{x} {sb - rise:.1f} q46 -54 84 -4 q18 24 40 4" stroke="#ecd9a8" stroke-width="8" fill="none" stroke-linecap="round"/>'
    s += plat(x, py, t, spring, 290, 330, load)
    if otis: s += gent(x + 66, py, osc, t, "otis", mood, arm=arm, hat=hat)
    return s
def ledge(y, x=764): return f'<rect x="{x}" y="{y}" width="150" height="22" rx="5" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/><path d="M{x + 6} {y + 22} L{x + 6} {y + 120} L{x + 110} {y + 22}" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linejoin="round"/>'
def axeman(x, y, t, swing=0., s=.34):
    a = 58 - 70 * swing; hx = x - 62; hy = y - 118
    g = gent(x, y, s, t, "work", "ok", flip=True, arm="point")
    return g + f'<g transform="translate({hx},{hy}) rotate({a:.1f})"><path d="M20 0 H-170" stroke="{NAVY}" stroke-width="20" stroke-linecap="round"/><path d="M20 0 H-170" stroke="#8a5a2c" stroke-width="10" stroke-linecap="round"/><path d="M-150 -40 L-206 -26 L-206 34 L-150 16Z" fill="{STEEL}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/></g>'
def crowd(y, t, n=7, mood="ok", seed=5):
    s = ""
    for i in range(n):
        x = 60 + i * (960 / (n - 1)); c = ["#6a3d7a", "#3f7a5a", "#a8523a", "#31456b", "#b8860b"][i % 5]; ch = mood == "cheer"; bob = (14 if ch else 5) * math.sin(t * (11 if ch else 5) + i * 1.7); top = i % 3 != 1
        s += f'<g transform="translate({x:.0f},{y + bob:.1f})">'
        if ch: s += "".join(f'<g transform="translate({sg * 60},20) rotate({sg * (150 + 14 * math.sin(t * 12 + i))})"><rect x="-17" y="0" width="34" height="120" rx="17" fill="{c}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="124" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>' for sg in (-1, 1))
        s += f'<rect x="-66" y="-10" width="132" height="460" rx="50" fill="{c}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="-70" r="60" fill="{SKIN}" stroke="{NAVY}" stroke-width="8"/><circle cx="-20" cy="-88" r="8" fill="{NAVY}"/><circle cx="22" cy="-88" r="8" fill="{NAVY}"/>'
        if mood == "gasp": s += f'<ellipse cx="1" cy="-46" rx="12" ry="16" fill="{NAVY}"/>'
        elif ch: s += f'<path d="M-24 -56 q25 34 50 0Z" fill="#fff" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
        else: s += f'<path d="M-16 -46 q17 10 34 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/>'
        if top: s += f'<rect x="-44" y="-208" width="88" height="88" rx="8" fill="#2b2f45" stroke="{NAVY}" stroke-width="8"/><ellipse cx="0" cy="-122" rx="74" ry="14" fill="#2b2f45" stroke="{NAVY}" stroke-width="8"/>'
        else: s += f'<path d="M-66 -84 Q-72 -156 0 -158 Q72 -156 66 -84 Q0 -120 -66 -84Z" fill="#f2a7b5" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
        s += '</g>'
    return s
def bed(x, y, k):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})"><rect x="-150" y="-190" width="26" height="190" rx="8" fill="{WOOD2}" stroke="{NAVY}" stroke-width="8"/><rect x="124" y="-120" width="26" height="120" rx="8" fill="{WOOD2}" stroke="{NAVY}" stroke-width="8"/><rect x="-126" y="-96" width="252" height="50" rx="10" fill="#fff" stroke="{NAVY}" stroke-width="8"/><rect x="-126" y="-58" width="252" height="26" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/><rect x="-116" y="-132" width="84" height="42" rx="16" fill="#e9f6ff" stroke="{NAVY}" stroke-width="7"/></g>'
def minihoist(x, y, k, t):
    if k <= 0: return ""
    up = 60 + 40 * math.sin(t * 3)
    return f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})"><rect x="-96" y="-330" width="20" height="330" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/><rect x="76" y="-330" width="20" height="330" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/><rect x="-110" y="-350" width="220" height="26" rx="6" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/><path d="M0 -324 V{-up - 70:.0f}" stroke="{NAVY}" stroke-width="8"/><rect x="-66" y="{-up - 70:.0f}" width="132" height="70" rx="6" fill="#d9a35c" stroke="{NAVY}" stroke-width="7"/><rect x="-76" y="{-up:.0f}" width="152" height="22" rx="5" fill="{WOOD2}" stroke="{NAVY}" stroke-width="7"/><circle cx="96" cy="-380" r="50" fill="#3fae6a" stroke="{NAVY}" stroke-width="8"/><path d="M72 -380 l18 20 l32 -42" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
def palace(x, yb, t):
    g = f'<g transform="translate({x},{yb})">'
    g += f'<path d="M-250 -430 A250 290 0 0 1 250 -430Z" fill="{GLASS}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>' + "".join(f'<path d="M{dx} -430 Q{dx * .5:.0f} -700 0 -720" stroke="{IRON}" stroke-width="7" fill="none"/>' for dx in (-250, -150, -50, 50, 150, 250)) + f'<path d="M-236 -520 H236 M-190 -610 H190" stroke="{IRON}" stroke-width="6"/>'
    g += f'<path d="M0 -720 V-830" stroke="{NAVY}" stroke-width="9"/><path d="M0 -830 q40 {-14 + 8 * math.sin(t * 6):.0f} 86 0 v48 q-46 {14 - 8 * math.sin(t * 6):.0f} -86 0Z" fill="{RED}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    g += f'<rect x="-480" y="-430" width="960" height="430" fill="{GLASS}" stroke="{NAVY}" stroke-width="10"/><path d="M-480 -300 H480 M-480 -150 H480" stroke="{IRON}" stroke-width="8"/>'
    g += "".join(f'<path d="M{-420 + i * 105} -10 V-110 Q{-420 + i * 105 + 32} -150 {-420 + i * 105 + 64} -110 V-10Z" fill="#e9fbf8" stroke="{IRON}" stroke-width="7"/><path d="M{-420 + i * 105} -170 V-260 Q{-420 + i * 105 + 32} -296 {-420 + i * 105 + 64} -260 V-170Z" fill="#e9fbf8" stroke="{IRON}" stroke-width="7"/><rect x="{-420 + i * 105}" y="-410" width="64" height="86" rx="8" fill="#e9fbf8" stroke="{IRON}" stroke-width="7"/>' for i in range(9) if i != 4)
    g += f'<path d="M-70 0 V-200 Q0 -290 70 -200 V0Z" fill="{IRON}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M0 0 V-244" stroke="{NAVY}" stroke-width="6"/>'
    for sx in (-480, 480): g += f'<rect x="{sx - 46}" y="-560" width="92" height="560" fill="{GLASS2}" stroke="{NAVY}" stroke-width="10"/><path d="M{sx - 60} -560 L{sx} -660 L{sx + 60} -560Z" fill="{IRON}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M{sx} -660 V-730" stroke="{NAVY}" stroke-width="8"/><path d="M{sx} -730 l56 16 l-56 18Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    return g + '</g>'
def store(x, yb, t, k):
    fhh = 170; wd = 660; top = yb - 5 * fhh
    g = f'<rect x="{x - wd / 2}" y="{top}" width="{wd}" height="{5 * fhh}" fill="#efe2c4" stroke="{NAVY}" stroke-width="10"/><rect x="{x - wd / 2 - 20}" y="{top - 86}" width="{wd + 40}" height="90" rx="8" fill="{IRON}" stroke="{NAVY}" stroke-width="10"/>' + txt("E.V. HAUGHWOUT &amp; CO.", x, top - 26, 44, CREAM, 0)
    g += f'<rect x="{x - 62}" y="{top + 8}" width="124" height="{5 * fhh - 8}" fill="#3a2a2a" stroke="{NAVY}" stroke-width="8"/>'
    for f in range(5):
        fy = yb - f * fhh
        g += f'<path d="M{x - wd / 2} {fy - fhh} H{x - 62} M{x + 62} {fy - fhh} H{x + wd / 2}" stroke="{NAVY}" stroke-width="8"/>'
        for sg in (-1, 1):
            for c in range(2):
                wx = x + sg * (118 + c * 112) - 38; g += f'<path d="M{wx} {fy - 26} V{fy - 104} Q{wx + 38} {fy - 146} {wx + 76} {fy - 104} V{fy - 26}Z" fill="#bfe6f2" stroke="{NAVY}" stroke-width="6"/>'
                if (f + c + (sg > 0)) % 2 == 0: g += f'<circle cx="{wx + 38}" cy="{fy - 70 + 3 * math.sin(t * 5 + f + c):.1f}" r="20" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/><rect x="{wx + 16}" y="{fy - 50}" width="44" height="24" rx="8" fill="{["#6a3d7a", "#3f7a5a", "#a8523a"][(f + c) % 3]}"/>'
        g += f'<g transform="translate({x - wd / 2 - 62},{fy - fhh / 2})"><circle r="40" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/><text y="20" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="54" fill="{NAVY}">{f + 1}</text></g>'
    cy = yb - 14 - (4 * fhh) * k
    g += f'<path d="M{x} {top + 8} V{cy - 140:.1f}" stroke="#ecd9a8" stroke-width="7"/><rect x="{x - 48}" y="{cy - 140:.1f}" width="96" height="140" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/><circle cx="{x}" cy="{cy - 92:.1f}" r="24" fill="{SKIN}" stroke="{NAVY}" stroke-width="6"/><rect x="{x - 26}" y="{cy - 68:.1f}" width="52" height="60" rx="14" fill="#6a3d7a" stroke="{NAVY}" stroke-width="6"/>'
    return g
def bubble(x, y, w, h, tx, ty, k):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({back(k / .1):.3f})"><path d="M{-w / 2 + 50} {-h / 2} H{w / 2 - 50} Q{w / 2} {-h / 2} {w / 2} {-h / 2 + 50} V{h / 2 - 50} Q{w / 2} {h / 2} {w / 2 - 50} {h / 2} H110 L{tx - x} {ty - y} L30 {h / 2} H{-w / 2 + 50} Q{-w / 2} {h / 2} {-w / 2} {h / 2 - 50} V{-h / 2 + 50} Q{-w / 2} {-h / 2} {-w / 2 + 50} {-h / 2}Z" fill="#fff" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/></g>'
# ---------- characters (1850s gents + workers; thick outline, round head — same family as person()) ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "hips": (38, -38), "wave": (14, -150), "both": (50, -62), "tip": (14, -150)}
KINDS = {"otis": ("#3b6e5a", "#2b2f45", "#5a3a26", "hat"), "barnum": ("#c8323c", "#2b2f45", "#3a2a22", "hat"), "c1": ("#6a3d7a", "#3d3d55", "#b9b9c4", "hat"), "c2": ("#31456b", "#3d3d55", "#5a3a26", "hat"),
         "c3": ("#d99a4e", "#4a4a5e", "#2a1d18", "cap"), "work": ("#d99a4e", "#4a4a5e", "#2a1d18", "cap")}
def gent(x, y, s=1., t=0., kind="otis", mood="ok", flip=False, arm="down", rot=0., prop=None, hat=(0, 0, 0)):
    col, col2, hair, hd = KINDS[kind]; cap = hd == "cap"
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110)"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    if not cap: g += f'<path d="M-82 -170 L-100 -44 L-22 -62 L0 -120 L22 -62 L100 -44 L82 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if cap: g += f'<path d="M-44 -296 V-150 M44 -296 V-150" stroke="#6b4a2a" stroke-width="12"/>'
    else: g += f'<path d="M-40 -300 L0 -190 L40 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-30 -282 L0 -268 L30 -282 L30 -252 L0 -266 L-30 -252Z" fill="{"#c8323c" if kind == "otis" else "#2a2f4a"}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' + "".join(f'<circle cx="0" cy="{-170 + i * 30}" r="7" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(2))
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
    if kind == "otis": g += f'<path d="M-84 -356 Q-84 -300 -52 -256 H52 Q84 -300 84 -356 Q50 -298 0 -300 Q-50 -298 -84 -356Z" fill="{hair}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    if not cap: g += f'<path d="M2 -352 q-26 -22 -50 4 q26 16 50 2 q24 14 50 -2 q-24 -26 -50 -4Z" fill="{hair}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    if cap: g += f'<path d="M-98 -400 Q-96 -470 0 -474 Q96 -470 98 -400Z" fill="#6b5a3a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-40 -404 H130" stroke="{NAVY}" stroke-width="14" stroke-linecap="round"/>'
    else: g += f'<g transform="translate({hat[0]},{hat[1]}) rotate({hat[2]} 0 -455)"><rect x="-80" y="-626" width="160" height="176" rx="12" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/><rect x="-80" y="-500" width="160" height="30" fill="{GOLD if kind == "otis" else "#8a93a8"}" stroke="{NAVY}" stroke-width="6"/><ellipse cx="0" cy="-455" rx="126" ry="24" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/></g>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
SKYB = [(40, 150, 210, 620), (200, 170, 260, 980), (380, 140, 180, 760), (530, 190, 300, 1120), (730, 150, 220, 860), (890, 160, 190, 680)]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += hall(t) + rig(t, 1060, 556, 1500, mood="smirk", arm="point") + ledge(770) + axeman(826, 770, t, .1 + .1 * math.sin(t * 7))
        s += f'<path d="M150 1110 V1330" stroke="{NAVY}" stroke-width="9" stroke-dasharray="20 14"/><path d="M128 1140 L150 1104 L172 1140 M128 1300 L150 1336 L172 1300" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        s += crowd(1580, t, 7, "gasp")
        s += txt("HE HAD HIS", 540, 272, 104, "#fff", 24) + txt("ONLY ROPE CUT", 540, 378, 96, GOLD, 22) + txt("HIGH ABOVE A CROWD", 540, 466, 66, "#fff", 20)
        s += burst("CUT IT!", 190, 800, lk - e[0], 150, RED, 62, -8) + stamp("TRUE STORY", 800, 1250, lk - e[1], -6, 50, "#e23b3b")
    elif n == "doubt":
        k1 = lk - e[1]
        s += hall(t) + f'<g transform="translate(540,640) scale(.5) translate(-540,-1040)" opacity=".9">' + rig(t, 1040, 520, 1500, mood="smirk", arm="hips") + '</g>'
        s += gent(215, 1580, 1.0, t, "c1", "shock", arm="hips") + gent(865, 1580, 1.0, t, "c2", "shock", flip=True, arm="point") + gent(540, 1640, 1.1, t, "c3", "shock", arm="up")
        s += badge("THE CROWD GASPED", 540, 250, lk - e[0], "#fff", 70) + stamp("MADNESS?", 540, 800, k1, -6, 120, "#e23b3b")
    elif n == "fear":
        k4 = lk - e[4]; G = 1500
        s += grad("#7a5646", "#4a342a") + "".join(f'<path d="M-200 {j * 70} H1300" stroke="#5f4236" stroke-width="5"/>' for j in range(22)) + "".join(f'<path d="M{i * 150 + (j % 2) * 75} {j * 70} v70" stroke="#5f4236" stroke-width="5"/>' for i in range(9) for j in range(22))
        s += "".join(f'<rect x="{wx}" y="640" width="150" height="230" rx="10" fill="#ffe9a8" stroke="{NAVY}" stroke-width="9"/><path d="M{wx + 75} 640 V870 M{wx} 755 H{wx + 150}" stroke="{NAVY}" stroke-width="7"/>' for wx in (60, 870)) + floor(G, "#9a7450")
        if k4 < 0: py = 1380 - 380 * ease((lk - e[1]) / (e[3] - e[1]))
        else: py = min(1420., 1000 + 45000 * k4 * k4)
        down = k4 > 0 and py >= 1420
        s += rig(t, py, 520, 1500, cut=k4, teeth=False, load=not down, otis=False)
        if down: s += crate(330, 1500, 84, 84, "#d9a35c", -24) + crate(770, 1496, 60, 56, "#e8bd7a", 38) + barrel(640, 1500, 82) + "".join(f'<circle cx="{cx}" cy="{1470 - 60 * (lk - e[5]) * 8:.0f}" r="{46 + 30 * i}" fill="#e9dcc0" opacity="{cl(.5 - (lk - e[5]) * 4):.2f}"/>' for i, cx in enumerate((400, 560, 700)))
        s += gent(120, 1570, .62, t, "work", "ok" if k4 < 0 else "shock", arm="hold" if k4 < 0 else "up") + gent(965, 1570, .62, t, "c1", "ok" if k4 < 0 else "shock", flip=True, arm="hips" if k4 < 0 else "up")
        s += badge("THE 1850s", 540, 250, lk - e[0], "#fff", 76) + stamp("NOBODY TRUSTED A HOIST", 540, 400, lk - e[1], -4, 54, "#e23b3b")
        if k4 < 0: s += badge("ONE SINGLE ROPE", 540, 1240, lk - e[3], GOLD, 60)
        else: s += burst("SNAP!", 800, 640, k4, 150, RED, 70, 8) + burst("CRASH!", 540, 1180, lk - e[5], 230, "#e23b3b", 92, -6)
    elif n == "otis":
        k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#f7cf7a", "#f0a35c") + "".join(f'<path d="M{i * 180 - 100} -200 V1420" stroke="#e8b866" stroke-width="10" opacity=".6"/>' for i in range(8)) + floor(1420, "#8a5a3c")
        s += bed(180, 1420, k2) + minihoist(905, 1420, k3, t) + gent(540, 1540, 1.2, t, "otis", "grin" if k3 > 0 else "ok", arm="point" if k3 > 0 else "hips")
        s += badge("ELISHA OTIS", 540, 250, lk - e[0], "#fff", 80) + badge("MECHANIC", 540, 400, lk - e[1], GOLD, 60) + badge("BED FACTORY, YONKERS, N.Y.", 540, 545, k2, CREAM, 44) + badge("A HOIST WORKERS COULD TRUST", 540, 690, k3, "#e9f6ff", 42)
    elif n == "nosale":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#9fd6e0", "#f6e6c4") + cloud((t * 20 + 100) % 1500 - 200, 620, .8) + f'<rect x="150" y="640" width="780" height="800" fill="{BRICK}" stroke="{NAVY}" stroke-width="10"/><rect x="120" y="600" width="840" height="60" rx="8" fill="{BRICK2}" stroke="{NAVY}" stroke-width="10"/>'
        s += f'<rect x="210" y="700" width="660" height="120" rx="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/>' + txt("OTIS ELEVATORS", 540, 786, 66, NAVY, 0)
        s += f'<rect x="590" y="900" width="270" height="330" rx="10" fill="#e9f6ff" stroke="{NAVY}" stroke-width="9"/><rect x="250" y="1040" width="170" height="400" fill="#4a2f22" stroke="{NAVY}" stroke-width="9"/><circle cx="392" cy="1250" r="10" fill="{GOLD}"/>'
        s += f'<g transform="translate(725,1210) scale(.46)">' + plat(0, 0, t, .5 + .5 * math.sin(t * 3), 290, 330, False) + '</g>' + floor(1440, "#c9a26a")
        if k1 > 0: s += f'<g transform="translate(725,880) rotate({5 * math.sin(t * 4):.1f}) scale({back(k1 / .1):.3f})"><rect x="-120" y="0" width="240" height="84" rx="10" fill="#fff" stroke="{NAVY}" stroke-width="8"/><text y="60" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="44" fill="{RED}">FOR SALE</text></g>'
        s += gent(335 if k2 < 0 else 300, 1560, .9, t, "otis", "grin" if k2 < 0 else "ugh", arm="point" if k2 < 0 else "down")
        if k2 > 0:
            tx = 1250 - 4200 * k2; s += f'<g transform="translate({tx:.0f},{1520 - 30 * abs(math.sin(t * 6)):.0f}) rotate({-t * 260:.0f})"><circle r="60" fill="none" stroke="#a9824d" stroke-width="12"/><path d="M-50 -20 Q0 40 50 -24 M-30 44 Q10 -30 40 40 M-56 10 H56" stroke="#8a6a3a" stroke-width="8" fill="none"/></g>'
        s += badge("A SAFETY BRAKE", 540, 250, lk - e[0], "#fff", 72) + badge("1853: ELEVATORS FOR SALE", 540, 410, k1, GOLD, 50) + stamp("ALMOST NO BUYERS", 560, 1010, k2, -6, 70, "#e23b3b")
    elif n == "fair":
        k2 = lk - e[2]
        s += grad("#7cc4e8", "#fde9c4") + cloud((t * 22 + 150) % 1500 - 200, 560, 1.) + cloud((t * 14 + 800) % 1500 - 200, 700, .7) + palace(540, 1420, t) + floor(1420, "#cdb98f")
        s += gent(190 + 60 * ease(lk * 2), 1570, .7, t, "otis", "ok", arm="hold", prop="case")
        if k2 > 0: s += gent(850 + (1 - ease(k2 / .1)) * 520, 1580, .95, t, "barnum", "grin", flip=True, arm="wave") + badge("P.T. BARNUM, SHOWMAN", 600, 905, k2, RED, 46, "#fff")
        s += badge("NEW YORK, 1854", 540, 250, lk - e[0], "#fff", 74) + badge("THE CRYSTAL PALACE FAIR", 540, 410, lk - e[1], GOLD, 52)
        if lk > e[3]: s += "".join(f'<path d="M{640 - i * 26} {1180 - i * 44} l-70 -22" stroke="{NAVY}" stroke-width="10" stroke-linecap="round" opacity="{.5 + .5 * math.sin(t * 16 + i):.2f}"/>' for i in range(3))
    elif n == "axe":
        k2 = lk - e[2]; k3 = lk - e[3]; py = 1380 - 480 * ease(lk / e[1])
        s += hall(t) + rig(t, py, 380, 1500, cut=k3, mood="grin", arm="hips")
        if lk > e[1] + .04: s += ledge(610) + axeman(826, 610, t, ease(k2 / .05) if k2 > 0 else .08 + .08 * math.sin(t * 7))
        s += crowd(1590, t, 7, "ok" if lk < e[1] else "gasp")
        s += badge("HIGH ABOVE THEIR HEADS", 540, 1140, lk - e[0], "#fff", 54) + (badge("AN ASSISTANT + AN AXE", 540, 1275, lk - e[1] - .08, GOLD, 52) if k3 < 0 else "") + burst("CHOP!", 230, 560, k3, 160, RED, 70, -8)
    elif n == "drop":
        k0 = lk - e[0]; k1 = lk - e[1]; py = 900 + 62 * ease(k1 / .06); done = lk > e[3]
        s += hall(t) + '<g transform="translate(540,1000) scale(1.5) translate(-540,-900)">' + rig(t, py, 380, 1500, spring=ease((k1 - .03) / .04), cut=k0, mood="grin" if done else ("shock" if k0 > 0 else "ok"), arm="hips" if done else ("up" if k0 > 0 else "down"))
        if k1 > .06: s += f'<path d="M395 900 H690" stroke="{RED}" stroke-width="6" stroke-dasharray="14 9"/><path d="M700 902 V960 M686 902 H714 M686 960 H714" stroke="{RED}" stroke-width="7" stroke-linecap="round"/>'
        s += '</g>'
        s += burst("SNAP!", 820, 330, k0, 160, RED, 76, 8) + badge("A FEW INCHES", 540, 1330, lk - e[2], GOLD, 70) + stamp("STOPPED", 540, 1500, lk - e[3], -4, 96, TEAL)
    elif n == "safe":
        s += hall(t) + '<g transform="translate(540,1160) scale(1.3) translate(-540,-1080)">' + rig(t, 1080, 560, 1500, spring=1, cut=1, mood="grin", arm="tip", hat=(150, 40, 22)) + '</g>'
        s += crowd(1600, t, 7, "cheer")
        s += "".join(f'<rect x="{(i * 197) % 1080}" y="{((i * 131 + t * (260 + i * 9)) % 1300) + 150:.0f}" width="18" height="28" fill="{[GOLD, RED, TEAL, "#fff"][i % 4]}" transform="rotate({(t * 200 + i * 40) % 360:.0f} {(i * 197) % 1080 + 9} {((i * 131 + t * (260 + i * 9)) % 1300) + 164:.0f})"/>' for i in range(26))
        s += bubble(540, 345, 900, 250, 640, 600, lk - e[0]) + (txt("ALL SAFE, GENTLEMEN.", 540, 325, 62, NAVY, 0) if lk > e[0] + .05 else "") + (txt("ALL SAFE.", 540, 423, 84, RED, 0) if lk > e[1] else "")
    elif n == "spring":
        k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; sp = ease(k3 / .025); rise = 150 * (1 - sp); hs = 250 + 86 * sp; sb = 1150; ap = sb - rise
        s += grad("#17454d", "#0d2a30") + "".join(f'<path d="M{i * 90} -200 V2200 M-200 {i * 90} H1300" stroke="#2c6a73" stroke-width="3" opacity=".5"/>' for i in range(25))
        for sg in (-1, 1):
            px = 540 + sg * 400; fc = px - sg * 50
            s += "".join(f'<path d="M{fc} {y} h{-sg * 56} L{fc} {y + 70}Z" fill="{WOOD2}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>' for y in range(720, 1700, 110)) + f'<rect x="{px - 50}" y="600" width="100" height="1200" fill="{WOOD}" stroke="{NAVY}" stroke-width="10"/>'
        s += f'<rect x="262" y="1200" width="36" height="600" fill="{WOOD2}" stroke="{NAVY}" stroke-width="9"/><rect x="782" y="1200" width="36" height="600" fill="{WOOD2}" stroke="{NAVY}" stroke-width="9"/><rect x="250" y="1166" width="580" height="46" rx="8" fill="{WOOD}" stroke="{NAVY}" stroke-width="10"/>'
        if k2 < 0: s += rope(540, -100, 540, ap - 6) + (arrow_up(690, 800, .62, GOLD, 14 * math.sin(t * 8)) if k1 > 0 else "")
        else:
            fl = f'M540 {ap - 6:.1f} q70 -150 130 -30 q30 70 80 20'; s += f'<path d="{fl}" stroke="{NAVY}" stroke-width="16" fill="none" stroke-linecap="round"/><path d="{fl}" stroke="#ecd9a8" stroke-width="8" fill="none" stroke-linecap="round" stroke-dasharray="14 6"/>'
        d1 = f'M{540 - hs:.1f} {sb} Q540 {sb - 2 * rise:.1f} {540 + hs:.1f} {sb}'; d2 = f'M{540 - hs * .6:.1f} {sb - .64 * rise + 18:.1f} Q540 {sb - 1.36 * rise + 18:.1f} {540 + hs * .6:.1f} {sb - .64 * rise + 18:.1f}'
        for d in (d2, d1): s += f'<path d="{d}" stroke="{NAVY}" stroke-width="34" fill="none" stroke-linecap="round"/><path d="{d}" stroke="{STEEL}" stroke-width="18" fill="none" stroke-linecap="round"/>'
        s += f'<circle cx="540" cy="{ap + 4:.1f}" r="22" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>'
        s += badge("AN OLD WAGON SPRING", 540, 300, lk - e[0], GOLD, 58)
        if k2 < 0: s += badge("THE ROPE HOLDS IT BACK", 540, 470, k1, "#fff", 50)
        else: s += badge("ROPE GOES SLACK...", 540, 470, k2, "#e9f6ff", 54)
        if 0 < k3 < .13: s += burst("SNAP!", 540, 800, k3, 200, RED, 96, -6)
        if lk > e[4]: s += "".join(f'<path transform="translate({540 + sg * 250},1420) rotate({sg * 90}) scale(.55)" d="M0 -110 L74 -20 H32 V110 H-32 V-20 H-74Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="12" stroke-linejoin="round"/>' for sg in (-1, 1))
        s += badge("TOOTHED RAILS", 540, 1420, lk - e[4], GOLD, 46) + stamp("JAMMED", 540, 790, lk - e[5], -6, 130, "#e23b3b")
    elif n == "orders":
        k2 = lk - e[2]
        if k2 < 0:
            s += grad("#f7cf7a", "#f0a35c") + "".join(f'<path d="M{i * 180 - 100} -200 V1420" stroke="#e8b866" stroke-width="10" opacity=".6"/>' for i in range(8)) + floor(1420, "#8a5a3c")
            for i in range(10):
                kk = lk - e[0] - i * .028
                if kk > 0: q = ease(kk / .08); s += f'<g transform="translate({1300 - (1300 - 770 - (i % 3) * 14) * q:.0f},{500 + i * 60 + (1380 - i * 30 - 500 - i * 60) * q:.0f}) rotate({(1 - q) * 200 + (i % 5) * 5 - 10:.0f})"><rect x="-90" y="-56" width="180" height="112" rx="8" fill="#fff" stroke="{NAVY}" stroke-width="7"/><path d="M-60 -22 H60 M-60 6 H60 M-60 32 H10" stroke="#9aa3b5" stroke-width="7" stroke-linecap="round"/></g>'
            s += gent(300, 1550, 1.0, t, "otis", "grin", arm="up")
            s += badge("NOW THE ORDERS CAME", 540, 250, lk - e[0], "#fff", 62)
            if lk > e[1]: s += f'<g transform="translate(720,760) scale({back((lk - e[1]) / .1):.3f})">' + txt("15", 0, 0, 320, GOLD, 36) + '</g>' + badge("ELEVATORS IN 1855", 700, 880, lk - e[1] - .04, CREAM, 44)
        else:
            s += grad("#8fd0ea", "#fde9c4") + cloud((t * 18 + 100) % 1500 - 200, 420, .8) + floor(1470, "#b9a98a") + store(560, 1470, t, ease((k2 - .08) / .4))
            s += badge("1857", 540, 230, k2, GOLD, 90) + badge("FIRST PASSENGER ELEVATOR", 540, 380, lk - e[3], "#fff", 46) + stamp("5 STORIES", 560, 1392, lk - e[4], -6, 70, "#e23b3b")
    elif n == "sky":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#2b2f6b", "#f39a6b") + "".join(f'<circle cx="{(i * 173) % 1080}" cy="{(i * 97) % 700}" r="{3 + i % 3}" fill="#fff" opacity="{.5 + .4 * math.sin(t * 3 + i):.2f}"/>' for i in range(24))
        for i, (bx, bw, h0, h1) in enumerate(SKYB):
            h = h0 + (h1 - h0) * ease((k2 - i * .025) / .3); y = 1600 - h; c = ["#3d4a7a", "#56407a", "#2f5f7a", "#6a3d5a", "#3f5a8a", "#4a4a7a"][i]
            s += f'<rect x="{bx}" y="{y:.0f}" width="{bw}" height="{h + 400:.0f}" fill="{c}" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<rect x="{bx + 18 + cx * ((bw - 36) / 3 + 2):.0f}" y="{y + 30 + r * 62:.0f}" width="{(bw - 36) / 3 - 14:.0f}" height="34" rx="4" fill="#ffe9a8" opacity="{.95 if (r * 3 + cx + i) % 4 else .35}"/>' for r in range(int(h // 62)) for cx in (0, 2))
            ey = 1600 - 50 - (h - 110) * ((t * .32 + i * .37) % 1); s += f'<rect x="{bx + bw / 2 - 16:.0f}" y="{y + 10:.0f}" width="32" height="{h:.0f}" fill="#1b1f3b" opacity=".55"/><rect x="{bx + bw / 2 - 15:.0f}" y="{ey:.0f}" width="30" height="40" rx="5" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>'
        s += floor(1600, "#2a2440")
        if k2 < .16: s += gent(540, 1590 + 1100 * ease(k2 / .15), 1.15, t, "otis", "grin", arm="tip", hat=(150, 40, 22))
        s += badge("ONE SPRING BRAKE", 540, 240, lk - e[0], "#fff", 66) + badge("PASSENGER ELEVATORS: POSSIBLE", 540, 390, k1, GOLD, 44)
        if lk > e[3]: s += arrow_up(120, 760, .8, GOLD, 14 * math.sin(t * 9)) + arrow_up(960, 760, .8, GOLD, 14 * math.sin(t * 9 + 1))
        s += stamp("STRAIGHT UP", 540, 640, lk - e[3], -5, 100, "#e23b3b")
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
                act = a2 <= p < a2 + wlen(w); a2 += wlen(w); sp.append((w.upper().strip(",.:\""), "#ffd23f" if act else "#fff"))
            sc = 1 + .14 * (1 - ease((p - g0) / tot * (l["end"] - l["start"]) / .08))
            ws_ = [tw(w) for w, _ in sp]; totw = sum(ws_) + 34 * (len(sp) - 1); x0 = -totw / 2; o = ""
            for (w, c_), ww in zip(sp, ws_): o += txt(w, x0 + ww / 2, 0, 92, c_, 24); x0 += ww + 34
            return f'<g transform="translate(540,1660) scale({sc * min(1, 880 / totw):.3f})">{o}</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1854)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def tuba(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x)
        return (w * np.minimum(1, x / .012) * np.exp(-x * 5) * vol).astype(np.float32)
    def cal(f, d, vol):  # fairground calliope pipe: soft attack, light vibrato, odd harmonics
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * f * x + .35 * np.sin(2 * np.pi * 5.5 * x); w = np.sin(ph) + .33 * np.sin(3 * ph) + .16 * np.sin(5 * ph)
        return (w * np.minimum(1, x / .02) * np.clip((d - x) / .03, 0, 1) * vol).astype(np.float32)
    # fairground polka: F major, 2/4 at 126 bpm, tuba oom-pah + calliope (new key / meter / timbre vs the last episodes)
    beat = 60 / 126
    prog = [(87.3, (349.2, 440.0, 523.3)), (130.8, (329.6, 392.0, 466.2)), (87.3, (349.2, 440.0, 523.3)), (116.5, (349.2, 466.2, 587.3))]
    mel = [698.5, 784.0, 880.0, 698.5, 1046.5, 0, 880.0, 0, 784.0, 659.3, 784.0, 932.3, 880.0, 0, 698.5, 0, 587.3, 698.5, 932.3, 0, 880.0, 784.0, 698.5, 0, 784.0, 0, 659.3, 523.3, 698.5, 0, 0, 0]
    L = {l["scene"]: l for l in lines}
    def at(sc, f): return L[sc]["start"] + f * (L[sc]["end"] - L[sc]["start"])
    gain_from = L["spring"]["s0"]; tt = 0; b = 0
    while tt < DUR:
        root, ch = prog[(b // 2) % 4]; pos = b % 2; g = 1.0 + .45 * cl((tt - gain_from) / 1.5)
        if pos == 0: add(mix, tuba(root, beat * 1.2, .26 * g), tt)
        else:
            for f in ch: add(mix, cal(f, beat * .4, .022 * g), tt)
        for j in range(2):
            f = mel[(b * 2 + j) % len(mel)]
            if f: add(mix, cal(f, beat * .46, .05 * g), tt + j * beat / 2)
        tt += beat; b += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.26 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (170 * np.exp(-x * 10) + 50) * x) * np.exp(-x * 13) * .7 + rng.standard_normal(m) * np.exp(-x * 45) * .2; add(sfx, th.astype(np.float32), it)
    def crack(a_, vol=.6):
        m = int(.09 * SR); x = np.arange(m) / SR; add(sfx, (rng.standard_normal(m) * np.exp(-x * 70) * vol).astype(np.float32), a_)
    def boom(a_, vol=.9):
        m = int(.5 * SR); x = np.arange(m) / SR; add(sfx, ((np.sin(2 * np.pi * (90 * np.exp(-x * 6) + 38) * x) * np.exp(-x * 8) + rng.standard_normal(m) * np.exp(-x * 18) * .35) * vol).astype(np.float32), a_)
    crack(at("drop", EV["drop"][0])); boom(at("drop", EV["drop"][1] + .06), .7); crack(at("fear", EV["fear"][4])); boom(at("fear", EV["fear"][5]), 1.0); crack(at("axe", EV["axe"][3])); crack(at("spring", EV["spring"][3]), .5)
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
