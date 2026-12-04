#!/usr/bin/env python3
"""TH_001 — The Great Emu War. Self-contained: TTS (Kokoro) + SVG frames (cairosvg) + synth music + ffmpeg.
Usage: python3 TH_001_emu_war.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "bm_george", 1.22, "en-gb"
LINES = [
 ("hook",   "In 1932, Australia sent its army to fight birds. The birds won."),
 ("invade", "Every year, emus migrate toward the coast. In 1932, twenty thousand found the wheat farms of Western Australia."),
 ("farmers","The farmers, World War One veterans hit by the Great Depression, asked the army for help."),
 ("army",   "The army sent three soldiers, two machine guns, and ten thousand bullets."),
 ("fail",   "But emus sprint at fifty kilometres an hour, scatter in small groups, and even outran the army truck."),
 ("jam",    "At one ambush, a thousand emus walked into range. The gun jammed after twelve."),
 ("stats",  "A month later, the army claimed nine hundred eighty-six emus, for nearly ten thousand bullets. Ten per bird. The army withdrew."),
 ("bounty", "What actually worked? A bounty. In six months of 1934, farmers claimed fifty-seven thousand emus."),
 ("score",  "Final score: emus one, army zero."),
]
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (_, tx) in enumerate(LINES):
        a, sr = k.create(tx, voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()

# ---------- timeline ----------
lines = []; t = 0.12
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); assert sr == SR
    a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 400):nz[-1] + 1200]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.32 if i < len(LINES) - 1 else 1.3)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2 + .05; 
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
def env_arr(a):
    e = np.abs(a); n = SR // 30; return np.array([e[i:i + n].mean() for i in range(0, len(e), n)])
for l in lines: l["env"] = env_arr(l["audio"]); l["env"] /= l["env"].max() + 1e-6

NAVY = "#1b1f3b"
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def txt(s, x, y, size, fill="#fff", sw=16, rot=0, anchor="middle"):
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ""
    b = f'x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="Poppins" font-weight="700" font-size="{size}"{tr}'
    return f'<text {b} fill="none" stroke="{NAVY}" stroke-width="{sw}" stroke-linejoin="round">{s}</text><text {b} fill="{fill}">{s}</text>'
def badge(s, x, y, k, fill="#ffd23f", size=64, tc=NAVY):
    if k <= 0: return ""
    w = len(s) * size * .66 + 80; sc = back(k / .14)
    return f'<g transform="translate({x},{y}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-58" width="{w:.0f}" height="104" rx="52" fill="{fill}" stroke="{NAVY}" stroke-width="9"/><text y="20" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{tc}">{s}</text></g>'

# ---------- backgrounds ----------
random.seed(7)
def wheat(y0, y1, n, hh=150):
    s = ""
    for i in range(n):
        x = random.uniform(-20, W + 20); y = random.uniform(y0, y1); h = hh * random.uniform(.8, 1.15); lean = random.uniform(-14, 14)
        s += f'<path d="M{x:.0f} {y:.0f} Q{x + lean / 2:.0f} {y - h / 2:.0f} {x + lean:.0f} {y - h:.0f}" stroke="#c9942a" stroke-width="7" fill="none"/><ellipse cx="{x + lean:.0f}" cy="{y - h - 16:.0f}" rx="11" ry="30" fill="#f2c14e" stroke="#a8761c" stroke-width="4" transform="rotate({lean} {x + lean:.0f} {y - h:.0f})"/>'
    return s
def bg(sky1="#ffe9a8", sky2="#ffb86b", wheat_back=True):
    s = f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky2}"/><stop offset="1" stop-color="{sky1}"/></linearGradient></defs>'
    s += f'<rect width="{W}" height="{H}" fill="url(#sky)"/><circle cx="850" cy="760" r="150" fill="#fff3c4" opacity=".85"/>'
    s += '<path d="M0 1010 Q200 900 420 990 T820 960 T1080 1000 V1200 H0Z" fill="#d98a4e"/><path d="M0 1080 Q300 1000 560 1070 T1080 1050 V1300 H0Z" fill="#c8733a"/>'
    s += f'<rect y="1150" width="{W}" height="{H - 1150}" fill="#d9703a"/><rect y="1150" width="{W}" height="14" fill="#b85a2b"/>'
    if wheat_back: s += wheat(1170, 1215, 46, 120)
    s += f'<ellipse cx="200" cy="1650" rx="160" ry="16" fill="#c2602f"/><ellipse cx="800" cy="1760" rx="220" ry="18" fill="#c2602f"/>'
    return s
BG = bg(); BG_SUNSET = bg("#ffc98a", "#f2784b"); FRONT_WHEAT = wheat(1700, 1780, 34, 170)

# ---------- characters ----------
def eye(cx, cy, r, mood, look=1):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{cx + look * r * .3:.1f}" cy="{cy + (r * .15 if mood != "shock" else 0):.1f}" r="{r * (.34 if mood == "shock" else .48):.1f}" fill="{NAVY}"/>'
    if mood == "angry": s += f'<path d="M{cx - r - 4} {cy - r - 6} L{cx + r + 4} {cy - r * .2}" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    if mood == "smug": s += f'<path d="M{cx - r} {cy - 1} A{r} {r} 0 0 1 {cx + r} {cy - 1}Z" fill="#7b5a3c" stroke="{NAVY}" stroke-width="5"/>'
    return s
def emu(x, y, s=1., t=0., run=1., flip=False, mood="normal", ph=0., hat=None, tank=False, bob=0.):
    a = math.sin(t * 15 * run + ph) * (38 if run else 0); by = -abs(math.sin(t * 15 * run + ph)) * (14 if run else 0) + bob
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    if tank:
        g += f'<rect x="-190" y="-120" width="380" height="120" rx="58" fill="#4b5320" stroke="{NAVY}" stroke-width="9"/>' + "".join(f'<circle cx="{-130 + i * 65}" cy="-60" r="26" fill="#2e3314" stroke="{NAVY}" stroke-width="6"/>' for i in range(5))
        g += f'<rect x="-150" y="-215" width="300" height="110" rx="34" fill="#6b7a2a" stroke="{NAVY}" stroke-width="9"/><rect x="120" y="-185" width="150" height="26" rx="10" fill="#4b5320" stroke="{NAVY}" stroke-width="7"/>'
    else:
        for sg in (1, -1):
            g += f'<g transform="translate({-10 + sg * 12},{-150 + by:.1f}) rotate({sg * a:.1f})"><path d="M0 0 L0 142 L34 150" stroke="{NAVY}" stroke-width="24" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M0 0 L0 142 L34 150" stroke="#d9963c" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>'
    g += f'<g transform="translate(0,{by:.1f})">'
    if not tank:
        g += f'<path d="M-105 -250 l-55 -22 l30 34 l-48 6 l44 26Z" fill="#54381f" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    g += f'<path d="M62 -262 C92 -330 78 -400 112 -474" stroke="{NAVY}" stroke-width="50" fill="none" stroke-linecap="round"/><path d="M62 -262 C92 -330 78 -400 112 -474" stroke="#8a6a4a" stroke-width="34" fill="none" stroke-linecap="round"/>'
    if not tank:
        g += f'<ellipse cx="0" cy="-225" rx="118" ry="88" fill="#6b4a2f" stroke="{NAVY}" stroke-width="9"/><path d="M-60 -205 q30 34 60 0 M-10 -180 q30 34 60 0 M-78 -255 q26 30 52 0" stroke="#54381f" stroke-width="7" fill="none" stroke-linecap="round"/>'
    g += f'<circle cx="118" cy="-486" r="50" fill="#7b5a3c" stroke="{NAVY}" stroke-width="9"/><path d="M92 -456 q22 22 46 4" stroke="#5aa7cf" stroke-width="12" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M160 -500 L226 -478 L160 -462Z" fill="#f29b30" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>' + eye(128, -498, 21, mood)
    g += '<path d="M96 -534 l-8 -30 M114 -538 l2 -32 M132 -534 l12 -28" stroke="#54381f" stroke-width="7" stroke-linecap="round"/>'
    if hat == "crown": g += f'<path d="M78 -536 l-6 -62 l28 30 l20 -40 l20 40 l28 -30 l-6 62Z" fill="#ffd23f" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
    return g + '</g></g>'
def person(x, y, s=1., t=0., kind="soldier", mood="ok", walk=0., flip=False, arm="down", major=False, talk=0.):
    col, col2 = ("#a9a35c", "#8b854a") if kind == "soldier" else ("#4f86c6", "#3d6a9e")
    a = math.sin(t * 11) * 26 * walk; by = -abs(math.sin(t * 11)) * 10 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1):
        g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="80" width="68" height="34" rx="14" fill="#4a3526" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if kind == "soldier": g += f'<rect x="-82" y="-170" width="164" height="22" fill="#5c4a2e" stroke="{NAVY}" stroke-width="6"/><rect x="-14" y="-176" width="28" height="34" rx="6" fill="#e0b84a" stroke="{NAVY}" stroke-width="5"/>'
    else: g += f'<rect x="-50" y="-300" width="100" height="90" rx="12" fill="#e9e2d0" stroke="{NAVY}" stroke-width="7"/>'
    arms = {"down": ((-96, -200, 16), (96, -200, -16)), "salute": ((-96, -200, 16), (70, -330, -150)), "face": ((-96, -200, 16), (40, -330, -160)), "up": ((-90, -330, 160), (90, -330, -160)), "phone": ((-96, -200, 16), (64, -320, -150)), "point": ((-96, -200, 16), (120, -250, -80))}[arm]
    for ax, ay, ar in arms: g += f'<g transform="translate({ax},{ay}) rotate({ar})"><rect x="-19" y="-74" width="38" height="96" rx="19" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="-80" r="22" fill="#f2c9a0" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="#f2c9a0" stroke="{NAVY}" stroke-width="9"/>'
    if mood == "shock": g += eye(-30, -392, 26, "shock", 0) + eye(34, -392, 26, "shock", 0) + f'<ellipse cx="2" cy="-330" rx="20" ry="26" fill="{NAVY}"/>'
    elif mood == "sad": g += f'<circle cx="-30" cy="-386" r="9" fill="{NAVY}"/><circle cx="34" cy="-386" r="9" fill="{NAVY}"/><path d="M-50 -412 l34 -10 M54 -412 l-34 -10" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/><path d="M-24 -326 q26 -22 52 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/>'
        if talk > .08: g += f'<ellipse cx="2" cy="-330" rx="22" ry="{6 + talk * 22:.1f}" fill="{NAVY}"/>'
        else: g += f'<path d="M-26 -338 q28 {26 if mood == "ok" else -8} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if mood == "sweat": g += ''.join(f'<path d="M{dx} {dy + (t * 90 % 40):.0f} q-12 22 0 30 q12 -8 0 -30Z" fill="#7fd0ff" stroke="{NAVY}" stroke-width="4"/>' for dx, dy in ((-100, -440), (104, -420)))
    if major: g += f'<path d="M-44 -352 q22 -18 46 0 q24 -18 46 0 q-22 22 -46 6 q-24 16 -46 -6Z" fill="#6b4a2f" stroke="{NAVY}" stroke-width="5"/>'
    if kind == "soldier": g += f'<ellipse cx="0" cy="-446" rx="132" ry="28" fill="#8a7d3f" stroke="{NAVY}" stroke-width="9"/><path d="M-78 -450 q4 -84 78 -84 q74 0 78 84Z" fill="#9a8d4a" stroke="{NAVY}" stroke-width="9"/><rect x="-78" y="-470" width="156" height="16" fill="#5c4a2e"/>'
    else: g += f'<ellipse cx="0" cy="-446" rx="150" ry="26" fill="#f2d27a" stroke="{NAVY}" stroke-width="9"/><path d="M-70 -450 q6 -70 70 -70 q64 0 70 70Z" fill="#f7dc8e" stroke="{NAVY}" stroke-width="9"/>'
    return g + '</g></g>'
def gun(x, y, s=1., fire=0., t=0., smoke=False):
    g = f'<g transform="translate({x},{y}) scale({s})"><path d="M-40 0 L0 -110 L60 0 M0 -110 L-70 -30" stroke="{NAVY}" stroke-width="16" fill="none" stroke-linecap="round"/>'
    g += f'<rect x="-120" y="-150" width="150" height="50" rx="12" fill="#6e5a43" stroke="{NAVY}" stroke-width="8"/><rect x="20" y="-146" width="210" height="40" rx="18" fill="#8d9aa6" stroke="{NAVY}" stroke-width="8"/><ellipse cx="10" cy="-160" rx="62" ry="20" fill="#5f6b76" stroke="{NAVY}" stroke-width="8"/>'
    if fire > 0 and int(t * 18) % 2 == 0:
        g += f'<path d="M232 -126 l70 -40 l-22 34 l60 6 l-60 10 l22 34Z" fill="#ffd23f" stroke="#f2784b" stroke-width="6" stroke-linejoin="round"/>'
    if smoke:
        for i in range(4):
            p = (t * .7 + i * .25) % 1; g += f'<circle cx="{236 + math.sin(p * 6 + i) * 22:.0f}" cy="{-150 - p * 190:.0f}" r="{22 + p * 34:.0f}" fill="#d9d9d9" opacity="{.85 * (1 - p):.2f}"/>'
    return g + '</g>'
def burst(s, x, y, k, r=170, fill="#ff5d5d", size=88, rot=-10):
    if k <= 0: return ""
    sc = back(k / .12); pts = " ".join(f"{math.cos(i * math.pi / 9) * (r if i % 2 == 0 else r * .72):.0f},{math.sin(i * math.pi / 9) * (r * .7 if i % 2 == 0 else r * .5):.0f}" for i in range(18))
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({sc:.3f})"><polygon points="{pts}" fill="{fill}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="{size * .34:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="#fff" stroke="{NAVY}" stroke-width="5" paint-order="stroke">{s}</text></g>'
def truck(x, y, t):
    b = math.sin(t * 22) * 7
    g = f'<g transform="translate({x:.0f},{y + b:.0f})"><rect x="-230" y="-230" width="300" height="170" rx="18" fill="#6b7a2a" stroke="{NAVY}" stroke-width="9"/><path d="M70 -190 h110 q40 0 50 50 v80 h-160Z" fill="#7d8d33" stroke="{NAVY}" stroke-width="9"/><rect x="100" y="-170" width="70" height="56" rx="8" fill="#bfe6ff" stroke="{NAVY}" stroke-width="7"/>'
    for wx in (-150, 150): g += f'<circle cx="{wx}" cy="{-40 - b:.0f}" r="52" fill="#333" stroke="{NAVY}" stroke-width="9"/><circle cx="{wx}" cy="{-40 - b:.0f}" r="18" fill="#999"/>'
    for i in range(3):
        p = (t * 2 + i / 3) % 1; g += f'<circle cx="{-260 - p * 160:.0f}" cy="{-30 - p * 50:.0f}" r="{24 + p * 30:.0f}" fill="#e9b48a" opacity="{.8 * (1 - p):.2f}"/>'
    return g + '</g>'

# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def talk_amp(l, t):
    i = int((t - l["start"]) * 30); return float(l["env"][i]) if 0 <= i < len(l["env"]) else 0.
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); tl = t - l["s0"]; s = ""
    if n == "hook":
        lost = lk > .66
        s += txt("1932", 540, 470, 230, "#ffd23f", 30) + ("" if lost else txt("AUSTRALIA vs. EMUS", 540, 610, 84, "#fff", 20))
        s += person(300, 1420, 1.2, t, mood="shock" if lost else "ok", major=True, arm="down" if lost else "salute")
        s += emu(800, 1430, 1.25, t, run=0, flip=True, mood="smug" if lost else "angry", bob=math.sin(t * 5) * 6)
        s += burst("...AND LOST", 540, 650, lk - .66, 270, "#ff5d5d", 88, -6)
    elif n == "invade":
        for i in range(8):
            sp = 520 + i * 37; x = W + 250 - ((tl * sp + i * 260) % (W + 560)); y = 1330 + (i * 53) % 190; sc = .62 + ((i * 53) % 190) / 190 * .5
            s += emu(x, y, sc, t, run=1 + i * .07, flip=True, mood="angry", ph=i * 1.3)
        s += badge("Every year: migration", 540, 400, lk - .03, "#fff", 58) + badge("20,000 EMUS", 540, 550, lk - .45, size=88) + badge("Western Australia, 1932", 540, 700, lk - .7, "#fff", 50)
    elif n == "farmers":
        s += person(330, 1430, 1.25, t, kind="farmer", mood="shock", arm="phone") + f'<rect x="388" y="1010" width="34" height="90" rx="14" fill="#222" stroke="{NAVY}" stroke-width="6"/>'
        s += emu(820, 1440, 1.15, t, run=0, flip=True, mood="smug", bob=abs(math.sin(t * 7)) * 26) + badge("WWI veterans", 330, 800, lk - .1, "#fff", 52) + badge("Great Depression", 540, 370, lk - .4, "#ff8a5c", 60)
        k = lk - .75
        if k > 0: sc = back(k / .12); s += f'<g transform="translate(600,570) scale({sc:.3f})"><path d="M-250 -110 h500 q40 0 40 40 v120 q0 40 -40 40 h-330 l-70 80 l10 -80 h-110 q-40 0 -40 -40 v-120 q0 -40 40 -40Z" fill="#fff" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><text y="22" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="84" fill="#e23b3b">SEND HELP!</text></g>'
    elif n == "army":
        for i, (x, k0) in enumerate(((230, .02), (540, .08), (850, .14))):
            k = lk - k0
            if k > 0: s += person(x, 1400 + (0 if i == 1 else 30), 1.05 * back(k / .12), t, major=i == 1, arm="salute" if i == 1 else "down")
        if lk > .46: s += gun(280, 1640, 1.0 * back((lk - .46) / .1)) + gun(640, 1640, 1.0 * back((lk - .5) / .1))
        s += badge("3 SOLDIERS", 540, 330, lk - .2, size=76) + badge("2 MACHINE GUNS", 540, 470, lk - .46, "#fff", 76) + badge("10,000 BULLETS", 540, 610, lk - .72, "#ff8a5c", 76)
    elif n == "fail":
        if lk < .62:
            d = max(0, lk - .2) * 4.5
            s += person(150, 1470, 1.0, t, mood="ok" if lk < .3 else "shock") + gun(250, 1560, 1.0, fire=1, t=t)
            for i in range(6): 
                bx = 520 + ((t * 1500 + i * 190) % 700); s += f'<rect x="{bx:.0f}" y="{1420 + (i % 3) * 14}" width="46" height="9" rx="4" fill="#ffd23f" stroke="{NAVY}" stroke-width="3"/>'
            for i, (ex, ey, vx, vy) in enumerate(((560, 1330, 60, -150), (720, 1450, 230, -40), (880, 1340, 260, -120), (640, 1600, 150, 90), (930, 1560, 280, 60))):
                zz = math.sin(t * 9 + i * 2) * 40 * min(1, d)
                s += emu(ex + vx * d + zz, ey + vy * d * .5, .8 + (ey - 1330) / 900, t, run=1.2 if d > 0 else 0, flip=(i % 2 == 0 and d > .2), mood="smug" if d > 0 else "normal", ph=i)
            s += burst("50 KM/H", 560, 620, min(lk - .14, .46 - lk + .12) if lk < .5 else 0, 290, "#ff5d5d", 104)
        else:
            k = (lk - .62) / .38
            s += truck(-260 + k * 520, 1560, t)
            for i in range(3): s += emu(520 + k * 760 + i * 190, 1420 + i * 70, .85 + i * .1, t, run=1.6, mood="smug", ph=i * 2)
            s += badge("TOO FAST", 540, 520, lk - .7, "#fff", 84)
    elif n == "jam":
        s += person(170, 1480, 1.05, t, mood="sad", arm="face") + gun(360, 1610, 1.55, smoke=True, t=t)
        s += emu(900, 1470, 1.2, t, run=0, flip=True, mood="normal", bob=math.sin(t * 4) * 8) + badge("1,000 EMUS IN RANGE", 540, 330, lk - .22, "#fff", 62) + burst("JAM!", 560, 640, lk - .62, 250, "#ffb02e", 160) + badge("ONLY 12 HIT", 540, 930, lk - .82, "#ff8a5c", 62)
    elif n == "stats":
        s += person(230, 1470, 1.2, t, mood="sweat", major=True, talk=talk_amp(l, t)) + emu(830, 1480, 1.2, t, run=0, flip=True, mood="smug", bob=math.sin(t * 5) * 8)
        s += badge("986 EMUS (claimed)", 540, 330, lk - .22, "#fff", 62) + badge("9,860 BULLETS", 540, 470, lk - .42, size=76) + badge("= 10 PER BIRD", 540, 610, lk - .6, "#ff8a5c", 76) + badge("DEC 1932: WITHDRAWN", 540, 750, lk - .82, "#fff", 58)
    elif n == "bounty":
        k = (t - l["s0"]) / (l["s1"] - l["s0"])
        for i in range(3): s += person(420 - k * 520 - i * 180, 1480 + (i % 2) * 40, .9, t, mood="sad", walk=1, flip=True, major=i == 0)
        s += person(760, 1470, 1.25, t, kind="farmer", mood="ok", arm="up" if lk > .2 else "down")
        for i in range(5):
            kk = lk - .3 - i * .05
            if kk > 0: s += f'<g transform="translate({(575, 610, 945, 910, 760)[i]},{(1090, 950, 1090, 950, 800)[i]}) scale({back(kk / .1):.3f})"><circle r="38" fill="#ffd23f" stroke="{NAVY}" stroke-width="8"/><text y="16" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="44" fill="{NAVY}">$</text></g>'
        s += badge("WHAT WORKED: BOUNTIES", 540, 400, lk - .2, size=60) + badge("57,034 EMUS", 540, 550, lk - .72, "#ff8a5c", 84) + badge("in 6 months of 1934", 540, 690, lk - .78, "#fff", 52)
    elif n == "score":
        s += f'<rect x="90" y="280" width="900" height="470" rx="44" fill="#1f5c3a" stroke="{NAVY}" stroke-width="14"/><rect x="118" y="308" width="844" height="414" rx="28" fill="none" stroke="#fff" stroke-width="5" opacity=".5"/>'
        s += txt("EMUS", 150, 470, 120, "#fff", 0, anchor="start") + txt("ARMY", 150, 660, 120, "#fff", 0, anchor="start")
        if lk > .42: s += f'<g transform="translate(860,470) scale({back((lk - .42) / .12):.3f})">' + txt("1", 0, 0, 150, "#ffd23f", 0) + '</g>'
        if lk > .78: s += f'<g transform="translate(860,660) scale({back((lk - .78) / .12):.3f})">' + txt("0", 0, 0, 130, "#ff8a5c", 0) + '</g>'
        s += emu(500, 1640, 1.2, t, run=0, mood="smug", hat="crown", bob=-abs(math.sin(t * 7)) * 50)
        random.seed(3)
        for i in range(40):
            cx = random.uniform(0, W); sp = random.uniform(260, 520); cy = (random.uniform(0, H) + tl * sp) % H; c = random.choice(["#ffd23f", "#ff5d5d", "#5aa7cf", "#fff", "#7bd389"])
            s += f'<rect x="{cx:.0f}" y="{cy:.0f}" width="22" height="12" fill="{c}" transform="rotate({(tl * 300 + i * 40) % 360:.0f} {cx:.0f} {cy:.0f})"/>'
    return s
def caption(l, t):
    if not (l["start"] - .05 <= t <= l["end"] + .25): return ""
    ws = l["text"].split(); ch = []; curc = []
    for w in ws:
        curc.append(w)
        if len(curc) == 3 or w[-1] in ".,?!:": ch.append(" ".join(curc)); curc = []
    if curc: ch.append(" ".join(curc))
    tot = sum(len(c) for c in ch); p = cl((t - l["start"]) / (l["end"] - l["start"]), 0, .999); acc = 0
    for c in ch:
        a0 = acc / tot; acc += len(c)
        if p < acc / tot:
            k = (p - a0) * (l["end"] - l["start"]); sc = 1 + .12 * (1 - ease(k / .1))
            return f'<g transform="translate(540,1620) scale({sc:.3f})">' + txt(c.upper().rstrip(",."), 0, 0, 80, "#fff" , 20) + '</g>'
    return ""
def frame_svg(t):
    l = cur(t); tl = t - l["s0"]; z = 1.10 - .10 * (1 if l["s0"] == 0 else ease(tl / .22)) + .03 * (tl / (l["s1"] - l["s0"])); 
    world = (BG_SUNSET if l["scene"] in ("bounty",) else BG) + scene(l, t) + (FRONT_WHEAT if l["scene"] in ("invade", "bounty") else "")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#d9703a"/><g transform="translate(540,1000) scale({z:.4f}) translate(-540,-1110)">{world}</g>{caption(l, t)}</svg>'
def render(i):
    cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)

# ---------- audio ----------
def tone(f, d, vol=.3, kind="sq"):
    n = int(d * SR); x = np.arange(n) / SR; w = np.sin(2 * np.pi * f * x) + (.35 * np.sin(4 * np.pi * f * x) + .2 * np.sin(6 * np.pi * f * x) if kind == "sq" else 0)
    return (w * np.minimum(1, x / .008) * np.exp(-x / (d * .55)) * vol).astype(np.float32)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1)
    beat = 60 / 126; N = {"C": 261.6, "D": 293.7, "E": 329.6, "G": 392, "A": 440, "c": 523.3, "d": 587.3, "e": 659.3, "_": 0}
    mel = "C E G c G E C _ D G A d A G D _ E G c e c G E _ D G A G E D C _".split(); 
    tt = 0; i = 0
    while tt < DUR:
        a = int(tt * SR)
        b = tone(65.4 if (i // 8) % 2 == 0 else 73.4, beat * .9, .34, "sin"); 
        if i % 2 == 0: mix[a:a + len(b)] += b
        else:
            sn = (rng.standard_normal(int(.11 * SR)) * np.exp(-np.arange(int(.11 * SR)) / (.03 * SR)) * .16).astype(np.float32); mix[a:a + len(sn)] += sn
        for h in (0, .5):
            f = N[mel[(i * 2 + int(h * 2)) % len(mel)]]
            if f: m = tone(f, beat * .45, .13); a2 = int((tt + h * beat) * SR); mix[a2:a2 + len(m)] += m[:max(0, n - a2)]
        tt += beat; i += 1
    mix *= .5; vo = np.zeros(n, np.float32)
    for l in lines: a = int(l["start"] * SR); vo[a:a + len(l["audio"])] += l["audio"]
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .55 * np.minimum(1, duck * 3))
    out = vo + mix; fo = int(1.0 * SR); out[int(DUR * SR) - fo:int(DUR * SR)] *= np.linspace(1, .25, fo)
    sf.write(f"{OUT}/audio.wav", out[:int(DUR * SR)], SR)

if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=540, output_height=960)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["s0"], 2), round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    build_audio()
    with Pool(2) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/TH_001_emu_war_v2.mp4"], check=True)
    print("done", DUR)
