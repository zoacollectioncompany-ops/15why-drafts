#!/usr/bin/env python3
"""TH_20261208_S1 — Joseph Bazalgette and the Great Stink of London (1858). Usage: python3 TH_20261208_S1_great-stink.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261208_S1_great-stink"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 0.94, "en-us"; SPD = {"hook": 1.2}  # hook stays under 2.0 s, the rest is paced for a 30 s cut
LINES = [
 ("hook",   "This man saved London from a smell."),
 ("river",  "In summer 1858, heat baked the River Thames, full of London's sewage. They called it the Great Stink."),
 ("parl",   "Parliament soaked its curtains in chemicals. Lawmakers covered their noses."),
 ("law",    "In just 18 days, they passed a law to fix it."),
 ("build",  "Engineer Joseph Bazalgette built 1,100 miles of sewers."),
 ("today",  "London still uses them today."),
 ("share",  "Send this to someone who never takes out the trash."),
 ("ask",    "Hero or plumber?"),
]
EV = {"hook": [.12, .6], "river": [.04, .2, .5, .8], "parl": [.05, .3, .68], "law": [.08, .5, .82], "build": [.06, .5, .82], "today": [.1, .55], "share": [.1, .6], "ask": [.1]}
SAY = {"river": "In summer eighteen fifty-eight, heat baked the River Thames, full of London's sewage. They called it the Great Stink.",
       "law": "In just eighteen days, they passed a law to fix it.",
       "build": "Engineer Joseph Bazalgette built eleven hundred miles of sewers."}  # spoken form where the caption shows digits
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPD.get(sc, SPEED), lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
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
# ---------- palette (new: murky Thames green / sandstone / brick red "Victorian London") ----------
GOLD = "#ffd23f"; STK = "#b9e23a"; STONE = "#d8b978"; CREAM = "#fff4dc"; TEAL = "#1f8a8a"; BRICK = "#b5523a"; MUD = "#7d7a34"
def stink(x, y, t, n=3, s=1., o=.9, gap=70):
    out = ""
    for i in range(n):
        dy = -((t * 70 + i * 45) % 120); sw = 26 * math.sin(t * 3 + i * 1.7)
        out += f'<path d="M{x + i * gap * s:.0f} {y + dy:.0f} q{(40 + sw) * s:.0f} {-50 * s:.0f} 0 {-100 * s:.0f} q{(-40 - sw) * s:.0f} {-50 * s:.0f} 0 {-100 * s:.0f} q{(40 + sw) * s:.0f} {-50 * s:.0f} 0 {-100 * s:.0f}" stroke="{STK}" stroke-width="{16 * s:.0f}" fill="none" stroke-linecap="round" opacity="{o * (1 + dy / 170):.2f}"/>'
    return out
def parliament(y=1180):
    s = f'<rect x="250" y="{y - 420}" width="170" height="420" fill="{STONE}" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<path d="M{250 + i * 85 - 12} {y - 420} l12 -60 l12 60Z" fill="{STONE}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>' for i in range(3))
    s += f'<path d="M335 {y - 470} v-70" stroke="{NAVY}" stroke-width="8"/><path d="M335 {y - 540} h70 v40 h-70Z" fill="#e23b3b" stroke="{NAVY}" stroke-width="6"/>'
    s += f'<rect x="-60" y="{y - 260}" width="1200" height="260" fill="{STONE}" stroke="{NAVY}" stroke-width="9"/>'
    s += "".join(f'<rect x="{-30 + i * 62}" y="{y - 215}" width="26" height="160" rx="13" fill="#7a6540"/>' for i in range(19))
    s += "".join(f'<path d="M{-60 + i * 120} {y - 260} l20 -60 l20 60Z" fill="{STONE}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>' for i in range(11))
    s += f'<rect x="850" y="{y - 480}" width="130" height="480" fill="{STONE}" stroke="{NAVY}" stroke-width="9"/><path d="M832 {y - 480} L915 {y - 620} L998 {y - 480}Z" fill="#5f7a6a" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    s += f'<circle cx="915" cy="{y - 390}" r="46" fill="#fff8e6" stroke="{NAVY}" stroke-width="8"/><path d="M915 {y - 390} v-28 M915 {y - 390} h20" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>'
    return s
def thames(t, y0=1180, c1=MUD, c2="#5f5c26", dirty=True):
    s = f'<rect x="-200" y="{y0}" width="{W + 400}" height="1100" fill="{c1}"/><rect x="-200" y="{y0}" width="{W + 400}" height="14" fill="{NAVY}" opacity=".3"/>'
    for i in range(14):
        x = (i * 230 + t * 50 * (1 if i % 2 else -1)) % 1500 - 200; yy = y0 + 50 + (i % 7) * 62
        s += f'<path d="M{x:.0f} {yy} q30 -16 60 0 q30 16 60 0" stroke="{c2}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    if dirty:
        r = random.Random(5)
        for i in range(12):
            bx = r.randint(0, 1080); by = y0 + r.randint(40, 420); rr = 10 + 8 * (1 + math.sin(t * 4 + i * 1.3))
            s += f'<circle cx="{bx}" cy="{by}" r="{rr:.0f}" fill="#a5a04a" stroke="{c2}" stroke-width="5"/>'
    return s
def quay(y=1440):
    s = f'<path d="M-200 {y - 62} H1300" stroke="{NAVY}" stroke-width="12"/>' + "".join(f'<rect x="{-20 + i * 190}" y="{y - 80}" width="30" height="84" rx="8" fill="#6b6680" stroke="{NAVY}" stroke-width="7"/>' for i in range(7))
    return s + f'<rect x="-200" y="{y}" width="{W + 400}" height="900" fill="#9a958a"/><rect x="-200" y="{y}" width="{W + 400}" height="34" fill="#b8b3a6" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<path d="M{-100 + i * 260 + (j % 2) * 130} {y + 110 + j * 90} h200" stroke="#827d72" stroke-width="7" stroke-linecap="round"/>' for i in range(6) for j in range(5))
def london_bg(t, sk=True):
    s = grad("#2f5a52", "#93ab62") + parliament() + thames(t)
    if sk: s += stink(120, 1330, t, 2) + stink(600, 1360, t + 1, 3, 1., .9, 150)
    return s + quay()
def sun(x, y, r, t):
    rays = "".join(f'<path d="M0 {-r - 24} L16 {-r - 80} L-16 {-r - 80}Z" fill="#ff8a2b" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round" transform="rotate({i * 30 + t * 25:.1f})"/>' for i in range(12))
    return f'<g transform="translate({x},{y})">{rays}<circle r="{r * (1 + .04 * math.sin(t * 6)):.0f}" fill="#ffb21a" stroke="{NAVY}" stroke-width="10"/></g>'
def thermo(x, y, k):
    if k <= 0: return ""
    sc = back(k / .05); lvl = 40 + ease(cl(k / .16)) * 170
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="-28" y="-240" width="56" height="290" rx="28" fill="#fff" stroke="{NAVY}" stroke-width="9"/><rect x="-10" y="{-lvl:.0f}" width="20" height="{lvl + 20:.0f}" fill="#e23b3b"/><circle cx="0" cy="56" r="48" fill="#e23b3b" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<path d="M28 {-200 + i * 50} h22" stroke="{NAVY}" stroke-width="6"/>' for i in range(5)) + '</g>'
def riverside(t):
    s = grad("#ff9d3c", "#ffe59a") + sun(870, 520, 110, t)
    r = random.Random(9)
    for i in range(9):
        x = -80 + i * 140; h = r.randint(110, 230)
        s += f'<rect x="{x}" y="{1120 - h}" width="130" height="{h}" fill="{["#8a5a4a", "#6b4a4a", "#9a6a4a"][i % 3]}" stroke="{NAVY}" stroke-width="8"/><rect x="{x + 20}" y="{1120 - h - 50}" width="30" height="50" fill="#4a3a3a" stroke="{NAVY}" stroke-width="6"/><rect x="{x + 70}" y="{1120 - h + 30}" width="36" height="44" rx="6" fill="#ffe9a8" stroke="{NAVY}" stroke-width="5"/>'
    s += thames(t, 1120)
    for sg in (1, -1):
        s += f'<g transform="translate({540 - sg * 540},1190) scale({sg},1)"><path d="M150 26 q50 0 56 70 v{90 + 10 * math.sin(t * 9):.0f} h-64 v-90 q0 -30 -30 -30Z" fill="#6b4a2a" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><rect x="-80" y="-10" width="250" height="76" rx="12" fill="#6b6680" stroke="{NAVY}" stroke-width="9"/><rect x="150" y="-22" width="30" height="100" rx="8" fill="#857f99" stroke="{NAVY}" stroke-width="8"/></g>'
    return s + stink(140, 1130, t, 3, .9, .9, 110) + stink(640, 1130, t + .7, 3, .9, .9, 120)
def boat(x, y, t):
    b = 10 * math.sin(t * 3)
    return f'<g transform="translate({x},{y + b:.1f}) rotate({2 * math.sin(t * 3 + 1):.1f})">' + gent(0, 60, .62, t, "boat", "ugh", hank=True) + f'<path d="M-230 -30 H230 L170 70 H-170Z" fill="#8a5a3c" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><path d="M-200 5 H200" stroke="#6b4328" stroke-width="8"/></g>'
def chamber(t, k):
    s = grad("#2f5d50", "#234a40") + f'<defs><clipPath id="win"><path d="M360 1090 V560 Q540 330 720 560 V1090Z"/></clipPath></defs><path d="M360 1090 V560 Q540 330 720 560 V1090Z" fill="#c9cf6a" stroke="{NAVY}" stroke-width="12"/>'
    s += '<g clip-path="url(#win)">' + stink(410, 1100, t, 3, 1.1, .9, 110) + stink(450, 820, t + .5, 2, 1., .8, 150) + f'</g><path d="M540 440 V1090 M360 760 H720" stroke="{NAVY}" stroke-width="10"/>'
    for sg in (-1, 1):
        s += f'<path d="M{540 + sg * 175} 410 Q{540 + sg * 250} 760 {540 + sg * 195} 1110 H{540 + sg * 350} V410Z" fill="#a3323a" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>' + "".join(f'<path d="M{540 + sg * (250 + j * 40)} 440 Q{540 + sg * (275 + j * 40)} 760 {540 + sg * (250 + j * 40)} 1090" stroke="#7a222a" stroke-width="7" fill="none"/>' for j in range(3))
        if k > 0: s += "".join(f'<path d="M0 0 q-14 22 0 32 q14 -10 0 -32Z" fill="#e9f6ff" stroke="{NAVY}" stroke-width="4" transform="translate({540 + sg * (215 + j * 42)},{1110 + ((t * 260 + j * 83) % 250):.0f})"/>' for j in range(4))
    s += f'<rect x="150" y="386" width="780" height="30" rx="15" fill="{GOLD}" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<rect x="-200" y="1400" width="{W + 400}" height="900" fill="#5a3a2a"/><rect x="-200" y="1400" width="{W + 400}" height="16" fill="{NAVY}" opacity=".35"/>'
    return s
def bucket(x, y, k):
    if k <= 0: return ""
    sc = back(k / .1)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><path d="M-80 -150 q80 -90 160 0" stroke="{NAVY}" stroke-width="9" fill="none"/><path d="M-90 -150 H90 L70 0 H-70Z" fill="#8a93a8" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><ellipse cx="0" cy="-150" rx="90" ry="20" fill="#e9f6ff" stroke="{NAVY}" stroke-width="8"/>' + txt("LIME", 0, -50, 46, NAVY, 0) + '</g>'
def commons(t):
    s = grad("#2e6b4f", "#1c4a36")
    for j in range(4): s += f'<rect x="{-260 + j * 30}" y="{1130 + j * 130}" width="{1600 - j * 60}" height="150" rx="40" fill="{["#3d8a63", "#357a57"][j % 2]}" stroke="{NAVY}" stroke-width="9"/>'
    return s
def cal(x, y, k, num):
    if k <= 0: return ""
    sc = back(k / .1) * .85
    return f'<g transform="translate({x},{y}) rotate(-6) scale({sc:.3f})"><rect x="-150" y="-170" width="300" height="340" rx="18" fill="#fff" stroke="{NAVY}" stroke-width="10"/><rect x="-150" y="-170" width="300" height="100" rx="18" fill="#e23b3b" stroke="{NAVY}" stroke-width="10"/>' + txt("DAY", 0, -98, 62, "#fff", 0) + txt(str(num), 0, 110, 170, NAVY, 0) + '</g>'
def bill(x, y, k):
    if k <= 0: return ""
    sc = back(k / .1)
    g = f'<g transform="translate({x},{y}) rotate(4) scale({sc:.3f})"><rect x="-220" y="-280" width="440" height="560" rx="14" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>' + txt("NEW SEWERS", 0, -190, 56, NAVY, 0) + txt("LAW", 0, -120, 64, "#c8323c", 0)
    return g + "".join(f'<path d="M-160 {-60 + i * 50} h{320 if i % 3 else 240}" stroke="#b9ad90" stroke-width="10" stroke-linecap="round"/>' for i in range(6)) + '</g>'
def tunnel(t, cx=540, cy=1250, r=420):
    s = grad("#4a3326", "#2f2018") + "".join(f'<circle cx="{(i * 197) % 1080}" cy="{600 + (i * 331) % 1300}" r="{10 + i % 3 * 6}" fill="#3a271c"/>' for i in range(24))
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#1d1512" stroke="{BRICK}" stroke-width="84"/><circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="none" stroke="{NAVY}" stroke-width="42" stroke-dasharray="7 62" opacity=".55"/><circle cx="{cx}" cy="{cy}" r="{r - 22}" fill="none" stroke="{NAVY}" stroke-width="42" stroke-dasharray="7 62" stroke-dashoffset="34" opacity=".55"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{NAVY}" stroke-width="5" opacity=".5"/><circle cx="{cx}" cy="{cy}" r="{r + 42}" fill="none" stroke="{NAVY}" stroke-width="10"/><circle cx="{cx}" cy="{cy}" r="{r - 42}" fill="none" stroke="{NAVY}" stroke-width="10"/>'
    s += f'<defs><clipPath id="tun"><circle cx="{cx}" cy="{cy}" r="{r - 46}"/></clipPath></defs><g clip-path="url(#tun)"><ellipse cx="{cx}" cy="{cy - 60}" rx="330" ry="300" fill="#ffd27a" opacity="{.16 + .03 * math.sin(t * 9):.2f}"/><rect x="0" y="{cy + 250}" width="1080" height="400" fill="#4f7fa8"/>'
    s += "".join(f'<path d="M{(i * 170 + t * 90) % 1000 + 40:.0f} {cy + 290 + (i % 3) * 40} q26 -14 52 0 q26 14 52 0" stroke="#9cc4e4" stroke-width="8" fill="none" stroke-linecap="round"/>' for i in range(7))
    s += f'<rect x="0" y="{cy + 232}" width="1080" height="30" fill="#8a5a3c" stroke="{NAVY}" stroke-width="8"/></g>'
    return s
def city(t):
    s = grad("#63b8ff", "#d7efff") + f'<g transform="translate(200,760)"><circle r="170" fill="none" stroke="{NAVY}" stroke-width="22"/><circle r="170" fill="none" stroke="#fff" stroke-width="10"/>' + "".join(f'<path d="M0 0 L{170 * math.cos(i * math.pi / 6 + t * .4):.0f} {170 * math.sin(i * math.pi / 6 + t * .4):.0f}" stroke="{NAVY}" stroke-width="6"/><circle cx="{170 * math.cos(i * math.pi / 6 + t * .4):.0f}" cy="{170 * math.sin(i * math.pi / 6 + t * .4):.0f}" r="18" fill="#ff6b6b" stroke="{NAVY}" stroke-width="5"/>' for i in range(12)) + f'<path d="M0 0 L-70 250 M0 0 L70 250" stroke="{NAVY}" stroke-width="12"/><circle r="20" fill="{NAVY}"/></g>'
    for i, (x, w, h, c) in enumerate(((420, 130, 300, "#7fa6c9"), (560, 150, 430, "#5c86b0"), (720, 120, 250, "#9bb9d6"), (850, 140, 370, "#6f97bd"), (1000, 140, 220, "#7fa6c9"))):
        s += f'<rect x="{x}" y="{1010 - h}" width="{w}" height="{h}" rx="8" fill="{c}" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<rect x="{x + 18 + cc * 38}" y="{1010 - h + 24 + rr * 52}" width="22" height="30" rx="4" fill="#e9f6ff"/>' for rr in range(int(h // 52) - 1) for cc in range(int((w - 20) // 38)))
    s += thames(t, 1010, "#3b8fd6", "#8cc4f0", False)
    s += f'<rect x="-200" y="1130" width="{W + 400}" height="1100" fill="#5a3d2b"/><rect x="-200" y="1130" width="{W + 400}" height="26" fill="#6fae4f" stroke="{NAVY}" stroke-width="7"/>' + "".join(f'<circle cx="{(i * 197) % 1080}" cy="{1200 + (i * 331) % 700}" r="{10 + i % 3 * 6}" fill="#463021"/>' for i in range(20))
    s += f'<rect x="-200" y="1290" width="{W + 400}" height="250" fill="#1d1512" stroke="{BRICK}" stroke-width="56"/><path d="M-200 1290 H1300 M-200 1540 H1300" stroke="{NAVY}" stroke-width="40" stroke-dasharray="7 62" opacity=".55"/><path d="M-200 1262 H1300 M-200 1318 H1300 M-200 1512 H1300 M-200 1568 H1300" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<rect x="-200" y="1440" width="{W + 400}" height="72" fill="#4f7fa8"/>' + "".join(f'<path d="M{(i * 190 + t * 160) % 1300 - 100:.0f} {1466 + (i % 2) * 22} q26 -12 52 0 q26 12 52 0" stroke="#9cc4e4" stroke-width="8" fill="none" stroke-linecap="round"/>' for i in range(8))
    return s
def trash(x, y, t, s=1.):
    w = 4 * math.sin(t * 8)
    return f'<g transform="translate({x},{y}) rotate({w:.1f}) scale({s})"><path d="M-110 0 Q-160 -150 -40 -210 L-24 -256 L34 -256 L46 -210 Q160 -150 110 0Z" fill="#3d3d55" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><path d="M-34 -214 h76" stroke="{GOLD}" stroke-width="12" stroke-linecap="round"/><path d="M-50 -130 q34 30 20 86 M40 -150 q20 40 6 70" stroke="#5a5a7c" stroke-width="8" fill="none" stroke-linecap="round"/></g>' + stink(x - 80, y - 280, t, 3, .8, .95, 100)
def medal(x, y, k):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) scale({back(k / .12):.3f})"><path d="M-50 -150 L-10 -30 L30 -30 L-10 -150Z" fill="#e23b3b" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M50 -150 L10 -30 L-30 -30 L10 -150Z" fill="#3b6fd6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><circle cx="0" cy="20" r="70" fill="{GOLD}" stroke="{NAVY}" stroke-width="9"/><path d="M0 -20 L12 8 L42 10 L18 28 L27 58 L0 40 L-27 58 L-18 28 L-42 10 L-12 8Z" fill="#fff6a8" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/></g>'
def plunger(x, y, k, t=0.):
    if k <= 0: return ""
    return f'<g transform="translate({x},{y}) rotate({12 + 5 * math.sin(t * 6):.1f}) scale({back(k / .12):.3f})"><rect x="-13" y="-170" width="26" height="190" rx="12" fill="#c98a4a" stroke="{NAVY}" stroke-width="8"/><path d="M-80 90 Q-80 0 0 0 Q80 0 80 90Z" fill="#e23b3b" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/></g>'
# ---------- characters (Victorian gents; same thick-outline, round-head style as person()) ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "hips": (38, -38), "wave": (14, -150), "nose": (14, 136)}
KINDS = {"baz": ("#1f6f78", "#2b2f45", "#5a3a26", True), "mp1": ("#7a2f3a", "#3d3d55", "#b9b9c4", True), "mp2": ("#3b4f8a", "#3d3d55", "#5a3a26", True), "boat": ("#8a6a3c", "#3d3d55", "#2a1d18", False), "modern": ("#ff8a4c", "#3d5a99", "#5a3a26", False)}
def gent(x, y, s=1., t=0., kind="baz", mood="ok", flip=False, arm="down", rot=0., hank=False, prop=None):
    col, col2, hair, hat = KINDS[kind]; mod = kind == "modern"
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110)"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    if not mod: g += f'<path d="M-82 -170 L-100 -44 L-22 -62 L0 -120 L22 -62 L100 -44 L82 -170Z" fill="{col}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if mod: g += f'<path d="M-50 -300 Q0 -250 50 -300" stroke="{NAVY}" stroke-width="7" fill="#e86f36"/><rect x="-46" y="-200" width="92" height="56" rx="16" fill="#e86f36" stroke="{NAVY}" stroke-width="6"/>'
    else: g += f'<path d="M-40 -300 L0 -190 L40 -300Z" fill="#f7f2e6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M-30 -282 L0 -268 L30 -282 L30 -252 L0 -266 L-30 -252Z" fill="{"#c8323c" if kind == "baz" else "#2a2f4a"}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>' + "".join(f'<circle cx="0" cy="{-170 + i * 30}" r="7" fill="{GOLD}" stroke="{NAVY}" stroke-width="3"/>' for i in range(2))
    la, ra = ARMS["nose" if hank else arm]
    if arm == "wave" and not hank: ra += math.sin(t * 11) * 20
    def one(sg, ar): return f'<g transform="translate({sg * 86},-270) rotate({ar:.1f})"><rect x="-17" y="-14" width="34" height="104" rx="17" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="96" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += one(-1, la) + ("" if hank else one(1, ra))
    if prop == "plan" and not hank:
        a = math.radians(ra); hx = 86 - math.sin(a) * 96; hy = -270 + math.cos(a) * 96
        g += f'<g transform="translate({hx:.0f},{hy:.0f}) rotate(-12)"><rect x="-20" y="-150" width="150" height="120" rx="8" fill="#3b6fd6" stroke="{NAVY}" stroke-width="7"/><path d="M0 -120 h110 M0 -90 h80 M0 -60 h110" stroke="#cfe0ff" stroke-width="6" stroke-linecap="round"/><circle cx="90" cy="-90" r="18" fill="none" stroke="#cfe0ff" stroke-width="6"/></g><circle cx="{hx:.0f}" cy="{hy:.0f}" r="22" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if not mod and kind != "boat": g += "".join(f'<ellipse cx="{sg * 80}" cy="-348" rx="24" ry="44" fill="{hair}" stroke="{NAVY}" stroke-width="7"/>' for sg in (-1, 1))
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-322" rx="18" ry="22" fill="{NAVY}"/>'
    elif mood == "ugh":
        g += f'<path d="M-50 -408 L-22 -392 L-50 -376 M54 -408 L26 -392 L54 -376" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M-22 -318 q24 -16 48 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -338 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-332 if mood == "ok" else -320} q28 {24 if mood == "ok" else -16} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if not mod and kind != "boat": g += f'<path d="M2 -352 q-26 -22 -50 4 q26 16 50 2 q24 14 50 -2 q-24 -26 -50 -4Z" fill="{hair}" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    if hat: g += f'<rect x="-80" y="-626" width="160" height="176" rx="12" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/><rect x="-80" y="-500" width="160" height="30" fill="{GOLD if kind == "baz" else "#8a93a8"}" stroke="{NAVY}" stroke-width="6"/><ellipse cx="0" cy="-455" rx="126" ry="24" fill="#2b2f45" stroke="{NAVY}" stroke-width="9"/>'
    elif kind == "boat": g += f'<path d="M-98 -400 Q-96 -470 0 -474 Q96 -470 98 -400Z" fill="#6b5a3a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-40 -404 H130" stroke="{NAVY}" stroke-width="14" stroke-linecap="round"/>'
    else: g += f'<path d="M-92 -396 Q-90 -482 0 -478 Q90 -482 92 -396 Q50 -440 -92 -396Z" fill="{hair}" stroke="{NAVY}" stroke-width="8"/>'
    if hank: g += one(1, ra) + f'<path d="M-34 -366 Q0 -384 44 -362 L52 -300 L24 -280 L4 -300 L-18 -276 L-40 -304Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += london_bg(t) + gent(540, 1570, 1.15, t, "baz", "grin", arm="up" if lk > e[1] else "hips")
        s += txt("THIS MAN", 540, 300, 104, "#fff", 22) + txt("SAVED LONDON", 540, 425, 112, GOLD, 24) + txt("FROM A SMELL", 540, 555, 112, STK, 24)
        s += burst("PHEW!", 850, 1000, lk - e[0], 135, "#5fa32a", 70, 8) + stamp("TRUE STORY", 540, 705, lk - e[1], -5, 70, "#e23b3b")
    elif n == "river":
        s += riverside(t) + boat(540, 1400, t)
        s += badge("LONDON, 1858", 540, 290, lk - e[0], "#fff", 66) + thermo(170, 600, lk - e[1]) + badge("HEAT WAVE", 380, 500, lk - e[1], "#ff8a2b", 54, "#fff")
        s += badge("FULL OF SEWAGE", 540, 1030, lk - e[2], "#6b4a2a", 56, "#fff") + stamp("THE GREAT STINK", 540, 800, lk - e[3], -7, 70, "#3d7a1f")
    elif n == "parl":
        k2 = lk - e[2]
        s += chamber(t, lk - e[1]) + bucket(540, 1400, lk - e[1])
        s += gent(215, 1560, 1., t, "mp1", "ugh" if k2 > 0 else "sad", hank=k2 > 0) + gent(865, 1560, 1., t, "mp2", "ugh" if k2 > 0 else "shock", flip=True, hank=k2 > 0)
        s += badge("PARLIAMENT", 540, 290, lk - e[0], "#fff", 66) + badge("CURTAINS SOAKED IN CHEMICALS", 540, 690, lk - e[1], "#e9f6ff", 40) + burst("UGH!", 540, 960, k2, 150, "#5fa32a", 84, -6)
    elif n == "law":
        k0 = lk - e[0]; num = 18 if lk >= e[1] - .06 else max(1, int(1 + 17 * cl(k0 / (e[1] - .06 - e[0]))))
        s += commons(t) + gent(140, 1590, .78, t, "mp1", "grin", arm="up") + gent(940, 1590, .78, t, "mp2", "grin", flip=True, arm="up")
        s += cal(250, 860, k0, num) + bill(640, 1020, lk - e[1]) + stamp("18 DAYS", 540, 460, k0, -6, 150, "#e23b3b") + stamp("PASSED", 650, 1130, lk - e[2], -12, 100, TEAL)
    elif n == "build":
        s += tunnel(t) + gent(540, 1500, .95, t, "baz", "grin", arm="hold", prop="plan")
        s += badge("JOSEPH BAZALGETTE", 540, 290, lk - e[0], "#fff", 58) + stamp("1,100 MILES", 540, 500, lk - e[1], -5, 100, "#e23b3b") + badge("OF STREET SEWERS", 540, 690, lk - e[2], GOLD, 52)
    elif n == "today":
        s += city(t) + gent(810, 1132, .42, t, "modern", "grin", arm="wave")
        s += stamp("STILL IN USE", 540, 430, lk - e[0], -5, 90, TEAL) + badge("TODAY", 540, 620, lk - e[1], GOLD, 76) + badge("BAZALGETTE'S SEWERS", 540, 1230, lk - e[0], CREAM, 44)
    elif n == "share":
        s += london_bg(t, False) + gent(250, 1570, .95, t, "baz", "grin", arm="point")
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-470" y="-300" width="940" height="560" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -170, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -60, 84, NAVY, 0) + txt("NEVER TAKES", 0, 60, 88, "#c8323c", 0) + txt("OUT THE TRASH", 0, 170, 88, "#c8323c", 0) + '</g>'
        s += trash(800, 1540, t, 1.05)
    elif n == "ask":
        s += london_bg(t) + gent(540, 1570, 1.2, t, "baz", "grin", arm="up")
        k = lk - e[0]
        if k > 0:
            s += medal(210, 1090, k) + badge("HERO", 210, 1260, k, GOLD, 58) + plunger(850, 1090, k, t) + badge("PLUMBER", 835, 1260, k, "#e9f6ff", 50)
            sc = back(k / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,400) scale({sc:.3f})">' + txt("HERO OR", 0, -60, 120, "#fff", 24) + txt("PLUMBER?", 0, 90, 132, GOLD, 24) + '</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(41)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def tuba(f, d, vol):  # round brass-ish bass
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x) + .22 * np.sin(6 * np.pi * f * x)
        return (w * np.minimum(1, x / .012) * np.exp(-x * 5) * vol).astype(np.float32)
    def reed(f, d, vol):  # clarinet-ish: odd partials
        m = int(d * SR); x = np.arange(m) / SR; w = np.sin(2 * np.pi * f * x) + .33 * np.sin(6 * np.pi * f * x) + .18 * np.sin(10 * np.pi * f * x)
        return (w * np.minimum(1, x / .015) * np.clip((d - x) / .03, 0, 1) * np.exp(-x * 2.2) * vol).astype(np.float32)
    # music-hall oom-pah shuffle in B-flat major, 4/4 at 104 bpm, tuba + reed (new key, meter feel, timbre)
    beat = 60 / 104; sw = beat * 2 / 3
    prog = [(116.5, (233.1, 293.7, 349.2)), (116.5, (233.1, 293.7, 349.2)), (155.6, (233.1, 311.1, 392.0)), (174.6, (220.0, 261.6, 349.2))]
    mel = [466.2, 0, 587.3, 523.3, 466.2, 0, 392.0, 349.2, 466.2, 523.3, 587.3, 0, 698.5, 587.3, 523.3, 0, 622.3, 0, 523.3, 466.2, 392.0, 466.2, 523.3, 0, 523.3, 440.0, 349.2, 440.0, 523.3, 0, 587.3, 0]
    tt = 0; b = 0
    while tt < DUR:
        root, ch = prog[(b // 4) % 4]; pos = b % 4
        if pos % 2 == 0: add(mix, tuba(root if pos == 0 else root * .75, beat * .95, .24), tt)
        else:
            for f in ch: add(mix, tone(f, beat * .3, .045, False), tt)
        for j, off in ((0, 0.), (1, sw)):
            f = mel[(b * 2 + j) % len(mel)]
            if f: add(mix, reed(f, beat * (.62 if j == 0 else .32), .075), tt + off)
        tt += beat; b += 1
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
