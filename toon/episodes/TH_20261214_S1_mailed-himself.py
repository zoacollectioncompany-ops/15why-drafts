#!/usr/bin/env python3
"""TH_20261214_S1 — W. Reginald Bray, the London accountant who read the Post Office Guide and had himself delivered by the Royal Mail (1900).
story_standard_v4: hook = person + odd act + object, "You see," twice, answer at the end, no CTA / question / loop.
Usage: python3 TH_20261214_S1_mailed-himself.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261214_S1_mailed-himself"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.32, "en-us"; SPD = {"hook": 1.42}
# (scene, beat, caption text)
LINES = [
 ("hook",     "hook",       "A London accountant walked into a post office and mailed himself home."),
 ("doubt",    "doubt",      "It sounds like a joke. It was an experiment."),
 ("guide",    "stakes",     "You see, in 1898, Reginald Bray bought a copy of the Post Office Guide, the rule book of Britain's Royal Mail."),
 ("rules",    "stakes",     "It listed every rule and every price for sending the mail. And Reginald decided to test its limits."),
 ("objects",  "escalation", "He mailed a bowler hat with no wrapping. Then a bicycle pump. Then a rabbit's skull."),
 ("turnip",   "escalation", "He even carved an address straight into a turnip. And the postmen kept delivering."),
 ("creature", "escalation", "Then he found the strangest rule in the book. Living creatures could travel by post. Anything bigger than a bee, and smaller than an elephant."),
 ("dog",      "escalation", "So he mailed his dog. An Irish terrier. And the dog was delivered, safe and sound."),
 ("turn",     "turn",       "And in 1900, Reginald went one step further. He asked the Royal Mail to deliver him."),
 ("reveal",   "reveal",     "You see, a man is a living creature too. Bigger than a bee. Smaller than an elephant. So the rule book covered him."),
 ("door",     "payoff",     "A messenger escorted him, bicycle and all, and delivered him to his father's front door."),
 ("end",      "payoff",     "He did it again in 1903. And again in 1932. In his lifetime, he mailed about 30,000 strange things. But the strangest was himself."),
]
EV = {"hook": [.1, .62], "doubt": [.06, .55], "guide": [.05, .3, .6, .85], "rules": [.05, .3, .62, .86], "objects": [.06, .36, .52, .76],
      "turnip": [.05, .32, .62, .86], "creature": [.05, .34, .52, .68, .86], "dog": [.05, .28, .55, .84], "turn": [.05, .3, .6, .84],
      "reveal": [.05, .36, .5, .66, .86], "door": [.05, .3, .5, .78], "end": [.04, .2, .34, .56, .78, .93]}
SAY = {"guide": "You see, in eighteen ninety-eight, Reginald Bray bought a copy of the Post Office Guide, the rule book of Britain's Royal Mail.",
       "turn": "And in nineteen hundred, Reginald went one step further. He asked the Royal Mail to deliver him.",
       "end": "He did it again in nineteen oh three. And again in nineteen thirty-two. In his lifetime, he mailed about thirty thousand strange things. But the strangest, was himself."}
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
KS = 1.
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
    k = k * KS
    w = len(s) * size * .66 + 80; sc = back(k / .12)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-58" width="{w:.0f}" height="104" rx="52" fill="{fill}" stroke="{NAVY}" stroke-width="9"/><text y="20" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{tc}">{s}</text></g>'
def stamp(s, x, y, k, rot=-12, size=150, col="#e23b3b"):
    if k <= 0: return ""
    k = k * KS
    sc = slam(k); w = len(s) * size * .68 + 70
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})" opacity="{cl(k / .05):.2f}"><rect x="{-w/2:.0f}" y="{-size * .72:.0f}" width="{w:.0f}" height="{size * 1.3:.0f}" rx="24" fill="#fff" fill-opacity=".9" stroke="{col}" stroke-width="18"/><text y="{size * .3:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{col}">{s}</text></g>'
def burst(s, x, y, k, r=170, fill="#ff5d5d", size=88, rot=-8):
    if k <= 0: return ""
    k = k * KS
    sc = back(k / .1); pts = " ".join(f"{math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .74):.0f},{math.sin(i * math.pi / 9) * (r * .62 if i % 2 == 0 else r * .46):.0f}" for i in range(18))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="{size * .34:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#fff" stroke="{NAVY}" stroke-width="5" paint-order="stroke">{s}</text></g>'
def grad(c1, c2): return f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
# ---------- palette (new: "Edwardian post" — pillar-box red, uniform navy, sage wall, parcel cream, London brick) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; PBRED = "#d7262b"; PBRED2 = "#a81b22"; SAGE = "#bcd3bf"; SAGE2 = "#9cbba3"; WOOD = "#b9793f"; WOOD2 = "#8a5528"; BRICK = "#b5654a"; BRICK2 = "#96503a"
TEAL = "#1f8a8a"; MAROON = "#8c2f39"; PAVE = "#c9c2b4"; UNI = "#27346b"; PAPERC = "#fffaf0"; TURN = "#c66bb0"; LEAF = "#4f9a4a"; FUR = "#c0703a"; ELE = "#9aa3b5"
def cloud(x, y, s=1.): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity=".92"><circle cx="-70" cy="10" r="50" fill="#fff"/><circle cx="0" cy="-20" r="72" fill="#fff"/><circle cx="80" cy="12" r="54" fill="#fff"/><rect x="-110" y="14" width="230" height="50" rx="25" fill="#fff"/></g>'
def floor(G, col=PAVE): return f'<rect x="-200" y="{G}" width="{W + 400}" height="1000" fill="{col}"/><rect x="-200" y="{G}" width="{W + 400}" height="18" fill="{NAVY}" opacity=".3"/>'
def rowhouses(G, h0=420, var=130, cols=("#b5654a", "#c98a5c", "#a9765e", "#b86a6a", "#d2a77a", "#9a6a58")):
    s = ""; x = -40; i = 0
    while x < 1120:
        w = 190 + (i * 37) % 60; h = h0 + (i * 71) % var; c = cols[i % len(cols)]
        s += f'<rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/><path d="M{x - 8} {G - h} L{x + w / 2} {G - h - 90} L{x + w + 8} {G - h}Z" fill="#5a4a5a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><rect x="{x + w - 60}" y="{G - h - 120}" width="34" height="80" fill="{BRICK2}" stroke="{NAVY}" stroke-width="6"/>'
        for r in range(int((h - 30) // 130)):
            for cx in range(2): s += f'<rect x="{x + 28 + cx * (w - 102)}" y="{G - h + 40 + r * 130}" width="46" height="74" rx="6" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/>'
        x += w; i += 1
    return s
def street(t, G=1440): return grad("#a9d8e8", "#f6ead0") + cloud((t * 18 + 160) % 1500 - 200, 420, .7) + cloud((t * 11 + 900) % 1500 - 200, 560, .5) + rowhouses(G, 520, 150) + floor(G) + "".join(f'<path d="M{i * 190 - 80} {G + 40} h110" stroke="#aaa294" stroke-width="7" stroke-linecap="round"/>' for i in range(8))
def paper(x, y, w, h, k, rot=-4., col=PAPERC):
    if k <= 0: return ""
    k = k * KS
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({back(k / .12):.3f})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="14" fill="{col}" stroke="{NAVY}" stroke-width="10"/>'
def pop(k, d=.12): return 0 if k <= 0 else back(k * KS / d)
def tag(x, y, s=1., rot=0., word="HOME"):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})"><path d="M-70 -36 H46 L78 0 L46 36 H-70Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><circle cx="52" cy="0" r="8" fill="{NAVY}"/><text x="-14" y="13" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="36" fill="{MAROON}">{word}</text></g>'
def pstamp(x, y, s=1., rot=6.): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot}) scale({s})"><rect x="-30" y="-36" width="60" height="72" fill="#fff" stroke="{NAVY}" stroke-width="5" stroke-dasharray="7 4"/><rect x="-21" y="-27" width="42" height="54" fill="{PBRED}"/><circle cy="-4" r="13" fill="{CREAM}"/></g>'
def postbox(x, yb, s=1., wob=0.):
    g = f'<g transform="translate({x:.1f},{yb:.1f}) rotate({wob:.1f}) scale({s})"><rect x="-128" y="-60" width="256" height="64" rx="12" fill="#2b2f45" stroke="{NAVY}" stroke-width="10"/><rect x="-110" y="-470" width="220" height="420" fill="{PBRED}" stroke="{NAVY}" stroke-width="11"/><rect x="-110" y="-470" width="52" height="420" fill="{PBRED2}" opacity=".55"/>'
    g += f'<path d="M-132 -470 Q-120 -560 0 -572 Q120 -560 132 -470Z" fill="{PBRED}" stroke="{NAVY}" stroke-width="11" stroke-linejoin="round"/><rect x="-140" y="-486" width="280" height="34" rx="12" fill="{PBRED2}" stroke="{NAVY}" stroke-width="9"/>'
    g += f'<rect x="-76" y="-420" width="152" height="34" rx="8" fill="#1a1622" stroke="{NAVY}" stroke-width="7"/><rect x="-62" y="-350" width="124" height="96" rx="8" fill="{CREAM}" stroke="{NAVY}" stroke-width="7"/><path d="M-40 -322 h80 M-40 -300 h80 M-40 -278 h54" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>'
    return g + f'<text y="-170" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="46" fill="{GOLD}">POST</text></g>'
def bike(x, y, s=1., t=0., roll=0.):
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
    for wx in (-130, 130):
        g += f'<g transform="translate({wx},-92) rotate({roll:.0f})"><circle r="92" fill="none" stroke="{NAVY}" stroke-width="16"/><circle r="92" fill="none" stroke="#4a4a5e" stroke-width="7"/>' + "".join(f'<path d="M0 0 L{92 * math.cos(i * math.pi / 4):.0f} {92 * math.sin(i * math.pi / 4):.0f}" stroke="#8a93a8" stroke-width="4"/>' for i in range(8)) + f'<circle r="12" fill="{NAVY}"/></g>'
    g += f'<path d="M-130 -92 L-40 -230 L90 -230 L20 -92 L-130 -92 M-40 -230 L20 -92 M90 -230 L130 -92 M90 -230 L76 -276" stroke="{NAVY}" stroke-width="20" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="M-130 -92 L-40 -230 L90 -230 L20 -92 L-130 -92 M-40 -230 L20 -92 M90 -230 L130 -92 M90 -230 L76 -276" stroke="{TEAL}" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
    return g + f'<path d="M46 -284 H112" stroke="{NAVY}" stroke-width="16" stroke-linecap="round"/><path d="M-78 -244 H-10" stroke="{NAVY}" stroke-width="24" stroke-linecap="round"/><path d="M-40 -230 V-244" stroke="{NAVY}" stroke-width="12"/><circle cx="20" cy="-92" r="20" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/></g>'
def bowler(x, y, s=1., rot=0.): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})"><path d="M-78 0 Q-84 -112 0 -116 Q84 -112 78 0Z" fill="#2b2f45" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-78" y="-24" width="156" height="22" fill="#8a93a8" stroke="{NAVY}" stroke-width="5"/><path d="M-124 2 Q0 30 124 2" stroke="{NAVY}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-124 2 Q0 30 124 2" stroke="#2b2f45" stroke-width="12" fill="none" stroke-linecap="round"/></g>'
def pump(x, y, s=1., rot=0.): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})"><rect x="-120" y="-20" width="190" height="40" rx="12" fill="#cfd6e0" stroke="{NAVY}" stroke-width="8"/><rect x="70" y="-7" width="80" height="14" fill="#8a93a8" stroke="{NAVY}" stroke-width="6"/><rect x="146" y="-34" width="18" height="68" rx="8" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/><rect x="-150" y="-10" width="34" height="20" rx="6" fill="#2b2f45" stroke="{NAVY}" stroke-width="6"/></g>'
def skull(x, y, s=1., rot=0.):
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})"><path d="M-96 -20 Q-104 -96 -30 -100 Q60 -106 104 -50 Q134 -14 110 22 Q84 44 40 38 L-40 40 Q-90 36 -96 -20Z" fill="#f4efe2" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    return g + f'<circle cx="-30" cy="-36" r="26" fill="{NAVY}"/><path d="M70 -4 l22 14 M96 24 v24 M76 30 v22" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><path d="M-66 -96 Q-110 -190 -60 -214 Q-30 -150 -34 -100Z" fill="#f4efe2" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/></g>'
def turnip(x, y, s=1., rot=0., carve=0., stp=0.):
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})">' + "".join(f'<path d="M0 -150 Q{sg * 40} -260 {sg * 96} -300 Q{sg * 60} -210 {sg * 14} -146Z" fill="{LEAF}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>' for sg in (-1, 0.1, 1))
    g += f'<path d="M0 -160 Q170 -160 176 -20 Q176 110 30 170 Q0 220 -8 250 Q-10 220 -34 170 Q-176 110 -176 -20 Q-170 -160 0 -160Z" fill="#f6efe6" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><path d="M0 -160 Q170 -160 176 -20 Q120 -60 0 -62 Q-120 -60 -176 -20 Q-170 -160 0 -160Z" fill="{TURN}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    rows = [(-96, -8, 190), (-84, 34, 170), (-66, 76, 130), (-44, 116, 88)]
    for i, (lx, ly, ln) in enumerate(rows):
        kk = cl(carve * 4 - i)
        if kk > 0: g += f'<path d="M{lx} {ly} ' + " ".join(f'q8 -14 16 0 q8 14 16 0' for _ in range(int(ln * kk // 32) + 1)) + f'" stroke="{WOOD2}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if stp > 0: g += pstamp(104, -96, pop(stp) * 1.1, 10)
    return g + '</g>'
def bee(x, y, s=1., t=0.):
    f = 30 * math.sin(t * 60)
    g = f'<g transform="translate({x + 14 * math.sin(t * 5):.1f},{y + 16 * math.sin(t * 7.3):.1f}) scale({s})">' + "".join(f'<ellipse cx="{sg * 26}" cy="-58" rx="30" ry="50" transform="rotate({sg * (24 + f)} {sg * 10} -30)" fill="#e9f6ff" stroke="{NAVY}" stroke-width="6" opacity=".9"/>' for sg in (-1, 1))
    return g + f'<ellipse rx="76" ry="54" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/><path d="M-22 -51 V51 M16 -53 V53" stroke="{NAVY}" stroke-width="20"/><circle cx="-52" cy="-10" r="8" fill="{NAVY}"/><path d="M76 0 l30 0" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/></g>'
def elephant(x, yb, s=1., t=0.):
    tr = 8 * math.sin(t * 3)
    g = f'<g transform="translate({x:.1f},{yb:.1f}) scale({s})">' + "".join(f'<rect x="{lx}" y="-170" width="84" height="170" rx="26" fill="{ELE}" stroke="{NAVY}" stroke-width="9"/>' for lx in (-190, -90, 60, 150))
    g += f'<path d="M232 -330 q40 40 20 110" stroke="{NAVY}" stroke-width="10" fill="none" stroke-linecap="round"/><ellipse cx="20" cy="-290" rx="230" ry="170" fill="{ELE}" stroke="{NAVY}" stroke-width="10"/>'
    g += f'<path d="M-250 -330 Q-300 -200 -270 -60 Q{-262 + tr:.0f} -20 {-216 + tr:.0f} -40" stroke="{NAVY}" stroke-width="72" fill="none" stroke-linecap="round"/><path d="M-250 -330 Q-300 -200 -270 -60 Q{-262 + tr:.0f} -20 {-216 + tr:.0f} -40" stroke="{ELE}" stroke-width="54" fill="none" stroke-linecap="round"/>'
    g += f'<circle cx="-200" cy="-380" r="130" fill="{ELE}" stroke="{NAVY}" stroke-width="10"/><ellipse cx="-96" cy="-380" rx="84" ry="124" transform="rotate({6 * math.sin(t * 4):.1f} -150 -380)" fill="#b4bccb" stroke="{NAVY}" stroke-width="9"/><circle cx="-244" cy="-404" r="12" fill="{NAVY}"/><path d="M-268 -300 q-30 30 -70 26" stroke="#fff" stroke-width="18" fill="none" stroke-linecap="round"/>'
    return g + '</g>'
def terrier(x, y, s=1., t=0., flip=False, tagged=True):
    b = 6 * abs(math.sin(t * 9)); wag = 24 * math.sin(t * 22)
    g = f'<g transform="translate({x:.1f},{y - b:.1f}) scale({-s if flip else s:.3f},{s:.3f})">' + "".join(f'<rect x="{lx}" y="-70" width="26" height="{70 + (6 * math.sin(t * 9 + j) if j % 2 else -6 * math.sin(t * 9 + j)):.0f}" rx="10" fill="{FUR}" stroke="{NAVY}" stroke-width="7"/>' for j, lx in enumerate((-96, -66, 44, 74)))
    g += f'<path d="M-110 -130 L-150 -196" stroke="{NAVY}" stroke-width="24" stroke-linecap="round" transform="rotate({wag:.0f} -110 -130)"/><path d="M-110 -130 L-150 -196" stroke="{FUR}" stroke-width="12" stroke-linecap="round" transform="rotate({wag:.0f} -110 -130)"/>'
    g += f'<rect x="-124" y="-156" width="240" height="100" rx="40" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/><rect x="70" y="-236" width="120" height="96" rx="30" fill="{FUR}" stroke="{NAVY}" stroke-width="9"/><rect x="150" y="-196" width="80" height="54" rx="18" fill="#d99a66" stroke="{NAVY}" stroke-width="8"/><circle cx="226" cy="-178" r="12" fill="{NAVY}"/><circle cx="140" cy="-200" r="8" fill="{NAVY}"/><path d="M84 -232 l-6 -50 l46 30Z" fill="{WOOD2}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M168 -142 q10 26 30 16" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    if tagged: g += f'<path d="M88 -146 H170" stroke="{PBRED}" stroke-width="14"/>' + tag(120, -96, .62, 78 + 8 * math.sin(t * 9), "POST")
    return g + '</g>'
def book(x, y, k, s=1., rot=-5.):
    if k <= 0: return ""
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({pop(k) * s:.3f})"><rect x="-236" y="-316" width="500" height="640" rx="16" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/><rect x="-260" y="-330" width="500" height="640" rx="16" fill="{MAROON}" stroke="{NAVY}" stroke-width="11"/><rect x="-224" y="-294" width="428" height="568" rx="8" fill="none" stroke="{GOLD}" stroke-width="6"/>' + txt("POST OFFICE", -10, -150, 58, GOLD, 0) + txt("GUIDE", -10, -50, 104, GOLD, 0) + f'<circle cx="-10" cy="90" r="62" fill="none" stroke="{GOLD}" stroke-width="7"/><path d="M-44 70 h68 v44 h-68Z M-44 70 l34 26 l34 -26" stroke="{GOLD}" stroke-width="6" fill="none" stroke-linejoin="round"/>' + txt("RULES &amp; PRICES", -10, 226, 36, CREAM, 0) + '</g>'
def openbook(k=1., head_l="RULES", head_r="PRICES"):
    g = f'<g transform="translate(540,900) scale({pop(k) if k < .3 else 1:.3f})"><rect x="-500" y="-470" width="1000" height="960" rx="20" fill="{MAROON}" stroke="{NAVY}" stroke-width="12"/><rect x="-470" y="-450" width="462" height="910" rx="8" fill="{PAPERC}" stroke="{NAVY}" stroke-width="8"/><rect x="8" y="-450" width="462" height="910" rx="8" fill="{PAPERC}" stroke="{NAVY}" stroke-width="8"/>'
    for sx, hd in ((-239, head_l), (239, head_r)):
        g += txt(hd, sx, -350, 60, MAROON, 0) + "".join(f'<path d="M{sx - 180} {-270 + i * 62} h{360 - (i * 53) % 120}" stroke="#b9b3a3" stroke-width="12" stroke-linecap="round"/>' for i in range(11))
    return g + '</g>'
def po(t):
    s = grad(SAGE, "#dfe9d2") + "".join(f'<path d="M{i * 180 - 60} -200 V1440" stroke="{SAGE2}" stroke-width="8" opacity=".6"/>' for i in range(8)) + f'<rect x="-200" y="1250" width="1480" height="200" fill="{SAGE2}"/><rect x="-200" y="1240" width="1480" height="16" fill="{NAVY}" opacity=".35"/>' + floor(1440, "#b98f62")
    s += f'<rect x="230" y="560" width="620" height="120" rx="14" fill="{MAROON}" stroke="{NAVY}" stroke-width="10"/>' + txt("POST OFFICE", 540, 644, 70, GOLD, 0)
    return s
def counter(): return f'<rect x="520" y="1180" width="800" height="300" fill="{WOOD}" stroke="{NAVY}" stroke-width="10"/><rect x="500" y="1150" width="840" height="50" rx="10" fill="{WOOD2}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<rect x="{560 + i * 170}" y="1240" width="130" height="190" rx="8" fill="none" stroke="{WOOD2}" stroke-width="8"/>' for i in range(4)) + f'<path d="M700 1150 v-40 h70 v40" fill="#c9a24a" stroke="{NAVY}" stroke-width="7"/><circle cx="735" cy="1096" r="20" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
def house(t, door=0.):
    s = grad("#a9d8e8", "#f1e3c6") + f'<rect x="-200" y="330" width="1480" height="1130" fill="{BRICK}"/>' + "".join(f'<path d="M-200 {y} H1280" stroke="{BRICK2}" stroke-width="5"/>' for y in range(330, 1440, 58)) + "".join(f'<path d="M{x} {y} v58" stroke="{BRICK2}" stroke-width="5"/>' for j, y in enumerate(range(330, 1440, 58)) for x in range(-40 + (j % 2) * 65, 1120, 130))
    s += f'<rect x="60" y="640" width="300" height="420" rx="10" fill="#bfe6f2" stroke="{CREAM}" stroke-width="22"/><rect x="60" y="640" width="300" height="420" rx="10" fill="none" stroke="{NAVY}" stroke-width="8"/><path d="M210 640 V1060 M60 850 H360" stroke="{CREAM}" stroke-width="14"/><path d="M70 650 q70 160 40 400 M350 650 q-70 160 -40 400" stroke="{MAROON}" stroke-width="30" fill="none" opacity=".85"/>'
    s += floor(1440) + f'<rect x="520" y="1400" width="480" height="60" fill="#e6dcc8" stroke="{NAVY}" stroke-width="9"/><rect x="560" y="700" width="400" height="710" rx="12" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/><rect x="590" y="730" width="340" height="680" fill="#3a2a30"/>'
    return s
def doorleaf(door=0.):
    w = 340 * (1 - .82 * ease(door))
    return f'<rect x="590" y="730" width="{w:.0f}" height="680" fill="#2f6b4f" stroke="{NAVY}" stroke-width="9"/>' + (f'<rect x="{590 + w * .18:.0f}" y="780" width="{w * .64:.0f}" height="230" rx="8" fill="none" stroke="#24543d" stroke-width="8"/><circle cx="{590 + w * .84:.0f}" cy="1090" r="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>' if w > 120 else "") + f'<rect x="700" y="600" width="120" height="70" rx="10" fill="{CREAM}" stroke="{NAVY}" stroke-width="8"/>' + txt("135", 760, 652, 46, NAVY, 0)
# ---------- characters (same family as person(): thick navy outline, flat colour, big round head) ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "hips": (38, -38), "wave": (14, -150), "both": (50, -62), "toss": (14, -140)}
KINDS = {"bray": ("#3f7a5a", "#2b2f45", "#5a3a26", "bowler"), "clerk": ("#6b5a48", "#3d3d55", "#8a8a94", "none"), "post": (UNI, "#1f2a55", "#3a2a22", "post"), "dad": ("#7a4a6a", "#3d3d55", "#c9c9d2", "none"), "friend": ("#31456b", "#3d3d55", "#5a3a26", "bowler")}
def gent(x, y, s=1., t=0., kind="bray", mood="ok", flip=False, arm="down", rot=0., prop=None, hat=(0, 0, 0)):
    col, col2, hair, hd = KINDS[kind]; cap = hd == "post"
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110)"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    if not cap: g += f'<path d="M-82 -170 L-100 -44 L-22 -62 L0 -120 L22 -62 L100 -44 L82 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if cap: g += f'<path d="M-46 -298 H46" stroke="{PBRED}" stroke-width="16" stroke-linecap="round"/>' + "".join(f'<circle cx="0" cy="{-250 + i * 40}" r="8" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(4)) + f'<path d="M-70 -290 L60 -130" stroke="#6b4a2a" stroke-width="14"/><rect x="40" y="-150" width="74" height="84" rx="10" fill="#a86a3a" stroke="{NAVY}" stroke-width="7"/>'
    else: g += f'<path d="M-40 -300 L0 -190 L40 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-30 -282 L0 -268 L30 -282 L30 -252 L0 -266 L-30 -252Z" fill="{PBRED if kind == "bray" else "#2a2f4a"}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' + "".join(f'<circle cx="0" cy="{-170 + i * 30}" r="7" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(2))
    if prop == "tag": g += f'<path d="M-30 -296 L-6 -226 L30 -296" stroke="#8a5528" stroke-width="6" fill="none"/>' + tag(-4, -196, .92, 4 + 5 * math.sin(t * 6))
    la, ra = ARMS[arm]
    if arm == "wave": ra += math.sin(t * 11) * 20
    def one(sg, ar): return f'<g transform="translate({sg * 86},-270) rotate({ar:.1f})"><rect x="-17" y="-14" width="34" height="104" rx="17" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += one(-1, la) + one(1, ra)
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
    if kind in ("bray", "dad"): g += f'<path d="M2 -352 q-26 -22 -50 4 q26 16 50 2 q24 14 50 -2 q-24 -26 -50 -4Z" fill="{hair}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    if hd == "none": g += f'<path d="M-90 -400 Q-70 -480 0 -476 Q70 -480 90 -400 Q40 -440 0 -436 Q-40 -440 -90 -400Z" fill="{hair}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif cap: g += f'<path d="M-96 -420 L-84 -520 H84 L96 -420Z" fill="{UNI}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-96" y="-446" width="192" height="30" fill="{PBRED}" stroke="{NAVY}" stroke-width="6"/><path d="M-30 -414 H132" stroke="{NAVY}" stroke-width="16" stroke-linecap="round"/><circle cx="0" cy="-482" r="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>'
    else: g += f'<g transform="translate({hat[0]},{hat[1]}) rotate({hat[2]} 0 -455)">' + bowler(0, -452, 1.05) + '</g>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def fly(k, d, p0, p1, hgt=260):
    u = cl(k / d); x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u - hgt * math.sin(math.pi * u); return x, y, u
def scene(l, t):
    global KS
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""; KS = max(1., (l["end"] - l["start"]) / 3.6)
    if n == "hook":
        k1 = lk - e[1]
        s += po(t) + gent(830, 1335, 1.02, t, "clerk", "shock", flip=True, arm="up") + counter()
        s += bike(140, 1600, .78, t) + gent(330, 1600, 1.2, t, "bray", "grin", arm="point", prop="tag", hat=(0, -10 + 10 * math.sin(t * 9), 5 * math.sin(t * 7)))
        s += txt("HE MAILED", 540, 300, 128, "#fff", 26) + txt("HIMSELF HOME", 540, 440, 118, GOLD, 26)
        s += burst("POST ME!", 290, 775, lk - e[0], 165, PBRED, 46, -6) + stamp("TRUE STORY", 800, 790, k1, -6, 50, "#e23b3b")
    elif n == "doubt":
        k0 = lk - e[0]; k1 = lk - e[1]
        s += grad("#f7cf7a", "#f0a35c") + "".join(f'<path d="M540 1000 L{540 + 1600 * math.cos(i * math.pi / 8 + t * .25):.0f} {1000 + 1600 * math.sin(i * math.pi / 8 + t * .25):.0f} L{540 + 1600 * math.cos(i * math.pi / 8 + .2 + t * .25):.0f} {1000 + 1600 * math.sin(i * math.pi / 8 + .2 + t * .25):.0f}Z" fill="#fff" opacity=".13"/>' for i in range(16))
        s += gent(540, 1720, 1.75, t, "bray", "smirk" if k1 > 0 else "grin", arm="hips", prop="tag", hat=(0, 0, 4 * math.sin(t * 5)))
        if k1 <= 0: s += stamp("A JOKE?", 540, 420, k0, -8, 150, "#e23b3b")
        else: s += stamp("AN EXPERIMENT", 540, 420, k1, -5, 92, TEAL)
    elif n == "guide":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#e9dcc0", "#d9c29a") + "".join(f'<rect x="{i * 270 - 60}" y="560" width="200" height="520" rx="8" fill="#b89a6a" stroke="{NAVY}" stroke-width="7" opacity=".55"/>' for i in range(5)) + floor(1440, "#8a5a3c")
        bx = 540 - 300 * ease(k2 / .08)
        s += gent(bx, 1600, 1.15, t, "bray", "grin" if k2 > 0 else "ok", arm="point" if k2 > 0 else "hold")
        s += book(720, 1010, k2, .92) + badge("1898", 540, 250, k0, GOLD, 110) + badge("REGINALD BRAY", 540, 420, k1, "#fff", 66) + badge("THE ROYAL MAIL RULE BOOK", 540, 1500, k3, CREAM, 48)
        if k2 > 0 and k2 < .1: s += burst("NEW!", 900, 640, k2, 130, PBRED, 60, 8)
    elif n == "rules":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#d9c29a", "#c9a877") + openbook(max(k0 * KS, .001))
        s += badge("EVERY RULE", 300, 250, k0, "#fff", 56) + badge("EVERY PRICE", 780, 250, k1, GOLD, 56)
        if k1 > 0: s += "".join(pstamp(650 + i * 110, 1250, pop(k1 - .03 * i) * 1.5, -8 + 8 * i) for i in range(3))
        if k2 > 0: s += gent(250, 1700 + (1 - ease(k2 / .1)) * 700, 1.25, t, "bray", "smirk", arm="point", hat=(0, 0, 5 * math.sin(t * 6)))
        s += stamp("TEST IT", 700, 800, k3, -8, 130, "#e23b3b")
    elif n == "objects":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; d = .13
        hit = max((1 - abs(kk - d) / .04) for kk in (k0, k2, k3)); hit = max(0., hit)
        s += street(t) + postbox(740, 1590, 1.5, 3 * hit * math.sin(t * 60))
        s += gent(250, 1600, 1.1, t, "bray", "grin", arm="toss" if any(0 < kk < d for kk in (k0, k2, k3)) else "hold")
        for kk, fn, nm in ((k0, bowler, "A BOWLER HAT"), (k2, pump, "A BICYCLE PUMP"), (k3, skull, "A RABBIT'S SKULL")):
            if kk > 0:
                x, y, u = fly(kk, d, (380, 1180), (740, 975), 330)
                if u < 1: s += fn(x, y, .8 * (1 - .35 * u), 360 * u)
        cur_ = [(k3, skull, "A RABBIT'S SKULL"), (k2, pump, "A BICYCLE PUMP"), (k0, bowler, "A BOWLER HAT")]
        for kk, fn, nm in cur_:
            if kk > 0:
                s += f'<g transform="translate(300,560) scale({pop(kk):.3f})"><circle r="190" fill="{CREAM}" stroke="{NAVY}" stroke-width="11"/></g>' + (fn(300, 560 + (50 if fn is bowler else 20), 1.15 * min(1, pop(kk)), -8) if pop(kk) > .3 else "") + badge(nm, 540, 250, kk, "#fff", 60); break
        if 0 < k1 and k2 <= 0: s += badge("NO WRAPPING", 760, 480, k1, GOLD, 50)
        for kk in (k0, k2, k3):
            if d < kk < d + .1: s += burst("PLOP!", 900, 830, kk - d, 120, TEAL, 50, 8)
    elif n == "turnip":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#cfe6d2", "#9fcaa8") + "".join(f'<circle cx="{(i * 211) % 1080}" cy="{520 + (i * 137) % 800}" r="{50 + i % 3 * 26}" fill="#fff" opacity=".12"/>' for i in range(12)) + floor(1440, "#8a6a4a")
        mv = ease(k2 / .1) if k2 > 0 else 0
        if k2 > 0: s += gent(800 + (1 - mv) * 600, 1610, 1.15, t, "post", "ugh", flip=True, arm="hold")
        tx_ = 540 - 130 * mv; ty_ = 980 + 60 * mv; ts = 2.0 - .75 * mv
        s += turnip(tx_, ty_, ts, 4 * math.sin(t * 3), cl(k0 / max(.05, e[1] - e[0])), k1)
        if 0 < k0 < e[1] - e[0]:
            kx = 540 - 190 + 380 * ((k0 * 9) % 1); s += f'<g transform="translate({kx:.0f},{960 + 20 * math.sin(t * 40):.0f}) rotate(35)"><rect x="-14" y="-200" width="28" height="120" rx="10" fill="{WOOD}" stroke="{NAVY}" stroke-width="7"/><path d="M-12 -80 L12 -80 L4 40 L-6 40Z" fill="#dfe5ee" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/></g>'
        s += badge("ADDRESS: CARVED IN", 540, 250, k0, "#fff", 58) + badge("STAMP: ON", 540, 400, k1, GOLD, 56) + stamp("DELIVERED", 420, 1480, k3, -6, 96, TEAL)
    elif n == "creature":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; k4 = lk - e[4]
        s += grad("#d9c29a", "#c9a877") + f'<rect x="40" y="330" width="1000" height="1230" rx="18" fill="{PAPERC}" stroke="{NAVY}" stroke-width="11"/><rect x="40" y="330" width="60" height="1230" fill="{MAROON}" stroke="{NAVY}" stroke-width="9"/>'
        s += "".join(f'<path d="M150 {1420 + i * 44} h{820 - i * 130}" stroke="#cfc8b8" stroke-width="12" stroke-linecap="round"/>' for i in range(3))
        s += badge("THE STRANGEST RULE", 540, 250, k0, "#fff", 62)
        if k1 > 0: s += f'<g transform="translate(570,520) scale({pop(k1):.3f})">' + txt("LIVING", 0, -20, 104, MAROON, 0) + txt("CREATURES", 0, 90, 104, MAROON, 0) + '</g>'
        s += badge("MAY GO BY POST", 570, 720, k2, PBRED, 56, "#fff")
        if k1 <= 0: s += txt("?", 570, 900 + 14 * math.sin(t * 6), 420, MAROON, 0)
        if k3 > 0: s += f'<g transform="translate(330,900) scale({pop(k3):.3f})">' + bee(0, 0, 1.2, t) + '</g>' + badge("BIGGER THAN THIS", 330, 1040, k3 - .04, GOLD, 36)
        if k4 > 0: s += f'<g transform="translate(770,1380) scale({pop(k4):.3f})">' + elephant(0, 0, .6, t) + '</g>' + badge("SMALLER THAN THIS", 740, 1470, k4 - .03, GOLD, 36)
        s += gent(190, 1800, 1.05, t, "bray", "grin" if k1 > 0 else "ok", arm="point", hat=(0, 0, 4 * math.sin(t * 5)))
    elif n == "dog":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        px = 90 + 280 * ease(lk / .8)
        s += street(t)
        if k2 > 0: s += gent(960 + (1 - ease(k2 / .1)) * 400, 1600, 1.0, t, "friend", "shock" if k3 < 0 else "grin", flip=True, arm="up" if k3 < 0 else "wave")
        s += gent(px, 1600, 1.05, t, "post", "ok", arm="hold") + f'<path d="M{px + 96:.0f} {1600 - 190:.0f} Q{px + 190:.0f} {1600 - 150:.0f} {px + 270:.0f} {1600 - 150:.0f}" stroke="{WOOD2}" stroke-width="8" fill="none"/>' + terrier(px + 250, 1600, 1.0, t)
        s += burst("WOOF!", px + 380, 1230, k0, 140, FUR, 60, 6) if k0 < .3 else ""
        s += badge("ONE IRISH TERRIER", 540, 250, k1, "#fff", 62) + badge("SENT BY POST", 540, 400, k2, GOLD, 54) + stamp("DELIVERED", 540, 700, k3, -6, 110, TEAL)
    elif n == "turn":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        wx = -400 + 700 * ease((lk - .02) / .3)
        s += po(t) + gent(830, 1335, 1.02, t, "clerk", "shock" if k2 > 0 else "ok", flip=True, arm="up" if k2 > 0 else "down") + counter()
        s += bike(wx - 170, 1600, .78, t, wx * 1.2) + gent(wx + 30, 1600, 1.2, t, "bray", "grin", arm="point" if k2 > 0 else "hold", prop="tag" if k3 > 0 else None)
        s += badge("1900", 540, 250, k0, GOLD, 110) + badge("ONE STEP FURTHER", 540, 420, k1, "#fff", 56)
        s += burst("DELIVER ME!", 500, 830, k2, 190, PBRED, 54, -6) + stamp("ADDRESSED", 250, 1010, k3, -8, 54, TEAL)
    elif n == "reveal":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; k4 = lk - e[4]
        s += grad("#bfe3e6", "#e9f3dc") + floor(1440, "#8fb89a") + f'<path d="M60 1440 H1020" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<path d="M{60 + i * 96} 1440 v{34 if i % 2 == 0 else 20}" stroke="{NAVY}" stroke-width="7"/>' for i in range(11))
        if k3 > 0: s += f'<g transform="translate(810,1440) scale({pop(k3):.3f})">' + elephant(0, 0, 1.0, t) + '</g>'
        s += gent(400, 1450, 1.15, t, "bray", "grin", arm="hips" if k4 < 0 else "up", prop="tag")
        if k1 > 0: s += f'<g transform="translate(130,1180) scale({pop(k1):.3f})">' + bee(0, 0, .8, t) + '</g>'
        s += badge("A LIVING CREATURE", 540, 250, k0, "#fff", 64)
        s += badge("BIGGER THAN A BEE", 540, 395, k1, GOLD, 54) + badge("SMALLER THAN AN ELEPHANT", 540, 530, k3, GOLD, 46)
        if 0 < k2 < .14: s += badge("THAT IS HIM", 400, 690, k2, PBRED, 44, "#fff")
        s += stamp("THE RULE FITS", 560, 680, k4, -6, 96, TEAL)
    elif n == "door":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        wx = -520 + 760 * ease(lk / .42); dk = k2 / .08 if k2 > 0 else 0
        s += house(t)
        if k2 > 0: s += gent(770, 1400, 1.0, t, "dad", "shock", flip=True, arm="up")
        s += doorleaf(dk) + f'<rect x="520" y="1400" width="480" height="60" fill="#e6dcc8" stroke="{NAVY}" stroke-width="9"/>'
        s += bike(wx - 210, 1620, .74, t, wx * 1.2) + gent(wx, 1620, 1.1, t, "bray", "grin", arm="wave" if k2 > 0 else "hold", prop="tag") + gent(wx + 200, 1620, .9, t, "post", "ok", arm="point" if k2 > 0 else "down")
        s += badge("BY MESSENGER", 540, 250, k0, "#fff", 62) + (burst("RING!", 200, 1040, k1, 130, TEAL, 56, -6) if k1 < .22 else "") + badge("TO: HIS FATHER", 540, 400, k2, GOLD, 58) + stamp("DELIVERED", 330, 620, k3, -6, 100, "#e23b3b")
    elif n == "end":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; k4 = lk - e[4]; k5 = lk - e[5]
        s += grad("#27346b", "#1b1f3b") + "".join(f'<circle cx="{(i * 197) % 1080}" cy="{(i * 331 + t * 30) % 1500 + 100:.0f}" r="{4 + i % 3 * 3}" fill="#fff" opacity=".25"/>' for i in range(26)) + floor(1500, "#3a4a8a")
        if k3 > 0:
            objs = [(bowler, 150, 0), (pump, 900, 20), (skull, 250, -10), (turnip, 860, 8), (bowler, 930, 12), (skull, 110, 14), (pump, 200, -20), (turnip, 170, -6)]
            for i, (fn, ox, ro) in enumerate(objs):
                kk = k3 - i * .012
                if kk > 0:
                    yy = min(1480 - (i // 2) * 130, 300 + 3200 * (kk * KS) ** 1.6); s += fn(ox, yy - (0 if fn is not turnip else 90), .7 if fn is not turnip else .42, ro)
        s += gent(540, 1650, 1.4, t, "bray", "grin", arm="up" if k5 > 0 else "hips", prop="tag", hat=(0, -8 * abs(math.sin(t * 8)) if k5 > 0 else 0, 0))
        if k2 <= 0: s += badge("AGAIN: 1903", 540, 400, k0, GOLD, 96) + badge("AND AGAIN: 1932", 540, 600, k1, "#fff", 80)
        elif k4 <= 0: s += badge("IN HIS LIFETIME", 540, 300, k2, "#fff", 60) + (f'<g transform="translate(540,540) scale({pop(k3):.3f})">' + txt("ABOUT 30,000", 0, 0, 120, GOLD, 26) + txt("STRANGE THINGS", 0, 100, 70, "#fff", 20) + '</g>' if k3 > 0 else "")
        else: s += badge("THE STRANGEST?", 540, 300, k4, "#fff", 72) + stamp("HIMSELF", 540, 560, k5, -6, 170, "#e23b3b")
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
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1900)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def tuba(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x) + .15 * np.sin(6 * np.pi * f * x)
        return (w * np.minimum(1, x / .015) * np.exp(-x * 5.0) * vol).astype(np.float32)
    def banjo(f, d, vol):  # bright plucked chord stab
        m = int(d * SR); x = np.arange(m) / SR; w = sum(np.sin(2 * np.pi * f * h * x) / h * np.exp(-x * (9 + 3 * h)) for h in (1, 2, 3, 4))
        return (w * np.minimum(1, x / .002) * vol).astype(np.float32)
    def clar(f, d, vol):  # clarinet-like: odd harmonics, soft attack, light vibrato
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * f * x + .12 * np.sin(2 * np.pi * 5.5 * x); w = np.sin(ph) + .33 * np.sin(3 * ph) + .14 * np.sin(5 * ph)
        return (w * np.minimum(1, x / .025) * np.clip((d - x) / .05, 0, 1) * vol).astype(np.float32)
    # music-hall two-step: G major, 4/4 at 112 bpm, tuba + banjo off-beats + clarinet tune (new key / meter / timbre vs the last episodes)
    q = 60 / 112; e8 = q / 2
    prog = [(98.0, (392.0, 493.88, 587.33)), (82.41, (329.63, 392.0, 493.88)), (65.41, (329.63, 392.0, 523.25)), (73.42, (369.99, 440.0, 587.33))]
    mel = [783.99, 0, 987.77, 880.0, 783.99, 0, 659.25, 0, 783.99, 0, 659.25, 587.33, 493.88, 0, 587.33, 0,
           659.25, 0, 783.99, 659.25, 1046.5, 0, 987.77, 0, 880.0, 739.99, 880.0, 0, 1174.66, 0, 0, 0]
    L = {l["scene"]: l for l in lines}
    def at(sc, f): return L[sc]["start"] + f * (L[sc]["end"] - L[sc]["start"])
    gain_from = L["turn"]["s0"]; tt = 0; b = 0
    while tt < DUR:
        root, ch = prog[(b // 8) % 4]; pos = b % 8; g = 1.0 + .45 * cl((tt - gain_from) / 1.5)
        if pos in (0, 4): add(mix, tuba(root * (1 if pos == 0 else 1.5), q * 1.6, .32 * g), tt)
        if pos in (2, 6):
            for cf in ch: add(mix, banjo(cf, q, .035 * g), tt)
        if pos == 7: add(mix, banjo(ch[1], q * .6, .03 * g), tt)
        f = mel[b % len(mel)]
        if f: add(mix, clar(f, e8 * (1.9 if mel[(b + 1) % len(mel)] == 0 else .95), .04 * g), tt)
        tt += e8; b += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.26 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (170 * np.exp(-x * 10) + 50) * x) * np.exp(-x * 13) * .7 + rng.standard_normal(m) * np.exp(-x * 45) * .2; add(sfx, th.astype(np.float32), it)
    def bell(a_, vol=.45):  # bicycle bell: two quick dings
        for dt in (0, .16):
            m = int(.5 * SR); x = np.arange(m) / SR; add(sfx, ((np.sin(2 * np.pi * 2350 * x) + .6 * np.sin(2 * np.pi * 3520 * x)) * np.exp(-x * 9) * vol).astype(np.float32), a_ + dt)
    def boom(a_, vol=.9):
        m = int(.5 * SR); x = np.arange(m) / SR; add(sfx, ((np.sin(2 * np.pi * (90 * np.exp(-x * 6) + 38) * x) * np.exp(-x * 8) + rng.standard_normal(m) * np.exp(-x * 18) * .35) * vol).astype(np.float32), a_)
    def plop(a_, vol=.6):
        m = int(.18 * SR); x = np.arange(m) / SR; add(sfx, (np.sin(2 * np.pi * (520 * np.exp(-x * 22) + 120) * x) * np.exp(-x * 20) * vol).astype(np.float32), a_)
    def woof(a_, vol=.5):
        m = int(.16 * SR); x = np.arange(m) / SR; w = np.sign(np.sin(2 * np.pi * (330 - 600 * x) * x)) * .5 + rng.standard_normal(m) * .3; add(sfx, (np.convolve(w, np.ones(8) / 8, "same") * np.sin(np.pi * x / .16) * vol).astype(np.float32), a_)
    bell(at("hook", EV["hook"][0]), .35); bell(at("turn", EV["turn"][1])); bell(at("door", EV["door"][1]))
    for i_ in (0, 2, 3): plop(at("objects", EV["objects"][i_] + .13))
    woof(at("dog", EV["dog"][0])); woof(at("dog", EV["dog"][0]) + .22)
    boom(at("doubt", EV["doubt"][1]), .6); boom(at("reveal", EV["reveal"][4]), .7); boom(at("door", EV["door"][3]), .7); boom(at("end", EV["end"][5]), .9)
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
