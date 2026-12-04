#!/usr/bin/env python3
"""Casa Lumi episode 5 (Slot B, 2026-12-04): "¡Qué hambre tiene Bruno! La basura no va al suelo".
Garden, Lumi + Bruno (the grumpy-but-sweet bin). Habit: litter goes in the bin, not on the ground.
Usage: python3 kids/episodes/CL_20261204_B_basura.py kids/episodes/CL_20261204_B_basura.json out [--frame t1 t2 ...]
Everything here is original: characters, drawings, synthesized music and sound effects.
Unlike earlier episodes the action is driven by keyframe tracks (kf): Lumi walks, bends, carries and drops things."""
import sys, os, json, math, subprocess, itertools
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool

W, H, FPS, SR = 1080, 1920, 30, 24000
ep = json.load(open(sys.argv[1])); OUT = sys.argv[2]
os.makedirs(OUT + "/frames", exist_ok=True)

# ---------- timeline from voice lines ----------
PRE = {"hambre": .75, "tira": .45, "pide": .45, "uno": .85, "dos": 1.0, "limpio": .8, "final": .45, "otra": .7}
POST = {"hambre": 1.25, "tira": .7, "pide": 1.1, "uno": .9, "dos": 1.0, "limpio": 1.2, "final": 1.0, "otra": .95}
GAP = .5
GAPS = {5: 1.2, 7: 1.35}       # longer pause before these line indexes: the thing has to fall in and Bruno chews
lines = []; scenes = []; t = 0.0
for i, l in enumerate(ep["lines"]):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); assert sr == SR
    a = a.astype(np.float32); a = a / (np.abs(a).max() + 1e-6) * .9
    sc = l["scene"]
    if not scenes or scenes[-1]["name"] != sc:
        if scenes: t += POST[scenes[-1]["name"]]; scenes[-1]["end"] = t
        scenes.append({"name": sc, "start": t, "lines": []}); t += PRE[sc]
    else:
        t += GAPS.get(i, GAP)
    lines.append({**l, "start": t, "end": t + len(a) / SR, "audio": a}); scenes[-1]["lines"].append(lines[-1]); t += len(a) / SR
t += POST[scenes[-1]["name"]]; scenes[-1]["end"] = t
DUR = t; NF = int(DUR * FPS)
SC = {s["name"]: s for s in scenes}
S = {k: v["start"] for k, v in SC.items()}
L = lines

def env_for(who):
    e = np.zeros(NF + 2)
    for l in lines:
        if l["who"] != who: continue
        a = l["audio"]; n = int(SR / FPS)
        for k in range(len(a) // n):
            f = int(l["start"] * FPS) + k
            if f < len(e): e[f] = float(np.sqrt((a[k * n:(k + 1) * n] ** 2).mean()))
    m = e.max() or 1
    return np.clip(e / m * 1.8, 0, 1)
ENV = {"lumi": env_for("lumi"), "bruno": env_for("bruno")}

# ---------- helpers ----------
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def back(x):  # overshoot pop
    x = cl(x); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def sc_at(t):
    for s in scenes:
        if s["start"] <= t < s["end"]: return s
    return scenes[-1]
def line_at(t):
    for l in lines:
        if l["start"] - .05 <= t <= l["end"] + .35: return l
    return None
def kf(track, t):
    """Keyframe track [(time, value or tuple), ...] with eased interpolation."""
    if t <= track[0][0]: return track[0][1]
    for (t0, v0), (t1, v1) in zip(track, track[1:]):
        if t0 <= t < t1:
            k = ease((t - t0) / (t1 - t0))
            if isinstance(v0, tuple): return tuple(lerp(a, b, k) for a, b in zip(v0, v1))
            return lerp(v0, v1, k)
    return track[-1][1]

NAVY = "#1b2550"
BX = 850                        # Bruno's base centre (ground line y = 1500)
LX0, LXW, LXE = 190, 410, 230   # Lumi: start, working spot next to Bruno, ending spot
G1, G2, G3 = (345, 1556), (500, 1556), (615, 1548)   # where the peel lands, the paper ball, the little juice box
HOLD = (4, 44)                  # a carried thing hangs this far below the centre of Lumi's hand (drawn in front of it)
BIN_IN = (BX - 30, 1500 - 330)  # things fall to this point inside Bruno

# key moments
T_TOSS = L[1]["start"] + 1.05
T_PICK1 = S["uno"] + .5
T_DROP1 = L[4]["end"] + .2
T_CHOMP1 = T_DROP1 + .42
T_PICK2 = S["dos"] + .6
T_DROP2 = L[6]["start"] + .65
T_PICK3 = L[6]["start"] + 1.2
T_DROP3 = L[6]["start"] + 1.95
T_CHOMP2 = T_DROP3 + .42
T_CHECK = L[10]["end"] - .5         # "... a Bruno!"
CHOMPS = (T_CHOMP1, T_CHOMP2)
GROWLS = ((-.3, .72), (S["otra"] + .05, S["otra"] + .68), (L[11]["end"] + .15, DUR + .6))
def growl(t):
    g = max(min(ease((t - a) / .15), ease((b - t) / .25)) for a, b in GROWLS)
    return max(g, .25 if (t < S["tira"] or t >= S["otra"]) else 0)

# ---------- keyframe tracks ----------
REST, LREST, P_UP = (150, 1290), (-150, 1290), (325, 1040)
LXT = [(0, LX0), (S["uno"] + .6, LX0), (L[4]["start"] + .9, LXW), (S["limpio"] + .05, LXW), (S["limpio"] + .8, LXE), (S["otra"], LXE), (S["otra"] + .6, LX0)]
def lumi_x(t): return kf(LXT, t)
RH = [(0, (150, 1200)), (L[1]["start"] + .5, (150, 1185)), (T_TOSS, (180, 1330)), (T_TOSS + .45, REST), (L[2]["start"] - .1, REST),
      (L[2]["start"] + .25, (75, 1250)), (S["pide"], (75, 1250)), (S["pide"] + .45, REST), (S["uno"] + .1, REST),
      (T_PICK1, (G1[0] - HOLD[0] - LX0, G1[1] - HOLD[1])), (T_PICK1 + .12, (G1[0] - HOLD[0] - LX0, G1[1] - HOLD[1])),
      (L[4]["start"] + 1.2, P_UP), (T_DROP1 + .25, P_UP), (T_DROP1 + .8, REST), (S["dos"] + .15, REST),
      (T_PICK2, (G2[0] - HOLD[0] - LXW, G2[1] - HOLD[1])), (T_PICK2 + .1, (G2[0] - HOLD[0] - LXW, G2[1] - HOLD[1])),
      (T_DROP2 - .15, P_UP), (T_DROP2 + .15, P_UP),
      (T_PICK3, (G3[0] - HOLD[0] - LXW, G3[1] - HOLD[1])), (T_PICK3 + .08, (G3[0] - HOLD[0] - LXW, G3[1] - HOLD[1])),
      (T_DROP3 - .12, P_UP), (T_DROP3 + .25, P_UP), (T_DROP3 + .8, REST), (S["limpio"] + .1, REST), (S["limpio"] + .75, (175, 1120)),
      (S["final"], (175, 1120)), (S["final"] + .4, REST), (L[10]["start"] - .1, REST), (L[10]["start"] + .4, (120, 1235)),
      (T_CHECK + .2, (215, 1205)), (S["otra"], (215, 1205)), (S["otra"] + .4, REST)]
LH = [(0, LREST), (L[2]["start"] - .1, LREST), (L[2]["start"] + .25, (-75, 1250)), (S["pide"], (-75, 1250)), (S["pide"] + .45, LREST),
      (S["uno"] + .1, LREST), (T_PICK1, (-175, 1340)), (T_PICK1 + .5, LREST), (S["dos"] + .15, LREST), (T_PICK2, (-175, 1340)),
      (T_PICK2 + .4, LREST), (T_PICK3 - .3, LREST), (T_PICK3, (-175, 1340)), (T_PICK3 + .4, LREST), (S["limpio"] + .1, LREST),
      (S["limpio"] + .75, (-175, 1120)), (S["final"], (-175, 1120)), (S["final"] + .4, LREST), (L[10]["start"] - .1, LREST),
      (L[10]["start"] + .2, (-180, 1165)), (L[10]["start"] + .6, (-180, 1165)), (L[10]["start"] + .95, LREST), (DUR, LREST)]
LEAN = [(0, 2), (L[1]["start"] + .5, 2), (T_TOSS, 8), (T_TOSS + .5, 2), (L[2]["start"] + .25, -5), (S["pide"] + .45, 2), (S["uno"] + .1, 2),
        (T_PICK1, 15), (T_PICK1 + .4, 6), (T_DROP1 + .3, 7), (T_DROP1 + .8, 3), (S["dos"] + .15, 3), (T_PICK2, 11), (T_PICK2 + .35, 6),
        (T_DROP2 + .15, 7), (T_PICK3, 12), (T_PICK3 + .35, 7), (T_DROP3 + .3, 7), (T_DROP3 + .8, 2), (S["limpio"], 2),
        (S["limpio"] + .4, -4), (S["limpio"] + .9, 0), (DUR, 0)]
def hand_r(t):
    o = kf(RH, t); return lumi_x(t) + o[0], o[1]

B_BELLY, B_WAIT, B_ALARM, B_CHEER = (66, 1390), (183, 1335), (200, 1185), (172, 1150)
def bh(sx, p): return (BX + sx * p[0], p[1])
BLH = [(0, bh(-1, B_BELLY)), (L[2]["start"] - .15, bh(-1, B_BELLY)), (L[2]["start"] + .1, bh(-1, B_ALARM)), (S["pide"] + .1, bh(-1, B_ALARM)),
       (L[3]["start"] + .3, (BX - 196, 1150)), (S["uno"] + .2, (BX - 196, 1150)), (S["uno"] + .6, bh(-1, B_WAIT)), (T_CHOMP1, bh(-1, B_WAIT)),
       (T_CHOMP1 + .3, bh(-1, B_BELLY)), (S["dos"] + .2, bh(-1, B_BELLY)), (S["dos"] + .6, bh(-1, B_WAIT)), (T_CHOMP2, bh(-1, B_WAIT)),
       (T_CHOMP2 + .3, bh(-1, B_BELLY)), (S["limpio"] + .1, bh(-1, B_BELLY)), (S["limpio"] + .5, bh(-1, B_CHEER)), (S["final"], bh(-1, B_CHEER)),
       (S["final"] + .35, (BX - 212, 1255)), (L[10]["end"], (BX - 212, 1255)), (L[10]["end"] + .3, bh(-1, B_CHEER)),
       (S["otra"] + .1, bh(-1, B_CHEER)), (S["otra"] + .45, bh(-1, B_BELLY))]
BRH = [(0, bh(1, B_BELLY)), (L[2]["start"] - .15, bh(1, B_BELLY)), (L[2]["start"] + .1, bh(1, B_ALARM)), (S["pide"] + .1, bh(1, B_ALARM)),
       (L[3]["start"] + .3, bh(1, B_BELLY)), (S["uno"] + .2, bh(1, B_BELLY)), (S["uno"] + .6, bh(1, B_WAIT)), (T_CHOMP1, bh(1, B_WAIT)),
       (T_CHOMP1 + .3, bh(1, B_BELLY)), (S["dos"] + .2, bh(1, B_BELLY)), (S["dos"] + .6, bh(1, B_WAIT)), (T_CHOMP2, bh(1, B_WAIT)),
       (T_CHOMP2 + .3, bh(1, B_BELLY)), (S["limpio"] + .1, bh(1, B_BELLY)), (S["limpio"] + .5, bh(1, B_CHEER)), (S["final"], bh(1, B_CHEER)),
       (S["final"] + .35, (BX + 178, 1340)), (L[10]["end"], (BX + 178, 1340)), (L[10]["end"] + .3, bh(1, B_CHEER)),
       (S["otra"] + .1, bh(1, B_CHEER)), (S["otra"] + .45, bh(1, B_BELLY))]
LID = [(0, 0), (L[3]["start"] + .15, 0), (L[3]["start"] + .5, 64), (T_CHOMP1 - .09, 64), (T_CHOMP1, 0), (S["dos"] + .25, 0), (S["dos"] + .6, 64),
       (T_CHOMP2 - .09, 64), (T_CHOMP2, 0), (DUR, 0)]

# camera: (start time, (zoom, cx, cy), blend seconds)
CLOSE, WIDE = (1.6, 790, 1240), (1.0, 520, 1010)
SHOTS = [(0, CLOSE, .5), (L[0]["end"] + .1, WIDE, .9), (S["tira"], (1.45, 310, 1210), .5), (L[2]["start"] - .3, (1.42, 830, 1240), .45),
         (S["pide"], (1.25, 845, 1130), .5), (S["uno"], (1.05, 560, 1120), .6), (T_DROP1 + .05, (1.4, 820, 1200), .4),
         (S["dos"], (1.15, 640, 1160), .5), (T_DROP3 + .1, (1.45, 830, 1220), .4), (S["limpio"], WIDE, .6),
         (S["final"], (1.04, 545, 1100), .5), (S["otra"], CLOSE, .7)]
def cam_at(t):
    i = max(k for k, sh in enumerate(SHOTS) if sh[0] <= t)
    cur = SHOTS[i][1]; prev = SHOTS[i - 1][1] if i else cur
    k = ease((t - SHOTS[i][0]) / SHOTS[i][2]); drift = 1 + .02 * cl((t - SHOTS[i][0]) / 4)
    return lerp(prev[0], cur[0], k) * drift, lerp(prev[1], cur[1], k), lerp(prev[2], cur[2], k)

def star(x, y, r, rot=0, fill="#fff3a0"):
    pts = []
    for i in range(8):
        a = rot + i * math.pi / 4; rr = r if i % 2 == 0 else r * .36
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'

# ---------- garden ----------
def cloud(x, y, s=1.0):
    return f'<g transform="translate({x},{y}) scale({s})" fill="#fff"><ellipse cx="0" cy="0" rx="92" ry="40"/><ellipse cx="-44" cy="-26" rx="50" ry="36"/><ellipse cx="26" cy="-38" rx="60" ry="44"/></g>'

def background():
    s = '<rect x="-500" y="-500" width="2100" height="2000" fill="#bfe8ff"/>'
    s += '<circle cx="330" cy="290" r="150" fill="#fff6c9" opacity=".7"/><circle cx="330" cy="290" r="96" fill="#ffe26b"/>'
    s += cloud(760, 330, 1.25) + cloud(170, 610, .9) + cloud(1010, 640, .8)
    s += '<ellipse cx="180" cy="1180" rx="560" ry="300" fill="#b4eba3"/><ellipse cx="1000" cy="1210" rx="600" ry="360" fill="#a3e394"/>'
    for cx, cy, r, c in ((-120, 900, 150, "#6cc56a"), (20, 820, 175, "#7fd37a"), (160, 915, 125, "#6cc56a"),
                         (1210, 930, 150, "#6cc56a"), (1075, 850, 165, "#7fd37a"), (935, 940, 110, "#6cc56a")):
        s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'
    for ax, ay in ((-20, 800), (95, 880), (1040, 800), (1140, 900), (980, 905)):   # little red fruits in the trees
        s += f'<circle cx="{ax}" cy="{ay}" r="17" fill="#ff6b7d"/><circle cx="{ax - 5}" cy="{ay - 6}" r="5" fill="#ffc2c9"/>'
    # fence
    s += '<rect x="-500" y="1085" width="2100" height="28" fill="#f2c88f"/><rect x="-500" y="1335" width="2100" height="28" fill="#f2c88f"/>'
    for x in range(-420, 1560, 124):
        s += f'<path d="M{x} 1445 L{x} 1000 Q{x + 52} 948 {x + 104} 1000 L{x + 104} 1445 Z" fill="#ffe3bd" stroke="#e9b780" stroke-width="6" stroke-linejoin="round"/>'
        s += f'<circle cx="{x + 52}" cy="1099" r="7" fill="#e9b780"/><circle cx="{x + 52}" cy="1349" r="7" fill="#e9b780"/>'
    # lawn
    s += '<rect x="-500" y="1436" width="2100" height="900" fill="#8ddc6a"/>'
    for x in range(-480, 1600, 46): s += f'<circle cx="{x}" cy="1440" r="27" fill="#8ddc6a"/>'
    for i in range(64):
        x = -400 + i * 31 + (i * 37 % 23); y = 1476 + (i * 53 % 380)
        s += f'<path d="M{x} {y} q5 -24 10 0 q6 -28 12 0" fill="none" stroke="#74c956" stroke-width="6" stroke-linecap="round"/>'
    return s
BG = background()

FLOWERS = ((-60, "#ff8fa3", 120), (62, "#ffffff", 96), (560, "#ffb347", 104), (668, "#ff8fa3", 126), (1080, "#ffffff", 100), (1190, "#ffb347", 122))
def flowers(t, joy):
    s = ""
    for i, (x, col, h) in enumerate(FLOWERS):
        sw = 9 * math.sin(t * 1.7 + i * 1.3); hop = joy * 20 * abs(math.sin(t * 6.2 + i))
        hx, hy = x + sw, 1452 - h - hop
        s += f'<path d="M{x} 1452 Q{x - 10} {1452 - h / 2:.1f} {hx:.1f} {hy:.1f}" fill="none" stroke="#4fb35a" stroke-width="10" stroke-linecap="round"/>'
        s += f'<ellipse cx="{x + 20}" cy="{1452 - h * .4:.1f}" rx="22" ry="10" fill="#5fc468" transform="rotate(-28 {x + 20} {1452 - h * .4:.1f})"/>'
        for k in range(5):
            a = k * 1.2566 + t * .4 * joy
            s += f'<circle cx="{hx + 23 * math.cos(a):.1f}" cy="{hy + 23 * math.sin(a):.1f}" r="19" fill="{col}"/>'
        s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="15" fill="#ffd23f"/>'
    return s

def butterfly(x, y, t, col):
    f = .25 + .75 * abs(math.sin(t * 17))
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({12 * math.sin(t * 3):.1f})">'
    for sx in (-1, 1):
        g += f'<ellipse cx="{sx * 24 * f:.1f}" cy="-12" rx="{24 * f:.1f}" ry="28" fill="{col}" stroke="{NAVY}" stroke-width="5"/><ellipse cx="{sx * 17 * f:.1f}" cy="18" rx="{17 * f:.1f}" ry="18" fill="{col}" stroke="{NAVY}" stroke-width="5"/>'
    return g + f'<line x1="0" y1="-24" x2="0" y2="26" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/></g>'

# ---------- litter ----------
def peel(x, y, rot=0):
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round">'
    g += '<path d="M-6 -24 Q-52 -22 -58 30 Q-30 10 -2 4 Z" fill="#ffd84a"/><path d="M6 -24 Q52 -22 58 30 Q30 10 2 4 Z" fill="#ffd84a"/>'
    g += '<path d="M-13 -24 Q-10 22 0 42 Q10 22 13 -24 Z" fill="#fff0a8"/><rect x="-8" y="-40" width="16" height="19" rx="5" fill="#9a6a35"/>'
    return g + '</g>'

def paper(x, y, rot=0):
    pts = " ".join(f"{r * math.cos(i * .628):.1f},{r * math.sin(i * .628):.1f}" for i, r in enumerate((34, 29, 35, 30, 33, 28, 35, 31, 34, 29)))
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})"><polygon points="{pts}" fill="#fbf8f0" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"/>'
    return g + '<path d="M-18 -8 L-2 4 L-12 16 M4 -20 L12 -4 L24 -8 M2 12 L16 16" fill="none" stroke="#bdb7cc" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>'

def box(x, y, rot=0):
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})"><line x1="9" y1="-36" x2="22" y2="-64" stroke="{NAVY}" stroke-width="13" stroke-linecap="round"/><line x1="9" y1="-36" x2="22" y2="-64" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    g += f'<rect x="-28" y="-38" width="56" height="76" rx="9" fill="#ff8fa3" stroke="{NAVY}" stroke-width="6"/><rect x="-25" y="-12" width="50" height="24" fill="#fff"/><circle cx="0" cy="0" r="8" fill="#ffb347"/>'
    return g + '</g>'

def litter(t):
    """Where the three things are right now. Layers: ground, hand (carried by Lumi), bin (falling into Bruno)."""
    out = {"ground": "", "hand": "", "bin": ""}
    hx, hy = hand_r(t); held = (hx + HOLD[0], hy + HOLD[1])
    def into_bin(t0, draw, r0):
        k = (t - t0) / .38
        if 0 <= k < 1:
            p = hand_r(t0)
            out["bin"] += draw(lerp(p[0] + HOLD[0], BIN_IN[0], k), lerp(p[1] + HOLD[1], BIN_IN[1], k * k), r0 + 140 * k)
    # banana peel
    if t < T_TOSS: out["hand"] += peel(*held, -12)
    elif t < T_PICK1:
        k = cl((t - T_TOSS) / .4); p = hand_r(T_TOSS); dt = t - T_TOSS - .4
        y = lerp(p[1] + HOLD[1], G1[1], k * k) - (16 * abs(math.sin(dt * 13)) * math.exp(-dt * 6) if dt > 0 else 0)
        out["ground"] += peel(lerp(p[0] + HOLD[0], G1[0], k), y, lerp(-12, 0, k) + 30 * math.sin(k * math.pi))
    elif t < T_DROP1: out["hand"] += peel(*held, -8)
    else: into_bin(T_DROP1, peel, -8)
    # paper ball
    if t < T_PICK2: out["ground"] += paper(*G2)
    elif t < T_DROP2: out["hand"] += paper(*held)
    else: into_bin(T_DROP2, paper, 0)
    # little juice box
    if t < T_PICK3: out["ground"] += box(*G3, -16)
    elif t < T_DROP3: out["hand"] += box(hx + HOLD[0], hy + HOLD[1] + 8, -6)
    else: into_bin(T_DROP3, box, -6)
    return out

# ---------- character drawing (eyes, mouth, hand, Lumi's body: unchanged from pipeline/render.py) ----------
def eyes(cx, cy, dx, r, mood, blink, look=(0, 0)):
    s = ""
    for sx in (-1, 1):
        x = cx + sx * dx
        if mood == "happy":
            s += f'<path d="M{x - r * .8} {cy + r * .2} Q{x} {cy - r} {x + r * .8} {cy + r * .2}" fill="none" stroke="{NAVY}" stroke-width="{r * .32:.1f}" stroke-linecap="round"/>'
            continue
        ry = r * (0.12 if blink else 1)
        s += f'<ellipse cx="{x}" cy="{cy}" rx="{r}" ry="{ry:.1f}" fill="#fff" stroke="{NAVY}" stroke-width="7"/>'
        if not blink:
            pr = r * (.42 if mood == "worried" else .55)
            px, py = x + look[0] * r * .3, cy + look[1] * r * .3
            s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" fill="{NAVY}"/><circle cx="{px - pr * .35:.1f}" cy="{py - pr * .35:.1f}" r="{pr * .32:.1f}" fill="#fff"/>'
        if mood == "worried":
            s += f'<path d="M{x - sx * r * .9:.1f} {cy - r * 1.75:.1f} L{x + sx * r * .7:.1f} {cy - r * 1.35:.1f}" stroke="{NAVY}" stroke-width="10" stroke-linecap="round"/>'
    return s

def mouth(cx, cy, w, amp, mood):
    if amp > .12:
        h = w * (.25 + .55 * amp)
        return f'<ellipse cx="{cx}" cy="{cy + h * .3:.1f}" rx="{w * .5:.1f}" ry="{h:.1f}" fill="#7a1f3d" stroke="{NAVY}" stroke-width="7"/><ellipse cx="{cx}" cy="{cy + h * .85:.1f}" rx="{w * .3:.1f}" ry="{h * .35:.1f}" fill="#ff7a9a"/>'
    if mood == "worried":
        return f'<path d="M{cx - w * .5} {cy + w * .25} Q{cx} {cy - w * .2} {cx + w * .5} {cy + w * .25}" fill="none" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
    return f'<path d="M{cx - w * .6} {cy} Q{cx} {cy + w * .7} {cx + w * .6} {cy}" fill="none" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'

def hand(x, y):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="46" fill="#ffe1ad" stroke="{NAVY}" stroke-width="7"/>'

def lumi_mood(t):
    if S["tira"] <= t < L[2]["start"] - .1: return "happy"                       # carefree: "the peel goes on the ground"
    if L[2]["start"] - .1 <= t < S["pide"] + .3: return "worried"
    if T_CHOMP1 <= t < S["dos"] + .1: return "happy"
    if T_CHOMP2 <= t < S["final"] + .2: return "happy"
    if L[10]["end"] - .1 <= t < S["otra"] + .2: return "happy"
    return "normal"

def lumi(t):
    """Returns (body svg, arms svg, hands svg, (lx, ly, rx, ry))."""
    bx = lumi_x(t); vx = (lumi_x(t + .02) - lumi_x(t - .02)) / .04
    walking = abs(vx) > 30
    party = (S["limpio"] + .85 < t < S["final"]) or (L[10]["end"] < t < S["otra"])
    amp = ENV["lumi"][min(int(t * FPS), NF)]
    mood = lumi_mood(t)
    bounce = abs(math.sin(t * 11)) * 22 if walking else abs(math.sin(t * 6.2)) * 30 if party else abs(math.sin(t * 3.2)) * 9
    sq = 1 + .035 * math.sin(t * 6.4)
    by = 1500 - bounce
    lean = kf(LEAN, t) + 2 * math.sin(t * 2.1) + (4 if vx > 30 else -4 if vx < -30 else 0)
    o = kf(RH, t); rx, ry = bx + o[0], o[1]
    o = kf(LH, t); lx, ly = bx + o[0], o[1]
    if walking: lx += 16 * math.sin(t * 11); ly += 10 * math.sin(t * 11)
    if L[10]["start"] <= t < L[10]["start"] + .5: lx += 22 * math.sin(t * 22)       # "¡No!" wag
    if party: ly -= 24 * abs(math.sin(t * 6.2)); ry -= 20 * abs(math.sin(t * 6.2 + .6))
    near_pick = any(-.4 < t - tp < .15 for tp in (T_PICK1, T_PICK2, T_PICK3))
    carrying = T_PICK1 < t < T_DROP1 + .3 or T_PICK2 < t < T_DROP2 + .2 or T_PICK3 < t < T_DROP3 + .3
    look = (.6, .9) if near_pick else (.9, -.3) if carrying else (.5, .6) if S["tira"] <= t < T_TOSS + .5 else (.9, .25)
    blink = ((t + 1.3) % 2.9) < .11
    g = f'<g transform="translate({bx:.1f},{by:.1f}) rotate({lean:.2f}) scale({1 / sq:.3f},{sq:.3f}) translate({-bx:.1f},{-1500})">'
    g += f'<ellipse cx="{bx:.1f}" cy="1505" rx="150" ry="22" fill="#000" opacity=".12"/>'
    g += f'<circle cx="{bx:.1f}" cy="1085" r="{250 + 12 * math.sin(t * 3):.1f}" fill="#fff6b8" opacity=".35"/>'
    g += f'<rect x="{bx - 120:.1f}" y="1440" width="240" height="62" rx="31" fill="#ff8a3d" stroke="{NAVY}" stroke-width="8"/><rect x="{bx - 26:.1f}" y="1230" width="52" height="220" rx="20" fill="#ffa55e" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<path d="M{bx - 120:.1f} 930 Q{bx:.1f} 890 {bx + 120:.1f} 930 L{bx + 200:.1f} 1225 Q{bx:.1f} 1275 {bx - 200:.1f} 1225 Z" fill="#ffd23f" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M{bx - 96:.1f} 955 Q{bx - 40:.1f} 935 {bx + 10:.1f} 938" fill="none" stroke="#fff3b0" stroke-width="16" stroke-linecap="round"/>'
    g += eyes(round(bx, 1), 1075, 62, 44, mood, blink, look)
    g += f'<circle cx="{bx - 120:.1f}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/><circle cx="{bx + 120:.1f}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/>'
    g += mouth(round(bx, 1), 1160, 64, amp, mood)
    g += '</g>'
    arms = ""; a = math.radians(lean)
    for sx, hx, hy in ((-1, lx, ly), (1, rx, ry)):
        px = sx * 30
        ax, ay = bx + px * math.cos(a) + 200 * math.sin(a), by + px * math.sin(a) - 200 * math.cos(a)
        d = f'M{ax:.1f} {ay:.1f} Q{(ax + hx) / 2 + sx * 40:.1f} {(ay + hy) / 2 + 70:.1f} {hx:.1f} {hy:.1f}'
        arms += f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="30" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#ffa55e" stroke-width="17" stroke-linecap="round"/>'
    return g, arms, hand(lx, ly) + hand(rx, ry), (lx, ly, rx, ry)

def bruno_mood(t):
    """(mood, brow tilt left, brow tilt right); tilt +1 = grumpy, -1 = pleading, None = no extra brows."""
    if t < S["tira"]: return "worried", None, None
    if t < L[2]["start"] - .15: return "normal", .6, .6
    if t < S["pide"] + .2: return "worried", None, None
    if t < S["uno"]: return "normal", 1, 1
    if t < T_CHOMP1: return "normal", -1, -1
    if t < S["dos"] + .2: return "happy", None, None
    if t < T_CHOMP2: return "normal", -1, -1
    if t < S["final"] + .2: return "happy", None, None
    if t < L[10]["end"] - .1: return "normal", 1, -.7
    if t < S["otra"] + .25: return "happy", None, None
    return "worried", None, None

def bruno(t):
    """Bruno, the grumpy-but-sweet garden bin. Returns (back layer, front layer, arms + hands). See kids/pipeline/characters.md."""
    g = growl(t)
    amp = ENV["bruno"][min(int(t * FPS), NF)]
    if t < L[0]["start"]: amp = max(amp, .45)                                    # mouth already open on frame 0 ...
    if t > L[11]["end"] + .2: amp = max(amp, .45 * ease((t - L[11]["end"] - .2) / .25))   # ... and on the last frame, so the loop connects
    mood, bl, br = bruno_mood(t)
    hop = 0.0; sy = 1 + .012 * math.sin(t * 2.6)
    dt = t - L[2]["start"]
    if 0 <= dt < .7: hop = 46 * abs(math.sin(dt * 9)) * (1 - dt / .7)
    cheer = (S["limpio"] + .4 < t < S["final"]) or (L[10]["end"] < t < S["otra"])
    if cheer: hop = 20 * abs(math.sin(t * 6.2 + 1))
    lid = kf(LID, t) + 6 * abs(math.sin(t * 18)) * (g if g > .3 else 0)
    chewing = False
    for tc in CHOMPS:
        d = t - tc
        if 0 <= d < .8:
            sy = 1 - .07 * math.sin(d * 20) * math.exp(-d * 2.5); chewing = d < .6
            lid += 9 * abs(math.sin(d * 14)) * (1 - d / .8)
    rot = 2.2 * math.sin(t * 9) * g + 1.2 * math.sin(t * 1.7)
    x, y = BX + 4 * math.sin(t * 40) * g, 1500 - hop
    T = f'translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({2 - sy:.3f},{sy:.3f})'
    back = f'<ellipse cx="{BX}" cy="1504" rx="{150 - hop * .6:.1f}" ry="20" fill="#000" opacity=".12"/><g transform="{T}">'
    if lid > 2: back += '<ellipse cx="0" cy="-396" rx="150" ry="26" fill="#43318f"/>'
    back += f'<g transform="translate(150,-392) rotate({lid:.1f})"><path d="M-312 0 Q-306 -72 -150 -78 Q6 -72 12 0 Z" fill="#7f5fd6" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    back += f'<path d="M-270 -22 Q-250 -56 -190 -62" fill="none" stroke="#b19df2" stroke-width="12" stroke-linecap="round"/><circle cx="-150" cy="-90" r="20" fill="#ffc94d" stroke="{NAVY}" stroke-width="7"/></g></g>'
    f = f'<g transform="{T}">'
    f += f'<path d="M-150 -380 L150 -380 L124 -24 Q122 0 98 0 L-98 0 Q-122 0 -124 -24 Z" fill="#9b7bea" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    f += f'<path d="M-127 -46 L127 -46 L124 -24 Q122 0 98 0 L-98 0 Q-122 0 -124 -24 Z" fill="#7f5fd6" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    f += f'<rect x="-44" y="-18" width="88" height="32" rx="13" fill="#ffc94d" stroke="{NAVY}" stroke-width="6"/>'
    f += '<path d="M-120 -330 L-108 -150" fill="none" stroke="#c3aef7" stroke-width="15" stroke-linecap="round"/>'
    wob = math.sin(t * 26) * g
    f += f'<ellipse cx="{6 * math.sin(t * 13) * g:.1f}" cy="-112" rx="{86 * (1 + .1 * wob):.1f}" ry="{56 * (1 - .1 * wob):.1f}" fill="#d9ccfc"/>'
    f += f'<rect x="-162" y="-398" width="324" height="34" rx="17" fill="#7f5fd6" stroke="{NAVY}" stroke-width="8"/>'
    if t < S["tira"] or t >= S["otra"] + .25: look = (0, .7)
    elif kf(LID, t) > 30: look = (-.5, -.8)
    else: look = (-.85, .15)
    f += eyes(0, -282, 56, 36, mood, ((t + .7) % 3.3) < .1, look)
    if bl is not None and mood == "normal":
        for sx, gb in ((-1, bl), (1, br)):
            f += f'<path d="M{sx * 24} {-338 + 12 * gb:.1f} L{sx * 88} {-338 - 8 * gb:.1f}" stroke="{NAVY}" stroke-width="11" stroke-linecap="round"/>'
    f += '<circle cx="-106" cy="-236" r="17" fill="#ff9a8a" opacity=".7"/><circle cx="106" cy="-236" r="17" fill="#ff9a8a" opacity=".7"/>'
    if chewing: f += f'<ellipse cx="0" cy="-210" rx="{20 + 6 * math.sin(t * 24):.1f}" ry="{9 + 5 * math.cos(t * 24):.1f}" fill="{NAVY}"/>'
    else: f += mouth(0, -216, 44, amp, mood)
    f += '</g>'
    (lx, ly), (rx, ry) = kf(BLH, t), kf(BRH, t)
    rub = g > .3 or any(.3 < t - tc < 1.6 for tc in CHOMPS)
    if rub and abs(lx - (BX - 66)) < 4: lx += 12 * math.sin(t * 6); rx += 12 * math.sin(t * 6)
    if 0 <= dt < .9: lx += 8 * math.sin(t * 30); rx += 8 * math.sin(t * 30)
    if cheer: ly -= 20 * abs(math.sin(t * 6.2)); ry -= 20 * abs(math.sin(t * 6.2 + .7))
    ly -= hop * .5; ry -= hop * .5
    arms = ""
    for sx, hx_, hy_ in ((-1, lx, ly), (1, rx, ry)):
        ax, ay = x + sx * 134, y - 205 * sy
        d = f'M{ax:.1f} {ay:.1f} Q{(ax + hx_) / 2 + sx * 34:.1f} {(ay + hy_) / 2 + 30:.1f} {hx_:.1f} {hy_:.1f}'
        arms += f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="26" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#7f5fd6" stroke-width="14" stroke-linecap="round"/>'
    hands = ""
    if L[3]["start"] + .3 <= t < S["uno"] + .2:      # pointing finger: "it goes here"
        hands += f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{lx + 34:.1f}" y2="{ly - 56:.1f}" stroke="{NAVY}" stroke-width="30" stroke-linecap="round"/><line x1="{lx:.1f}" y1="{ly:.1f}" x2="{lx + 34:.1f}" y2="{ly - 56:.1f}" stroke="#efe7ff" stroke-width="17" stroke-linecap="round"/>'
    for hx_, hy_ in ((lx, ly), (rx, ry)):
        hands += f'<circle cx="{hx_:.1f}" cy="{hy_:.1f}" r="36" fill="#efe7ff" stroke="{NAVY}" stroke-width="6"/>'
    return back, f, arms + hands

def wrap(text, limit=18):
    """Balanced subtitle rows: fewest rows with every row <= limit chars, then the most even split."""
    words = text.split(); best = None
    for n in range(1, len(words) + 1):
        for cuts in itertools.combinations(range(1, len(words)), n - 1):
            rows = [" ".join(words[a:b]) for a, b in zip((0,) + cuts, cuts + (len(words),))]
            if max(len(r) for r in rows) > limit and n < len(words): continue
            score = max(len(r) for r in rows) - min(len(r) for r in rows)
            if best is None or score < best[0]: best = (score, rows)
        if best: return best[1]
    return [text]

SUBCOL = {"lumi": "#fff3a0", "bruno": "#e6dbff"}
def subtitle(t):
    l = line_at(t)
    if not l: return ""
    rows = wrap(l["text"])
    k = back((t - l["start"] + .05) * 6); s = f'<g transform="translate(540,1640) scale({k:.3f})">'
    col = SUBCOL[l["who"]]
    for i, r in enumerate(rows):
        y = (i - (len(rows) - 1) / 2) * 104 + 30
        r = r.replace("&", "&amp;")
        s += f'<text x="0" y="{y:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="86" fill="none" stroke="{NAVY}" stroke-width="22" stroke-linejoin="round">{r}</text><text x="0" y="{y:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="86" fill="{col}">{r}</text>'
    return s + '</g>'

def frame_svg(t):
    sc = sc_at(t); name = sc["name"]
    zoom, cx, cy = cam_at(t)
    joy = ease((t - S["limpio"] - .3) / .5) * (1 - ease((t - S["otra"]) / .4))
    body, arms, hands, _ = lumi(t)
    bback, bfront, barms = bruno(t)
    lit = litter(t)
    world = BG + flowers(t, joy)
    world += bback + lit["bin"] + bfront + barms + body + lit["ground"] + arms + hands + lit["hand"]
    g = growl(t)
    if g > .3:                                             # rumbling tummy
        for sx in (-1, 1):
            for i in range(2):
                x0 = BX + sx * (152 + i * 28) + 4 * math.sin(t * 40 + i)
                world += f'<path d="M{x0:.1f} 1352 Q{x0 + sx * 18:.1f} 1388 {x0:.1f} 1424" fill="none" stroke="#ff5d73" stroke-width="10" stroke-linecap="round" opacity="{g * (.9 - .35 * i):.2f}"/>'
        world += f'<g transform="translate({BX - 242},1442) rotate(-10) scale({.85 + .15 * g + .05 * math.sin(t * 30):.3f})" opacity="{g:.2f}"><text text-anchor="middle" font-family="Poppins" font-weight="700" font-size="58" fill="#ff5d73" stroke="#fff" stroke-width="5">¡GRRR!</text></g>'
    if L[3]["start"] + .5 <= t < S["uno"] + .3:            # "it goes in here" arrow above the open lid
        k = back((t - L[3]["start"] - .5) * 3) * (1 - ease((t - S["uno"]) / .3))
        world += f'<g transform="translate({BX - 28},{985 + 14 * math.sin(t * 8):.1f}) scale({k:.3f})"><path d="M-22 -76 L22 -76 L22 -12 L54 -12 L0 52 L-54 -12 L-22 -12 Z" fill="#ff5d73" stroke="#fff" stroke-width="9" stroke-linejoin="round"/></g>'
    for tc in CHOMPS:                                      # little puff of stars when the lid snaps shut
        d = t - tc
        if 0 <= d < .55:
            for i in range(5):
                a = -2.6 + i * .52; rr = 60 + 190 * ease(d / .55)
                world += star(BX + rr * math.cos(a), 1100 + rr * math.sin(a), 26 * (1 - d / .55) + 4, d * 6 + i)
    if joy > .02:                                          # clean garden: sparkles where the litter was, butterflies
        for i, (sx_, sy_) in enumerate((G1, G2, G3, (200, 1600), (760, 1610), (930, 1580), (90, 1540))):
            world += star(sx_, sy_ - 14, joy * (16 + 14 * abs(math.sin(t * 4.5 + i * 1.7))), t * 1.5 + i, "#ffffff")
        up = 700 * ease((t - S["otra"] + .1) / .5)
        world += butterfly(600 + 190 * math.sin(t * .9), 760 + 70 * math.sin(t * 2.3) - 500 * (1 - ease((t - S["limpio"]) / .9)) - up, t, "#ff8fa3")
        world += butterfly(250 + 150 * math.sin(t * .7 + 2), 640 + 60 * math.sin(t * 1.9 + 1) - 600 * (1 - ease((t - S["limpio"] - .2) / .9)) - up, t + .3, "#8fd9ff")
    tk = t - T_CHECK
    if tk >= 0 and t < S["otra"] + .25:                    # "¡Se la damos a Bruno!" -> green check above Bruno
        k = back(tk * 3.5) * (1 - ease((t - S["otra"]) / .25))
        world += f'<g transform="translate({BX - 6},{880 - 20 * abs(math.sin(t * 6.2 + 1)):.1f}) scale({k:.3f})"><circle r="72" fill="#35c97a" stroke="#fff" stroke-width="10"/><path d="M-34 2 L-10 28 L36 -24" fill="none" stroke="#fff" stroke-width="19" stroke-linecap="round" stroke-linejoin="round"/></g>'
        for i in range(8):
            a = i * .785 + t; rr = 150 + 120 * ease(tk / .6)
            world += star(BX - 6 + rr * math.cos(a), 880 + rr * math.sin(a) * .8, 14 + 6 * math.sin(t * 8 + i), t * 2 + i)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#8ddc6a"/>'
    svg += f'<g transform="translate(540,960) scale({zoom:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{subtitle(t)}</svg>'
    return svg

def render(i):
    cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
    return i

# ---------- audio: voice + original synthesized garden polka + effects ----------
def tone(freq, dur, vol=.5, decay=5.0, h3=.25):
    n = int(SR * dur); x = np.arange(n) / SR
    a = (np.sin(2 * np.pi * freq * x) + h3 * np.sin(6 * np.pi * freq * x) + .15 * np.sin(4 * np.pi * freq * x)) * np.exp(-x * decay) * vol
    a[:int(SR * .008)] *= np.linspace(0, 1, int(SR * .008))
    return a.astype(np.float32)

def put(buf, a, tt):
    s = int(max(tt, 0) * SR)
    if s >= len(buf): return
    a = a[:len(buf) - s]; buf[s:s + len(a)] += a

def growl_sfx(dur):
    """Comic tummy rumble: wobbling low tone with harmonics (so small speakers still play it)."""
    n = int(SR * dur); x = np.arange(n) / SR
    f = 118 + 16 * np.sin(2 * np.pi * 6.5 * x) - 14 * x / dur
    ph = 2 * np.pi * np.cumsum(f) / SR
    a = (np.sin(ph) + .6 * np.sin(2 * ph) + .45 * np.sin(3 * ph) + .2 * np.sin(5 * ph)) * (.55 + .45 * np.sin(2 * np.pi * 12 * x))
    env = np.minimum(1, x / .06) * np.minimum(1, (dur - x) / .18)
    return (a * env * .11).astype(np.float32)

def chomp_sfx():
    rng = np.random.default_rng(5); n = int(SR * .05)
    clack = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / SR * 90) * .16
    a = np.zeros(int(SR * .7), np.float32)
    put(a, clack, 0); put(a, tone(392, .18, .28, 26.0, .1), 0)
    for i, f in enumerate((330, 294)): put(a, tone(f, .1, .16, 30.0, .1), .2 + i * .17)
    return a

def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32)
    for l in lines: put(mix, l["audio"], l["start"])
    # music: original 4/4 "garden polka" in F major, beat = .4 s, 8-bar loop (oom-pah bass + plucked melody in eighths)
    N = {"e": 659.25, "f": 698.46, "g": 783.99, "a": 880.0, "b": 932.33, "c": 1046.5, "d": 1174.66, "F": 1396.91}
    F3, C4, C3, G3, Bb3 = 174.61, 261.63, 130.81, 196.0, 233.08
    A4, C5, G4, Bb4, D5, E4 = 440.0, 523.25, 392.0, 466.16, 587.33, 329.63
    bars = [(F3, C4, (A4, C5), "c.a.f.a."), (F3, C4, (A4, C5), "c..dc.a."), (C4, G3, (G4, Bb4), "b.g.e.g."), (C4, G3, (G4, Bb4), "b..cb.g."),
            (F3, C4, (A4, C5), "a.c.F.c."), (Bb3, F3, (Bb4, D5), "d..Fd.b."), (C4, G3, (E4 * 2, G4), "c.a.g.e."), (F3, C4, (A4, C5), "f...F...")]
    q = .4; mus = np.zeros(n, np.float32); tt = 0.0; bi = 0
    while tt < DUR:
        b1, b2, chord, mel = bars[bi % 8]
        put(mus, tone(b1, .5, .8, 5.0, .12), tt); put(mus, tone(b2, .5, .6, 5.0, .12), tt + 2 * q)
        for beat in (1, 3):
            for c in chord: put(mus, tone(c, .2, .2, 11.0), tt + beat * q)
        for k, m in enumerate(mel):
            if m != ".": put(mus, tone(N[m], .4, .42, 7.0, .12), tt + k * q / 2)
        tt += 4 * q; bi += 1
    duck = np.ones(n, np.float32)                                   # quieter under the tummy rumbles
    for a_, b_ in GROWLS:
        s0, s1 = int(max(a_, 0) * SR), int(min(b_ + .1, DUR) * SR); duck[s0:s1] = .45
    mix += mus * duck * .12
    put(mix, growl_sfx(.72), 0.0)
    put(mix, growl_sfx(.62), S["otra"] + .05)
    put(mix, growl_sfx(DUR - L[11]["end"] - .15), L[11]["end"] + .15)
    plop = tone(196, .16, .2, 22.0, .1); put(mix, plop, T_TOSS + .4)                      # peel lands on the grass
    for tc in CHOMPS: put(mix, chomp_sfx(), tc - .02)                                    # lid snaps shut + munch
    for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0, 2637.0)): put(mix, tone(f, .4, .11, 7.0, .1), S["limpio"] + .35 + i * .08)   # clean-garden sparkle
    for i, f in enumerate((1318.5, 1760.0)): put(mix, tone(f, .45, .12, 6.0, .1), T_CHECK + i * .1)                     # check mark ding
    mix = mix[:int(DUR * SR)]
    sf.write(f"{OUT}/audio.wav", np.clip(mix, -1, 1), SR)

if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/preview_{ts}.png", output_width=W // 2, output_height=H // 2)
        print("scenes", [(s["name"], round(s["start"], 2), round(s["end"], 2)) for s in scenes], "dur", round(DUR, 2))
        print("lines", [(round(l["start"], 2), round(l["end"], 2)) for l in lines])
        print("keys", {k: round(v, 2) for k, v in dict(toss=T_TOSS, pick1=T_PICK1, drop1=T_DROP1, chomp1=T_CHOMP1, pick2=T_PICK2, drop2=T_DROP2, pick3=T_PICK3, drop3=T_DROP3, chomp2=T_CHOMP2).items()})
        sys.exit()
    build_audio()
    with Pool(os.cpu_count() or 2) as p:
        for i in p.imap_unordered(render, range(NF), chunksize=8):
            if i % 150 == 0: print("frame", i, "/", NF, flush=True)
    name = ep["id"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav",
                    "-af", "acompressor=threshold=-20dB:ratio=4:attack=4:release=90:makeup=7dB,alimiter=limit=0.8:level=false,loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", f"{OUT}/{name}.mp4"], check=True)
    print("done", f"{OUT}/{name}.mp4", round(DUR, 2), "s")
