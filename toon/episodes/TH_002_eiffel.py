#!/usr/bin/env python3
"""TH_002 — The man who sold the Eiffel Tower. Usage: python3 TH_002_eiffel.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.2, "en-us"
LINES = [
 ("hook",  "This man sold the Eiffel Tower. Then he came back to sell it again."),
 ("rust",  "Paris, 1925. A newspaper says the tower is rusting, and too expensive to fix."),
 ("forge", "Victor Lustig fakes government papers, and tells scrap dealers: the city is secretly selling it."),
 ("pays",  "One dealer pays about seventy thousand francs. Lustig runs to Austria."),
 ("shame", "The victim is too ashamed to call the police."),
 ("again", "So Lustig returns to Paris, and tries the same trick again."),
 ("cops",  "This time, someone tips off the police, and he escapes to America."),
 ("ask",   "Would you have fallen for it?"),
]
EV = {"hook": [.36, .88], "rust": [.12, .6], "forge": [.22, .62, .9], "pays": [.3, .62], "shame": [.3, .72], "again": [.2, .78], "cops": [.08, .62], "ask": [.1]}
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (_, tx) in enumerate(LINES):
        a, sr = k.create(tx, voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.08
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.16 if i < len(LINES) - 1 else 1.1)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
NAVY = "#1b1f3b"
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
# ---------- backgrounds ----------
def sky(c1, c2, ground, night=False):
    random.seed(5)
    s = f'<defs><linearGradient id="g{c1[1:]}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#g{c1[1:]})"/>'
    if night: s += "".join(f'<circle cx="{random.uniform(0, W):.0f}" cy="{random.uniform(0, 1000):.0f}" r="{random.uniform(2, 5):.1f}" fill="#fff" opacity=".8"/>' for _ in range(50)) + '<circle cx="860" cy="330" r="90" fill="#fdf3c4"/>'
    else: s += '<g fill="#fff" opacity=".85"><ellipse cx="220" cy="520" rx="150" ry="46"/><ellipse cx="300" cy="490" rx="100" ry="50"/><ellipse cx="860" cy="760" rx="170" ry="44"/></g>'
    x = -40; col = "#2a2f55" if night else "#b9a8c9"
    while x < W + 40:
        w = random.uniform(90, 170); h = random.uniform(150, 330); s += f'<rect x="{x:.0f}" y="{1420 - h:.0f}" width="{w:.0f}" height="{h + 10:.0f}" fill="{col}"/><path d="M{x:.0f} {1420 - h:.0f} l{w / 2:.0f} -46 l{w / 2:.0f} 46Z" fill="{col}"/>'; x += w + 6
    return s + f'<rect x="-200" y="1410" width="{W + 400}" height="900" fill="{ground}"/><rect x="-200" y="1410" width="{W + 400}" height="16" fill="{NAVY}" opacity=".25"/>'
DAY = sky("#8fd3ff", "#ffe3c2", "#9ccf7a"); DUSK = sky("#ff9f6b", "#ffe0a3", "#8fbf6a"); NIGHT = sky("#141a3c", "#3a3470", "#2b3a55", True)
def tower(x, y, s=1., rust=False):
    c, c2 = "#6f5a4b", "#8f7663"
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M0 -1040 V-1160" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/><path d="M-240 0 Q-74 -330 -38 -720 L-15 -1040 L15 -1040 L38 -720 Q74 -330 240 0 L132 0 Q0 -260 -132 0Z" fill="{c}" stroke="{NAVY}" stroke-width="11" stroke-linejoin="round"/>'
    for yy, hw in ((-470, 96), (-560, 76), (-650, 58), (-820, 32), (-900, 26), (-980, 20)): g += f'<path d="M{-hw} {yy} L{hw} {yy - 60} M{hw} {yy} L{-hw} {yy - 60}" stroke="{c2}" stroke-width="8"/>'
    g += f'<path d="M-200 -90 L-120 -250 M200 -90 L120 -250 M-170 -40 L-96 -300 M170 -40 L96 -300" stroke="{c2}" stroke-width="9"/>'
    g += f'<rect x="-138" y="-372" width="276" height="34" rx="8" fill="{c2}" stroke="{NAVY}" stroke-width="9"/><rect x="-70" y="-738" width="140" height="28" rx="8" fill="{c2}" stroke="{NAVY}" stroke-width="9"/><rect x="-26" y="-1066" width="52" height="34" rx="8" fill="{c2}" stroke="{NAVY}" stroke-width="9"/>'
    if rust:
        for rx, ry, rr in ((-60, -200, 34), (88, -300, 26), (-30, -520, 22), (20, -640, 18), (-110, -120, 24), (10, -860, 14), (130, -80, 22)): g += f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="#d9702a" opacity=".9"/><path d="M{rx} {ry + rr - 4} v{rr * 1.6:.0f}" stroke="#d9702a" stroke-width="9" stroke-linecap="round" opacity=".9"/>'
    return g + '</g>'
def person(x, y, s=1., t=0., kind="lustig", mood="ok", walk=0., flip=False, arm="down"):
    col, col2, hat = {"lustig": ("#2f3150", "#23243c", "top"), "dealer": ("#a8683f", "#8a5432", "bowler"), "cop": ("#2f5fb3", "#244a8c", "kepi")}[kind]
    a = math.sin(t * 16) * 30 * walk; by = -abs(math.sin(t * 16)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#222" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if kind != "cop": g += f'<path d="M-30 -300 L0 -236 L30 -300Z" fill="#fff" stroke="{NAVY}" stroke-width="7"/><path d="M0 -262 l-14 20 l14 60 l14 -60Z" fill="{"#e23b3b" if kind == "lustig" else "#3d6a9e"}" stroke="{NAVY}" stroke-width="5"/>'
    else: g += ''.join(f'<circle cx="0" cy="{-260 + i * 44}" r="9" fill="#ffd23f" stroke="{NAVY}" stroke-width="4"/>' for i in range(3))
    arms = {"down": ((-96, -200, 16), (96, -200, -16)), "up": ((-90, -330, 160), (90, -330, -160)), "point": ((-96, -200, 16), (120, -250, -80)), "shh": ((-96, -200, 16), (36, -318, -168)), "hold": ((-96, -200, 16), (110, -214, -70))}[arm]
    for ax, ay, ar in arms: g += f'<g transform="translate({ax},{ay}) rotate({ar})"><rect x="-19" y="-74" width="38" height="96" rx="19" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="-80" r="22" fill="#f2c9a0" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="#f2c9a0" stroke="{NAVY}" stroke-width="9"/>'
    if mood in ("shock", "blush"):
        if mood == "blush": g += '<ellipse cx="-52" cy="-350" rx="26" ry="16" fill="#ff6b6b" opacity=".85"/><ellipse cx="56" cy="-350" rx="26" ry="16" fill="#ff6b6b" opacity=".85"/>'
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + (f'<ellipse cx="2" cy="-326" rx="18" ry="24" fill="{NAVY}"/>' if mood == "shock" else f'<path d="M-26 -322 q8 -12 16 0 q8 12 16 0 q8 -12 16 0" stroke="{NAVY}" stroke-width="7" fill="none" stroke-linecap="round"/>')
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -344 q38 46 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 -338 q28 {24 if mood == "ok" else -14} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if mood == "blush": g += ''.join(f'<path d="M{dx} {dy + (t * 90 % 40):.0f} q-12 22 0 30 q12 -8 0 -30Z" fill="#7fd0ff" stroke="{NAVY}" stroke-width="4"/>' for dx, dy in ((-100, -440), (104, -420)))
    if kind == "lustig": g += f'<path d="M-40 -354 q20 -14 42 0 q22 -14 42 0" stroke="{NAVY}" stroke-width="9" fill="none" stroke-linecap="round"/><circle cx="34" cy="-390" r="24" fill="none" stroke="#ffd23f" stroke-width="6"/><ellipse cx="0" cy="-452" rx="120" ry="20" fill="#1c1c2b" stroke="{NAVY}" stroke-width="8"/><rect x="-74" y="-610" width="148" height="160" rx="10" fill="#1c1c2b" stroke="{NAVY}" stroke-width="8"/><rect x="-74" y="-492" width="148" height="24" fill="#e23b3b"/>'
    elif kind == "dealer": g += f'<ellipse cx="0" cy="-448" rx="124" ry="20" fill="#3b2b22" stroke="{NAVY}" stroke-width="8"/><path d="M-76 -450 q0 -92 76 -92 q76 0 76 92Z" fill="#4a362b" stroke="{NAVY}" stroke-width="8"/>'
    else: g += f'<rect x="-80" y="-516" width="160" height="74" rx="12" fill="#244a8c" stroke="{NAVY}" stroke-width="8"/><path d="M-84 -446 h190 q10 0 4 12 h-194Z" fill="#111" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-480" r="14" fill="#ffd23f" stroke="{NAVY}" stroke-width="4"/>'
    return g + '</g></g>'
def bill(x, y, r, s=1.): return f'<g transform="translate({x:.0f},{y:.0f}) rotate({r:.0f}) scale({s})"><rect x="-56" y="-30" width="112" height="60" rx="8" fill="#7bd389" stroke="{NAVY}" stroke-width="6"/><circle r="17" fill="#c9f2d0" stroke="{NAVY}" stroke-width="4"/><text y="9" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="24" fill="{NAVY}">F</text></g>'
def case(x, y, s=1., r=0): return f'<g transform="translate({x:.0f},{y:.0f}) rotate({r:.0f}) scale({s})"><path d="M-40 -84 v-26 q0 -16 16 -16 h48 q16 0 16 16 v26" fill="none" stroke="{NAVY}" stroke-width="12"/><rect x="-110" y="-84" width="220" height="150" rx="18" fill="#b5651d" stroke="{NAVY}" stroke-width="9"/><rect x="-110" y="-30" width="220" height="16" fill="#8a4a12"/><rect x="-18" y="-40" width="36" height="36" rx="6" fill="#ffd23f" stroke="{NAVY}" stroke-width="5"/></g>'
def paper(x, y, k, t):
    if k <= 0: return ""
    sc = back(k / .12); g = f'<g transform="translate({x},{y}) rotate(-6) scale({sc:.3f})"><rect x="-190" y="-250" width="380" height="500" rx="10" fill="#fffdf2" stroke="{NAVY}" stroke-width="9"/>' + txt("R&#201;PUBLIQUE", 0, -180, 40, NAVY, 0) + txt("FRAN&#199;AISE", 0, -132, 40, NAVY, 0)
    g += ''.join(f'<rect x="-150" y="{-90 + i * 44}" width="{300 - (i % 3) * 50}" height="14" rx="7" fill="#c9c4b0"/>' for i in range(5))
    if k > .22: g += f'<g transform="translate(90,170) scale({slam(k - .22):.3f})"><circle r="62" fill="#e23b3b" stroke="{NAVY}" stroke-width="7"/><circle r="44" fill="none" stroke="#fff" stroke-width="5"/><text y="11" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="28" fill="#fff">FAKE</text></g>'
    return g + '</g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; e = EV[n]; s = ""
    if n == "hook":
        s += DAY + tower(640, 1480, 1.02)
        for i in range(7): p = (t * .5 + i / 7) % 1; s += bill(400 + math.sin(t * 3 + i) * 50 - p * 60, 1260 - p * 560, t * 140 + i * 50, .9)
        s += person(200, 1560, 1.25, t, mood="grin", arm="hold") + case(370, 1340, .8, -8)
        s += txt("HE SOLD THE", 540, 300, 104, "#fff", 22) + txt("EIFFEL TOWER", 540, 430, 124, "#ffd23f", 26)
        s += stamp("SOLD", 680, 880, lk - e[0], -14, 190) + stamp("AGAIN?!", 640, 1160, lk - e[1], 9, 130, "#7a2be2")
    elif n == "rust":
        s += DUSK + tower(540, 1500, 1.08, rust=True) + badge("PARIS, 1925", 540, 300, lk - e[0], size=84)
        for i in range(6):
            p = (t * .9 + i / 6) % 1; s += f'<circle cx="{420 + i * 46}" cy="{700 + p * 700:.0f}" r="{12 - p * 6:.0f}" fill="#d9702a" opacity="{1 - p:.2f}"/>'
        if lk > e[1]:
            for i in range(8): p = cl((lk - e[1]) * 3 + 0) ; s += bill(540 + (i - 3.5) * 40 * (1 + p * 5), 1100 - p * 500 - (i % 3) * 90, t * 200 + i * 45)
        s += burst("TOO EXPENSIVE", 540, 1180, lk - e[1], 400, "#ff5d5d", 78)
    elif n == "forge":
        s += NIGHT + person(250, 1560, 1.3, t, mood="grin", arm="shh" if lk > e[2] - .1 else "point") + paper(720, 820, lk - e[0], t)
        for i in range(4):
            k = lk - e[1] - i * .05
            if k > 0: s += person(520 + i * 150, 1640 + (i % 2) * 50, .72 * back(k / .1), t, kind="dealer", mood="shock" if lk > e[2] else "ok", flip=True)
        s += badge("SCRAP DEALERS", 760, 1220, lk - e[1], "#fff", 56) + burst("SECRET SALE", 540, 330, lk - e[2], 380, "#7a2be2", 88)
    elif n == "pays":
        if lk < e[1]:
            k = ease((lk - e[0]) / .2); s += DAY + tower(540, 1440, .7) + person(240, 1560, 1.25, t, mood="grin", arm="hold") + person(840, 1560, 1.25, t, kind="dealer", mood="ok", flip=True, arm="hold")
            s += case(700 - k * 320, 1340 - math.sin(k * math.pi) * 160, .85, -k * 14)
            for i in range(6): s += bill(700 - k * 320 + math.sin(i * 2.1) * 120, 1250 - ((t * 1.2 + i / 6) % 1) * 380, t * 160 + i * 60, .8)
            s += badge("~70,000 FRANCS", 540, 330, lk - e[0] + .12, size=80)
        else:
            k = (lk - e[1]) / (1 - e[1] + .3); s += DUSK
            for i in range(5): s += f'<rect x="{(i * 320 - t * 1500) % 1500 - 200:.0f}" y="{1500 + i * 60}" width="170" height="12" rx="6" fill="#fff" opacity=".7"/>'
            s += person(250 + k * 700, 1560, 1.25, t, mood="grin", walk=1, arm="hold") + case(420 + k * 700, 1350 + math.sin(t * 16) * 14, .8, 10)
            for i in range(4): s += bill(180 + k * 700 - i * 90, 1150 + math.sin(t * 9 + i) * 80, t * 220 + i * 70, .8)
            s += f'<g transform="translate(830,1000) scale({back((lk - e[1]) / .1):.3f})"><rect x="-16" y="0" width="32" height="420" fill="#8a5a3c" stroke="{NAVY}" stroke-width="8"/><path d="M-190 -70 h330 l70 70 l-70 70 h-330Z" fill="#fff" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>' + txt("AUSTRIA", -20, 26, 70, NAVY, 0) + '</g>'
    elif n == "shame":
        s += DAY + f'<rect x="-200" y="-200" width="1500" height="2400" fill="#ffd6d6" opacity=".55"/>' + person(540, 1700, 2.0, t, kind="dealer", mood="blush")
        k = lk - e[0]
        if k > 0: sc = back(k / .1); s += f'<g transform="translate(830,520) scale({sc:.3f})"><circle r="118" fill="#2f5fb3" stroke="{NAVY}" stroke-width="10"/><text y="16" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="50" fill="#fff">POLICE</text></g>'
        if lk > e[1]: sc = slam(lk - e[1]); s += f'<g transform="translate(830,520) scale({sc:.3f})"><path d="M-120 -120 L120 120 M120 -120 L-120 120" stroke="#e23b3b" stroke-width="34" stroke-linecap="round"/></g>'
        s += badge("TOO ASHAMED", 400, 330, lk - e[0], "#fff", 76) + badge("NO POLICE REPORT", 540, 1790 - 1300 + 0, lk - e[1] - 9, "#fff", 60)
    elif n == "again":
        k = ease(tl / .35); s += DAY + tower(620, 1480, 1.02) + stamp("SOLD", 640, 820, 1, -14, 150) + person(1300 - k * 1060, 1560, 1.25, t, mood="grin", walk=1 - k, flip=True, arm="point" if k >= 1 else "down")
        s += badge("BACK IN PARIS", 540, 300, lk - e[0], size=80) + stamp("SELL IT AGAIN", 540, 1130, lk - e[1], 8, 104, "#7a2be2")
    elif n == "cops":
        fl = int(t * 8) % 2
        if lk < e[1]:
            s += NIGHT + tower(930, 1460, .75) + f'<rect x="-200" y="-200" width="1500" height="2400" fill="{"#e23b3b" if fl else "#2f6bff"}" opacity=".28"/>'
            s += person(230, 1560, 1.25, t, kind="cop", mood="shock", walk=1, arm="point") + person(620 + lk * 600, 1560, 1.25, t, mood="shock", walk=1, arm="up")
            s += burst("POLICE!", 420, 420, lk - e[0], 330, "#2f6bff", 120)
        else:
            k = (lk - e[1]) / (1 - e[1] + .25); s += DUSK + f'<rect x="-200" y="1250" width="1500" height="900" fill="#3d7fc4"/>'
            sx = 250 + k * 420; sy = 1290 + math.sin(t * 4) * 14
            s += f'<g transform="translate({sx:.0f},{sy:.0f}) rotate({math.sin(t * 4) * 2:.1f})"><rect x="-60" y="-330" width="60" height="150" fill="#e23b3b" stroke="{NAVY}" stroke-width="9"/><rect x="50" y="-300" width="60" height="120" fill="#e23b3b" stroke="{NAVY}" stroke-width="9"/><rect x="-170" y="-190" width="340" height="90" rx="12" fill="#fff" stroke="{NAVY}" stroke-width="9"/><path d="M-300 -110 h600 l-70 150 h-460Z" fill="#2f3150" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/>' + ''.join(f'<circle cx="{-110 + i * 74}" cy="-146" r="18" fill="#8fd3ff" stroke="{NAVY}" stroke-width="6"/>' for i in range(4)) + '</g>'
            for i in range(3): p = (t * .8 + i / 3) % 1; s += f'<circle cx="{sx - 30 - p * 120:.0f}" cy="{sy - 350 - p * 170:.0f}" r="{26 + p * 40:.0f}" fill="#eee" opacity="{.8 * (1 - p):.2f}"/>'
            s += ''.join(f'<path d="M{-100 + i * 240 - (t * 120 % 240):.0f} 1345 q60 -40 120 0 t120 0" stroke="#bfe6ff" stroke-width="10" fill="none"/>' for i in range(7))
            s += badge("ESCAPED TO AMERICA", 540, 420, lk - e[1], size=70)
    elif n == "ask":
        s += DAY + tower(700, 1500, 1.0) + stamp("SOLD", 720, 860, 1, -14, 130) + person(260, 1570, 1.35, t, mood="grin", arm="hold") + case(450, 1330, .85, -8)
        sc = back((lk - e[0]) / .12) * (1 + .03 * math.sin(t * 7)); s += f'<g transform="translate(540,360) scale({sc:.3f})">' + txt("WOULD YOU", 0, -50, 118, "#fff", 24) + txt("FALL FOR IT?", 0, 90, 118, "#ffd23f", 24) + '</g>'
    return s
try:
    from PIL import ImageFont
    _fp = subprocess.run(["fc-match", "-f", "%{file}", "Poppins:bold"], capture_output=True, text=True).stdout.strip(); _F = ImageFont.truetype(_fp, 92) if "Poppins" in _fp else None
except Exception: _F = None
def tw(w): return _F.getlength(w) if _F else len(w) * 92 * .655  # real glyph widths so caption words never touch
def caption(l, t):
    if not (l["start"] - .03 <= t <= l["end"] + .2): return ""
    ws = l["text"].split(); ch = []; c = []
    for w in ws:
        c.append(w)
        if len(c) == 3 or w[-1] in ".,?!:": ch.append(c); c = []
    if c: ch.append(c)
    tot = sum(len(w) for g in ch for w in g); p = cl((t - l["start"]) / (l["end"] - l["start"]), 0, .999) * tot; acc = 0
    for g in ch:
        g0 = acc; n = sum(len(w) for w in g)
        if p < g0 + n:
            sp = []; a2 = g0
            for w in g:
                act = a2 <= p < a2 + len(w); a2 += len(w); sp.append((w.upper().strip(",.:"), "#ffd23f" if act else "#fff"))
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
# ---------- audio ----------
def tone(f, d, vol=.3, sq=True):
    n = int(d * SR); x = np.arange(n) / SR; w = np.sin(2 * np.pi * f * x) + ((.35 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x)) if sq else 0)
    return (w * np.minimum(1, x / .006) * np.exp(-x / (d * .5)) * vol).astype(np.float32)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(2)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0: buf[i:i + m] += a[:m]
    beat = 60 / 138; N = {"A": 220, "C": 261.6, "D": 293.7, "E": 329.6, "G": 392, "a": 440, "c": 523.3, "_": 0}
    mel = "A _ C E a _ E C D _ E G a G E _ A _ C E c _ a E G _ E D C D E _".split(); tt = 0; i = 0
    while tt < DUR:
        add(mix, tone(55 if (i // 8) % 2 == 0 else 65.4, beat * .8, .36, False), tt) if i % 2 == 0 else add(mix, (rng.standard_normal(int(.09 * SR)) * np.exp(-np.arange(int(.09 * SR)) / (.025 * SR)) * .17).astype(np.float32), tt)
        add(mix, (rng.standard_normal(int(.03 * SR)) * np.exp(-np.arange(int(.03 * SR)) / (.008 * SR)) * .07).astype(np.float32), tt + beat / 2)
        for h in (0, .5):
            f = N[mel[(i * 2 + int(h * 2)) % len(mel)]]
            if f: add(mix, tone(f, beat * .42, .12), tt + h * beat)
        tt += beat; i += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    for it in IMP:
        m = int(.28 * SR); x = np.arange(m) / SR; th = np.sin(2 * np.pi * (140 * np.exp(-x * 9) + 45) * x) * np.exp(-x * 13) * .75 + rng.standard_normal(m) * np.exp(-x * 45) * .22; add(sfx, th.astype(np.float32), it)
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
    with Pool(2) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/TH_002_eiffel.mp4"], check=True)
    print("done", DUR)
