#!/usr/bin/env python3
"""TH_20261213_S1 — Alfred Ely Beach digs a one-block tunnel under Broadway and moves a subway car with a giant fan (New York, 1870).
story_standard_v4: hook = person + odd act + object, "You see," twice, answer at the end, no CTA / question / loop.
Usage: python3 TH_20261213_S1_air-subway.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261213_S1_air-subway"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.34, "en-us"; SPD = {"hook": 1.44}
# (scene, beat, caption text)
LINES = [
 ("hook",    "hook",       "A magazine editor dug a tunnel under Broadway and parked a giant fan inside."),
 ("doubt",   "doubt",      "City Hall had already told him no."),
 ("jam",     "stakes",     "You see, in the 1860s, Broadway was choked with horse-drawn wagons and buses."),
 ("beach",   "stakes",     "Alfred Beach, the editor of Scientific American, wanted to move people underground. But the city's political boss, William Tweed, refused."),
 ("permit",  "escalation", "So Beach got a permit for something smaller: tubes to carry the mail. Then he rented space beneath a clothing store on Broadway. And from there, his crew quietly bored a tunnel one block long."),
 ("opening", "escalation", "In February 1870, he opened the doors. Visitors walked down into a station with chandeliers, a grand piano, and a fountain full of goldfish."),
 ("riders",  "escalation", "That first year, about 400,000 visitors paid 25 cents to ride."),
 ("turn",    "turn",       "But the strangest thing sat at the platform. One round car. No horses. No locomotive."),
 ("reveal",  "reveal",     "You see, the car fit the tunnel like a cork in a bottle. The giant fan blew, and the air pushed the car down the track. Then the fan reversed, and sucked it back like soda through a straw."),
 ("stall",   "payoff",     "But politics, and the financial panic of 1873, ended his plan to extend it."),
 ("sealed",  "payoff",     "The tunnel was sealed and forgotten."),
 ("found",   "payoff",     "Then, in 1912, workers digging New York's new subway broke through a wall. And found his little car, still sitting on its track."),
]
EV = {"hook": [.12, .6], "doubt": [.05, .5], "jam": [.06, .4, .8], "beach": [.04, .2, .42, .62, .85], "permit": [.04, .25, .4, .68, .92],
      "opening": [.04, .3, .52, .68, .84], "riders": [.06, .3, .62], "turn": [.05, .55, .75, .88], "reveal": [.05, .34, .46, .67, .78, .93],
      "stall": [.05, .3, .55, .85], "sealed": [.08, .6], "found": [.04, .5, .62, .9]}
SAY = {"jam": "You see, in the eighteen sixties, Broadway was choked with horse-drawn wagons and buses.",
       "opening": "In February eighteen seventy, he opened the doors. Visitors walked down into a station with chandeliers, a grand piano, and a fountain full of goldfish.",
       "riders": "That first year, about four hundred thousand visitors paid twenty-five cents to ride.",
       "stall": "But politics, and the financial panic of eighteen seventy-three, ended his plan to extend it.",
       "found": "Then, in nineteen twelve, workers digging New York's new subway broke through a wall. And found his little car, still sitting on its track."}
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
# ---------- palette (new: "under Broadway 1870" — earth brown, white tunnel brick, emerald car, maroon parlour, gaslight amber) ----------
GOLD = "#ffd23f"; CREAM = "#fff4dc"; EARTH = "#6b4a35"; EARTH2 = "#543826"; BRICKW = "#f3ead8"; BRICKL = "#cdbf9f"; EMER = "#2e8b6e"; EMER2 = "#256f58"; MAROON = "#8c2f39"; GAS = "#ffc46b"
COBBLE = "#b9ab95"; STEEL = "#aeb6c6"; WOOD = "#c08a4e"; WOOD2 = "#9a6a36"; TEAL = "#1f8a8a"; DARK = "#2a2230"; FLOOR = "#d9b98a"
def cloud(x, y, s=1.): return f'<g transform="translate({x:.0f},{y}) scale({s})" opacity=".92"><circle cx="-70" cy="10" r="50" fill="#fff"/><circle cx="0" cy="-20" r="72" fill="#fff"/><circle cx="80" cy="12" r="54" fill="#fff"/><rect x="-110" y="14" width="230" height="50" rx="25" fill="#fff"/></g>'
def arrow(x, y, s=1., rot=0., col=GOLD): return f'<path transform="translate({x:.1f},{y:.1f}) rotate({rot}) scale({s})" d="M0 -110 L74 -20 H32 V110 H-32 V-20 H-74Z" fill="{col}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>'
def floor(G, col=FLOOR): return f'<rect x="-200" y="{G}" width="{W + 400}" height="1000" fill="{col}"/><rect x="-200" y="{G}" width="{W + 400}" height="18" fill="{NAVY}" opacity=".3"/>'
def rowhouses(G, h0=420, var=130, cols=("#c97b5a", "#d9a35c", "#8fb0b8", "#b86a6a", "#e0c08a", "#9a86b0")):
    s = ""; x = -40; i = 0
    while x < 1120:
        w = 190 + (i * 37) % 60; h = h0 + (i * 71) % var; c = cols[i % len(cols)]
        s += f'<rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/><rect x="{x - 8}" y="{G - h - 22}" width="{w + 16}" height="28" rx="6" fill="{c}" stroke="{NAVY}" stroke-width="8"/>'
        for r in range(int((h - 30) // 120)):
            for cx in range(2): s += f'<rect x="{x + 28 + cx * (w - 102)}" y="{G - h + 36 + r * 120}" width="46" height="70" rx="6" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/>'
        x += w; i += 1
    return s
def cutaway(t, G=800, h0=170):
    s = grad("#a9d8e8", "#f6e6c4") + cloud((t * 16 + 200) % 1500 - 200, 590, .6) + rowhouses(G, h0, 120)
    s += f'<rect x="-200" y="{G}" width="1480" height="70" fill="{COBBLE}" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{i * 90 - 60} {G + 24 + (i % 2) * 22} h44" stroke="#8f8371" stroke-width="7" stroke-linecap="round"/>' for i in range(15))
    s += f'<rect x="-200" y="{G + 70}" width="1480" height="1500" fill="{EARTH}"/>' + "".join(f'<ellipse cx="{(i * 173) % 1080}" cy="{G + 120 + (i * 97) % 1050}" rx="{16 + i % 3 * 8}" ry="{9 + i % 2 * 5}" fill="{EARTH2}"/>' for i in range(30))
    return s
def tube(x0, x1, y0, y1, dark=False):
    c = "#463c4e" if dark else BRICKW; ln = "#3a3142" if dark else BRICKL
    s = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="46" fill="{c}" stroke="{NAVY}" stroke-width="12"/>'
    s += "".join(f'<path d="M{x0 + 26} {y} H{x1 - 26}" stroke="{ln}" stroke-width="4"/>' for y in range(y0 + 52, y1 - 50, 52))
    s += "".join(f'<path d="M{x} {y} v52" stroke="{ln}" stroke-width="4"/>' for j, y in enumerate(range(y0 + 52, y1 - 100, 52)) for x in range(x0 + 60 + (j % 2) * 60, x1 - 40, 120))
    s += "".join(f'<rect x="{x}" y="{y1 - 30}" width="26" height="14" fill="{WOOD2}" stroke="{NAVY}" stroke-width="4"/>' for x in range(x0 + 40, x1 - 40, 70)) + f'<path d="M{x0 + 26} {y1 - 34} H{x1 - 26}" stroke="{NAVY}" stroke-width="10" stroke-linecap="round"/>'
    return s
def fan(x, y, r, ang, housing=True):
    g = f'<g transform="translate({x},{y})">'
    if housing: g += f'<rect x="{-r - 26}" y="{-r - 26}" width="{2 * r + 52}" height="{2 * r + 52}" rx="40" fill="{WOOD}" stroke="{NAVY}" stroke-width="11"/>'
    g += f'<circle r="{r}" fill="#2b2f45" stroke="{NAVY}" stroke-width="12"/><g transform="rotate({ang:.1f})">'
    for i in range(6): g += f'<path transform="rotate({i * 60})" d="M0 0 Q{r * .5:.0f} {-r * .38:.0f} {r * .9:.0f} {-r * .12:.0f} Q{r * .62:.0f} {r * .26:.0f} 0 0Z" fill="{STEEL}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    return g + f'</g><circle r="{r * .17:.0f}" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/></g>'
def wind(x0, x1, y, t, d=1, rows=3, gap=74, sp=620, col="#fff"):
    s = ""; L = x1 - x0
    for r in range(rows):
        for i in range(3):
            p = (t * sp * d + i * L / 3 + r * 57) % L; yy = y + (r - (rows - 1) / 2) * gap + 10 * math.sin(t * 7 + i + r); a = math.sin(math.pi * p / L)
            s += f'<path d="M{x0 + p:.0f} {yy:.0f} h{90 * d}" stroke="{col}" stroke-width="11" stroke-linecap="round" opacity="{.85 * a:.2f}"/>'
    return s
def car(x, yb, sc=1., heads=True, dust=0., lit=True):
    g = f'<g transform="translate({x:.1f},{yb:.1f}) scale({sc})">'
    g += "".join(f'<circle cx="{wx}" cy="-24" r="26" fill="#4a4a5e" stroke="{NAVY}" stroke-width="8"/><circle cx="{wx}" cy="-24" r="7" fill="{NAVY}"/>' for wx in (-110, 110))
    g += f'<rect x="-190" y="-300" width="380" height="262" rx="74" fill="{EMER}" stroke="{NAVY}" stroke-width="11"/><rect x="-185" y="-122" width="370" height="28" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
    for i, wx in enumerate((-150, -40, 70)):
        g += f'<rect x="{wx}" y="-256" width="80" height="104" rx="20" fill="{"#ffe9a8" if lit else "#59606e"}" stroke="{NAVY}" stroke-width="7"/>'
        if heads: g += f'<circle cx="{wx + 40}" cy="-196" r="24" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/><rect x="{wx + 20}" y="-240" width="40" height="24" rx="5" fill="{["#2b2f45", "#8c2f39", "#31456b"][i]}" stroke="{NAVY}" stroke-width="4"/><rect x="{wx + 18}" y="-172" width="44" height="20" rx="8" fill="{["#6a3d7a", "#3f7a5a", "#a8523a"][i]}"/>'
    if dust > 0: g += f'<rect x="-190" y="-300" width="380" height="262" rx="74" fill="#b9ab95" opacity="{.45 * dust:.2f}"/><path d="M-190 -230 q60 40 80 -70 M190 -240 q-50 30 -70 -60" stroke="#e9e2d2" stroke-width="5" fill="none" opacity="{dust:.2f}"/>'
    return g + '</g>'
def mouth(x, y, R, dark=1.):
    g = f'<circle cx="{x}" cy="{y}" r="{R + 62}" fill="{BRICKW}" stroke="{NAVY}" stroke-width="12"/>' + "".join(f'<path d="M{x + math.cos(i * math.pi / 12) * (R + 4):.0f} {y + math.sin(i * math.pi / 12) * (R + 4):.0f} L{x + math.cos(i * math.pi / 12) * (R + 58):.0f} {y + math.sin(i * math.pi / 12) * (R + 58):.0f}" stroke="{BRICKL}" stroke-width="6"/>' for i in range(24))
    return g + f'<circle cx="{x}" cy="{y}" r="{R}" fill="{DARK}" stroke="{NAVY}" stroke-width="12"/>'
def carfront(x, y, r, lit=1., dust=0.):
    g = f'<g transform="translate({x:.1f},{y:.1f})"><circle r="{r:.0f}" fill="{EMER}" stroke="{NAVY}" stroke-width="12"/><circle r="{r * .86:.0f}" fill="none" stroke="{GOLD}" stroke-width="8"/>'
    g += f'<rect x="{-r * .27:.0f}" y="{-r * .46:.0f}" width="{r * .54:.0f}" height="{r * 1.12:.0f}" rx="{r * .2:.0f}" fill="{EMER2}" stroke="{NAVY}" stroke-width="9"/><rect x="{-r * .17:.0f}" y="{-r * .36:.0f}" width="{r * .34:.0f}" height="{r * .42:.0f}" rx="{r * .1:.0f}" fill="#ffe9a8" opacity="{.35 + .65 * lit:.2f}" stroke="{NAVY}" stroke-width="7"/><circle cx="{r * .16:.0f}" cy="{r * .3:.0f}" r="{r * .035:.0f}" fill="{GOLD}"/>'
    g += "".join(f'<rect x="{sg * r * .58 - r * .12:.0f}" y="{-r * .3:.0f}" width="{r * .24:.0f}" height="{r * .4:.0f}" rx="{r * .1:.0f}" fill="#ffe9a8" opacity="{.35 + .65 * lit:.2f}" stroke="{NAVY}" stroke-width="7"/>' for sg in (-1, 1))
    g += f'<circle cy="{-r * .68:.0f}" r="{r * .3:.0f}" fill="#fff7c2" opacity="{.28 * lit:.2f}"/><circle cy="{-r * .68:.0f}" r="{r * .11:.0f}" fill="#fff7c2" stroke="{NAVY}" stroke-width="7"/>'
    if dust > 0: g += f'<circle r="{r:.0f}" fill="#b9ab95" opacity="{.4 * dust:.2f}"/>'
    return g + '</g>'
def horse(x, y, s=1., t=0., col="#8a5a3c", flip=False):
    b = 6 * math.sin(t * 6 + x * .01); mane = "#3a2a22"
    g = f'<g transform="translate({x:.1f},{y + b:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    g += "".join(f'<rect x="{lx - 11}" y="-112" width="24" height="112" rx="10" fill="{col}" stroke="{NAVY}" stroke-width="7"/>' for lx in (-74, -42, 48, 80))
    g += f'<path d="M-104 -170 q-50 30 -34 96" stroke="{mane}" stroke-width="16" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="-152" rx="112" ry="62" fill="{col}" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<path d="M62 -176 L112 -292 L166 -266 L122 -140Z" fill="{col}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M70 -190 L112 -292" stroke="{mane}" stroke-width="16" stroke-linecap="round"/>'
    g += f'<path d="M108 -306 l8 -40 l24 30Z" fill="{col}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/><ellipse cx="160" cy="-282" rx="62" ry="36" transform="rotate(18 160 -282)" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="150" cy="-296" r="8" fill="{NAVY}"/><circle cx="208" cy="-262" r="5" fill="{NAVY}"/>'
    return g + '</g>'
def wheel(x, y, r, a): return f'<g transform="translate({x},{y}) rotate({a:.0f})"><circle r="{r}" fill="#6b4a2a" stroke="{NAVY}" stroke-width="8"/><circle r="{r - 14}" fill="{COBBLE}" stroke="{NAVY}" stroke-width="5"/><path d="M{-r + 6} 0 H{r - 6} M0 {-r + 6} V{r - 6}" stroke="{NAVY}" stroke-width="6"/></g>'
def bus(x, y, s=1., t=0., col="#c8323c", flip=False):
    j = 4 * math.sin(t * 9 + x * .02)
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})"><g transform="translate(0,{j:.1f})"><rect x="-170" y="-290" width="340" height="210" rx="24" fill="{col}" stroke="{NAVY}" stroke-width="9"/><rect x="-186" y="-306" width="372" height="34" rx="12" fill="{CREAM}" stroke="{NAVY}" stroke-width="8"/>'
    g += "".join(f'<rect x="{wx}" y="-246" width="78" height="84" rx="12" fill="#bfe6f2" stroke="{NAVY}" stroke-width="7"/><circle cx="{wx + 39}" cy="-196" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/>' for wx in (-146, -40, 66)) + '</g>'
    return g + wheel(-96, -50, 50, t * 40) + wheel(100, -50, 50, t * 40) + '</g>'
def cart(x, y, s=1., t=0., flip=False):
    j = 4 * math.sin(t * 8 + x * .02)
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})"><g transform="translate(0,{j:.1f})"><rect x="-150" y="-170" width="300" height="80" rx="8" fill="{WOOD}" stroke="{NAVY}" stroke-width="9"/><rect x="-120" y="-250" width="90" height="80" rx="6" fill="#e8bd7a" stroke="{NAVY}" stroke-width="7"/><rect x="-20" y="-270" width="110" height="100" rx="6" fill="#d9a35c" stroke="{NAVY}" stroke-width="7"/><rect x="-80" y="-320" width="80" height="60" rx="6" fill="#c97b5a" stroke="{NAVY}" stroke-width="7"/></g>'
    return g + wheel(-90, -50, 50, t * 40) + wheel(96, -50, 50, t * 40) + '</g>'
def cityhall(x, yb, t):
    g = f'<g transform="translate({x},{yb})"><rect x="-70" y="-760" width="140" height="130" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/><path d="M-92 -760 A92 80 0 0 1 92 -760Z" fill="#8fb0b8" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M0 -840 V-930" stroke="{NAVY}" stroke-width="8"/><path d="M0 -930 q36 {-12 + 7 * math.sin(t * 6):.0f} 76 0 v44 q-40 {12 - 7 * math.sin(t * 6):.0f} -76 0Z" fill="{RED}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    g += f'<rect x="-410" y="-470" width="820" height="420" fill="#e6dcc8" stroke="{NAVY}" stroke-width="10"/><path d="M-70 -50 V-250 Q0 -330 70 -250 V-50Z" fill="#4a2f22" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += "".join(f'<rect x="{-390 + i * 148 - 30}" y="-470" width="60" height="420" rx="12" fill="#fff" stroke="{NAVY}" stroke-width="8"/>' for i in range(6) if i not in (2, 3)) + "".join(f'<rect x="{sx - 30}" y="-470" width="60" height="420" rx="12" fill="#fff" stroke="{NAVY}" stroke-width="8"/>' for sx in (-118, 118))
    g += f'<path d="M-460 -470 L0 -640 L460 -470Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><rect x="-460" y="-490" width="920" height="46" rx="8" fill="{CREAM}" stroke="{NAVY}" stroke-width="9"/><circle cx="0" cy="-545" r="34" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/>'
    g += f'<rect x="-480" y="-56" width="960" height="30" fill="#cfc5b0" stroke="{NAVY}" stroke-width="8"/><rect x="-520" y="-28" width="1040" height="30" fill="#cfc5b0" stroke="{NAVY}" stroke-width="8"/>'
    return g + '</g>'
def storefront(x, G, t, bounce=0.):
    wd = 800; top = G - 470
    g = f'<rect x="{x - wd / 2}" y="{top}" width="{wd}" height="470" fill="#e9d9b8" stroke="{NAVY}" stroke-width="10"/>'
    for sg in (-1, 1):
        wx = x + sg * 235 - 125; g += f'<rect x="{wx}" y="{top + 150}" width="250" height="270" rx="10" fill="#bfe6f2" stroke="{NAVY}" stroke-width="8"/>'
        for c, cc in enumerate(("#31456b", "#8c2f39")): cx = wx + 70 + c * 110; g += f'<path d="M{cx} {top + 196} q0 -22 0 -22" stroke="{NAVY}" stroke-width="6"/><path d="M{cx - 40} {top + 214} L{cx} {top + 190} L{cx + 40} {top + 214} L{cx + 34} {top + 380} H{cx - 34}Z" fill="{cc}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    g += f'<rect x="{x - 66}" y="{top + 170}" width="132" height="300" rx="8" fill="#4a2f22" stroke="{NAVY}" stroke-width="9"/><circle cx="{x + 40}" cy="{top + 330}" r="9" fill="{GOLD}"/>'
    g += f'<g transform="translate({x},{top + 56}) scale({1 + .08 * bounce:.3f})"><rect x="{-wd / 2 - 18}" y="-64" width="{wd + 36}" height="128" rx="12" fill="{MAROON}" stroke="{NAVY}" stroke-width="10"/>' + txt("DEVLIN &amp; CO.", 0, -6, 52, GOLD, 0) + txt("CLOTHING", 0, 46, 40, CREAM, 0) + '</g>'
    return g
def chandelier(x, y, t, k=1.):
    if k <= 0: return ""
    k = k * KS
    g = f'<g transform="translate({x},{y}) rotate({5 * math.sin(t * 2.2 + x):.1f}) scale({back(k / .12):.3f})"><path d="M0 0 V190" stroke="{NAVY}" stroke-width="9"/><circle cy="300" r="150" fill="#ffe9a8" opacity=".16"/>'
    g += f'<path d="M-150 250 Q0 340 150 250" stroke="{NAVY}" stroke-width="24" fill="none" stroke-linecap="round"/><path d="M-150 250 Q0 340 150 250" stroke="{GOLD}" stroke-width="11" fill="none" stroke-linecap="round"/><circle cy="215" r="34" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>'
    for dx, dy in ((-150, 0), (-75, 30), (0, 42), (75, 30), (150, 0)):
        cy = 250 + dy; f = 5 * math.sin(t * 13 + dx)
        g += f'<rect x="{dx - 10}" y="{cy - 62}" width="20" height="50" rx="4" fill="#fff" stroke="{NAVY}" stroke-width="5"/><path d="M{dx} {cy - 108 - f:.0f} q18 24 0 44 q-18 -20 0 -44Z" fill="#ffb347" stroke="{NAVY}" stroke-width="4"/>'
    return g + f'<path d="M0 290 l-16 40 h32Z" fill="#bfe6f2" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/></g>'
def piano(x, y, t, k=1.):
    if k <= 0: return ""
    k = k * KS
    g = f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})">' + "".join(f'<rect x="{lx}" y="-130" width="24" height="130" rx="6" fill="#2b2230" stroke="{NAVY}" stroke-width="7"/>' for lx in (-170, 60, 150))
    g += f'<path d="M-150 -250 L150 -420 L196 -404 L176 -250Z" fill="#4a3d56" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M90 -250 L120 -380" stroke="{NAVY}" stroke-width="7"/>'
    g += f'<path d="M-200 -250 H170 Q210 -250 210 -210 V-130 H-200Z" fill="#2b2230" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="-222" y="-196" width="120" height="34" rx="5" fill="#fff" stroke="{NAVY}" stroke-width="6"/>' + "".join(f'<path d="M{-208 + i * 15} -196 v20" stroke="{NAVY}" stroke-width="5"/>' for i in range(7))
    for i in range(2):
        p = (t * .7 + i * .5) % 1; nx = -150 + i * 70 + 24 * math.sin(p * 6); ny = -300 - 210 * p
        g += f'<g opacity="{1 - p:.2f}"><ellipse cx="{nx:.0f}" cy="{ny:.0f}" rx="18" ry="13" fill="{CREAM}" stroke="{NAVY}" stroke-width="5"/><path d="M{nx + 16:.0f} {ny:.0f} v-58 l24 10" stroke="{CREAM}" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
    return g + '</g>'
def fountain(x, y, t, k=1.):
    if k <= 0: return ""
    k = k * KS
    g = f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})">' + "".join(f'<path d="M0 -262 Q{sg * 70} -330 {sg * 120} -100" stroke="#bfe6f2" stroke-width="12" fill="none" stroke-linecap="round" stroke-dasharray="26 12" stroke-dashoffset="{-t * 90:.0f}"/>' for sg in (-1, 1))
    g += f'<rect x="-22" y="-240" width="44" height="150" fill="#cfd6e0" stroke="{NAVY}" stroke-width="8"/><ellipse cy="-246" rx="76" ry="18" fill="#cfd6e0" stroke="{NAVY}" stroke-width="8"/>'
    for i in range(2):
        p = (t * .8 + i * .5) % 1; d = 1 if i == 0 else -1; fx = d * (-120 + 240 * p); fy = -112 - 120 * math.sin(math.pi * p); ro = d * (-50 + 100 * p)
        g += f'<g transform="translate({fx:.0f},{fy:.0f}) rotate({ro:.0f}) scale({d},1)"><path d="M-22 0 l-26 -18 v36Z" fill="#ff8a3c" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/><ellipse rx="28" ry="16" fill="#ff8a3c" stroke="{NAVY}" stroke-width="6"/><circle cx="14" cy="-4" r="4" fill="{NAVY}"/></g>'
    return g + f'<path d="M-176 -96 H176 L146 0 H-146Z" fill="#cfd6e0" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><ellipse cy="-96" rx="172" ry="24" fill="#7cc4e8" stroke="{NAVY}" stroke-width="8"/></g>'
def bricks(x0, y0, x1, y1, col="#7a4a3a", ln="#5a3428"):
    s = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{col}"/>' + "".join(f'<path d="M{x0} {y} H{x1}" stroke="{ln}" stroke-width="6"/>' for y in range(y0, y1, 64))
    return s + "".join(f'<path d="M{x} {y} v64" stroke="{ln}" stroke-width="6"/>' for j, y in enumerate(range(y0, y1, 64)) for x in range(x0 + (j % 2) * 70, x1, 140))
def pick(x, y, ang, s=1.): return f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f}) scale({s})"><path d="M0 0 V-230" stroke="{NAVY}" stroke-width="22" stroke-linecap="round"/><path d="M0 0 V-230" stroke="#8a5a2c" stroke-width="11" stroke-linecap="round"/><path d="M-110 -200 Q0 -270 110 -200" stroke="{NAVY}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M-110 -200 Q0 -270 110 -200" stroke="{STEEL}" stroke-width="13" fill="none" stroke-linecap="round"/></g>'
def lantern(x, y, t): return f'<g transform="translate({x:.0f},{y:.0f})"><circle r="{120 + 8 * math.sin(t * 9):.0f}" fill="#ffe9a8" opacity=".22"/><path d="M-22 -50 q22 -30 44 0" stroke="{NAVY}" stroke-width="7" fill="none"/><rect x="-28" y="-50" width="56" height="76" rx="10" fill="#ffd97a" stroke="{NAVY}" stroke-width="8"/><rect x="-34" y="20" width="68" height="16" rx="5" fill="#2b2f45" stroke="{NAVY}" stroke-width="5"/></g>'
def paper(x, y, w, h, k, rot=-4., col="#fffaf0"):
    if k <= 0: return ""
    k = k * KS
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({back(k / .12):.3f})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="14" fill="{col}" stroke="{NAVY}" stroke-width="10"/>'
def bubble(x, y, w, h, tx, ty, k):
    if k <= 0: return ""
    k = k * KS
    return f'<g transform="translate({x},{y}) scale({back(k / .1):.3f})"><path d="M{-w / 2 + 50} {-h / 2} H{w / 2 - 50} Q{w / 2} {-h / 2} {w / 2} {-h / 2 + 50} V{h / 2 - 50} Q{w / 2} {h / 2} {w / 2 - 50} {h / 2} H110 L{tx - x} {ty - y} L30 {h / 2} H{-w / 2 + 50} Q{-w / 2} {h / 2} {-w / 2} {h / 2 - 50} V{-h / 2 + 50} Q{-w / 2} {-h / 2} {-w / 2 + 50} {-h / 2}Z" fill="#fff" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/></g>'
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
    else: g += f'<path d="M-40 -300 L0 -190 L40 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-30 -282 L0 -268 L30 -282 L30 -252 L0 -266 L-30 -252Z" fill="{"#c8323c" if kind == "beach" else "#2a2f4a"}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' + "".join(f'<circle cx="0" cy="{-170 + i * 30}" r="7" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(2))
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
    if kind == "tweed": g += f'<path d="M-84 -356 Q-84 -300 -52 -256 H52 Q84 -300 84 -356 Q50 -298 0 -300 Q-50 -298 -84 -356Z" fill="{hair}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    if not cap: g += f'<path d="M2 -352 q-26 -22 -50 4 q26 16 50 2 q24 14 50 -2 q-24 -26 -50 -4Z" fill="{hair}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    if cap: g += f'<path d="M-98 -400 Q-96 -470 0 -474 Q96 -470 98 -400Z" fill="#6b5a3a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-40 -404 H130" stroke="{NAVY}" stroke-width="14" stroke-linecap="round"/>'
    else: g += f'<g transform="translate({hat[0]},{hat[1]}) rotate({hat[2]} 0 -455)"><rect x="-80" y="-626" width="160" height="176" rx="12" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/><rect x="-80" y="-500" width="160" height="30" fill="{GOLD if kind == "beach" else "#8a93a8"}" stroke="{NAVY}" stroke-width="6"/><ellipse cx="0" cy="-455" rx="126" ry="24" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/></g>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
KINDS.update({"beach": ("#3a5a8c", "#2b2f45", "#5a3a26", "hat"), "tweed": ("#6b5a48", "#3d3d55", "#8a8a94", "hat"), "nav": ("#4a6a8a", "#3d3d55", "#2a1d18", "cap")})
HOLE = "M210 1290 L170 1050 L250 900 L210 760 L420 700 L560 740 L760 690 L900 800 L860 980 L930 1150 L870 1300 L640 1270 L430 1310Z"
def scene(l, t):
    global KS
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""; KS = max(1., (l["end"] - l["start"]) / 3.6)
    if n == "hook":
        s += cutaway(t, 800) + bus(230, 800, .42, t, "#c8323c") + horse(400, 800, .42, t) + horse(650, 800, .42, t, "#5a4636", flip=True) + cart(830, 800, .42, t, flip=True)
        s += tube(50, 1030, 930, 1500) + fan(300, 1215, 212, t * 560) + wind(545, 1010, 1215, t, 1, 3, 130)
        s += gent(805, 1482, .76, t, "beach", "smirk", flip=True, arm="point", hat=(0, -16 + 12 * math.sin(t * 9), 7 * math.sin(t * 7)))
        s += txt("HE DUG A TUNNEL", 540, 272, 98, "#fff", 24) + txt("UNDER BROADWAY", 540, 378, 96, GOLD, 22) + txt("AND PUT A GIANT FAN IN IT", 540, 462, 58, "#fff", 20)
        s += burst("WHOOSH!", 610, 1030, lk - e[0], 150, RED, 50, -6) + stamp("TRUE STORY", 800, 640, lk - e[1], -6, 50, "#e23b3b")
    elif n == "doubt":
        k1 = lk - e[1]
        s += grad("#8fd0ea", "#fde9c4") + cloud((t * 20 + 100) % 1500 - 200, 480, .8) + floor(1440, COBBLE) + cityhall(540, 1440, t)
        s += gent(250, 1590, .95, t, "beach", "ugh" if k1 > 0 else "ok", arm="hold", prop="case") + gent(780, 1600, 1.3, t, "tweed", "ugh", flip=True, arm="point" if k1 > 0 else "hips")
        s += badge("CITY HALL", 540, 250, lk - e[0], "#fff", 76) + stamp("NO.", 540, 740, k1, -8, 230, "#e23b3b")
    elif n == "jam":
        def j(i): return 10 * math.sin(t * 3 + i * 2.1)
        s += grad("#f6c98a", "#f9e7c4") + rowhouses(1000, 470, 150) + f'<rect x="-200" y="1000" width="1480" height="1200" fill="{COBBLE}"/><rect x="-200" y="1000" width="1480" height="16" fill="{NAVY}" opacity=".3"/>' + "".join(f'<path d="M{(i * 137) % 1080} {1050 + (i * 89) % 560} h46" stroke="#8f8371" stroke-width="8" stroke-linecap="round"/>' for i in range(22))
        s += bus(170 + j(0), 1250, .62, t, EMER) + horse(400 + j(0), 1250, .62, t) + cart(640 + j(1), 1250, .62, t) + horse(860 + j(1), 1250, .62, t, "#5a4636") + bus(1090 + j(2), 1250, .62, t, "#31456b")
        s += horse(110 + j(3), 1560, .86, t, "#b98a5a", flip=True) + bus(430 + j(3), 1560, .86, t, "#c8323c", flip=True) + horse(760 + j(4), 1560, .86, t, "#3a2a22", flip=True) + cart(1060 + j(4), 1560, .86, t, flip=True)
        s += badge("BROADWAY, 1860s", 540, 250, lk - e[0], "#fff", 70) + stamp("GRIDLOCK", 540, 640, lk - e[1], -6, 120, "#e23b3b") + burst("NEIGH!", 800, 900, lk - e[2], 150, TEAL, 56, 8)
    elif n == "beach":
        k2 = lk - e[2]; k3 = lk - e[3]; k4 = lk - e[4]
        s += grad("#f7cf7a", "#f0a35c") + "".join(f'<path d="M{i * 180 - 100} -200 V1420" stroke="#e8b866" stroke-width="10" opacity=".6"/>' for i in range(8)) + floor(1420, "#8a5a3c")
        bx = 540 - 270 * ease(k3 / .08)
        s += gent(bx, 1560, 1.15, t, "beach", "ugh" if k4 > 0 else ("grin" if k3 < 0 else "ok"), arm="point" if (k2 > 0 and k3 < 0) else "hips")
        if k3 > 0: s += gent(800 + (1 - ease(k3 / .1)) * 600, 1590, 1.3, t, "tweed", "ugh", flip=True, arm="hips")
        s += badge("ALFRED ELY BEACH", 540, 250, lk - e[0], "#fff", 72) + badge("EDITOR, SCIENTIFIC AMERICAN", 540, 400, lk - e[1], GOLD, 46)
        if k3 < 0:
            s += badge("IDEA: MOVE PEOPLE UNDERGROUND", 540, 545, k2, CREAM, 42) + bubble(820, 830, 400, 280, 650, 1070, k2)
            if k2 > .06: s += car(820, 900, .55) + arrow(820, 740 + 8 * math.sin(t * 9), .28, 180, TEAL)
        else: s += badge("BOSS TWEED", 770, 545, k3, MAROON, 56, "#fff")
        s += stamp("REFUSED", 540, 900, k4, -6, 120, "#e23b3b")
    elif n == "permit":
        k0 = lk - e[0]; k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; k4 = lk - e[4]
        s += cutaway(t, 800, 120) + storefront(540, 800, t, max(0., 1 - abs(k2 - .03) / .03) if k2 > 0 else 0.)
        if k2 > 0:
            x1 = int(170 + 800 * ease(k3 / (1 - e[3] - .06))) if k3 > 0 else 170
            s += f'<rect x="100" y="806" width="130" height="160" fill="{DARK}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<path d="M100 {840 + i * 36} h130" stroke="{WOOD}" stroke-width="8"/>' for i in range(4))
            s += tube(90, x1 + 70, 940, 1300)
            if k3 > 0:
                s += gent(x1 - 40, 1288, .5, t, "work", "ok", arm="up") + pick(x1 + 22, 1150, 40 + 45 * math.sin(t * 14), .5)
                s += "".join(f'<circle cx="{x1 + 80 + 20 * i}" cy="{1180 + 60 * i - 30 * abs(math.sin(t * 14 + i)):.0f}" r="{16 - 3 * i}" fill="{EARTH2}" stroke="{NAVY}" stroke-width="5"/>' for i in range(3))
            s += badge("RENTED: THE SPACE BENEATH", 540, 250, k2, "#fff", 46) + badge("ONE BLOCK LONG", 540, 1450, k4, GOLD, 64)
        else:
            pk = paper(540, 660, 720, 540, k0)
            if pk: s += pk + txt("PERMIT", 0, -140, 100, NAVY, 0) + txt("SMALL TUBES", 0, -36, 60, MAROON, 0) + txt("FOR MAIL", 0, 40, 60, MAROON, 0) + f'<rect x="-90" y="90" width="180" height="116" rx="8" fill="#e9f6ff" stroke="{NAVY}" stroke-width="7"/><path d="M-90 94 L0 160 L90 94" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linejoin="round"/></g>'
            s += badge("PLAN B: A SMALLER PERMIT", 540, 250, k0, "#fff", 48) + stamp("APPROVED", 640, 900, k1, -10, 84, TEAL)
    elif n == "opening":
        k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; k4 = lk - e[4]
        s += grad("#8c2f39", "#5e1f2b") + "".join(f'<path d="M{i * 135 - 60} -200 V1420" stroke="#a33e4a" stroke-width="26" opacity=".5"/>' for i in range(10)) + f'<rect x="-200" y="1090" width="1480" height="18" fill="{GOLD}" opacity=".55"/>'
        s += f'<path d="M330 1420 V900 Q540 640 750 900 V1420Z" fill="{DARK}" stroke="{GOLD}" stroke-width="16" stroke-linejoin="round"/>' + carfront(540, 1235, 150, 1.) + floor(1420, "#c9a26a")
        s += "".join(f'<rect x="{i * 180 - 90}" y="1438" width="90" height="300" fill="#b08a55" opacity=".5"/>' for i in range(8))
        s += chandelier(245, 400, t, k2) + chandelier(835, 400, t, k2 - .03) + piano(235, 1440, t, k3) + fountain(850, 1452, t, k4)
        if k1 > 0:
            vx = (1 - ease(k1 / .12)) * -500
            s += gent(455 + vx, 1590, .72, t, "c1", "shock" if k2 > 0 else "ok", arm="up" if k2 > 0 else "down") + gent(630 + vx, 1600, .72, t, "c2", "shock" if k2 > 0 else "ok", flip=True, arm="point" if k3 > 0 else "down")
        s += badge("FEBRUARY 1870", 540, 250, lk - e[0], "#fff", 76) + badge("THE DOORS OPEN", 540, 395, lk - e[0] - .1, GOLD, 56)
        s += badge("CHANDELIERS", 540, 600, k2, CREAM, 44) + badge("A GRAND PIANO", 250, 950, k3, CREAM, 40) + badge("GOLDFISH!", 850, 1040, k4, "#ff8a3c", 46, "#fff")
    elif n == "riders":
        k1 = lk - e[1]; k2 = lk - e[2]
        s += grad("#1f6f78", "#0f3d45") + "".join(f'<circle cx="{gx}" cy="560" r="{150 + 10 * math.sin(t * 7 + gx)}" fill="#ffe9a8" opacity=".12"/>' for gx in (120, 960))
        cx = ((t * 300) % 1800) - 350
        s += tube(-100, 1200, 990, 1350) + wind(-80, max(-20, cx - 200), 1170, t, 1, 2, 110) + car(cx, 1338, 1.06) + crowd(1620, t, 7, "cheer")
        if k1 > 0: s += f'<g transform="translate(540,650) scale({back(k1 / .1):.3f})">' + txt("400,000", 0, 0, 200, GOLD, 34) + '</g>'
        s += badge("THE FIRST YEAR", 540, 250, lk - e[0], "#fff", 70) + badge("REPORTED VISITORS", 540, 760, k1 - .05, CREAM, 52)
        if k2 > 0: s += f'<g transform="translate(540,890) rotate(-5) scale({back(k2 / .1):.3f})"><rect x="-250" y="-62" width="500" height="124" rx="18" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/><circle cx="-250" cy="0" r="22" fill="#1f6f78" stroke="{NAVY}" stroke-width="8"/><circle cx="250" cy="0" r="22" fill="#1f6f78" stroke="{NAVY}" stroke-width="8"/>' + txt("25 CENTS A RIDE", 0, 22, 54, MAROON, 0) + '</g>'
    elif n == "turn":
        k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#5e1f2b", "#3a141c") + mouth(540, 980, 330) + carfront(540, 1000, 190 + 95 * ease(lk / e[1]), 1.)
        s += f'<rect x="-200" y="1340" width="1480" height="800" fill="#c9a26a"/><rect x="-200" y="1340" width="1480" height="18" fill="{NAVY}" opacity=".35"/>'
        if k1 > 0: s += txt("?", 130, 860 + 14 * math.sin(t * 6), 220, GOLD, 30, -12) + txt("?", 950, 860 + 14 * math.sin(t * 6 + 1), 220, GOLD, 30, 12)
        s += badge("AT THE PLATFORM...", 540, 250, lk - e[0], "#fff", 62) + badge("ONE ROUND CAR", 540, 400, k1, GOLD, 70)
        s += stamp("NO HORSES", 340, 1430, k2, -5, 64, "#e23b3b") + stamp("NO LOCOMOTIVE", 640, 1548, k3, 3, 58, "#e23b3b")
    elif n == "reveal":
        k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; k4 = lk - e[4]; k5 = lk - e[5]; rev = k3 > 0; blow = k1 > 0
        s += grad("#f3e3c2", "#e2c99a") + "".join(f'<path d="M{i * 90} -200 V2200 M-200 {i * 90} H1300" stroke="#d2b98a" stroke-width="3" opacity=".6"/>' for i in range(25))
        s += f'<rect x="-200" y="720" width="1480" height="600" fill="{EARTH}" stroke="{NAVY}" stroke-width="10"/>' + "".join(f'<ellipse cx="{(i * 173) % 1080}" cy="{750 + (i * 97) % 540}" rx="{16 + i % 3 * 8}" ry="{9 + i % 2 * 5}" fill="{EARTH2}"/>' for i in range(20))
        cx = 670 + 260 * ease(k2 / (e[3] - e[2] - .02)) - 260 * ease(k4 / (e[5] - e[4] - .02))
        s += tube(30, 1300, 830, 1200) + fan(215, 1015, 148, (t * 900 if blow else t * 90) * (-1 if rev else 1))
        if blow: s += wind(380, max(450, cx - 210), 1015, t, -1 if rev else 1, 3, 96, col="#9fd8ee" if rev else "#fff")
        s += car(cx, 1189, 1.06)
        s += badge("LIKE A CORK IN A BOTTLE", 540, 300, lk - e[0], GOLD, 54)
        if not rev: s += badge("FAN BLOWS: CAR GOES", 540, 470, k1, "#fff", 54) + (arrow(540, 620, .5, 90) if k2 > 0 else "")
        else: s += badge("FAN REVERSES: CAR COMES BACK", 540, 470, k3, "#e9f6ff", 44) + arrow(540, 620, .5, -90, TEAL)
        if k5 > 0: s += f'<g transform="translate(180,1500) scale({back(k5 / .1):.3f})"><path d="M-60 -150 L-46 0 H46 L60 -150Z" fill="#fff" fill-opacity=".8" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-52 -90 L-46 0 H46 L52 -90Z" fill="#e87a3c"/><path d="M10 -20 L60 -230" stroke="{NAVY}" stroke-width="20" stroke-linecap="round"/><path d="M10 -20 L60 -230" stroke="{RED}" stroke-width="10" stroke-linecap="round"/></g>'
        s += stamp("AIR POWER", 650, 1470, k5, -5, 96, TEAL)
    elif n == "stall":
        k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]
        s += grad("#31456b", "#17233f") + floor(1430, "#2a2440")
        s += paper(540, 800, 780, 460, 1., -3) + txt("THE PLAN: EXTEND THE LINE", 0, -130, 46, NAVY, 0) + f'<path d="M-300 30 H300" stroke="{EMER}" stroke-width="16" stroke-linecap="round" stroke-dasharray="40 22"/>' + "".join(f'<circle cx="{dx}" cy="30" r="24" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>' for dx in (-300, -100, 100, 300)) + txt("CITY HALL", -300, 120, 30, NAVY, 0) + txt("CENTRAL PARK", 250, 120, 30, NAVY, 0) + '</g>'
        s += stamp("BLOCKED", 540, 800, lk - e[0], -8, 130, "#e23b3b")
        s += gent(230, 1595, .9, t, "beach", "ugh" if lk > e[0] + .04 else "ok", arm="down")
        run = 1100 * ease(k2 / .35) if k2 > 0 else 0
        s += gent(680 + run, 1600 - (24 * abs(math.sin(t * 13)) if k2 > 0 else 0), .8, t, "c1", "shock" if k1 > 0 else "ok", flip=k2 <= 0, arm="up" if k1 > 0 else "hips") + gent(900 + run, 1600 - (24 * abs(math.sin(t * 13 + 1)) if k2 > 0 else 0), .8, t, "c2", "shock" if k1 > 0 else "ok", flip=k2 <= 0, arm="up" if k1 > 0 else "hold", prop=None if k1 > 0 else "case")
        if k1 > 0: s += "".join(f'<circle cx="{(i * 197 + 80) % 1000 + 40}" cy="{((i * 131 + (t - l["start"]) * (520 + i * 30)) % 900) + 560:.0f}" r="24" fill="{GOLD}" stroke="{NAVY}" stroke-width="7"/>' for i in range(9))
        s += burst("PANIC OF 1873", 620, 1120, k1, 330, RED, 60, -5) if k1 < .32 else ""
        s += badge("POLITICS...", 540, 250, lk - e[0], "#fff", 66) + stamp("NO EXTENSION", 540, 440, k3, -4, 84, "#e23b3b")
    elif n == "sealed":
        nrow = int(11 * cl(lk / .62)); y0 = 1310 - 64 * nrow
        s += grad("#3a141c", "#1d0a10") + mouth(540, 980, 330) + carfront(540, 1000, 250, .2, .7)
        if nrow > 0: s += f'<clipPath id="cm"><circle cx="540" cy="980" r="325"/></clipPath><g clip-path="url(#cm)">' + bricks(200, y0, 900, 1320) + f'<path d="M200 {y0} H900" stroke="{NAVY}" stroke-width="10"/></g>'
        s += f'<rect x="-200" y="1340" width="1480" height="800" fill="#8a7458"/><rect x="-200" y="1340" width="1480" height="18" fill="{NAVY}" opacity=".35"/>'
        s += badge("SEALED", 540, 250, lk - e[0], "#fff", 80) + stamp("FORGOTTEN", 540, 1480, lk - e[1], -5, 104, "#e23b3b")
    elif n == "found":
        k1 = lk - e[1]; k2 = lk - e[2]; k3 = lk - e[3]; lit = ease(k2 / .08) if k2 > 0 else 0.
        s += bricks(-200, -120, 1280, 2200)
        if k1 > 0:
            s += f'<clipPath id="ch"><path d="{HOLE}"/></clipPath><g clip-path="url(#ch)"><rect x="0" y="600" width="1080" height="800" fill="{DARK}"/><g opacity="{.3 + .7 * lit:.2f}">' + tube(-100, 1300, 770, 1262) + car(545, 1251, 1.15, heads=False, dust=1., lit=False) + '</g>'
            if lit > 0: s += f'<path d="M150 1300 L900 760 L900 1290Z" fill="#ffe9a8" opacity="{.2 * lit:.2f}"/>'
            s += f'</g><path d="{HOLE}" fill="none" stroke="{NAVY}" stroke-width="16" stroke-linejoin="round"/>' + "".join(f'<rect x="{rx}" y="{ry}" width="70" height="44" rx="6" fill="#7a4a3a" stroke="{NAVY}" stroke-width="7" transform="rotate({ro} {rx} {ry})"/>' for rx, ry, ro in ((330, 1340, 18), (470, 1372, -12), (640, 1330, 30), (760, 1366, -24)))
        s += gent(125, 1605, .85, t, "nav", "shock" if k1 > 0 else "ok", arm="hold") + lantern(215, 1378, t)
        s += gent(965, 1605, .85, t, "nav", "shock" if k1 > 0 else "ok", flip=True, arm="up")
        if k1 < 0: s += f'<path d="M540 780 l-44 96 l64 70 l-54 104 l72 84 l-40 110" stroke="{NAVY}" stroke-width="11" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{620 * cl(lk / e[1]):.0f} 3000"/>' + pick(800, 1180, -62 + 40 * math.sin(t * 12), .9) + "".join(f'<circle cx="{560 + 60 * i}" cy="{1010 + 40 * i + 30 * math.sin(t * 12 + i):.0f}" r="{14 - 3 * i}" fill="#c9a98a" stroke="{NAVY}" stroke-width="5"/>' for i in range(3))
        else: s += pick(1040, 1300, 14, .8)
        s += badge("1912", 540, 250, lk - e[0], GOLD, 96) + badge("DIGGING THE NEW SUBWAY", 540, 410, lk - e[0] - .08, "#fff", 50)
        if 0 < k1 < .16: s += burst("CRACK!", 560, 600, k1, 180, RED, 76, -6)
        s += stamp("STILL ON ITS TRACK", 540, 580, k3, -4, 64, TEAL)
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1870)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def bass(f, d, vol):  # plucked double bass
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) + .12 * np.sin(6 * np.pi * f * x)
        return (w * np.minimum(1, x / .008) * np.exp(-x * 4.2) * vol).astype(np.float32)
    def pno(f, d, vol):  # parlour piano: bright attack, quick decay
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x) * np.exp(-x * 6) + .25 * np.sin(6 * np.pi * f * x) * np.exp(-x * 9)
        return (w * np.minimum(1, x / .004) * np.exp(-x * 5.5) * vol).astype(np.float32)
    def pipe(f, d, vol):  # organ pipe with a little breath (the "air" voice)
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * f * x + .25 * np.sin(2 * np.pi * 4.8 * x); w = np.sin(ph) + .28 * np.sin(2 * ph) + .12 * np.sin(4 * ph) + rng.standard_normal(m) * .03
        return (w * np.minimum(1, x / .03) * np.clip((d - x) / .04, 0, 1) * vol).astype(np.float32)
    # air-organ barcarolle: E-flat major, 6/8 at dotted-quarter = 96 (new key / meter / timbre vs the last episodes)
    e8 = 60 / 96 / 3
    prog = [(77.78, (311.13, 392.0, 466.16)), (65.41, (261.63, 311.13, 392.0)), (103.83, (207.65, 261.63, 311.13)), (116.54, (233.08, 293.66, 415.30))]
    mel = [783.99, 0, 932.33, 783.99, 0, 622.25, 783.99, 0, 622.25, 523.25, 0, 622.25, 830.61, 0, 1046.5, 830.61, 0, 622.25, 698.46, 0, 587.33, 466.16, 0, 0]
    L = {l["scene"]: l for l in lines}
    def at(sc, f): return L[sc]["start"] + f * (L[sc]["end"] - L[sc]["start"])
    gain_from = L["turn"]["s0"]; tt = 0; b = 0
    while tt < DUR:
        root, ch = prog[(b // 6) % 4]; pos = b % 6; g = 1.0 + .45 * cl((tt - gain_from) / 1.5)
        if pos in (0, 3): add(mix, bass(root * (1 if pos == 0 else 1.5), e8 * 3.2, .3 * g), tt)
        add(mix, pno(ch[(0, 1, 2, 1, 2, 1)[pos]], e8 * 1.6, .05 * g), tt)
        f = mel[b % len(mel)]
        if f: add(mix, pipe(f, e8 * (1.9 if mel[(b + 1) % len(mel)] == 0 else .95), .045 * g), tt)
        tt += e8; b += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.26 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (170 * np.exp(-x * 10) + 50) * x) * np.exp(-x * 13) * .7 + rng.standard_normal(m) * np.exp(-x * 45) * .2; add(sfx, th.astype(np.float32), it)
    def crack(a_, vol=.6):
        m = int(.09 * SR); x = np.arange(m) / SR; add(sfx, (rng.standard_normal(m) * np.exp(-x * 70) * vol).astype(np.float32), a_)
    def boom(a_, vol=.9):
        m = int(.5 * SR); x = np.arange(m) / SR; add(sfx, ((np.sin(2 * np.pi * (90 * np.exp(-x * 6) + 38) * x) * np.exp(-x * 8) + rng.standard_normal(m) * np.exp(-x * 18) * .35) * vol).astype(np.float32), a_)
    def whoosh(a_, d=.9, vol=.5):
        m = int(d * SR); x = np.arange(m) / m; w = np.convolve(rng.standard_normal(m), np.ones(40) / 40, "same") * 6 * np.sin(np.pi * x) ** 2; add(sfx, (w * vol).astype(np.float32), a_)
    whoosh(at("hook", EV["hook"][0]) - .1, 1.0, .5); whoosh(at("reveal", EV["reveal"][1]), 1.3, .6); whoosh(at("reveal", EV["reveal"][3]), 1.3, .6)
    crack(at("found", EV["found"][1])); boom(at("found", EV["found"][1]) + .03, .8); boom(at("stall", EV["stall"][1]), .7); boom(at("doubt", EV["doubt"][1]), .6)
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
