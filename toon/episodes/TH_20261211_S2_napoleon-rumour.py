#!/usr/bin/env python3
"""TH_20261211_S2 — The 1814 'Napoleon is dead' hoax: a fake colonel's rumour moves the London Stock Exchange.
story_standard_v4: hook = person + odd act + object, "You see," twice, answer at the end, no CTA / question / loop.
Usage: python3 TH_20261211_S2_napoleon-rumour.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261211_S2_napoleon-rumour"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.30, "en-us"; SPD = {}
# (scene, beat, caption text)
LINES = [
 ("hook",     "hook",       "A soaked officer banged on an inn door and shouted, \"Napoleon is dead!\""),
 ("doubt",    "doubt",      "It was one in the morning, in a little port town. Nobody could check a word of it."),
 ("war",      "stakes",     "You see, it was February 1814, and Britain had been at war with Napoleon for years."),
 ("claim",    "stakes",     "The man called himself Colonel du Bourg. Napoleon killed, he said. The old French kings back on the throne."),
 ("signal",   "escalation", "He had the news sent on to London by semaphore, signal towers relaying it hill to hill."),
 ("ride",     "escalation", "Then he raced for London himself, telling his story at every inn along the road."),
 ("exchange", "escalation", "At the Stock Exchange, government bonds soared. By mid-morning, with no proof, they slipped."),
 ("royal",    "escalation", "Then men in French royalist uniforms were seen in the city, celebrating. Prices jumped again."),
 ("false",    "turn",       "That afternoon, the government made it official. The news was false. Napoleon was alive."),
 ("ledger",   "reveal",     "You see, the colonel was never a messenger. A week earlier, a small group had quietly bought government stock."),
 ("sell",     "reveal",     "That Monday, while the rumour pushed prices up, more than 1.1 million pounds of it was sold."),
 ("court",    "payoff",     "Six men were tried. Each got twelve months in prison, including a naval hero, Lord Cochrane, who swore he was innocent."),
 ("payoff",   "payoff",     "Napoleon was alive. But for one morning, his death was worth a fortune."),
]
EV = {"hook": [.12, .6], "doubt": [.08, .5], "war": [.08, .3, .62], "claim": [.06, .42, .72], "signal": [.08, .3, .55, .8],
      "ride": [.06, .4, .72], "exchange": [.08, .32, .62], "royal": [.08, .5, .78], "false": [.1, .38, .72],
      "ledger": [.06, .4, .72], "sell": [.08, .45, .7], "court": [.06, .3, .55, .8], "payoff": [.1, .45, .82]}
SAY = {"hook": "A soaked officer banged on an inn door, and shouted, Napoleon is dead!",
       "war": "You see, it was February eighteen fourteen, and Britain had been at war with Napoleon for years.",
       "claim": "The man called himself Colonel doo Boor. Napoleon killed, he said. The old French kings, back on the throne.",
       "sell": "That Monday, while the rumour pushed prices up, more than one point one million pounds of it was sold."}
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
# ---------- palette (new: "Regency 1814" — night harbour indigo, lantern amber, scarlet coat, exchange green/cream, banknote gold) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; SCAR = "#c8202e"; SCAR2 = "#9a1622"; INDIGO = "#1d2550"; NIGHT = "#2b3a78"; AMBER = "#ffb84d"; WOOD = "#7a4a2a"; WOOD2 = "#5a3420"
STONE = "#c9c1ad"; STONE2 = "#a59c86"; GREEN = "#2f7a5a"; GREEN2 = "#1f5a40"; PAPER = "#f6ecd2"; SEA = "#2f5f8f"; GRASS = "#6fa04a"; GRASS2 = "#4f8238"; GREY = "#8a8f9e"
def rain(t, n=34, op=.55):
    return "".join(f'<path d="M{(i * 151 + t * 120) % 1300 - 100:.0f} {((i * 233 + t * 1700) % 2100) - 150:.0f} l-14 52" stroke="#bcd3ff" stroke-width="6" stroke-linecap="round" opacity="{op}"/>' for i in range(n))
def stars(seed=5, n=26):
    r = random.Random(seed); return "".join(f'<circle cx="{r.randint(0, 1080)}" cy="{r.randint(0, 700)}" r="{r.choice((3, 4, 5))}" fill="#fff" opacity=".7"/>' for _ in range(n))
def moon(x, y, r=70): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff6d6"/><circle cx="{x + r * .38:.0f}" cy="{y - r * .2:.0f}" r="{r * .86:.0f}" fill="{NIGHT}" opacity=".0"/>'
def lantern(x, y, t, s=1.):
    fl = .85 + .15 * math.sin(t * 13) * math.sin(t * 7)
    return f'<g transform="translate({x},{y}) scale({s})"><circle r="150" fill="{AMBER}" opacity="{.18 * fl:.2f}"/><circle r="80" fill="{AMBER}" opacity="{.22 * fl:.2f}"/><path d="M0 -90 V-58" stroke="{NAVY}" stroke-width="8"/><path d="M-30 -58 H30 L22 40 H-22Z" fill="#ffe08a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-36 -64 H36 L0 -96Z" fill="#3d3d55" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><rect x="-26" y="40" width="52" height="14" fill="#3d3d55" stroke="{NAVY}" stroke-width="6"/></g>'
def inn(x, yb, s, t, knock=0.):
    sh = 6 * math.sin(knock * 40) * math.exp(-knock * 6) if knock > 0 else 0
    g = f'<g transform="translate({x},{yb}) scale({s})"><rect x="-520" y="-1100" width="1040" height="1100" fill="#e9dcc0" stroke="{NAVY}" stroke-width="10"/>'
    g += "".join(f'<path d="M-520 {-1100 + j * 70} H520" stroke="#d6c6a2" stroke-width="5"/>' for j in range(1, 16))
    g += f'<path d="M-560 -1100 L0 -1290 L560 -1100Z" fill="#4a4f6a" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
    for wx in (-380, 240):
        g += f'<rect x="{wx}" y="-900" width="140" height="190" rx="10" fill="#ffd27a" stroke="{NAVY}" stroke-width="8"/><path d="M{wx + 70} -900 V-710 M{wx} -805 H{wx + 140}" stroke="{NAVY}" stroke-width="6"/>'
    g += f'<g transform="translate({sh:.1f},0)"><rect x="-120" y="-420" width="240" height="420" rx="10" fill="{WOOD}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<path d="M{-120 + i * 60} -420 V0" stroke="{WOOD2}" stroke-width="6"/>' for i in range(1, 4)) + f'<circle cx="80" cy="-200" r="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/></g>'
    g += f'<path d="M-170 -470 H170" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/>'
    g += f'<g transform="translate(-330,-560) rotate({3 * math.sin(t * 2):.1f})"><path d="M0 -60 V-90 H160 V-60" stroke="{NAVY}" stroke-width="7" fill="none"/><rect x="-20" y="-60" width="200" height="120" rx="12" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/><text x="80" y="-8" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="36" fill="{GOLD}">SHIP</text><text x="80" y="36" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="36" fill="{GOLD}">INN</text></g>'
    return g + '</g>'
def cobbles(G, col="#4b4f63"):
    s = f'<rect x="-200" y="{G}" width="{W + 400}" height="1200" fill="{col}"/><rect x="-200" y="{G}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".4"/>'
    return s + "".join(f'<ellipse cx="{-80 + i * 120 + (j % 2) * 60}" cy="{G + 50 + j * 64}" rx="50" ry="20" fill="#5d6278" stroke="{NAVY}" stroke-width="4" opacity=".9"/>' for i in range(11) for j in range(9))
def sea(y, t, col=SEA, n=7):
    s = f'<rect x="-200" y="{y}" width="{W + 400}" height="700" fill="{col}"/>'
    return s + "".join(f'<path d="M{(i * 210 + t * 50) % 1400 - 160:.0f} {y + 40 + (i % 3) * 60} q30 -14 60 0 q30 14 60 0" stroke="#9fc5e8" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8"/>' for i in range(n * 2))
def hills(yb, cols=(GRASS, GRASS2), seed=2):
    r = random.Random(seed); s = ""
    for k, c in enumerate(cols):
        pts = " ".join(f"{x},{yb - 120 - k * -60 - 90 * math.sin(x / 210 + seed + k) - r.randint(0, 20)}" for x in range(-200, 1301, 100))
        s += f'<polygon points="-200,{yb + 900} {pts} 1300,{yb + 900}" fill="{c}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    return s
def tower(x, yb, s, k, t):
    g = f'<g transform="translate({x},{yb}) scale({s})"><rect x="-60" y="-260" width="120" height="260" fill="{STONE}" stroke="{NAVY}" stroke-width="9"/><path d="M-80 -260 H80 L60 -300 H-60Z" fill="#6b5a4a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    g += f'<rect x="-70" y="-560" width="140" height="260" fill="none" stroke="{NAVY}" stroke-width="10"/>'
    for r in range(3):
        for c in range(2):
            on = k > 0 and (int(t * 6) + r + c) % 2 == 0
            g += f'<rect x="{-60 + c * 64}" y="{-548 + r * 84}" width="56" height="72" rx="6" fill="{NAVY if on else "#fff"}" stroke="{NAVY}" stroke-width="6"/>'
    return g + '</g>'
def london(x, yb, s):
    g = f'<g transform="translate({x},{yb}) scale({s})">'
    g += "".join(f'<rect x="{-260 + i * 70}" y="{-120 - (i * 37) % 90}" width="62" height="{120 + (i * 37) % 90}" fill="#7b7f99" stroke="{NAVY}" stroke-width="6"/>' for i in range(8))
    g += f'<rect x="-60" y="-230" width="120" height="110" fill="#9aa0bd" stroke="{NAVY}" stroke-width="7"/><path d="M-80 -230 Q0 -380 80 -230Z" fill="#b8bdd6" stroke="{NAVY}" stroke-width="7"/><path d="M0 -330 V-380" stroke="{NAVY}" stroke-width="8"/>'
    return g + '</g>'
def wheel(x, y, r, t, col=SCAR): return f'<g transform="translate({x},{y}) rotate({t * 400 % 360:.0f})"><circle r="{r}" fill="none" stroke="{NAVY}" stroke-width="{r * .32:.0f}"/><circle r="{r}" fill="none" stroke="{col}" stroke-width="{r * .16:.0f}"/>' + "".join(f'<path d="M0 0 L{r * math.cos(i * math.pi / 4):.0f} {r * math.sin(i * math.pi / 4):.0f}" stroke="{NAVY}" stroke-width="6"/>' for i in range(8)) + '</g>'
def horse(x, y, s, t, col="#8a5a3c"):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for i, ph in enumerate((0, 1.7, .9, 2.6)):
        lx = (-70, -40, 70, 100)[i]; a = 28 * math.sin(t * 16 + ph)
        g += f'<g transform="translate({lx},-110) rotate({a:.1f})"><rect x="-13" y="0" width="26" height="120" rx="12" fill="{col}" stroke="{NAVY}" stroke-width="7"/><rect x="-16" y="104" width="32" height="22" rx="6" fill="{NAVY}"/></g>'
    g += f'<ellipse cx="15" cy="-150" rx="140" ry="64" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<path d="M110 -180 L190 -290 L250 -270 L240 -240 L180 -200 L150 -140Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cx="214" cy="-268" r="7" fill="{NAVY}"/>'
    g += f'<path d="M150 -220 q-20 -50 30 -90 q-6 40 -10 70Z" fill="#3a2418" stroke="{NAVY}" stroke-width="6"/><path d="M-120 -170 q-60 {10 + 10 * math.sin(t * 12):.0f} -80 70" stroke="#3a2418" stroke-width="22" fill="none" stroke-linecap="round"/>'
    return g + '</g>'
def chaise(x, y, s, t):
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-170 -120 H230" stroke="{NAVY}" stroke-width="10"/><rect x="-230" y="-330" width="300" height="220" rx="30" fill="#e8b33c" stroke="{NAVY}" stroke-width="10"/><rect x="-200" y="-300" width="110" height="100" rx="12" fill="#ffe9a8" stroke="{NAVY}" stroke-width="7"/>'
    g += wheel(-160, -70, 72, t, SCAR) + wheel(40, -70, 72, t, SCAR)
    return g + '</g>'
def column(x, y0, y1, w=90):
    return f'<rect x="{x - w / 2}" y="{y0}" width="{w}" height="{y1 - y0}" fill="{STONE}" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{x - w / 2 + 18 + i * 18} {y0 + 30} V{y1 - 20}" stroke="{STONE2}" stroke-width="5"/>' for i in range(3)) + f'<rect x="{x - w / 2 - 16}" y="{y0 - 30}" width="{w + 32}" height="34" fill="{STONE}" stroke="{NAVY}" stroke-width="8"/><rect x="{x - w / 2 - 16}" y="{y1 - 4}" width="{w + 32}" height="34" fill="{STONE}" stroke="{NAVY}" stroke-width="8"/>'
def hall(t):
    s = grad("#e9dcc0", "#cdbf9f") + "".join(column(x, 300, 1300) for x in (60, 1020))
    s += f'<path d="M-200 300 H1300" stroke="{NAVY}" stroke-width="10"/><rect x="-200" y="240" width="{W + 400}" height="60" fill="{STONE}" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<rect x="-200" y="1300" width="{W + 400}" height="1000" fill="#8a6a4a"/>' + "".join(f'<path d="M{-200 + i * 160} 1300 L{-400 + i * 200} 2200" stroke="#6f5338" stroke-width="6"/>' for i in range(12)) + f'<path d="M-200 1300 H1300" stroke="{NAVY}" stroke-width="10"/>'
    return s
CH = [26.5, 26.5]
def chart(x, y, w, h, pts, k, col=GREEN, label="GOVERNMENT BONDS"):
    """pts: list of (u in 0..1, v in 0..1) drawn up to progress k (0..1)."""
    s = f'<g transform="translate({x},{y})"><rect x="-16" y="-16" width="{w + 32}" height="{h + 32}" rx="18" fill="#203a30" stroke="{WOOD}" stroke-width="22"/><rect x="-16" y="-16" width="{w + 32}" height="{h + 32}" rx="18" fill="none" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(f'<path d="M0 {h * j / 4:.0f} H{w}" stroke="#3d5a4c" stroke-width="4"/>' for j in range(1, 4)) + f'<text x="20" y="54" font-family="Poppins" font-weight="700" font-size="40" fill="#e8f0e0">{label}</text>'
    if k > 0 and len(pts) > 1:
        tot = len(pts) - 1; kk = cl(k) * tot; i = int(min(kk, tot - 1e-6)); f = kk - i
        vis = pts[:i + 1] + [(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)]
        d = " ".join(f"{'M' if j == 0 else 'L'}{u * w:.0f} {h - v * h:.0f}" for j, (u, v) in enumerate(vis))
        s += f'<path d="{d}" stroke="{NAVY}" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" stroke="#fff6c8" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        u, v = vis[-1]; s += f'<circle cx="{u * w:.0f}" cy="{h - v * h:.0f}" r="20" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/>'
    return s + '</g>'
def paper(x, y, s, rot, lines_, k, title=None, col=PAPER):
    if k <= 0: return ""
    g = f'<g transform="translate({x},{y}) rotate({rot}) scale({s * back(k / .12):.3f})"><rect x="-230" y="-300" width="460" height="600" rx="12" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if title: g += f'<text x="0" y="-210" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="52" fill="{NAVY}">{title}</text>'
    g += "".join(f'<path d="M-170 {-130 + j * 62} H{170 - (j % 3) * 50}" stroke="#b8a982" stroke-width="12" stroke-linecap="round"/>' for j in range(lines_))
    return g + '</g>'
def coins(x, y, n, t=0., s=1.):
    return f'<g transform="translate({x},{y}) scale({s})">' + "".join(f'<ellipse cx="{(i % 5) * 54 - 108 + (i // 5) * 27}" cy="{-(i // 5) * 26}" rx="40" ry="16" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>' for i in range(n)) + '</g>'
def moneybag(x, y, s, k, lab="£"):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({s * back(k / .12):.3f})"><path d="M-40 -170 L40 -170 L22 -130 Q130 -90 120 10 Q110 70 0 70 Q-110 70 -120 10 Q-130 -90 -22 -130Z" fill="#c9a26a" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-44 -132 H44" stroke="{NAVY}" stroke-width="10"/><text y="40" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="120" fill="{NAVY}">{lab}</text></g>'
def bars(op=1.): return f'<g opacity="{op}">' + "".join(f'<rect x="{-40 + i * 140}" y="-200" width="34" height="2400" fill="#5a5f74" stroke="{NAVY}" stroke-width="7"/>' for i in range(9)) + f'<rect x="-200" y="560" width="{W + 400}" height="30" fill="#5a5f74" stroke="{NAVY}" stroke-width="7"/></g>'
def flagw(x, y, t, s=1.):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M0 0 V-260" stroke="{NAVY}" stroke-width="10"/><path d="M0 -260 q50 {-18 + 12 * math.sin(t * 7):.0f} 110 0 v80 q-60 {18 - 12 * math.sin(t * 7):.0f} -110 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/></g>'
def bicorne(x, y, s, rot=0., col="#1b1b26"):
    return f'<g transform="translate({x},{y}) rotate({rot:.1f}) scale({s})"><path d="M-170 0 Q-120 -150 0 -150 Q120 -150 170 0 Q0 -40 -170 0Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><circle cx="0" cy="-96" r="24" fill="#3b5bb0" stroke="{NAVY}" stroke-width="5"/><circle cx="0" cy="-96" r="12" fill="#fff"/></g>'
def crown(x, y, s, k):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({s * back(k / .12):.3f})"><path d="M-110 40 L-120 -70 L-55 -10 L0 -100 L55 -10 L120 -70 L110 40Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-112" y="34" width="224" height="40" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<circle cx="{cx}" cy="54" r="11" fill="{SCAR}"/>' for cx in (-60, 0, 60)) + '</g>'
def cloud(x, y, s=1.): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity=".92"><circle cx="-70" cy="10" r="50" fill="#fff"/><circle cx="0" cy="-20" r="72" fill="#fff"/><circle cx="80" cy="12" r="54" fill="#fff"/><rect x="-110" y="14" width="230" height="50" rx="25" fill="#fff"/></g>'
# ---------- characters (1860s gents + workers; thick outline, round head — same family as person()) ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "hips": (38, -38), "wave": (14, -150), "both": (50, -62)}
KINDS = {"off": ("#c8202e", "#efeadb", "#4a2f1e", "bicorne"), "roy": ("#f4f1e8", "#3b5bb0", "#5a3a26", "bicorne"), "navy": ("#1f2f6b", "#efeadb", "#6a4a2e", "bicorne"),
         "keep": ("#7a6a4a", "#4a4a5e", "#8a8a8a", "cap"), "bro1": ("#2f5f8f", "#2b2f45", "#4a2f1e", "hat"), "bro2": ("#3f7a5a", "#3d3d55", "#5a3a26", "hat"), "bro3": ("#7a2f3a", "#3d3d55", "#b9b9c4", "hat")}
def gent(x, y, s=1., t=0., kind="bro1", mood="ok", flip=False, arm="down", rot=0., prop=None):
    col, col2, hair, hd = KINDS[kind]; cap = hd == "cap"
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110)"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    if not cap: g += f'<path d="M-82 -170 L-100 -44 L-22 -62 L0 -120 L22 -62 L100 -44 L82 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if cap: g += f'<path d="M-44 -296 V-150 M44 -296 V-150" stroke="#6b4a2a" stroke-width="12"/>'
    else: g += f'<path d="M-40 -300 L0 -190 L40 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-30 -282 L0 -268 L30 -282 L30 -252 L0 -266 L-30 -252Z" fill="{"#c8323c" if kind == "bro1" else "#2a2f4a"}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' + "".join(f'<circle cx="0" cy="{-170 + i * 30}" r="7" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(2))
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    def one(sg, ar): return f'<g transform="translate({sg * 86},-270) rotate({ar:.1f})"><rect x="-17" y="-14" width="34" height="104" rx="17" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += one(-1, la) + one(1, ra)
    if hd == "bicorne": g += f'<path d="M-104 -298 h52 l-6 24 h-40Z M52 -298 h52 l-6 24 h-40Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/><path d="M-70 -296 L60 -110" stroke="#fff" stroke-width="16"/>' 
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
    elif hd == "bicorne": g += bicorne(0, -440, .78, 0, "#1b1b26")
    else: g += f'<rect x="-80" y="-626" width="160" height="176" rx="12" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/><rect x="-80" y="-500" width="160" height="30" fill="{GOLD if kind == "bro1" else "#8a93a8"}" stroke="{NAVY}" stroke-width="6"/><ellipse cx="0" cy="-455" rx="126" ry="24" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
BOND = [(0, .18), (.22, .2), (.38, .78), (.5, .9), (.62, .62), (.72, .5)]          # morning soar, mid-morning slip
BOND2 = BOND + [(.82, .92), (.9, .96)]                                               # royalists: up again
BOND3 = BOND2 + [(1., .14)]                                                          # afternoon: crash
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        G = 1440; kn = lk - e[0]
        s += grad(INDIGO, NIGHT) + stars() + moon(860, 520, 64) + inn(540, G, .86, t, max(0, (t % .55) / .55 * 3) if kn > 0 and lk < e[1] + .1 else 0) + lantern(372, 1150, t, .8) + cobbles(G) + rain(t)
        arm = "point" if int(t * 5) % 2 == 0 else "hold"
        s += gent(720, 1600, .92, t, "off", "shock", flip=True, arm=arm) + "".join(f'<path d="M{690 + i * 26} {1240 + ((t * 300 + i * 40) % 160):.0f} v18" stroke="#bcd3ff" stroke-width="7" stroke-linecap="round"/>' for i in range(4))
        if kn > 0 and lk < e[1]: s += burst("BANG!", 300, 1060, kn % .18 if kn > 0 else 0, 120, AMBER, 70, -10)
        s += txt("HE SHOUTED:", 540, 250, 100, "#fff", 24) + txt("NAPOLEON", 540, 372, 120, GOLD, 26) + txt("IS DEAD!", 540, 492, 120, GOLD, 26)
        s += stamp("1 A.M.", 860, 680, lk - e[0], 8, 70, "#e23b3b") + stamp("TRUE STORY", 300, 690, lk - e[1], -6, 64, "#e23b3b")
    elif n == "doubt":
        s += grad("#22306a", "#3a4d8f") + stars(9) + sea(1060, t, "#203f6a") + f'<path d="M-200 1060 Q300 1020 600 1070 T1300 1050" stroke="{NAVY}" stroke-width="8" fill="none"/>'
        s += f'<rect x="-200" y="1250" width="{W + 400}" height="900" fill="#4b4f63"/><rect x="-200" y="1250" width="{W + 400}" height="14" fill="{NAVY}" opacity=".4"/>'
        s += f'<g opacity=".9"><path d="M820 1060 L860 980 L1300 980 L1300 1060Z" fill="#c9c1ad" stroke="{NAVY}" stroke-width="7"/></g>' + txt("FRANCE", 930, 950, 46, CREAM, 12)
        s += gent(330, 1600, 1., t, "keep", "shock" if lk > e[1] else "ugh", arm="hold") + lantern(470, 1210, t, .55)
        s += gent(790, 1600, .9, t, "off", "grin", flip=True, arm="wave")
        s += badge("A LITTLE PORT TOWN", 540, 290, lk - e[0], "#fff", 62) + stamp("NO WAY TO CHECK", 540, 560, lk - e[1], -6, 76, "#e23b3b")
    elif n == "war":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#8fc7e0", "#e7f2f5") + sea(700, t, "#3f7fb0", 8)
        s += f'<path d="M-200 700 L-200 1500 L180 1500 Q260 1300 230 1120 Q320 1000 260 860 Q300 760 240 700Z" fill="{GRASS}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>' + txt("BRITAIN", 118, 1060, 46, "#fff", 12)
        s += f'<path d="M1300 700 L760 700 Q820 820 780 960 Q860 1100 820 1260 Q900 1400 860 1500 L1300 1500Z" fill="#d8b56a" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>' + txt("FRANCE", 950, 1140, 46, "#fff", 12)
        s += f'<rect x="-200" y="1500" width="{W + 400}" height="800" fill="#2e4f78"/>'
        if k1 > 0:
            a = 20 * math.sin(t * 9)
            s += f'<g transform="translate(520,1080) scale({back(k1 / .12):.3f})"><g transform="rotate({45 + a:.1f})"><rect x="-14" y="-230" width="28" height="330" rx="8" fill="#dfe3ee" stroke="{NAVY}" stroke-width="7"/><rect x="-60" y="96" width="120" height="26" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/></g><g transform="rotate({-45 - a:.1f})"><rect x="-14" y="-230" width="28" height="330" rx="8" fill="#dfe3ee" stroke="{NAVY}" stroke-width="7"/><rect x="-60" y="96" width="120" height="26" rx="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/></g></g>'
            s += burst("WAR!", 520, 760, k1, 130, SCAR, 70, -6)
        s += badge("FEBRUARY 1814", 540, 290, lk - e[0], "#fff", 70) + badge("AT WAR FOR YEARS", 540, 470, k2, GOLD, 58)
    elif n == "claim":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#3a2a5a", "#7a4a6a") + f'<circle cx="540" cy="900" r="420" fill="{AMBER}" opacity=".18"/>' + f'<rect x="-200" y="1420" width="{W + 400}" height="900" fill="{WOOD2}"/><rect x="-200" y="1420" width="{W + 400}" height="24" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/>'
        s += gent(300, 1640, 1.02, t, "off", "smirk", arm="point")
        if k1 > 0:
            fall = ease(k1 / .25); s += bicorne(800, 760 + 520 * fall, .9, 200 * fall) + (stamp("KILLED?", 790, 650, k1 - .12, 8, 80, "#e23b3b") if k1 > .12 else "")
        s += crown(800, 1100 - 60 * ease(k2 / .2), 1.1, k2)
        if k2 > 0: s += badge("KINGS BACK", 800, 930, k2, GOLD, 56)
        s += badge("“COLONEL DU BOURG”", 540, 290, lk - e[0], "#fff", 60)
    elif n == "signal":
        prog = cl((lk - e[0]) / (e[3] - e[0] + .05))
        s += grad("#9fd3e8", "#f3efd8") + cloud((t * 22 + 300) % 1500 - 200, 560, .9) if "cloud" in globals() else grad("#9fd3e8", "#f3efd8")
        s += hills(1480, (GRASS, GRASS2), 3)
        T = [(150, 1330, .55), (430, 1180, .5), (700, 1290, .5), (960, 1160, .46)]
        for i, (x, y, sc) in enumerate(T): s += tower(x, y, sc, prog * 4 - i, t)
        s += london(960, 1000, .7)
        for i in range(3):
            kk = prog * 4 - i - .5
            if 0 < kk < 1.4:
                x0, y0, _ = T[i]; x1, y1, _ = T[i + 1]; f = cl(kk)
                xm = x0 + (x1 - x0) * f; ym = (y0 - 300) + ((y1 - 300) - (y0 - 300)) * f - 90 * math.sin(math.pi * f)
                s += "".join(f'<circle cx="{xm:.0f}" cy="{ym:.0f}" r="{r}" fill="none" stroke="{SCAR}" stroke-width="7" opacity="{1 - r / 90:.2f}"/>' for r in (24, 48, 72))
        s += txt("LONDON", 960, 1050, 46, "#fff", 12)
        s += badge("SEMAPHORE", 540, 290, lk - e[0], "#fff", 72) + badge("HILL TO HILL", 540, 460, lk - e[2], GOLD, 60)
    elif n == "ride":
        k1 = lk - e[1]; k2 = lk - e[2]; G = 1420; off = (t * 900) % 1400
        s += grad("#ffcf8a", "#ffeac4") + hills(1250, ("#9cc46a", "#7fae52"), 6)
        for i in range(3):
            x = 1500 - ((t * 500 + i * 520) % 1700)
            s += f'<g transform="translate({x:.0f},{G})"><rect x="-150" y="-300" width="300" height="300" fill="#e9dcc0" stroke="{NAVY}" stroke-width="8"/><path d="M-180 -300 L0 -400 L180 -300Z" fill="#8a4f3a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="-40" y="-150" width="80" height="150" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/><text y="-210" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="40" fill="{NAVY}">INN</text></g>'
        s += f'<rect x="-200" y="{G}" width="{W + 400}" height="900" fill="#c9a26a"/><rect x="-200" y="{G}" width="{W + 400}" height="18" fill="{NAVY}" opacity=".35"/>' + "".join(f'<path d="M{(i * 260 - t * 900) % 1500 - 200:.0f} {G + 120} h120" stroke="#e0c08a" stroke-width="14" stroke-linecap="round"/>' for i in range(7))
        bob = 8 * math.sin(t * 16)
        s += chaise(420, G + 70 + bob * .5, 1.0, t) + horse(800, G + 70 + bob, .95, t) + gent(330, G - 150 + bob * .5, .55, t, "off", "grin", arm="wave")
        if k1 > 0: s += badge("\u201cNAPOLEON IS DEAD!\u201d", 540, 820, k1, "#fff", 58, SCAR)
        s += badge("TO LONDON!", 540, 290, lk - e[0], "#fff", 72) + badge("EVERY INN ON THE ROAD", 540, 470, k2, GOLD, 52)
    elif n == "exchange":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += hall(t) + chart(150, 420, 780, 560, BOND, .6 * ease(k1 / .25) + .4 * ease(k2 / .2) if k1 > 0 else 0)
        up = k1 > 0 and k2 < 0
        for i, x in enumerate((200, 440, 660, 880)):
            s += gent(x, 1640, .62, t, ("bro1", "bro2", "bro3", "bro1")[i], "grin" if up else ("ugh" if k2 > 0 else "ok"), flip=i % 2 == 1, arm="up" if up else ("hips" if k2 > 0 else "down"))
        s += badge("STOCK EXCHANGE", 540, 290, lk - e[0], "#fff", 66)
        s += burst("SOARED!", 800, 600, k1 if k2 < 0 else 0, 160, GREEN, 64, 8) + stamp("NO PROOF...", 540, 1120, k2, -6, 80, "#e23b3b")
    elif n == "royal":
        k1 = lk - e[1]; k2 = lk - e[2]; G = 1460
        s += grad("#bfe0ee", "#fbf2dc") + "".join(f'<rect x="{-150 + i * 260}" y="{560 + (i * 53) % 140}" width="240" height="{G - 560 - (i * 53) % 140}" fill="{("#d9c9a6", "#c4b08a", "#e3d6b8")[i % 3]}" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<rect x="{-120 + i * 260 + c * 90}" y="{640 + (i * 53) % 140 + r * 150}" width="56" height="90" rx="6" fill="#bfe6f2" stroke="{NAVY}" stroke-width="5"/>' for c in range(2) for r in range(3)) for i in range(6))
        s += cobbles(G, "#9a9484")
        for i, x in enumerate((230, 540, 850)):
            hop = 22 * abs(math.sin(t * 7 + i))
            s += flagw(x + 90, 1240 - hop, t + i, .9) + gent(x, 1640 - hop, .74, t, "roy", "grin", flip=i == 2, arm="up")
        s += badge("FRENCH ROYALISTS?", 540, 290, lk - e[0], "#fff", 62) + badge("CELEBRATING", 540, 450, k1, GOLD, 60)
        if k2 > 0: s += f'<g transform="translate(540,780) scale(.6)">' + chart(-390, -280, 780, 560, BOND2, .75 + .25 * ease(k2 / .15)) + '</g>' + burst("UP AGAIN!", 860, 640, k2, 150, GREEN, 54, 8)
    elif n == "false":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += hall(t) + chart(150, 420, 780, 560, BOND3, (7 / 8) + (1 / 8) * ease(k1 / .2) if k1 > 0 else 7 / 8)
        s += paper(540, 1180, .8, -3, 3, lk - e[0], "OFFICIAL")
        s += stamp("FALSE!", 540, 1220, k1, -10, 130, "#e23b3b")
        for i, x in enumerate((180, 900)): s += gent(x, 1660, .62, t, ("bro2", "bro3")[i], "shock" if k1 > 0 else "ok", flip=i == 1, arm="up" if k1 > 0 else "down")
        s += badge("THAT AFTERNOON", 540, 290, lk - e[0] if k2 < 0 else 0, "#fff", 66) + badge("NAPOLEON: ALIVE", 540, 290, k2, GOLD, 66)
    elif n == "ledger":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#2a1e2e", "#4a2e3e") + f'<circle cx="540" cy="1080" r="460" fill="{AMBER}" opacity=".16"/><rect x="-200" y="1250" width="{W + 400}" height="900" fill="{WOOD2}"/><rect x="-200" y="1250" width="{W + 400}" height="30" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/>'
        if k1 < 0: s += gent(540, 1560, 1.0, t, "off", "smirk", arm="hips") + stamp("NOT A MESSENGER", 540, 640, lk - e[0], -6, 70, "#e23b3b")
        else:
            s += "".join(gent(x, 1640, .72, t, k, "smirk", flip=x > 540, arm="hold") for x, k in ((200, "bro2"), (540, "bro3"), (880, "bro1")))
            s += paper(540, 940, .52, 0, 4, k1, "BUY", "#efe2bf") + lantern(880, 700, t, .7)
            s += badge("A WEEK EARLIER", 540, 290, k1, "#fff", 66) + stamp("QUIETLY BOUGHT", 540, 520, k2, -6, 70, GREEN)
    elif n == "sell":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += hall(t) + chart(150, 420, 780, 560, BOND2, 1.)
        for j in range(4):
            kk = k1 - j * .05
            if kk > 0: s += stamp("SELL!", (300, 760, 420, 690)[j], (600, 680, 820, 920)[j], kk, (-12, 10, -4, 14)[j], 60, SCAR)
        s += moneybag(540, 1280, 1.1, k2) + (coins(540, 1370, 12, t, 1.1) if k2 > 0 else "")
        num = 1.1 if k2 > .1 else 1.1 * ease(k2 / .1)
        s += badge("PRICES UP", 540, 290, lk - e[0], "#fff", 66)
        if k2 > 0: s += txt(f"£{num:.1f} MILLION+", 540, 1560, 96, GOLD, 24)
    elif n == "court":
        k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#5a5f74", "#2e3247") + f'<rect x="-200" y="1440" width="{W + 400}" height="900" fill="#3d3a46"/>'
        if k2 < 0:
            s += "".join(gent(150 + i * 156, 1600, .46, t, ("bro1", "bro2", "bro3", "navy", "bro2", "off")[i], "ugh", arm="down") for i in range(6))
            s += bars(cl(k1 / .1)) + badge("6 MEN TRIED", 540, 290, lk - e[0], "#fff", 66) + stamp("12 MONTHS", 540, 620, k1, -6, 110, "#e23b3b")
        else:
            s += gent(540, 1620, 1.05, t, "navy", "ugh" if k3 < 0 else "ok", arm="hips" if k3 < 0 else "point") + bars(.5)
            s += badge("LORD COCHRANE", 540, 290, k2, "#fff", 66) + badge("NAVAL HERO", 540, 450, k2 - .03, GOLD, 56) + burst("INNOCENT!", 820, 690, k3, 190, "#3b5bb0", 56, 8)
    elif n == "payoff":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#2a1e2e", "#5a3a3e") + f'<circle cx="540" cy="980" r="520" fill="{AMBER}" opacity=".2"/><rect x="-200" y="1360" width="{W + 400}" height="900" fill="{WOOD2}"/><rect x="-200" y="1360" width="{W + 400}" height="30" fill="{WOOD}" stroke="{NAVY}" stroke-width="8"/>'
        s += f'<g transform="translate(540,620)"><circle r="18" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/><path d="M0 0 L-150 120 L-150 560 L150 560 L150 120Z" fill="{SCAR}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><path d="M-40 120 L0 260 L40 120" stroke="{GOLD}" stroke-width="10" fill="none"/>' + "".join(f'<circle cx="0" cy="{300 + j * 70}" r="12" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for j in range(4)) + f'<path d="M-150 120 L-215 170 L-215 520 L-160 520 L-150 200Z M150 120 L215 170 L215 520 L160 520 L150 200Z" fill="{SCAR2}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-215 470 H-160 M215 470 H160" stroke="{GOLD}" stroke-width="12"/><path d="M-150 120 L-200 140 L-196 176 L-150 160Z M150 120 L200 140 L196 176 L150 160Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/><path d="M-120 60 Q0 -40 120 60" stroke="{WOOD}" stroke-width="16" fill="none"/></g>'
        s += "".join(f'<path d="M{430 + i * 70} {1190 + ((t * 260 + i * 50) % 170):.0f} v16" stroke="#bcd3ff" stroke-width="7" stroke-linecap="round"/>' for i in range(4))
        s += candle(860, 1360, t) if "candle" in globals() else lantern(860, 1260, t, .8)
        if k1 > 0: s += coins(300, 1460, 15, t, 1.15) + moneybag(250, 1330, .8, k1)
        s += badge("NAPOLEON: ALIVE", 540, 290, lk - e[0] if k1 < 0 else 0, "#fff", 66) + badge("FOR ONE MORNING...", 540, 290, k1, "#fff", 62) + burst("A FORTUNE!", 540, 500, k2, 230, GOLD, 74, -4)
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1814)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def bass(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x)
        return (w * np.minimum(1, x / .01) * np.exp(-x * 4) * vol).astype(np.float32)
    def harpsi(f, d, vol):  # bright plucked keyboard: odd+even partials, fast decay
        m = int(d * SR); x = np.arange(m) / SR; w = sum(np.sin(2 * np.pi * f * h * x) * (.8 ** h) for h in range(1, 9))
        return (w * np.minimum(1, x / .002) * np.exp(-x * 7) * vol).astype(np.float32)
    def snare(vol):
        m = int(.16 * SR); x = np.arange(m) / SR; return ((rng.standard_normal(m) * .7 + np.sin(2 * np.pi * 190 * x) * .4) * np.exp(-x * 30) * vol).astype(np.float32)
    # Regency intrigue march: A minor, 4/4 at 112 bpm, bass + harpsichord-like arpeggios + side drum (new key / meter / timbre)
    beat = 60 / 112
    prog = [(110.0, (220.0, 261.6, 329.6)), (87.3, (220.0, 261.6, 349.2)), (98.0, (196.0, 246.9, 293.7)), (82.4, (207.7, 246.9, 329.6))]
    mel = [440.0, 523.3, 659.3, 523.3, 440.0, 349.2, 440.0, 523.3, 392.0, 493.9, 587.3, 493.9, 415.3, 493.9, 659.3, 0]
    gain_from = lines[9]["s0"]; tt = 0; b = 0
    while tt < DUR:
        root, ch = prog[(b // 4) % 4]; pos = b % 4; g = 1.0 + .45 * cl((tt - gain_from) / 1.5)
        if pos in (0, 2): add(mix, bass(root, beat * 1.6, .32 * g), tt)
        if pos in (1, 3): add(mix, snare(.07 * g), tt); add(mix, snare(.035 * g), tt + beat * .75)
        for j in range(2):
            f = mel[(b * 2 + j) % len(mel)]
            if f: add(mix, harpsi(f, beat * .6, .05 * g), tt + j * beat / 2)
        if pos == 0:
            for q, f in enumerate(ch): add(mix, harpsi(f, beat, .025 * g), tt + q * .03)
        tt += beat; b += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.26 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (170 * np.exp(-x * 10) + 50) * x) * np.exp(-x * 13) * .7 + rng.standard_normal(m) * np.exp(-x * 45) * .2; add(sfx, th.astype(np.float32), it)
    hk = lines[0]
    for c in range(5):  # door knocks under the hook
        m = int(.09 * SR); x = np.arange(m) / SR; kn = (np.sin(2 * np.pi * 120 * x) * .8 + rng.standard_normal(m) * .3) * np.exp(-x * 60); add(sfx, kn.astype(np.float32), hk["start"] + .05 + c * .55 * (hk["end"] - hk["start"]) / 3)
    for l in lines[1:]:
        m = int(.22 * SR); x = np.arange(m) / m; wh = np.convolve(rng.standard_normal(m), np.ones(12) / 12, "same") * np.sin(np.pi * x) ** 2 * .5; add(sfx, wh.astype(np.float32), l["s0"] - .1)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .5 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .55; out = np.tanh(out * 1.5) * .8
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
