#!/usr/bin/env python3
"""TH_20261210_S2 — VARIANT v2 of TH_20261206_S1 (Dancing Plague of 1518): the CURE first (stages + musicians), 7-word hook, forest-green/rose palette, hurdy-gurdy estampie music; visual v2 inserts added afterwards with tools/visual. Usage: python3 TH_20261210_S2_dancing-plague-v2.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261210_S2_dancing-plague-v2"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.06, "en-us"
LINES = [
 ("hook",    "Their cure for dancing? More dancing."),
 ("stage",   "In 1518, Strasbourg built stages and hired musicians for the dancers."),
 ("doctors", "Doctors had blamed hot blood. Their advice? Dance it out."),
 ("street",  "It all started with one woman, Frau Troffea."),
 ("spread",  "Within days, over thirty had joined her."),
 ("many",    "It backfired. As many as 400 people caught it."),
 ("end",     "By September, it stopped. Nobody knows exactly why."),
 ("share",   "Send this to the worst dancer you know."),
 ("ask",     "Brilliant or bonkers? Their cure for…"),
]
EV = {"hook": [.25, .62, .85], "stage": [.08, .45, .9], "doctors": [.06, .3, .55, .82], "street": [.08, .4, .62, .7], "spread": [.06, .3, .5, .8],
      "many": [.04, .6, .86], "end": [.06, .5, .76], "share": [.1, .55], "ask": [.06, .55]}
SAY = {"stage": "In fifteen eighteen, Strasbourg built stages and hired musicians for the dancers.",
       "many": "It backfired. As many as four hundred people caught it.",
       "ask": "Brilliant, or bonkers? Their cure for..."}  # spoken form where the caption shows digits / ellipsis
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=(1.3 if sc == "hook" else SPEED), lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.08
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.34 if i < len(LINES) - 1 else 1.3)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
NAVY = "#1b1f3b"; SKIN = "#f2c9a0"; RED = "#d7383b"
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
# ---------- palette (new: violet / mustard / brick "medieval Alsace") ----------
GOLD = "#ffd23f"; VIOLET = "#2f7d4f"; BRICK = "#d6457a"; CREAM = "#fbf5ea"; TIMBER = "#4a3a2a"; PINK = "#ff9ab8"
WALLS = ["#f6efd9", "#d8ecc8", "#f7cfd9", "#ead9b5", "#cfe0d0"]; ROOFS = ["#7a3a2a", "#2f5f3f", "#8a4a6a"]
def stars(seed=3, n=26, col="#fff", o=.7, ymax=800):
    r = random.Random(seed); return "".join(f'<circle cx="{r.randint(-100, 1180)}" cy="{r.randint(-100, ymax)}" r="{r.choice((4, 6, 8))}" fill="{col}" opacity="{o}"/>' for _ in range(n))
def house(x, w, h, wall, roof, base=1400, var=0, lit=False):
    y = base - h; c3 = w / 3; r3 = h / 3; wc = "#ffd76a" if lit else "#6f5a9c"
    g = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{wall}"/>'
    g += f'<path d="M{x} {y + r3:.0f} h{w} M{x} {y + 2 * r3:.0f} h{w} M{x + c3:.0f} {y} v{h} M{x + 2 * c3:.0f} {y} v{h}" stroke="{TIMBER}" stroke-width="12"/>'
    if var % 2 == 0: g += f'<path d="M{x} {y + r3:.0f} L{x + c3:.0f} {y + 2 * r3:.0f} M{x + w} {y + r3:.0f} L{x + 2 * c3:.0f} {y + 2 * r3:.0f}" stroke="{TIMBER}" stroke-width="10"/>'
    else: g += f'<path d="M{x} {y + 2 * r3:.0f} L{x + c3:.0f} {y + h} M{x + c3:.0f} {y + 2 * r3:.0f} L{x} {y + h} M{x + w} {y + 2 * r3:.0f} L{x + 2 * c3:.0f} {y + h} M{x + 2 * c3:.0f} {y + 2 * r3:.0f} L{x + w} {y + h}" stroke="{TIMBER}" stroke-width="10"/>'
    for cx_, cy_ in ((1, 0), (1, 1)) + (((0, 0), (2, 0)) if var % 2 else ()):
        g += f'<rect x="{x + cx_ * c3 + c3 * .22:.0f}" y="{y + cy_ * r3 + r3 * .2:.0f}" width="{c3 * .56:.0f}" height="{r3 * .58:.0f}" rx="6" fill="{wc}" stroke="{NAVY}" stroke-width="6"/>'
    if var % 2 == 0: g += f'<path d="M{x + c3 * 1.18:.0f} {base} v{-r3 * .62:.0f} q{c3 * .32:.0f} {-r3 * .3:.0f} {c3 * .64:.0f} 0 v{r3 * .62:.0f}Z" fill="#3d2418" stroke="{NAVY}" stroke-width="6"/>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{NAVY}" stroke-width="9"/>'
    return g + f'<path d="M{x - 26} {y + 6} L{x + w / 2:.0f} {y - w * .6:.0f} L{x + w + 26} {y + 6}Z" fill="{roof}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
def spire(x, base, col, s=1.):
    g = f'<g transform="translate({x},{base}) scale({s})"><rect x="-90" y="-900" width="180" height="900" fill="{col}" stroke="{NAVY}" stroke-width="8"/><path d="M-104 -900 L0 -1290 L104 -900Z" fill="{col}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M0 -1290 v-70 M-22 -1330 h44" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    g += "".join(f'<path d="M-32 {yy + 120} v-80 q32 -56 64 0 v80Z" fill="{NAVY}" opacity=".35"/>' for yy in (-860, -620)) + f'<circle cx="0" cy="-420" r="46" fill="{NAVY}" opacity=".3"/>'
    return g + '</g>'
def cobbles(col, col2, base=1400, seed=7):
    r = random.Random(seed); s = f'<rect x="-200" y="{base}" width="{W + 400}" height="1100" fill="{col}"/><rect x="-200" y="{base}" width="{W + 400}" height="16" fill="{NAVY}" opacity=".3"/>'
    for row in range(8):
        y = base + 46 + row * 84
        for i in range(12): s += f'<rect x="{-180 + i * 130 + (65 if row % 2 else 0) + r.randint(-8, 8)}" y="{y}" width="96" height="42" rx="20" fill="{col2}" opacity=".55"/>'
    return s
HOUSES = [(-130, 300, 620), (180, 270, 760), (460, 250, 560), (720, 300, 700), (1030, 260, 600)]
def street(c1, c2, gcol, gcol2, sky="", hscale=1., base=1400, sp=None, lit=False, wshift=0, shade=0.):
    s = grad(c1, c2) + sky + (spire(sp[0], base, sp[1], sp[2]) if sp else "")
    for i, (x, w, h) in enumerate(HOUSES): s += house(x, w, int(h * hscale), WALLS[(i + wshift) % 5], ROOFS[(i + wshift) % 3], base, i + wshift, lit)
    if shade: s += f'<rect x="-200" y="-200" width="{W + 400}" height="{base + 200}" fill="#1a1440" opacity="{shade}"/>'
    return s + cobbles(gcol, gcol2, base)
DUSK = street("#1f3a2c", "#e88aa6", "#4f6f74", "#6f8f90", stars(5, 22, "#fff", .6, 600), .62, lit=True, shade=.18)
DAY = street("#bfe3b4", "#fff6dc", "#b9a58a", "#d4c2a4", "<!--SKY-->", 1., sp=(180, "#9cc7c2", .92), wshift=1)
SQUARE = street("#8fcf9f", "#fbe6ee", "#9aa58f", "#b8c2aa", '<g fill="#fff" opacity=".8"><ellipse cx="800" cy="260" rx="150" ry="42"/><ellipse cx="710" cy="232" rx="90" ry="42"/></g>', .8, sp=(880, "#7fb5c9", .95), wshift=3)
FAIR = street("#e9779e", "#ffe6c9", "#a8845a", "#c49e72", '<circle cx="200" cy="300" r="100" fill="#fff6c9"/>', .55, wshift=4)
NIGHT = street("#0f2418", "#3f6e52", "#2f4a5a", "#45657a", stars(11, 30, "#fff", .8, 520), .62, base=1150, lit=True, wshift=0, shade=.28)
DAWN = street("#f0b28a", "#fdf0d0", "#b09a8a", "#c8b4a4", '<circle cx="540" cy="760" r="170" fill="#fff0b8" opacity=".9"/>', .7, sp=(900, "#d98f7a", .9), wshift=2)
def study():
    s = grad("#2a2438", "#4f3a5c") + "".join(f'<rect x="{x}" y="{y}" width="330" height="22" rx="6" fill="{TIMBER}" stroke="{NAVY}" stroke-width="7"/>' for x, y in ((60, 560), (690, 470), (690, 720)))
    r = random.Random(4)
    for x, y in ((60, 560), (690, 470), (690, 720)):
        for i in range(4):
            hh = r.choice((70, 96, 120)); c = r.choice(("#7fd6c2", GOLD, PINK, "#b9a7f0", "#ff9a5a"))
            s += f'<rect x="{x + 24 + i * 76}" y="{y - hh}" width="50" height="{hh}" rx="14" fill="{c}" stroke="{NAVY}" stroke-width="7"/><rect x="{x + 38 + i * 76}" y="{y - hh - 22}" width="22" height="26" rx="5" fill="#d9c8a8" stroke="{NAVY}" stroke-width="6"/>'
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="1100" fill="#6b3f2a"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".35"/>'
    return s + "".join(f'<path d="M{-200 + i * 170} 1430 L{-270 + i * 200} 2100" stroke="#55301f" stroke-width="8"/>' for i in range(10))
STUDY = study()
def note(x, y, s=1., col=GOLD, rot=0.):
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s})"><path d="M20 -4 V-96 q34 8 40 46" stroke="{NAVY}" stroke-width="20" fill="none" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="0" cy="0" rx="28" ry="20" transform="rotate(-20)" fill="{col}" stroke="{NAVY}" stroke-width="8"/><path d="M20 -4 V-96 q34 8 40 46" stroke="{col}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
def notes(x, y, t, n=3, spread=260):
    s = ""
    for i in range(n):
        ph = (t * .7 + i / n) % 1; s += f'<g opacity="{cl(1.6 - 1.6 * ph):.2f}">' + note(x + (i - (n - 1) / 2) * spread / n + 30 * math.sin(t * 4 + i * 2), y - ph * 240, .8, [GOLD, PINK, "#fff"][i % 3], 12 * math.sin(t * 5 + i)) + '</g>'
    return s
def nomusic(x, y, k):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})"><circle r="112" fill="#fff" stroke="{NAVY}" stroke-width="10"/>' + note(-14, 40, 1.15, NAVY) + f'<circle r="96" fill="none" stroke="#e23b3b" stroke-width="20"/><path d="M-68 -68 L68 68" stroke="#e23b3b" stroke-width="20" stroke-linecap="round"/></g>'
def sweat(x, y, t, s=1.):
    g = ""
    for i in range(4):
        ph = (t * 1.8 + i * .25) % 1; a = [-2.5, -2.0, -1.1, -.6][i]; d = 110 + ph * 90
        g += f'<path d="M0 -16 q14 18 0 28 q-14 -10 0 -28Z" transform="translate({x + d * math.cos(a) * s:.0f},{y + d * math.sin(a) * s:.0f}) scale({s * 1.3:.2f})" fill="#8fd8ff" stroke="{NAVY}" stroke-width="5" opacity="{1 - ph:.2f}"/>'
    return g
def swoosh(x, y, t, s=1., col="#fff"):
    g = ""
    for sg in (1, -1):
        w_ = 6 * math.sin(t * 9)
        g += f'<path d="M{x + sg * 250 * s:.0f} {y - 260 * s:.0f} q{sg * (60 + w_) * s:.0f} {130 * s:.0f} 0 {260 * s:.0f}" stroke="{col}" stroke-width="12" fill="none" stroke-linecap="round" opacity=".75"/><path d="M{x + sg * 300 * s:.0f} {y - 170 * s:.0f} q{sg * (36 - w_) * s:.0f} {70 * s:.0f} 0 {140 * s:.0f}" stroke="{col}" stroke-width="10" fill="none" stroke-linecap="round" opacity=".55"/>'
    return g
def flask(x, y, t, s=1.):
    g = f'<g transform="translate({x},{y}) scale({s:.3f})">'
    for i in range(3): g += f'<path d="M{-50 + i * 50} 190 q-26 -40 0 -{70 + 14 * math.sin(t * 13 + i * 2):.0f} q26 {30 + 6 * math.sin(t * 11 + i):.0f} 0 70Z" fill="{"#ff9a3a" if i != 1 else GOLD}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    g += f'<circle cx="0" cy="0" r="130" fill="#e9f3ff" stroke="{NAVY}" stroke-width="10"/><rect x="-36" y="-250" width="72" height="140" fill="#e9f3ff" stroke="{NAVY}" stroke-width="10"/><rect x="-52" y="-270" width="104" height="30" rx="10" fill="#e9f3ff" stroke="{NAVY}" stroke-width="9"/><rect x="-31" y="-236" width="62" height="130" fill="#e9f3ff"/>'
    g += f'<path d="M-121 -20 Q-60 {-44 + 10 * math.sin(t * 10):.0f} 0 -20 Q60 {4 - 10 * math.sin(t * 10):.0f} 121 -20 A124 124 0 0 1 -121 -20Z" fill="#e23b3b"/>'
    for i in range(5):
        ph = (t * 1.6 + i * .21) % 1; g += f'<circle cx="{-70 + i * 35}" cy="{90 - ph * 300:.0f}" r="{10 + 6 * (i % 2)}" fill="#ff8f8f" stroke="{NAVY}" stroke-width="4" opacity="{cl(1.3 - ph):.2f}"/>'
    return g + '</g>'
def scroll(x, y, k, rows, rot=3):
    if k <= 0: return ""
    sc = back(k / .14); g = f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><rect x="-250" y="-250" width="500" height="500" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
    for yy in (-250, 250): g += f'<rect x="-285" y="{yy - 34}" width="570" height="68" rx="34" fill="#f0d9a8" stroke="{NAVY}" stroke-width="10"/>'
    for i, (tx_, sz, c) in enumerate(rows): g += txt(tx_, 0, -100 + i * 120, sz, c, 0)
    return g + '</g>'
def stage(x, y, k):
    if k <= 0: return ""
    sc = back(k / .16); g = f'<g transform="translate({x},{y + 150}) scale(1,{sc:.3f}) translate(0,-150)">'
    g += "".join(f'<rect x="{px}" y="-440" width="24" height="440" fill="{TIMBER}" stroke="{NAVY}" stroke-width="7"/>' for px in (-392, 368))
    g += f'<path d="M-380 -430 Q0 -350 380 -430" stroke="{NAVY}" stroke-width="7" fill="none"/>'
    for i in range(9):
        fx = -340 + i * 85; fy = -430 + 80 * (1 - ((fx / 380) ** 2)) * .98
        g += f'<path d="M{fx - 30} {fy - 4:.0f} h60 l-30 70Z" fill="{[BRICK, VIOLET, GOLD][i % 3]}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    g += f'<rect x="-420" y="0" width="840" height="56" rx="8" fill="#c08a52" stroke="{NAVY}" stroke-width="9"/><rect x="-400" y="56" width="800" height="110" fill="#8a5a30" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<path d="M{-300 + i * 100} 60 v102" stroke="{NAVY}" stroke-width="6" opacity=".5"/>' for i in range(7))
    return g + '</g>'
def drum(x, y, s=1., hit=0.):
    return f'<g transform="translate({x},{y + 6 * hit:.0f}) scale({s})"><rect x="-70" y="-50" width="140" height="110" fill="{BRICK}" stroke="{NAVY}" stroke-width="8"/><path d="M-70 -50 L-35 60 L0 -50 L35 60 L70 -50" stroke="{GOLD}" stroke-width="7" fill="none"/><ellipse cx="0" cy="-50" rx="70" ry="20" fill="{CREAM}" stroke="{NAVY}" stroke-width="8"/></g>'
def horn(x, y, s=1., rot=0.):
    return f'<g transform="translate({x},{y}) rotate({rot:.1f}) scale({s})"><path d="M0 -12 L190 -34 L230 -70 L230 70 L190 34 L0 12Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/></g>'
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
# ---------- characters (same family as person() in TH_002: thick navy outline, flat colour, big round head) ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "stop": (120, -120), "wave": (14, -150), "think": (14, -150), "hips": (40, -40)}
# kind: (top colour, lower colour, long skirt/robe, headwear, hair)
KINDS = {"troffea": ("#d6457a", "#d6457a", True, "coif", "#7a3b1e"), "w_green": ("#3f9c6b", "#3f9c6b", True, "coif", "#3b2418"), "w_blue": ("#3d6fc4", "#3d6fc4", True, "coif", "#3b2418"), "w_must": ("#e0a52e", "#e0a52e", True, "coif", "#3b2418"),
         "husband": ("#8a6a3f", "#4a4a6a", False, "straw", "#3b2418"), "m_green": ("#4c9a57", "#5a4a3a", False, "cap", "#3b2418"), "m_plum": ("#8a4fa8", "#3d3d55", False, "cap", "#5a3a26"), "m_must": ("#e0a52e", "#6a3a2e", False, "cap", "#2a2a3a"),
         "doctor": ("#1f3a2c", "#1f3a2c", True, "scholar", "#eee"), "piper": ("#e0572e", "#2e7d6b", False, "feather", "#3b2418"), "drummer": ("#3d6fc4", "#8c3b2a", False, "feather", "#5a3a26")}
CROWD = ["w_green", "m_plum", "w_blue", "m_green", "w_must", "m_must", "husband"]
def person(x, y, s=1., t=0., kind="troffea", mood="ok", flip=False, arm="down", rot=0., dance=0., ph=0., blink=False):
    col, col2, skirt, hat, hair = KINDS[kind]; woman = hat == "coif"; w_ = t * 9 + ph; sw = math.sin(w_) * dance
    by = -abs(math.sin(w_)) * 30 * dance; rot += 8 * sw
    g = f'<g transform="translate({x:.1f},{y + by:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    if woman: g += f'<path d="M-104 -400 Q-124 -290 -84 -262 L84 -262 Q124 -290 104 -400Z" fill="#fff" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    for sg in (1, -1):
        lift = max(0, sg * sw) * 30
        if skirt: g += f'<g transform="translate({sg * 36},{-30 - lift:.0f})"><rect x="-30" y="0" width="64" height="32" rx="14" fill="#4a2c1c" stroke="{NAVY}" stroke-width="8"/></g>'
        else: g += f'<g transform="translate({sg * 34},-110) rotate({sg * 22 * sw:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#4a2c1c" stroke="{NAVY}" stroke-width="8"/></g>'
    if skirt:
        k_ = 18 * sw
        g += f'<path d="M-70 -170 L{-128 + k_:.0f} -22 Q{k_:.0f} 6 {128 + k_:.0f} -22 L70 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
        if woman: g += f'<path d="M-36 -168 L{-52 + k_:.0f} -30 Q{k_:.0f} -16 {52 + k_:.0f} -30 L36 -168Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
        g += f'<rect x="-72" y="-300" width="144" height="150" rx="44" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
        if woman: g += f'<path d="M-40 -298 Q0 -256 40 -298" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/><path d="M-22 -250 L22 -214 M22 -250 L-22 -214 M-22 -208 L22 -176 M22 -208 L-22 -176" stroke="{NAVY}" stroke-width="5" opacity=".55"/>'
        else: g += f'<path d="M-58 -300 Q0 -236 58 -300 L40 -300 Q0 -262 -40 -300Z" fill="#e9dcc0" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/><rect x="-74" y="-190" width="148" height="22" fill="{GOLD}" stroke="{NAVY}" stroke-width="6"/>'
    else:
        g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/><rect x="-82" y="-176" width="164" height="22" fill="#4a2c1c" stroke="{NAVY}" stroke-width="6"/><path d="M-30 -300 L0 -256 L30 -300Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    la, ra = ARMS.get(arm, (0, 0))
    if arm == "dance": la, ra = 105 + 52 * math.sin(w_), -(105 - 52 * math.sin(w_))
    if arm == "wave": ra += math.sin(t * 11) * 20
    if arm == "stop": la += math.sin(t * 13) * 14; ra -= math.sin(t * 13) * 14
    sh = 74 if skirt else 86
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * sh},-270) rotate({ar:.1f})"><rect x="-17" y="-14" width="34" height="104" rx="17" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if hat == "scholar": g += f'<path d="M-66 -334 Q-56 -238 0 -226 Q56 -238 66 -334 Q0 -296 -66 -334Z" fill="#f4f0e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    if woman: g += f'<circle cx="-62" cy="-350" r="14" fill="#ff9aa2" opacity=".6"/><circle cx="66" cy="-350" r="14" fill="#ff9aa2" opacity=".6"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/><path d="M-58 -436 L-22 -428 M62 -436 L26 -428" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>'
    elif mood in ("grin", "wink"):
        le = f'<path d="M-46 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>' if mood == "grin" else f'<path d="M-46 -390 h32" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
        g += le + f'<path d="M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="{RED if woman else "#fff"}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        if blink: g += f'<path d="M-42 -390 h24 M22 -390 h24" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
        else: g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/>'
        g += f'<path d="M-26 {-338 if mood == "ok" else -326} q28 {24 if mood == "ok" else -16} 56 0" stroke="{RED if woman else NAVY}" stroke-width="{11 if woman else 8}" fill="none" stroke-linecap="round"/>'
        if mood == "think": g += f'<path d="M-50 -428 L-14 -420 M58 -432 L20 -420" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/>'
    if woman: g += f'<path d="M-98 -392 Q-94 -488 0 -484 Q94 -488 98 -392 Q52 -446 0 -440 Q-52 -446 -98 -392Z" fill="#fff" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-70 -418 Q-40 -444 -8 -440" stroke="{hair}" stroke-width="12" fill="none" stroke-linecap="round"/>'
    else:
        if hat != "scholar": g += f'<path d="M-92 -396 Q-90 -482 0 -478 Q90 -482 92 -396 Q50 -440 -92 -396Z" fill="{hair}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
        if hat in ("cap", "feather"): g += f'<path d="M-104 -436 Q-100 -528 6 -520 Q116 -512 108 -430 Q0 -470 -104 -436Z" fill="{col2 if hat == "cap" else VIOLET}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
        if hat == "feather": g += f'<path d="M60 -492 q70 -100 124 -40 q-70 -6 -96 70Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
        if hat == "straw": g += f'<path d="M-84 -452 q0 -78 84 -78 q84 0 84 78Z" fill="#f0d27a" stroke="{NAVY}" stroke-width="8"/><ellipse cx="0" cy="-450" rx="138" ry="24" fill="#f0d27a" stroke="{NAVY}" stroke-width="8"/>'
        if hat == "scholar": g += f'<path d="M-110 -440 L-92 -506 Q0 -530 92 -506 L110 -440 Q0 -466 -110 -440Z" fill="#2c2440" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><circle cx="-30" cy="-390" r="28" fill="none" stroke="{NAVY}" stroke-width="6"/><circle cx="34" cy="-390" r="28" fill="none" stroke="{NAVY}" stroke-width="6"/>'
    return g + '</g>'
def dancer(x, y, s, t, i, k=1., mood="shock"):
    """crowd member i popping in with progress k"""
    if k <= 0: return ""
    return person(x, y, s * back(k / .12), t, CROWD[i % len(CROWD)], mood, flip=i % 2 == 1, arm="dance", dance=1, ph=i * 1.7)
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
JOIN = [(150, 1440, .6), (930, 1440, .6), (330, 1420, .56), (760, 1420, .56), (120, 1570, .8), (960, 1570, .8), (300, 1530, .7), (790, 1530, .7)]
ROWS = [(1225, .34, 10), (1290, .4, 9), (1370, .48, 8), (1462, .58, 7), (1570, .7, 6)]
def title():
    return txt("THEIR CURE FOR", 540, 340, 96, "#fff", 22) + txt("DANCING?", 540, 460, 108, "#fff", 22) + txt("MORE DANCING.", 540, 600, 104, GOLD, 26)
def band(t, k=1.):
    if k <= 0: return ""
    hit = max(0, math.sin(t * 18)); sc_ = back(k / .12)
    return person(360, 1190, .72 * sc_, t, "drummer", "grin", arm="hold", dance=.5) + drum(400, 1060, .7 * sc_, hit) + person(700, 1190, .72 * sc_, t, "piper", "grin", flip=True, arm="hold", dance=.5, ph=2) + horn(650, 950, .62 * sc_, 168 + 5 * math.sin(t * 9)) + notes(530, 760, t, 4, 520)
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += FAIR + stage(540, 1190, 1) + band(t)
        for i, (x, y, sc_) in enumerate(((250, 1470, .6), (830, 1470, .6))): s += dancer(x, y, sc_, t, i + 2)
        s += person(260, 1600, 1.0, t, "doctor", "grin", arm="point") + person(780, 1600, 1.0, t, "troffea", "shock", flip=True, arm="dance", dance=1)
        s += title() + stamp("PRESCRIBED!", 560, 880, lk - e[0], -8, 92, BRICK)
    elif n == "street":
        q = cl((lk - .3) / .38) * 4 + .5; f = q % 1; moon = int(q) % 2 == 1; night = math.sin(math.pi * f) if moon else 0
        bx, by_ = 330 + 420 * f, 770 - 390 * math.sin(math.pi * f)
        body = (f'<circle cx="{bx:.0f}" cy="{by_:.0f}" r="70" fill="#fff3c4" stroke="{NAVY}" stroke-width="8"/><circle cx="{bx + 26:.0f}" cy="{by_ - 16:.0f}" r="50" fill="#5a4a9a"/>' if moon else f'<circle cx="{bx:.0f}" cy="{by_:.0f}" r="76" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>')
        s += DAY.replace("<!--SKY-->", body) + f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 600}" fill="#1a1440" opacity="{.5 * night:.2f}"/>'
        s += person(820, 1570, 1.0, t, "husband", "shock", flip=True, arm="hips") + swoosh(400, 1290, t, 1.05) + person(400, 1570, 1.15, t, "troffea", "shock", arm="dance", dance=1) + sweat(400, 1130, t)
        s += badge("WHERE IT BEGAN", 540, 270, lk - e[0], "#fff", 60) + stamp("ONE WOMAN", 560, 540, lk - e[1], 8, 120, BRICK) + badge("FRAU TROFFEA", 400, 780, lk - e[3], GOLD, 56)
    elif n == "spread":
        s += SQUARE
        for i, (x, y, sc_) in enumerate(JOIN): s += dancer(x, y, sc_, t, i, lk - (e[1] + i * .035 if i < 4 else e[3] + (i - 4) * .03))
        s += swoosh(540, 1300, t, 1.0) + person(540, 1580, 1.08, t, "troffea", "shock", arm="dance", dance=1)
        s += badge("WITHIN DAYS", 540, 280, lk - e[0], "#fff", 64) + burst("30+", 800, 640, lk - e[2], 200, BRICK, 130, -8) + badge("JOINED HER", 790, 830, lk - e[2] - .04, GOLD, 54)
    elif n == "doctors":
        b = lk >= e[2]; dn = lk > e[3] + .04
        s += STUDY + person(200, 1590, 1.0, t, "doctor", "grin" if dn else "think", arm="dance" if dn else "point", dance=.7 if dn else 0)
        s += badge("THE DOCTORS", 540, 270, lk - e[0], "#fff", 66)
        if not b: s += flask(760, 1130, t, 1.0) + burst("HOT BLOOD", 700, 690, lk - e[1], 250, "#e23b3b", 70, -6)
        else:
            s += flask(900, 1330, t, .5) + scroll(690, 800, lk - e[2], [("THEIR", 84, NAVY), ("CURE?", 110, BRICK)])
            s += stamp("DANCE IT OUT", 620, 925, lk - e[3], -7, 76, VIOLET)
    elif n == "stage":
        s += FAIR + stage(540, 1190, lk - e[0] + .05) + band(t, lk - e[1])
        for i, (x, y, sc_) in enumerate(((250, 1470, .6), (830, 1470, .6), (400, 1440, .52), (680, 1440, .52))): s += dancer(x, y, sc_, t, i + 2, lk - e[1] - i * .03)
        s += dancer(150, 1570, .8, t, 0) + dancer(940, 1570, .8, t, 1) + person(540, 1590, .98, t, "troffea", "shock", arm="dance", dance=1)
        s += badge("STRASBOURG, 1518", 540, 270, lk - e[0], "#fff", 60) + badge("BUILT STAGES", 540, 400, lk - e[0] - .05, GOLD, 56) + stamp("HIRED MUSICIANS", 540, 620, lk - e[1], -7, 64, VIOLET)
    elif n == "many":
        s += NIGHT
        wave = max(0, lk - e[2])
        for r_, (y, sc_, cnt) in enumerate(ROWS):
            for c in range(cnt):
                i = r_ * 3 + c; x = 540 + (c - (cnt - 1) / 2) * (1000 / cnt) + (30 if r_ % 2 else 0)
                s += person(x, y - 60 * math.sin(cl(wave * 6 - c * .08) * math.pi), sc_, t, CROWD[i % 7] if not (r_ == 4 and c == 3) else "troffea", "shock", flip=i % 2 == 1, arm="dance", dance=1, ph=i * 1.3)
        s += stamp("IT BACKFIRED", 540, 300, lk - e[0], -5, 72, BRICK)
        if lk > .14:
            num = int(34 + 366 * ease((lk - .14) / (e[1] - .14))); big = lk >= e[1]; sc_ = (1 + .5 * math.exp(-(lk - e[1]) * 40)) if big else 1
            s += txt("AS MANY AS", 540, 420, 76, "#fff", 20) + f'<g transform="translate(540,690) scale({sc_:.3f})">' + txt(str(400 if big else num), 0, 0, 290 if big else 230, GOLD if big else "#fff", 34) + '</g>'
            if big: s += badge("CAUGHT IT", 540, 800, lk - e[1] - .03, VIOLET, 62, "#fff")
    elif n == "end":
        s += DAWN
        out = ease(cl((lk - e[0]) / .5))
        s += person(170 - 420 * out, 1500, .7, t, "m_plum", "ok", flip=True, arm="down", dance=.25) + person(930 + 420 * out, 1500, .7, t, "w_green", "ok", arm="down", dance=.25, ph=2)
        s += person(330, 1580, 1.1, t, "troffea", "ok", arm="down", blink=(t * 1.3) % 1 < .12) + person(790, 1580, 1.05, t, "doctor", "think", flip=True, arm="think")
        s += badge("SEPTEMBER", 540, 270, lk - e[0], "#fff", 70) + badge("IT STOPPED", 540, 410, lk - e[0] - .05, GOLD, 60)
        k1 = lk - e[1]
        if k1 > 0:
            for i, (qx, qy, qs) in enumerate(((560, 730, 250), (360, 670, 150), (760, 660, 150))): s += f'<g transform="translate({qx},{qy + 14 * math.sin(t * 6 + i * 2):.0f}) rotate({(-12, 10, -8)[i]}) scale({back((k1 - i * .03) / .12):.3f})">' + txt("?", 0, 0, qs, [GOLD, "#fff", PINK][i], 26) + '</g>'
        s += stamp("NOBODY KNOWS WHY", 540, 895, lk - e[2], 5, 70, VIOLET)
    elif n == "share":
        s += DUSK + person(540, 1600, 1.12, t, "troffea", "wink" if lk > e[1] else "grin", arm="dance", dance=.6)
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,600) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("THE WORST", 0, -60, 84, NAVY, 0) + txt("DANCER", 0, 60, 104, BRICK, 0) + txt("YOU KNOW", 0, 175, 96, BRICK, 0) + '</g>'
        s += f'<g transform="translate({850 + 50 * math.sin(t * 3):.0f},{1010 - 30 * math.cos(t * 3):.0f}) rotate(-18)"><path d="M-80 0 L80 -50 L20 50Z" fill="#fff" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M80 -50 L-10 14 L20 50" fill="#dfe8f5" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/></g>' if k > .1 else ""
    elif n == "ask":
        s += (FAIR + stage(540, 1190, 1) + band(t) + person(260, 1600, 1.0, t, "doctor", "grin", arm="point") + person(780, 1600, 1.0, t, "troffea", "shock", flip=True, arm="dance", dance=1)) if lk > e[1] else (DUSK + swoosh(540, 1230, t, 1.2) + person(540, 1560, 1.28, t, "troffea", "shock", arm="dance", dance=1, ph=1.2))
        k = lk - e[0]; sw = 6 * math.sin(t * 5); k1 = lk - e[1]
        if k > 0 and k1 <= 0:
            sc = back(k / .12)
            s += f'<g transform="translate(170,900) rotate({-6 + sw:.1f}) scale({sc:.3f})"><circle cx="-50" cy="0" r="66" fill="{VIOLET}" stroke="{NAVY}" stroke-width="9"/><circle cx="50" cy="0" r="66" fill="{VIOLET}" stroke="{NAVY}" stroke-width="9"/><circle cx="0" cy="-44" r="76" fill="{VIOLET}" stroke="{NAVY}" stroke-width="9"/><rect x="-80" y="-30" width="160" height="80" fill="{VIOLET}"/><path d="M14 30 L-34 130 L4 122 L-16 210 L52 96 L14 104 L44 30Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/></g>'
            s += f'<g transform="translate(910,900) rotate({6 - sw:.1f}) scale({sc:.3f})"><circle r="104" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/><circle cx="-36" cy="-22" r="26" fill="#fff" stroke="{NAVY}" stroke-width="6"/><circle cx="36" cy="-22" r="26" fill="#fff" stroke="{NAVY}" stroke-width="6"/><circle cx="-36" cy="-20" r="9" fill="{NAVY}"/><circle cx="36" cy="-20" r="9" fill="{NAVY}"/><ellipse cx="0" cy="48" rx="22" ry="28" fill="{NAVY}"/><path d="M-70 -72 L-30 -62 M70 -72 L30 -62" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/></g>'
            s += badge("BRILLIANT", 190, 1170, k, VIOLET, 50, "#fff") + badge("BONKERS", 890, 1170, k, GOLD, 52)
            s += f'<g transform="translate(540,400) scale({sc * (1 + .03 * math.sin(t * 7)):.3f})">' + txt("BRILLIANT OR", 0, -60, 110, "#fff", 24) + txt("BONKERS?", 0, 96, 140, GOLD, 26) + '</g>'
        if k1 > 0:
            f = ease(k1 / .16); s += f'<g opacity="{f:.2f}">' + title() + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1518)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def pipe(f, d, vol):  # recorder-ish: sine + soft octave, gentle vibrato, breathy attack
        m = int(d * SR); x = np.arange(m) / SR; v = 1 + .004 * np.sin(2 * np.pi * 6 * x)
        return ((np.sin(2 * np.pi * f * v * x) + .22 * np.sin(4 * np.pi * f * v * x)) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .04) * vol).astype(np.float32)
    # medieval estampie in G mixolydian, 3/4 at 126 bpm: hurdy-gurdy style buzzing drone (G+D), bright shawm-ish tune, tabor on 1 (new meter/key/timbre vs S1 jig and v1 reel)
    q = 60 / 126
    def shawm(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * f * x * (1 + .003 * np.sin(2 * np.pi * 5 * x))
        w = np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph) + .15 * np.sin(4 * ph)
        return (w * .5 * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .03) * vol).astype(np.float32)
    def drone(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; saw = 2 * ((f * x) % 1) - 1; saw = np.convolve(saw, np.ones(8) / 8, "same")
        return (saw * (1 + .15 * np.sin(2 * np.pi * 7.5 * x)) * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .05) * vol).astype(np.float32)
    add(mix, drone(98, DUR + .5, .07), 0); add(mix, drone(146.8, DUR + .5, .05), 0)
    mel = [392, 440, 493.9, 523.3, 0, 493.9, 440, 0, 392, 349.2, 392, 440, 392, 0, 0, 587.3, 523.3, 493.9, 523.3, 0, 440, 493.9, 392, 0,
           587.3, 659.3, 587.3, 523.3, 493.9, 440, 523.3, 0, 493.9, 440, 0, 392, 349.2, 392, 440, 493.9, 440, 392, 392, 0, 0, 293.7, 349.2, 392]
    tt = 0; i = 0
    while tt < DUR:
        if i % 3 == 0:
            m = int(.2 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (100 * np.exp(-x * 9) + 60) * x) * np.exp(-x * 15) * .3; add(mix, th.astype(np.float32), tt)
        f = mel[i % 48]
        if f: add(mix, shawm(f, q * (1.85 if mel[(i + 1) % 48] == 0 else .9), .06), tt)
        tt += q / 1; i += 1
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
