#!/usr/bin/env python3
"""TH_20261211_S3 — The Captain of Köpenick (1906): a shoemaker in a used uniform commands ten soldiers. Usage: python3 TH_20261211_S3_kopenick.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess, random
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_20261211_S3_kopenick"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.3, "en-us"
LINES = [
 ("hook",    "A broke shoemaker bought a used uniform, and ten soldiers obeyed him."),
 ("doubt",   "It sounds like a comedy sketch. But it happened near Berlin, in 1906."),
 ("stakes",  "You see, Wilhelm Voigt was 57 and fresh out of prison. Without papers he couldn't get work, and without work he couldn't get papers."),
 ("uniform", "So he went to junk shops and bought, piece by piece, an old captain's uniform."),
 ("squad",   "On October 16th, he stopped soldiers in the street and told them they were now under his command. They saluted, and followed."),
 ("train",   "He took ten of them by train to the town of Köpenick, marched them into the town hall, and put a guard on every exit."),
 ("arrest",  "Then he arrested the mayor and the treasurer. The mayor didn't argue."),
 ("cash",    "He had the town's cash counted, took thousands of marks, and even signed a receipt. Then he sent his prisoners to Berlin, changed clothes, and vanished."),
 ("reveal",  "You see, in the Kaiser's Germany, nobody questioned a man in uniform. The uniform was the authority, not the man inside it."),
 ("caught",  "Ten days later, police caught him. He got four years. But the Kaiser laughed, and pardoned him."),
 ("payoff",  "The shoemaker spent the rest of his life signing photographs. In the uniform."),
]
BEAT = {"hook": "hook", "doubt": "doubt", "stakes": "stakes", "uniform": "stakes", "squad": "escalation", "train": "escalation", "arrest": "escalation", "cash": "turn", "reveal": "reveal", "caught": "payoff", "payoff": "payoff"}
EV = {"hook": [.06, .3, .65], "doubt": [.1, .55], "stakes": [.08, .35, .65], "uniform": [.2, .45, .7], "squad": [.1, .45, .8], "train": [.1, .45, .75], "arrest": [.12, .6], "cash": [.08, .3, .5, .8], "reveal": [.1, .55], "caught": [.08, .4, .75], "payoff": [.15, .6]}
SAY = {"doubt": "It sounds like a comedy sketch. But it happened near Berlin, in nineteen oh six.",
       "stakes": "You see, Wilhelm Voigt was fifty-seven and fresh out of prison. Without papers he couldn't get work, and without work he couldn't get papers.",
       "squad": "On October sixteenth, he stopped soldiers in the street and told them they were now under his command. They saluted, and followed.",
       "train": "He took ten of them by train to the town of Kerpenick, marched them into the town hall, and put a guard on every exit."}
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.0
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.08 if i < len(LINES) - 1 else 0.75)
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
# ---------- palette (new: "Prussia 1906" — Prussian blue / brick / cobble grey / autumn ochre / brass) ----------
GOLD = "#ffd23f"; PBLUE = "#2f4a8a"; PBLUE2 = "#22386c"; BRICK = "#b0523a"; COBBLE = "#8d8a86"; OCHRE = "#d9952e"; CREAM = "#fff4dc"; CORAL = "#ff7a6b"; BRASS = "#e0b040"; LEAF = "#c8642a"
def leaves(t, n=14):
    r = random.Random(5); s = ""
    for i in range(n):
        x = r.randint(-50, 1130) + 60 * math.sin(t * 1.3 + i); y = (r.randint(0, 2000) + t * 90) % 2100 - 100; a = (t * 120 + i * 40) % 360
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="16" ry="8" fill="{(LEAF, OCHRE, "#a8432a")[i % 3]}" transform="rotate({a:.0f} {x:.0f} {y:.0f})" opacity=".85"/>'
    return s
def street(t, sky=("#e9c9a0", "#b8cde0")):
    s = grad(*sky)
    for i, (x, w, h, c) in enumerate(((-40, 300, 700, "#c98a5a"), (250, 260, 820, "#d8b98a"), (500, 300, 640, BRICK), (790, 330, 760, "#c9a27a"))):
        y = 1300 - h; s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{NAVY}" stroke-width="8"/><path d="M{x - 10} {y} L{x + w / 2} {y - 110} L{x + w + 10} {y}Z" fill="#6a3a2a" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/>'
        s += "".join(f'<rect x="{x + 40 + j * (w - 120) / 2}" y="{y + 90 + k * 170}" width="60" height="96" rx="8" fill="#fff3c8" stroke="{NAVY}" stroke-width="6"/>' for j in range(3) for k in range(int((h - 260) / 170)))
    s += f'<rect x="-200" y="1300" width="{W + 400}" height="900" fill="{COBBLE}" stroke="{NAVY}" stroke-width="8"/>'
    s += "".join(f'<ellipse cx="{x}" cy="{y}" rx="38" ry="14" fill="#7a7672"/>' for x in range(-20, 1120, 110) for y in (1380, 1480, 1590, 1720, 1860))
    return s + leaves(t)
def townhall(t):
    s = grad("#d9c3a6", "#a9c0d6") + f'<rect x="80" y="520" width="920" height="800" fill="{BRICK}" stroke="{NAVY}" stroke-width="9"/>'
    s += f'<path d="M420 520 L540 230 L660 520Z" fill="#5a3226" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/><rect x="440" y="380" width="200" height="200" fill="{BRICK}" stroke="{NAVY}" stroke-width="8"/><circle cx="540" cy="460" r="60" fill="{CREAM}" stroke="{NAVY}" stroke-width="7"/><path d="M540 460 V418 M540 460 L568 474" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>'
    s += "".join(f'<path d="M{x} 900 V760 Q{x + 45} 700 {x + 90} 760 V900Z" fill="#fff3c8" stroke="{NAVY}" stroke-width="7"/>' for x in (130, 270, 720, 860))
    s += f'<path d="M440 1320 V1080 Q540 980 640 1080 V1320Z" fill="#5a3a2a" stroke="{NAVY}" stroke-width="8"/>'
    s += f'<rect x="-200" y="1320" width="{W + 400}" height="900" fill="{COBBLE}" stroke="{NAVY}" stroke-width="8"/>' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="38" ry="14" fill="#7a7672"/>' for x in range(-20, 1120, 110) for y in (1400, 1500, 1610, 1740, 1870))
    return s + leaves(t, 8)
def room(c1="#e7d6b8", c2="#c8b08a", floor="#7a5a3a"):
    s = grad(c1, c2) + f'<rect x="-200" y="1330" width="{W + 400}" height="900" fill="{floor}" stroke="{NAVY}" stroke-width="8"/>'
    return s + "".join(f'<path d="M{x} -200 V1330" stroke="#000" stroke-width="3" opacity=".06"/>' for x in range(0, 1080, 90))
def bars(k):
    if k <= 0: return ""
    y = -600 + 600 * ease(cl(k / .2))
    return f'<g transform="translate(0,{y:.0f})">' + "".join(f'<rect x="{x}" y="-200" width="34" height="2300" fill="#5a5a66" stroke="{NAVY}" stroke-width="6"/>' for x in range(60, 1080, 150)) + '</g>'
def train(x, y, t):
    g = f'<g transform="translate({x:.0f},{y:.0f})"><rect x="-500" y="-330" width="1000" height="330" rx="30" fill="#4a6a4a" stroke="{NAVY}" stroke-width="10"/><rect x="-520" y="-370" width="1040" height="56" rx="20" fill="#2f3f2f" stroke="{NAVY}" stroke-width="8"/>'
    g += "".join(f'<rect x="{wx}" y="-280" width="150" height="140" rx="14" fill="#fff3c8" stroke="{NAVY}" stroke-width="7"/>' for wx in (-440, -230, -20, 190))
    g += "".join(f'<circle cx="{wx}" cy="20" r="56" fill="#2a2a2a" stroke="{NAVY}" stroke-width="8"/><circle cx="{wx}" cy="20" r="16" fill="{BRASS}"/>' for wx in (-340, -160, 160, 340))
    return g + '</g>'
def helmet_head(x, y, s=1.):  # soldier peeking in a train window
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({s})"><circle r="46" fill="{SKIN}" stroke="{NAVY}" stroke-width="6"/><path d="M-50 -14 Q-50 -64 0 -66 Q50 -64 50 -14Z" fill="#2a2a2a" stroke="{NAVY}" stroke-width="6"/><path d="M-8 -66 L0 -104 L8 -66Z" fill="{BRASS}" stroke="{NAVY}" stroke-width="4"/><circle cx="-16" cy="4" r="6" fill="{NAVY}"/><circle cx="16" cy="4" r="6" fill="{NAVY}"/><path d="M-14 24 q14 10 28 0" stroke="{NAVY}" stroke-width="5" fill="none"/></g>'
def shop_item(kind, x, y, k):
    if k <= 0: return ""
    sc = back(k / .12); g = f'<g transform="translate({x},{y}) scale({sc:.3f})">'
    if kind == "cap": g += f'<path d="M-90 10 Q-90 -70 0 -76 Q90 -70 90 10Z" fill="{PBLUE}" stroke="{NAVY}" stroke-width="8"/><rect x="-92" y="-14" width="184" height="26" fill="#c8323c" stroke="{NAVY}" stroke-width="5"/><path d="M-96 12 h192 q-14 30 -96 30 q-82 0 -96 -30Z" fill="#1a1a1a" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-36" r="12" fill="{BRASS}" stroke="{NAVY}" stroke-width="4"/>'
    elif kind == "coat": g += f'<path d="M-90 -120 L90 -120 L120 130 L-120 130Z" fill="{PBLUE}" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M0 -120 V130" stroke="{NAVY}" stroke-width="6"/>' + "".join(f'<circle cx="{bx}" cy="{-80 + i * 50}" r="9" fill="{BRASS}" stroke="{NAVY}" stroke-width="4"/>' for i in range(4) for bx in (-26, 26)) + f'<rect x="-120" y="-130" width="60" height="22" rx="6" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/><rect x="60" y="-130" width="60" height="22" rx="6" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "boots": g += "".join(f'<path d="M{bx - 30} -110 h60 v130 h40 q10 30 -10 40 h-90Z" fill="#1a1a1a" stroke="{NAVY}" stroke-width="7"/>' for bx in (-50, 60))
    elif kind == "box": g += f'<rect x="-150" y="-80" width="300" height="170" rx="16" fill="#6b4328" stroke="{NAVY}" stroke-width="9"/><rect x="-150" y="-80" width="300" height="50" fill="#80522f" stroke="{NAVY}" stroke-width="7"/><rect x="-24" y="-40" width="48" height="40" rx="6" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/>' + "".join(f'<circle cx="{-110 + i * 44}" cy="-96" r="22" fill="{GOLD}" stroke="{NAVY}" stroke-width="5"/>' for i in range(6))
    elif kind == "receipt": g += f'<rect x="-150" y="-190" width="300" height="380" rx="8" fill="{CREAM}" stroke="{NAVY}" stroke-width="8" transform="rotate(4)"/>' + txt("RECEIPT", 0, -110, 56, NAVY, 0) + "".join(f'<rect x="-110" y="{-60 + i * 40}" width="{220 - (i % 2) * 60}" height="10" rx="5" fill="#c9b994"/>' for i in range(4)) + f'<path d="M-100 140 q30 -40 60 0 t60 0 t60 -10" stroke="#1b3a8a" stroke-width="7" fill="none" stroke-linecap="round"/>'
    elif kind == "photo": g += f'<rect x="-120" y="-160" width="240" height="320" rx="6" fill="#efe2c4" stroke="{NAVY}" stroke-width="8"/><rect x="-96" y="-136" width="192" height="230" fill="#b9a27c"/><circle cx="0" cy="-60" r="40" fill="#8a7454"/><path d="M-70 94 Q0 -10 70 94Z" fill="#6c5a40"/><path d="M-80 130 q30 -24 60 0 t70 -6" stroke="#1b3a8a" stroke-width="6" fill="none"/>'
    return g + '</g>'
def uniform_glow(x, y, t, k, z=1.):
    if k <= 0: return ""
    sc = back(k / .14) * z; r = "".join(f'<path d="M0 0 L{900 * math.cos(a):.0f} {900 * math.sin(a):.0f} L{900 * math.cos(a + .14):.0f} {900 * math.sin(a + .14):.0f}Z" fill="{GOLD}" opacity=".18"/>' for a in [i * .5 + t * .2 for i in range(13)])
    return f'<g transform="translate({x},{y}) scale({sc:.3f})">{r}<path d="M-30 -330 Q0 -370 30 -330" stroke="#5a4030" stroke-width="10" fill="none"/><path d="M-140 -300 H140" stroke="#5a4030" stroke-width="12" stroke-linecap="round"/>' + shop_item("coat", 0, -130, 1) + shop_item("cap", 0, -370, 1) + '</g>'
def headline(a, b, k, y=330, ca="#fff", cb=GOLD, sa=96, sb=96):
    if k <= 0: return ""
    sc = back(k / .12); return f'<g transform="translate(540,{y}) scale({sc:.3f})">' + txt(a, 0, -55, sa, ca, 22) + txt(b, 0, 70, sb, cb, 22) + '</g>'
def loop_sign(k, y=600):
    if k <= 0: return ""
    sc = back(k / .12); a = (k * 200) % 360
    return (f'<g transform="translate(540,{y}) scale({sc:.3f})"><circle r="190" fill="none" stroke="#fff" stroke-width="18" stroke-dasharray="40 26" transform="rotate({a:.0f})"/>'
            + badge("NO PAPERS", 0, -190, 1, CREAM, 50) + badge("NO WORK", 0, 190, 1, CORAL, 50, "#fff") + '</g>')
# ---------- characters ----------
ARMS = {"down": (14, -14), "up": (158, -158), "point": (14, -104), "hold": (14, -62), "salute": (14, 163), "march": (30, -30), "write": (14, -70), "shrug": (60, -60)}
KINDS = {"capt": (PBLUE, PBLUE2, "peak"), "sold": (PBLUE, PBLUE2, "pickel"), "civ": ("#8a6a4a", "#6a5038", "flat"), "mayor": ("#2a2a32", "#1a1a22", "bald"), "treas": ("#6a6a72", "#4a4a52", "bald"), "police": ("#1f2f55", "#16223f", "shako"), "kaiser": ("#e8e8f0", "#c0c0cc", "eagle")}
MUST = {"capt": "grey", "civ": "grey", "kaiser": "up", "mayor": "brown"}
def person(x, y, s=1., t=0., kind="capt", mood="ok", walk=0., flip=False, arm="down", rot=0., arm2=None):
    col, col2, cap = KINDS[kind]
    a = math.sin(t * 14) * 26 * walk; by = -abs(math.sin(t * 14)) * 12 * walk
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
    for sg in (1, -1): g += f'<g transform="translate({sg * 34},-110) rotate({sg * a:.1f})"><rect x="-24" y="0" width="48" height="96" rx="16" fill="{col2 if kind != "kaiser" else "#2a2a32"}" stroke="{NAVY}" stroke-width="8"/><rect x="-30" y="76" width="68" height="38" rx="14" fill="#1a1a1a" stroke="{NAVY}" stroke-width="8"/></g>'
    g += f'<g transform="translate(0,{by:.1f})"><rect x="-82" y="-300" width="164" height="200" rx="46" fill="{col}" stroke="{NAVY}" stroke-width="9"/>'
    if kind in ("capt", "sold", "police", "kaiser"):
        g += f'<path d="M-82 -150 H82" stroke="#1a1a1a" stroke-width="14"/><circle cx="0" cy="-150" r="10" fill="{BRASS}"/>' + "".join(f'<circle cx="{bx}" cy="{-270 + i * 36}" r="7" fill="{BRASS}" stroke="{NAVY}" stroke-width="3"/>' for i in range(3) for bx in (-22, 22))
        if kind in ("capt", "kaiser"): g += f'<rect x="-92" y="-300" width="44" height="20" rx="6" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/><rect x="48" y="-300" width="44" height="20" rx="6" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/>'
    elif kind == "civ": g += f'<path d="M-60 -250 H60 V-110 Q0 -96 -60 -110Z" fill="#c9b48a" stroke="{NAVY}" stroke-width="7"/>'
    elif kind == "mayor": g += f'<path d="M-60 -290 Q0 -200 60 -290" stroke="{BRASS}" stroke-width="12" fill="none"/><circle cx="0" cy="-236" r="22" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/><path d="M-20 -300 L0 -260 L20 -300Z" fill="#fff"/>'
    elif kind == "treas": g += f'<path d="M-20 -300 L0 -260 L20 -300Z" fill="#fff"/><path d="M-6 -262 V-150" stroke="#8a2a2a" stroke-width="10"/>'
    la, ra = ARMS[arm]
    if arm2: la = ARMS[arm2][0]
    if arm == "march": la, ra = 30 * math.sin(t * 14), -30 * math.sin(t * 14)
    if arm == "write": ra += 8 * math.sin(t * 18)
    for sg, ar in ((-1, la), (1, ra)): g += f'<g transform="translate({sg * 86},-266) rotate({ar:.1f})"><rect x="-19" y="-16" width="38" height="108" rx="19" fill="{col}" stroke="{NAVY}" stroke-width="8"/><circle cx="0" cy="98" r="23" fill="{SKIN}" stroke="{NAVY}" stroke-width="7"/></g>'
    g += f'<circle cx="0" cy="-380" r="92" fill="{SKIN}" stroke="{NAVY}" stroke-width="9"/>'
    if kind == "treas": g += f'<circle cx="-30" cy="-390" r="24" fill="none" stroke="{NAVY}" stroke-width="5"/><circle cx="34" cy="-390" r="24" fill="none" stroke="{NAVY}" stroke-width="5"/><path d="M-6 -392 h16" stroke="{NAVY}" stroke-width="5"/>'
    if mood == "shock":
        g += ''.join(f'<circle cx="{ex}" cy="-392" r="25" fill="#fff" stroke="{NAVY}" stroke-width="5"/><circle cx="{ex}" cy="-390" r="9" fill="{NAVY}"/>' for ex in (-30, 34)) + f'<ellipse cx="2" cy="-318" rx="16" ry="20" fill="{NAVY}"/>'
    elif mood == "grin":
        g += f'<path d="M-46 -392 q16 -18 32 0 M18 -392 q16 -18 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M-36 -318 q38 40 76 0Z" fill="#fff" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    elif mood == "laugh":
        g += f'<path d="M-46 -396 q16 14 32 0 M18 -396 q16 14 32 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/><ellipse cx="2" cy="-318" rx="34" ry="{22 + 8 * abs(math.sin(t * 12)):.0f}" fill="#8a1f2a" stroke="{NAVY}" stroke-width="6"/>'
    elif mood == "sly":
        g += f'<path d="M-48 -392 h32 M18 -392 h32" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/><path d="M-30 -322 q40 18 70 -6" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    else:
        g += f'<circle cx="-30" cy="-390" r="10" fill="{NAVY}"/><circle cx="34" cy="-390" r="10" fill="{NAVY}"/><path d="M-26 {-318 if mood == "ok" else -308} q28 {20 if mood == "ok" else -14} 56 0" stroke="{NAVY}" stroke-width="8" fill="none" stroke-linecap="round"/>'
        if mood == "stern": g += f'<path d="M-56 -424 L-14 -410 M60 -424 L18 -410" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    m = MUST.get(kind)
    if m == "grey": g += f'<path d="M-62 -334 q30 -30 62 -6 q32 -24 62 6 q-30 16 -62 0 q-32 16 -62 0Z" fill="#e8e8ea" stroke="{NAVY}" stroke-width="5"/>'
    elif m == "brown": g += f'<path d="M-44 -334 q22 -18 44 -4 q22 -14 44 4 q-22 10 -44 0 q-22 10 -44 0Z" fill="#6b4328" stroke="{NAVY}" stroke-width="5"/>'
    elif m == "up": g += f'<path d="M0 -336 q-40 -4 -60 -40 q20 30 60 22 q40 8 60 -22 q-20 36 -60 40Z" fill="#3a2a1a" stroke="{NAVY}" stroke-width="5"/>'
    if cap == "peak": g += f'<path d="M-92 -440 Q-92 -510 0 -514 Q92 -510 92 -440Z" fill="{PBLUE}" stroke="{NAVY}" stroke-width="8"/><rect x="-94" y="-468" width="188" height="28" fill="#c8323c" stroke="{NAVY}" stroke-width="5"/><path d="M-100 -440 h200 q-14 30 -100 30 q-86 0 -100 -30Z" fill="#1a1a1a" stroke="{NAVY}" stroke-width="7"/><circle cx="0" cy="-486" r="11" fill="{BRASS}" stroke="{NAVY}" stroke-width="4"/>'
    elif cap in ("pickel", "eagle"): g += f'<path d="M-96 -420 Q-96 -520 0 -524 Q96 -520 96 -420Z" fill="{"#1a1a1a" if cap == "pickel" else "#d8d8e0"}" stroke="{NAVY}" stroke-width="8"/><path d="M-14 -522 L0 -590 L14 -522Z" fill="{BRASS}" stroke="{NAVY}" stroke-width="6"/><path d="M-30 -490 h60 v34 q-30 16 -60 0Z" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/>'
    elif cap == "flat": g += f'<path d="M-96 -436 Q-90 -500 0 -502 Q100 -500 110 -446 L130 -430 Q20 -420 -96 -436Z" fill="#5a4a3a" stroke="{NAVY}" stroke-width="8"/>'
    elif cap == "shako": g += f'<path d="M-80 -440 L-70 -560 H70 L80 -440Z" fill="#16223f" stroke="{NAVY}" stroke-width="8"/><path d="M-96 -440 h192 q-12 24 -96 24 q-84 0 -96 -24Z" fill="#1a1a1a" stroke="{NAVY}" stroke-width="6"/><circle cx="0" cy="-500" r="20" fill="{BRASS}" stroke="{NAVY}" stroke-width="5"/>'
    else: g += f'<path d="M-90 -400 q-6 -40 20 -60 M90 -400 q6 -40 -20 -60" stroke="#8a8a8a" stroke-width="16" fill="none" stroke-linecap="round"/>'
    return g + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = ""
    if n == "hook":
        s += street(t)
        for i, (sx, ss) in enumerate(((880, .72), (760, .78), (640, .84))): s += person(sx, 1600 - i * 10, ss, t + i * .2, "sold", "ok", walk=.8, flip=True, arm="march")
        s += person(330, 1660, 1.15, t, "capt", "sly", walk=.8, flip=False, arm="point")
        s += txt("A BROKE SHOEMAKER", 540, 250, 84, "#fff", 20) + txt("10 SOLDIERS", 540, 380, 128, GOLD, 26) + txt("OBEYED HIM", 540, 490, 88, "#fff", 20)
        s += burst("TRUE!", 850, 780, lk - e[0], 130, CORAL, 64, 10) + badge("USED UNIFORM", 280, 780, lk - e[1], CREAM, 50)
    elif n == "doubt":
        s += street(t, ("#f0d2a8", "#c0d4e6")) + person(330, 1660, 1.1, t, "capt", "grin", arm="salute") + person(780, 1640, .95, t, "sold", "shock", flip=True, arm="down")
        s += stamp("HA HA?", 540, 420, lk - e[0], -8, 120, "#2f6b4a") + badge("BERLIN, 1906", 540, 640, lk - e[1], "#fff", 66)
    elif n == "stakes":
        s += room() + f'<rect x="560" y="1180" width="460" height="40" rx="10" fill="#6b4328" stroke="{NAVY}" stroke-width="8"/><rect x="600" y="1220" width="30" height="120" fill="#6b4328" stroke="{NAVY}" stroke-width="6"/><rect x="950" y="1220" width="30" height="120" fill="#6b4328" stroke="{NAVY}" stroke-width="6"/>'
        s += f'<path d="M700 1180 q20 -70 90 -70 h60 q30 0 30 30 v40Z" fill="#3a2a1a" stroke="{NAVY}" stroke-width="7"/>' + person(330, 1660, 1.1, t, "civ", "sad", arm="hold")
        s += badge("WILHELM VOIGT", 540, 260, lk - e[0], "#fff", 66) + badge("AGE 57", 210, 400, lk - e[1], GOLD, 56) + badge("JUST OUT OF PRISON", 680, 400, lk - e[1] - .03, CORAL, 46, "#fff") + loop_sign(lk - e[2], 760)
    elif n == "uniform":
        s += room("#d8c8a8", "#b39a76", "#5a4632") + "".join(f'<rect x="{x}" y="420" width="16" height="900" fill="#5a4030"/>' for x in (60, 1000)) + f'<path d="M60 520 H1016" stroke="#5a4030" stroke-width="12"/>'
        s += shop_item("cap", 230, 640, lk - e[0]) + shop_item("coat", 540, 700, lk - e[1]) + shop_item("boots", 850, 720, lk - e[2])
        s += badge("JUNK SHOPS", 540, 260, lk - .02, CREAM, 62) + person(540, 1660, 1.05, t, "civ", "sly", arm="point")
    elif n == "squad":
        s += street(t, ("#e6c49c", "#b0c8de"))
        for i, sx in enumerate((620, 740, 860, 980)):
            sal = lk > e[1] + i * .03
            s += person(sx, 1640 - (i % 2) * 14, .8, t + i * .3, "sold", "shock" if not sal else "ok", flip=True, arm="salute" if sal else "down")
        s += person(300, 1660, 1.12, t, "capt", "stern", arm="point") + badge("OCTOBER 16", 540, 260, lk - e[0], "#fff", 66) + burst("SALUTE!", 760, 720, lk - e[1], 150, CORAL, 64, -8) + badge("FOLLOW ME!", 300, 900, lk - e[2], GOLD, 56)
    elif n == "train":
        k = ease(cl(lk / .5)); s += grad("#e8c7a0", "#b9cfe2") + f'<rect x="-200" y="1340" width="{W + 400}" height="900" fill="#8a7a6a"/><path d="M-200 1360 H1300 M-200 1420 H1300" stroke="#4a4a4a" stroke-width="12"/>'
        x = 1500 - 960 * k; s += train(x, 1330, t) + "".join(helmet_head(x + wx, 1120, .9) for wx in (-365, -155, 55, 265))
        s += badge("10 SOLDIERS", 540, 300, lk - e[0], "#fff", 66) + badge("TO KÖPENICK", 540, 450, lk - e[1], GOLD, 62) + badge("GUARD ON EVERY EXIT", 540, 600, lk - e[2], CORAL, 50, "#fff")
    elif n == "arrest":
        s += room("#ead9b8", "#cbb38c") + f'<rect x="120" y="560" width="300" height="380" fill="#8a6a40" stroke="{NAVY}" stroke-width="8"/><rect x="150" y="590" width="240" height="320" fill="#c9a86a" stroke="{NAVY}" stroke-width="5"/>'
        s += person(250, 1660, 1.05, t, "capt", "stern", arm="point") + person(640, 1640, .95, t, "mayor", "shock", flip=True, arm="up") + person(880, 1640, .9, t + .5, "treas", "shock", flip=True, arm="up")
        s += stamp("ARRESTED", 600, 760, lk - e[0], -9, 110) + badge("MAYOR", 640, 1000, lk - e[0], GOLD, 50) + badge("TREASURER", 850, 1090, lk - e[0] - .02, CREAM, 44) + badge("NO ARGUMENT", 540, 300, lk - e[1], "#fff", 62)
    elif n == "cash":
        s += room("#e3d2b0", "#c2a982") + f'<rect x="80" y="1140" width="920" height="50" rx="10" fill="#6b4328" stroke="{NAVY}" stroke-width="8"/>'
        fade = 1 - ease(cl((lk - e[3]) / .15))
        s += f'<g opacity="{fade:.2f}">' + person(270, 1660, 1.05, t, "capt", "sly", arm="write") + '</g>'
        if lk > e[3]: s += f'<g opacity="{1 - fade:.2f}">' + txt("POOF!", 270, 1300, 110, "#fff", 22) + '</g>'
        s += shop_item("box", 680, 1060, lk - e[0]) + badge("THOUSANDS OF MARKS", 600, 820, lk - e[1], GOLD, 50) + shop_item("receipt", 760, 500, lk - e[2]) + badge("SIGNED!", 380, 300, lk - e[2] - .02, CORAL, 60, "#fff")
    elif n == "reveal":
        s += grad("#1d2a52", "#46619a") + uniform_glow(540, 1110, t, lk - e[0], 1.5)
        for i, sx in enumerate((150, 930)): s += person(sx, 1660, .85, t, "sold", "ok", flip=i == 1, arm="salute")
        s += person(540, 1680, .7, t, "mayor", "shock", arm="down") + badge("NOBODY ASKED", 540, 250, lk - e[0] - .03, "#fff", 62) + stamp("THE UNIFORM = AUTHORITY", 540, 1240, lk - e[1], -5, 64, "#c8323c")
    elif n == "caught":
        s += room("#cfd6e0", "#9eabc0", "#4a4a56") + person(300, 1660, 1.0, t, "capt", "sad", arm="down") + person(760, 1660, 1.0, t + .3, "police", "stern", flip=True, arm="point") + bars(lk - e[0] - .05)
        k = lk - e[2]
        if k <= 0: s += badge("10 DAYS LATER", 540, 260, lk - e[0], "#fff", 64) + stamp("4 YEARS", 540, 620, lk - e[1], -8, 130)
        if k > 0: s += f'<g opacity="{min(1, k / .06):.2f}">' + f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="#2a2440" opacity=".78"/>' + person(540, 1640, 1.15, t, "kaiser", "laugh", arm="shrug") + stamp("PARDONED", 540, 700, k, -8, 130, "#2fa36a") + txt("HA HA HA", 540, 430, 96, GOLD, 22) + '</g>'
    elif n == "payoff":
        s += room("#ecd9b4", "#c9ae84") + f'<rect x="60" y="1200" width="960" height="44" rx="10" fill="#6b4328" stroke="{NAVY}" stroke-width="8"/>'
        s += person(330, 1660, 1.12, t, "capt", "grin", arm="write")
        for i in range(5):
            kk = lk - e[0] - i * .08
            if kk > 0: s += shop_item("photo", 640 + i * 70, 1000 - i * 30, kk)
        s += badge("SIGNED PHOTOS", 540, 280, lk - e[0], GOLD, 62) + badge("IN THE UNIFORM", 540, 420, lk - e[1], "#fff", 58)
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
            return f'<g transform="translate(540,1640) scale({sc * min(1, 900 / totw):.3f})">{o}</g>'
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
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1906)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def pluck(f, d, vol):  # Karplus-Strong pizzicato string (new timbre)
        m = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p).astype(np.float32); out = np.zeros(m, np.float32)
        for i in range(m): out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .994
        return out * vol
    def reed(f, d, vol):  # bassoon-ish: square-leaning partials, soft attack
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * f * x
        w = np.sin(ph) + .45 * np.sin(3 * ph) + .25 * np.sin(5 * ph) + .3 * np.sin(2 * ph)
        return (w * np.minimum(1, x / .03) * np.exp(-x * 3) * vol).astype(np.float32)
    # D-minor "sneaky caper" 4/4 at 100 bpm: staccato pizzicato walking line + reed answers (original tune)
    beat = 60 / 100; e8 = beat / 2
    D = {"A2": 110, "D3": 146.8, "E3": 164.8, "F3": 174.6, "G3": 196, "A3": 220, "Bb3": 233.1, "C#4": 277.2, "D4": 293.7, "E4": 329.6, "F4": 349.2, "G4": 392, "A4": 440}
    walk = ["D3", None, "F3", None, "A3", None, "Bb3", "A3", "G3", None, "E3", None, "C#4", None, "A2", None]
    tune = [("D4", 1), (None, 1), ("F4", 1), ("E4", 1), ("D4", 2), (None, 2), ("A3", 1), (None, 1), ("C#4", 1), ("E4", 1), ("D4", 2), (None, 2),
            ("F4", 1), ("G4", 1), ("A4", 2), ("G4", 1), ("F4", 1), ("E4", 2), ("D4", 1), ("E4", 1), ("F4", 1), ("E4", 1), ("D4", 4)]
    pl = {}
    tt = .05; i = 0
    while tt < DUR:
        nm = walk[i % 16]
        if nm:
            if nm not in pl: pl[nm] = pluck(D[nm], .5, .22)
            add(mix, pl[nm], tt)
        if i % 4 == 2: mm = int(.05 * SR); add(mix, (rng.standard_normal(mm) * np.exp(-np.arange(mm) / SR * 90) * .05).astype(np.float32), tt)
        tt += e8; i += 1
    tt = .05 + 16 * e8
    while tt < DUR:
        for nm, ln in tune:
            if tt >= DUR: break
            if nm: add(mix, reed(D[nm], ln * e8 * .9, .045), tt)
            tt += ln * e8
        tt += 8 * e8
    mix *= .6; sfx = np.zeros(n, np.float32)
    for it in IMP:
        mm = int(.24 * SR); xx = np.arange(mm) / SR; th = np.sin(2 * np.pi * (160 * np.exp(-xx * 10) + 50) * xx) * np.exp(-xx * 13) * .6 + rng.standard_normal(mm) * np.exp(-xx * 45) * .18; add(sfx, th.astype(np.float32), it)
    for l in lines[1:]:
        mm = int(.2 * SR); xq = np.arange(mm) / mm; wh = np.convolve(rng.standard_normal(mm), np.ones(12) / 12, "same") * np.sin(np.pi * xq) ** 2 * .4; add(sfx, wh.astype(np.float32), l["s0"] - .1)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .5 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .45; fo = int(.5 * SR); e = int(DUR * SR); out[e - fo:e] *= np.linspace(1, .4, fo); sf.write(f"{OUT}/audio.wav", out[:e], SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
