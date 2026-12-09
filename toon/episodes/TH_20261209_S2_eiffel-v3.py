#!/usr/bin/env python3
"""TH_20261209_S2 — VARIANT v3 of TH_002_eiffel (Victor Lustig sells the Eiffel Tower) as SCRAP: 7-word claim hook about the scrap pitch, pitch-first order, silver-screen steel/red palette, Parisian galop music; visual v2 inserts added afterwards with tools/visual. Usage: python3 TH_20261209_S2_eiffel-v3.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261209_S2_eiffel-v3"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.06, "en-us"
LINES = [
 ("hook",    "He sold the Eiffel Tower as scrap."),
 ("pitch",   "Paris, 1925. Victor Lustig told scrap dealers the government would tear it down."),
 ("news",    "Newspapers had said repairs cost a fortune, so they believed him."),
 ("forge",   "He forged official papers and demanded total secrecy."),
 ("pays",    "One dealer paid, and Lustig left for Austria with the cash."),
 ("shame",   "The buyer was too embarrassed to report it."),
 ("again",   "Later, Lustig tried again, then fled to America."),
 ("share",   "Send this to someone who'd fall for it."),
 ("ask",     "Smart or shameless? He sold the Eiffel Tower…"),
]
EV = {"hook": [.2, .72], "pitch": [.05, .35, .7], "news": [.06, .3, .75], "forge": [.08, .45, .8], "pays": [.06, .45], "shame": [.1, .55],
      "again": [.06, .6, .85], "share": [.1, .55], "ask": [.06, .45]}
SAY = {"pitch": "Paris, nineteen twenty-five. Victor Lustig told scrap dealers the government would tear it down.",
       "ask": "Smart, or shameless? He sold the Eiffel Tower..."}  # spoken form where the caption shows digits / ellipsis
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=(1.25 if sc == "hook" else SPEED), lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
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
# ---------- palette (variant: lilac / magenta / mint, gold accents) ----------
GOLD = "#ffd23f"; MAG = "#d6283a"; MINT = "#3a8fd6"; LILAC = "#9fb3c8"; CREAM = "#f4f6f8"; RED = "#e23b3b"
def sky(c1, c2, ground, bcol, night=False, seed=9):
    r = random.Random(seed); s = grad(c1, c2)
    if night: s += "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, 1000):.0f}" r="{r.uniform(2, 5):.1f}" fill="#fff" opacity=".8"/>' for _ in range(50)) + '<circle cx="220" cy="330" r="80" fill="#fdf3c4"/><circle cx="250" cy="310" r="64" fill="' + c1 + '"/>'
    else: s += '<g fill="#fff" opacity=".85"><ellipse cx="840" cy="560" rx="150" ry="46"/><ellipse cx="760" cy="530" rx="100" ry="50"/><ellipse cx="200" cy="820" rx="160" ry="42"/></g>'
    x = -40
    while x < W + 40:
        w = r.uniform(110, 190); h = r.uniform(170, 340)
        s += f'<rect x="{x:.0f}" y="{1420 - h:.0f}" width="{w:.0f}" height="{h + 10:.0f}" fill="{bcol}"/><path d="M{x - 6:.0f} {1420 - h:.0f} h{w + 12:.0f} l-18 -40 h{-w + 24:.0f}Z" fill="{bcol}" opacity=".85"/>'
        for wy in range(int(1420 - h + 40), 1380, 70):
            for wx in range(int(x + 22), int(x + w - 30), 46): s += f'<rect x="{wx}" y="{wy}" width="20" height="30" rx="4" fill="{"#ffe28a" if night else "#fff"}" opacity="{.75 if night else .35}"/>'
        x += w + 8
    return s + f'<rect x="-200" y="1410" width="{W + 400}" height="900" fill="{ground}"/><rect x="-200" y="1410" width="{W + 400}" height="16" fill="{NAVY}" opacity=".25"/>'
DAY = sky("#c9d6e3", "#f1f4f7", "#8e9aa6", "#a9b6c4", seed=44); DUSK = sky("#4a5868", "#d9a0a0", "#5f6a76", "#7d8896", seed=51); NIGHT = sky("#14181f", "#3a4452", "#20262e", "#38424e", True, seed=63)
def tower(x, y, s=1., rust=False):
    c, c2 = "#7a5f52", "#a07f6c"
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M0 -1040 V-1160" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/><path d="M-240 0 Q-74 -330 -38 -720 L-15 -1040 L15 -1040 L38 -720 Q74 -330 240 0 L132 0 Q0 -260 -132 0Z" fill="{c}" stroke="{NAVY}" stroke-width="11" stroke-linejoin="round"/>'
    for yy, hw in ((-470, 96), (-560, 76), (-650, 58), (-820, 32), (-900, 26), (-980, 20)): g += f'<path d="M{-hw} {yy} L{hw} {yy - 60} M{hw} {yy} L{-hw} {yy - 60}" stroke="{c2}" stroke-width="8"/>'
    g += f'<path d="M-200 -90 L-120 -250 M200 -90 L120 -250 M-170 -40 L-96 -300 M170 -40 L96 -300" stroke="{c2}" stroke-width="9"/>'
    g += f'<rect x="-138" y="-372" width="276" height="34" rx="8" fill="{c2}" stroke="{NAVY}" stroke-width="9"/><rect x="-70" y="-738" width="140" height="28" rx="8" fill="{c2}" stroke="{NAVY}" stroke-width="9"/><rect x="-26" y="-1066" width="52" height="34" rx="8" fill="{c2}" stroke="{NAVY}" stroke-width="9"/>'
    if rust:
        for rx, ry, rr in ((-60, -200, 34), (88, -300, 26), (-30, -520, 22), (20, -640, 18), (-110, -120, 24), (10, -860, 14), (130, -80, 22)): g += f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="#d9702a" opacity=".9"/><path d="M{rx} {ry + rr - 4} v{rr * 1.6:.0f}" stroke="#d9702a" stroke-width="9" stroke-linecap="round" opacity=".9"/>'
    return g + '</g>'
def person(x, y, s=1., t=0., kind="lustig", mood="ok", walk=0., flip=False, arm="down"):
    col, col2, hat = {"lustig": ("#3a2f5c", "#28203f", "top"), "dealer": ("#6f7f8f", "#4f5d6b", "bowler"), "cop": ("#2f5fb3", "#244a8c", "kepi")}[kind]
    a = math.sin(t * 16) * 30 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if kind != "cop": g += f'<path d="M-30 -300 L0 -236 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="7"/><path d="M0 -262 l-14 20 l14 60 l14 -60Z" fill="{RED if kind == "lustig" else GOLD}" stroke="{NAVY}" stroke-width="5"/>'
    else: g += ''.join(f'<circle cx="0" cy="{-260 + i * 44}" r="9" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>' for i in range(3))
    arms = {"down": ((-96, -200, 16), (96, -200, -16)), "up": ((-90, -330, 160), (90, -330, -160)), "point": ((-96, -200, 16), (120, -250, -80)), "shh": ((-96, -200, 16), (36, -318, -168)), "hold": ((-96, -200, 16), (110, -214, -70)), "raise": ((-96, -200, 16), (96, -330, -160))}[arm]
    for ax, ay, ar in arms: g += f'<g transform="translate({ax},{ay}) rotate({ar})"><rect x="-19" y="-74" width="38" height="96" rx="19" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="-80" r="22" fill="#f2c9a0" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="#f2c9a0" stroke="{NAVY}" stroke-width="9"/>'
    if mood in ("shock", "blush"):
        if mood == "blush": g += '<ellipse cx="-52" cy="-350" rx="26" ry="16" fill="#ff6b6b" opacity=".85"/><ellipse cx="56" cy="-350" rx="26" ry="16" fill="#ff6b6b" opacity=".85"/>'
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + (f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>' if mood == "shock" else f'<path d="M-26 -322 q8 -12 16 0 q8 12 16 0 q8 -12 16 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    elif mood in ("grin", "wink"):
        le = '<path d="M-46 -392 q16 -18 32 0" stroke="' + NAVY + '" stroke-width="8" fill="none" stroke-linecap="round"/>' if mood == "grin" else '<path d="M-46 -390 h32" stroke="' + NAVY + '" stroke-width="8" stroke-linecap="round"/>'
        g += le + f'<path d="M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 -338 q28 {24 if mood == "ok" else -14} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if mood == "blush": g += ''.join(f'<path d="M{dx} {dy + (t * 90 % 40):.0f} q-12 22 0 30 q12 -8 0 -30Z" fill="#7fd0ff" stroke="{NAVY}" stroke-width="4"/>' for dx, dy in ((-100, -440), (104, -420)))
    if kind == "lustig": g += f'<path d="M-40 -354 q20 -14 42 0 q22 -14 42 0" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/><circle cx="34" cy="-390" r="24" fill="none" stroke="{GOLD}" stroke-width="6"/><ellipse cx="0" cy="-452" rx="120" ry="20" fill="#1c1c2b" stroke="{NAVY}" stroke-width="8"/><rect x="-74" y="-610" width="148" height="160" rx="10" fill="#1c1c2b" stroke="{NAVY}" stroke-width="8"/><rect x="-74" y="-492" width="148" height="24" fill="{MAG}"/>'
    elif kind == "dealer": g += f'<ellipse cx="0" cy="-448" rx="124" ry="20" fill="#3b2b22" stroke="{NAVY}" stroke-width="8"/><path d="M-76 -450 q0 -92 76 -92 q76 0 76 92Z" fill="#4a362b" stroke="{NAVY}" stroke-width="8"/><path d="M-60 -330 q30 18 60 0 q30 18 60 0" stroke="#4a362b" stroke-width="14" fill="none" stroke-linecap="round"/>'
    else: g += f'<rect x="-80" y="-516" width="160" height="74" rx="12" fill="#244a8c" stroke="{NAVY}" stroke-width="8"/><path d="M-84 -446 h190 q10 0 4 12 h-194Z" fill="#111" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-480" r="14" fill="{GOLD}" stroke="{NAVY}" stroke-width="4"/>'
    return g + '</g></g>'
def bill(x, y, r, s=1.): return f'<g transform="translate({x:.0f},{y:.0f}) rotate({r:.0f}) scale({s})"><rect x="-56" y="-30" width="112" height="60" rx="8" fill="#9be7b0" stroke="{NAVY}" stroke-width="6"/><circle r="17" fill="#d9f7e2" stroke="{NAVY}" stroke-width="4"/><text y="9" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="24" fill="{NAVY}">F</text></g>'
def case(x, y, s=1., r=0): return f'<g transform="translate({x:.0f},{y:.0f}) rotate({r:.0f}) scale({s})"><path d="M-40 -84 v-26 q0 -16 16 -16 h48 q16 0 16 16 v26" fill="none" stroke="{NAVY}" stroke-width="12"/><rect x="-110" y="-84" width="220" height="150" rx="18" fill="{MAG}" stroke="{NAVY}" stroke-width="9"/><rect x="-110" y="-30" width="220" height="16" fill="#8f1f50"/><rect x="-18" y="-40" width="36" height="36" rx="6" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/></g>'
def paper(x, y, k, t):
    if k <= 0: return ""
    sc = back(k / .12); g = f'<g transform="translate({x},{y}) rotate(5) scale({sc:.3f})"><rect x="-190" y="-250" width="380" height="500" rx="10" fill="#fffdf2" stroke="{NAVY}" stroke-width="9"/>' + txt("MINIST&#200;RE", 0, -180, 40, NAVY, 0) + txt("DES POSTES", 0, -132, 40, NAVY, 0)
    g += ''.join(f'<rect x="-150" y="{-90 + i * 44}" width="{300 - (i % 3) * 50}" height="14" rx="7" fill="#c9c4b0"/>' for i in range(5))
    if k > .22: g += f'<g transform="translate(90,170) scale({slam(k - .22):.3f})"><circle r="62" fill="{RED}" stroke="{NAVY}" stroke-width="7"/><circle r="44" fill="none" stroke="#fff" stroke-width="5"/><text y="11" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="28" fill="#fff">FAKE</text></g>'
    return g + '</g>'
def news(x, y, k, t):
    if k <= 0: return ""
    sc = back(k / .14); g = f'<g transform="translate({x},{y}) rotate({-8 + 3 * math.sin(t * 2):.1f}) scale({sc:.3f})"><rect x="-300" y="-200" width="600" height="400" fill="#f4efe0" stroke="{NAVY}" stroke-width="10"/>'
    g += txt("LE JOURNAL", 0, -120, 64, NAVY, 0) + f'<rect x="-270" y="-96" width="540" height="8" fill="{NAVY}"/>' + txt("TOWER REPAIRS", 0, -20, 54, RED, 0) + txt("COST A FORTUNE", 0, 46, 54, RED, 0)
    g += ''.join(f'<rect x="-260" y="{90 + i * 30}" width="{520 - (i % 2) * 120}" height="12" rx="6" fill="#c9c4b0"/>' for i in range(3))
    return g + '</g>'
def sign(x, y, k, rot=8):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><rect x="-14" y="0" width="28" height="300" fill="#8a5a3c" stroke="{NAVY}" stroke-width="8"/><rect x="-200" y="-130" width="400" height="150" rx="16" fill="#fff" stroke="{NAVY}" stroke-width="10"/>' + txt("FOR SALE", 0, -30, 84, RED, 0) + '</g>'
def ship(sx, sy, t):
    s = f'<g transform="translate({sx:.0f},{sy:.0f}) rotate({math.sin(t * 4) * 2:.1f})"><rect x="-60" y="-330" width="60" height="150" fill="{MAG}" stroke="{NAVY}" stroke-width="9"/><rect x="50" y="-300" width="60" height="120" fill="{MAG}" stroke="{NAVY}" stroke-width="9"/><rect x="-170" y="-190" width="340" height="90" rx="12" fill="#fff" stroke="{NAVY}" stroke-width="9"/><path d="M-300 -110 h600 l-70 150 h-460Z" fill="#3a2f5c" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>' + ''.join(f'<circle cx="{-110 + i * 74}" cy="-146" r="18" fill="#8fd3ff" stroke="{NAVY}" stroke-width="6"/>' for i in range(4)) + '</g>'
    for i in range(3): p = (t * .8 + i / 3) % 1; s += f'<circle cx="{sx - 30 - p * 120:.0f}" cy="{sy - 350 - p * 170:.0f}" r="{26 + p * 40:.0f}" fill="#eee" opacity="{.8 * (1 - p):.2f}"/>'
    return s
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def title():
    return txt("HE SOLD THE", 540, 360, 112, "#fff", 22) + txt("EIFFEL TOWER", 540, 495, 128, GOLD, 26) + txt("AS SCRAP", 540, 630, 120, "#fff", 22)
def scraptag(x, y, k, rot=-8, t=0.):
    if k <= 0: return ""
    sc = back(k / .12); sw = 4 * math.sin(t * 3)
    return f'<g transform="translate({x},{y}) rotate({rot + sw:.1f}) scale({sc:.3f})"><path d="M0 -150 v60" stroke="{NAVY}" stroke-width="8"/><path d="M-170 -90 h300 l60 70 l-60 70 h-300Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><circle cx="150" cy="-20" r="16" fill="#fff" stroke="{NAVY}" stroke-width="6"/>' + txt("SCRAP", -20, 8, 80, NAVY, 0) + '</g>'
def ball(x, y, t, s=1.):
    a = 18 * math.sin(t * 3)
    return f'<g transform="translate({x},{y}) rotate({a:.1f})"><path d="M0 0 V{420 * s:.0f}" stroke="{NAVY}" stroke-width="10"/><circle cx="0" cy="{500 * s:.0f}" r="{90 * s:.0f}" fill="#3a4452" stroke="{NAVY}" stroke-width="10"/><circle cx="-26" cy="{470 * s:.0f}" r="{18 * s:.0f}" fill="#fff" opacity=".35"/></g>'
def arrow(x, y, t):
    b = 14 * math.sin(t * 8); return f'<g transform="translate({x},{y + b:.0f}) rotate(140)"><path d="M0 -20 h90 v-30 l70 50 l-70 50 v-30 h-90Z" fill="{GOLD}" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/></g>'
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += DAY + tower(720, 1480, .95) + scraptag(720, 1000, lk - e[0] + .02, -8, t) + person(270, 1600, 1.3, t, mood="grin", arm="point")
        s += title() + stamp("SOLD", 760, 1280, lk - e[1], 10, 120, RED)
    elif n == "pitch":
        s += NIGHT + tower(800, 1460, .7) + ball(800, -260, t, 1.0) + person(260, 1580, 1.25, t, mood="grin", arm="point")
        for i in range(3):
            k = lk - e[1] - i * .05
            if k > 0: s += person(640 + i * 150, 1660 + (i % 2) * 40, .7 * back(k / .1), t, kind="dealer", mood="shock" if lk > e[2] else "ok", flip=True)
        s += badge("PARIS, 1925", 540, 280, lk - e[0], "#fff", 72) + badge("VICTOR LUSTIG", 280, 900, lk - e[0] + .05, GOLD, 50) + stamp("TEAR IT DOWN", 600, 640, lk - e[2], -6, 96, RED)
    elif n == "news":
        s += DUSK + tower(800, 1480, 1.0, rust=True) + news(430, 840, lk - e[1], t) + badge("THE NEWS", 540, 280, lk - e[0], "#fff", 72)
        for i in range(6): p = (t * .9 + i / 6) % 1; s += f'<circle cx="{720 + i * 32}" cy="{700 + p * 700:.0f}" r="{12 - p * 6:.0f}" fill="#d9702a" opacity="{1 - p:.2f}"/>'
        if lk > e[2]:
            for i in range(7): p = cl((lk - e[2]) * 3); s += bill(430 + (i - 3) * 40 * (1 + p * 4), 1250 - p * 300 - (i % 3) * 80, t * 200 + i * 45)
    elif n == "forge":
        s += NIGHT + person(260, 1560, 1.3, t, mood="grin", arm="shh" if lk > e[2] else "point") + paper(780, 820, lk - e[0], t)
        for i in range(4):
            k = lk - e[1] - i * .05
            if k > 0: s += person(560 + i * 140, 1640 + (i % 2) * 50, .7 * back(k / .1), t, kind="dealer", mood="shock" if lk > e[2] else "ok", flip=True)
        s += badge("OFFICIAL PAPERS", 300, 640, lk - e[0], GOLD, 44) + badge("SCRAP DEALERS", 760, 1210, lk - e[1], "#fff", 50) + stamp("TOP SECRET", 540, 300, lk - e[2], -6, 110, MAG)
    elif n == "pays":
        if lk < e[1]:
            k = ease((lk - e[0]) / .25); s += DAY + tower(540, 1440, .66) + person(240, 1560, 1.2, t, mood="grin", arm="hold") + person(840, 1560, 1.2, t, kind="dealer", mood="ok", flip=True, arm="hold")
            s += case(700 - k * 320, 1340 - math.sin(k * math.pi) * 160, .85, -k * 14)
            for i in range(6): s += bill(700 - k * 320 + math.sin(i * 2.1) * 120, 1250 - ((t * 1.2 + i / 6) % 1) * 380, t * 160 + i * 60, .8)
            s += stamp("PAID", 540, 330, lk - e[0] + .1, 6, 140, MINT)
        else:
            k = (lk - e[1]) / (1 - e[1] + .3); s += DUSK
            for i in range(5): s += f'<rect x="{(i * 320 - t * 1500) % 1500 - 200:.0f}" y="{1500 + i * 60}" width="170" height="12" rx="6" fill="#fff" opacity=".6"/>'
            s += person(250 + k * 700, 1560, 1.2, t, mood="grin", walk=1, arm="hold") + case(420 + k * 700, 1350 + math.sin(t * 16) * 14, .8, 10)
            for i in range(4): s += bill(180 + k * 700 - i * 90, 1150 + math.sin(t * 9 + i) * 80, t * 220 + i * 70, .8)
            s += f'<g transform="translate(830,1000) scale({back((lk - e[1]) / .1):.3f})"><rect x="-16" y="0" width="32" height="420" fill="#8a5a3c" stroke="{NAVY}" stroke-width="8"/><path d="M-190 -70 h330 l70 70 l-70 70 h-330Z" fill="#fff" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>' + txt("AUSTRIA", -20, 26, 70, NAVY, 0) + '</g>'
    elif n == "shame":
        s += NIGHT + f'<rect x="-200" y="-200" width="1500" height="2400" fill="#ffb3a0" opacity=".25"/>' + person(540, 1720, 2.0, t, kind="dealer", mood="blush")
        k = lk - e[1]
        if k > 0: sc = back(k / .1); s += f'<g transform="translate(760,600) scale({sc:.3f})"><rect x="-150" y="-110" width="300" height="220" rx="30" fill="#2f5fb3" stroke="{NAVY}" stroke-width="10"/><text y="16" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="54" fill="#fff">POLICE</text></g>'
        if lk > e[1] + .12: sc = slam(lk - e[1] - .12); s += f'<g transform="translate(760,600) scale({sc:.3f})"><path d="M-120 -120 L120 120 M120 -120 L-120 120" stroke="{RED}" stroke-width="34" stroke-linecap="round"/></g>'
        s += badge("TOO EMBARRASSED", 540, 290, lk - e[0], GOLD, 64) + stamp("NO REPORT", 540, 1080, lk - e[1] - .15, 6, 96, RED)
    elif n == "again":
        if lk < e[1]:
            k = ease(tl / .35); s += DAY + tower(420, 1480, .98) + person(1300 - k * 1000, 1580, 1.2, t, mood="grin", walk=1 - k, flip=True, arm="point" if k >= 1 else "down")
            s += badge("LATER…", 540, 290, lk - e[0], "#fff", 68) + stamp("TRIED AGAIN", 470, 820, lk - e[0] - .1, -8, 104, MAG)
        else:
            k = (lk - e[1]) / (1 - e[1] + .25); s += DUSK + f'<rect x="-200" y="1250" width="1500" height="900" fill="#3a6f9a"/>'
            s += ship(300 + k * 420, 1290 + math.sin(t * 4) * 14, t) + ''.join(f'<path d="M{-100 + i * 240 - (t * 120 % 240):.0f} 1345 q60 -40 120 0 t120 0" stroke="#cfe6ff" stroke-width="10" fill="none"/>' for i in range(7))
            s += badge("FLED TO AMERICA", 540, 420, lk - e[2] + .1, GOLD, 64)
    elif n == "share":
        s += NIGHT + person(540, 1620, 1.15, t, mood="wink" if lk > e[1] else "grin", arm="hold") + case(720, 1400, .8, 8)
        k = lk - e[0]
        if k > 0:
            sc = back(k / .12); s += f'<g transform="translate(540,620) scale({sc:.3f})"><rect x="-470" y="-280" width="940" height="520" rx="40" fill="{CREAM}" stroke="{NAVY}" stroke-width="10"/>'
            s += txt("SEND THIS TO", 0, -150, 84, NAVY, 0) + txt("SOMEONE WHO", 0, -40, 84, NAVY, 0) + txt("WOULD FALL", 0, 80, 100, MAG, 0) + txt("FOR IT", 0, 190, 100, MAG, 0) + '</g>'
    elif n == "ask":
        k = lk - e[0]; k1 = lk - e[1]
        if k1 <= 0:
            s += DUSK + tower(540, 1440, .6) + person(540, 1600, 1.3, t, mood="grin", arm="hold") + case(720, 1380, .8, -8)
            if k > 0:
                sc = back(k / .12); sw = 6 * math.sin(t * 5)
                s += f'<g transform="translate(190,1000) rotate({-6 + sw:.1f}) scale({sc:.3f})"><circle r="104" fill="{MINT}" stroke="{NAVY}" stroke-width="9"/><path d="M-30 50 h60 M-22 76 h44" stroke="{NAVY}" stroke-width="10" stroke-linecap="round"/><path d="M-50 -10 q-20 -90 50 -94 q70 4 50 94 q-14 20 -20 50 h-60 q-6 -30 -20 -50Z" fill="#fff6c9" stroke="{NAVY}" stroke-width="8"/></g>'
                s += f'<g transform="translate(890,1000) rotate({6 - sw:.1f}) scale({sc:.3f})"><circle r="104" fill="{MAG}" stroke="{NAVY}" stroke-width="9"/><path d="M-46 -20 q16 -18 32 0 M14 -20 q16 -18 32 0" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M-40 30 q40 40 80 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7"/></g>'
                s += badge("SMART", 190, 1170, k, MINT, 56, "#fff") + badge("SHAMELESS", 890, 1170, k, MAG, 50, "#fff")
                s += f'<g transform="translate(540,420) scale({sc * (1 + .03 * math.sin(t * 7)):.3f})">' + txt("SMART OR", 0, -60, 124, "#fff", 24) + txt("SHAMELESS?", 0, 96, 130, GOLD, 26) + '</g>'
        else:
            s += DAY + tower(720, 1480, .95) + scraptag(720, 1000, 1, -8, t) + person(270, 1600, 1.3, t, mood="grin", arm="point")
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1889)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def pipe(f, d, vol):  # recorder-ish: sine + soft octave, gentle vibrato, breathy attack
        m = int(d * SR); x = np.arange(m) / SR; v = 1 + .004 * np.sin(2 * np.pi * 6 * x)
        return ((np.sin(2 * np.pi * f * v * x) + .22 * np.sin(4 * np.pi * f * v * x)) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .04) * vol).astype(np.float32)
    # Parisian galop in C major, 2/4 at 152 bpm (straight 8ths): bright piccolo-ish lead + piano oom-pah (bass on 1, chord on &) + snare on 2 (new genre, meter, key, tempo)
    e8 = 60 / 152 / 2
    def lead(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR
        return ((np.sin(2 * np.pi * f * x) + .25 * np.sin(4 * np.pi * f * x) + .1 * np.sin(6 * np.pi * f * x)) * np.minimum(1, x / .008) * np.exp(-x * 3) * vol).astype(np.float32)
    mel = [784, 0, 659.3, 784, 880, 784, 659.3, 0, 698.5, 0, 587.3, 698.5, 784, 698.5, 587.3, 0, 659.3, 698.5, 784, 880, 987.8, 880, 784, 698.5, 659.3, 587.3, 523.3, 0, 587.3, 0, 523.3, 0,
           523.3, 587.3, 659.3, 523.3, 784, 0, 659.3, 0, 587.3, 659.3, 698.5, 587.3, 880, 0, 698.5, 0, 784, 880, 987.8, 1046.5, 987.8, 880, 784, 698.5, 659.3, 0, 784, 0, 523.3, 0, 0, 0]
    roots = [130.8, 98, 130.8, 98, 87.3, 98, 130.8, 98]; chords = [(329.6, 392), (293.7, 392), (329.6, 392), (293.7, 349.2), (349.2, 440), (293.7, 392), (329.6, 392), (293.7, 392)]
    tt = 0; i = 0
    while tt < DUR:
        bar = (i // 4) % 8
        if i % 2 == 0: add(mix, tone(roots[bar] if i % 4 == 0 else roots[bar] * 1.5, e8 * .9, .28, False), tt)
        else:
            for cf in chords[bar]: add(mix, tone(cf, e8 * .6, .06), tt)
        if i % 4 == 2:
            m = int(.08 * SR); x = np.arange(m) / SR; add(mix, (rng.standard_normal(m) * np.exp(-x * 45) * .09).astype(np.float32), tt)
        f = mel[i % 64]
        if f: add(mix, lead(f, e8 * (1.8 if mel[(i + 1) % 64] == 0 else .9), .08), tt)
        tt += e8; i += 1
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
