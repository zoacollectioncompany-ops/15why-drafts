#!/usr/bin/env python3
"""Casa Lumi episode 3 (Slot B, 2026-12-03): "¡Dame, dame! Lumi aprende a decir por favor".
Kitchen, Lumi + Don Tic (first appearance). Habit: say "por favor" and "gracias".
Usage: python3 kids/episodes/CL_20261203_B_porfavor.py kids/episodes/CL_20261203_B_porfavor.json out [--frame t1 t2 ...]
Everything here is original: characters, drawings, synthesized music and sound effects."""
import sys, os, json, math, subprocess, itertools
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool

W, H, FPS, SR = 1080, 1920, 30, 24000
ep = json.load(open(sys.argv[1])); OUT = sys.argv[2]
os.makedirs(OUT + "/frames", exist_ok=True)

# ---------- timeline from voice lines ----------
PRE = {"grita": .25, "ring": .45, "nada": .5, "magia": .5, "porfavor": .45, "da": .45, "gracias": .45, "final": .5}
POST = {"grita": .55, "ring": .9, "nada": .8, "magia": .7, "porfavor": 1.0, "da": 1.5, "gracias": 1.0, "final": 1.3}
GAP = .5
lines = []; scenes = []; t = 0.0
for i, l in enumerate(ep["lines"]):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); assert sr == SR
    a = a.astype(np.float32); a = a / (np.abs(a).max() + 1e-6) * .9
    sc = l["scene"]
    if not scenes or scenes[-1]["name"] != sc:
        if scenes: t += POST[scenes[-1]["name"]]; scenes[-1]["end"] = t
        scenes.append({"name": sc, "start": t, "lines": []}); t += PRE[sc]
    else:
        t += GAP
    lines.append({**l, "start": t, "end": t + len(a) / SR, "audio": a}); scenes[-1]["lines"].append(lines[-1]); t += len(a) / SR
t += POST[scenes[-1]["name"]]; scenes[-1]["end"] = t
DUR = t; NF = int(DUR * FPS)
SC = {s["name"]: s for s in scenes}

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
ENV = {"lumi": env_for("lumi"), "dontic": env_for("dontic")}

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
def second_line(name):  # start time of the 2nd voice line of a scene (Lumi's answer)
    return SC[name]["lines"][1]["start"]

NAVY = "#1b2550"
LBX = 320                      # Lumi stands left of the table
DX, DY = 830, 1180             # Don Tic's body centre (stands on the table, top at y=1340)
TABLE_Y = 1340

# camera: list of (start time, (zoom, cx, cy)); blends from the previous shot in .5 s
A_TIC, B_LUMI = (1.36, 770, 1150), (1.38, 400, 1105)
SHOTS = [(SC["grita"]["start"], (1.15, 550, 1120)), (SC["ring"]["start"], (1.6, 815, 1165)), (SC["nada"]["start"], (1.3, 430, 1150)),
         (SC["magia"]["start"], (1.0, 540, 1010)), (SC["porfavor"]["start"], A_TIC), (second_line("porfavor") - .35, B_LUMI),
         (SC["da"]["start"], (1.22, 610, 1170)), (SC["gracias"]["start"], A_TIC), (second_line("gracias") - .35, B_LUMI),
         (SC["final"]["start"], (1.0, 540, 1010)), (second_line("final") - .35, (1.15, 550, 1120))]
def cam_at(t):
    i = max(k for k, (ts, _) in enumerate(SHOTS) if ts <= t)
    cur = SHOTS[i][1]; prev = SHOTS[i - 1][1] if i else cur
    k = ease((t - SHOTS[i][0]) / .5); drift = 1 + .02 * cl((t - SHOTS[i][0]) / 4)
    return lerp(prev[0], cur[0], k) * drift, lerp(prev[1], cur[1], k), lerp(prev[2], cur[2], k)

HANDS = {"grita": ((150, 1150), (520, 1235)), "ring": ((170, 1240), (470, 1240)), "nada": ((160, 1265), (480, 1265)),
         "magia": ((185, 1320), (455, 1320)), "porfavor": ((288, 1305), (352, 1305)), "da": ((545, 1285), (668, 1285)),
         "gracias": ((262, 1310), (458, 1262)), "final": ((150, 1120), (478, 1150))}

HANDS_END = {"da": ((420, 1245), (556, 1245))}   # pose at the end of a scene when it differs from HANDS (Lumi lifts the cup)

def star(x, y, r, rot=0, fill="#fff3a0"):
    pts = []
    for i in range(8):
        a = rot + i * math.pi / 4; rr = r if i % 2 == 0 else r * .36
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'

def heart(x, y, s, fill="#ff5d73"):
    return f'<path transform="translate({x:.1f},{y:.1f}) scale({s:.3f})" d="M0 14 C-34 -12 -18 -38 0 -18 C18 -38 34 -12 0 14 Z" fill="{fill}" stroke="#fff" stroke-width="4"/>'

def background():
    # kitchen: lavender wall, pale wainscot, warm floor, window, shelf with jars, table
    s = '<rect x="-300" y="-300" width="1680" height="1900" fill="#d9d3fb"/>'
    for i in range(-3, 15):  # soft wall dots
        for j in range(0, 8):
            s += f'<circle cx="{i * 120 + (60 if j % 2 else 0)}" cy="{j * 130 + 120}" r="9" fill="#cbc3f6"/>'
    s += '<rect x="-300" y="1150" width="1680" height="360" fill="#f1edff"/><rect x="-300" y="1136" width="1680" height="26" rx="13" fill="#b9aef0"/>'
    for i in range(-2, 12): s += f'<line x1="{i * 140}" y1="1162" x2="{i * 140}" y2="1500" stroke="#e1dbfb" stroke-width="6"/>'
    s += '<rect x="-300" y="1500" width="1680" height="800" fill="#ffcf9e"/><rect x="-300" y="1500" width="1680" height="24" fill="#f2b47c"/>'
    # window (left)
    s += f'<rect x="70" y="330" width="360" height="400" rx="34" fill="#9fdcff" stroke="#fff" stroke-width="22"/><circle cx="335" cy="430" r="48" fill="#ffe26b"/>'
    s += '<ellipse cx="190" cy="600" rx="74" ry="34" fill="#fff"/><ellipse cx="240" cy="578" rx="52" ry="30" fill="#fff"/>'
    s += '<line x1="250" y1="330" x2="250" y2="730" stroke="#fff" stroke-width="14"/><rect x="40" y="722" width="420" height="30" rx="15" fill="#fff"/>'
    s += '<path d="M48 300 h404 v60 q-50 46 -101 0 q-50 46 -101 0 q-50 46 -101 0 q-50 46 -101 0z" fill="#ff8fa3"/>'
    # shelf with jars and a plant (right)
    s += '<rect x="600" y="640" width="430" height="26" rx="13" fill="#b9aef0"/><rect x="640" y="666" width="16" height="44" fill="#a79be6"/><rect x="975" y="666" width="16" height="44" fill="#a79be6"/>'
    for x, c, lid in ((660, "#ffb3c1", "#ff5d73"), (770, "#bff0d4", "#27c2a0")):
        s += f'<rect x="{x}" y="540" width="84" height="100" rx="20" fill="{c}" stroke="#fff" stroke-width="8"/><rect x="{x + 8}" y="518" width="68" height="26" rx="10" fill="{lid}"/>'
    s += '<rect x="900" y="578" width="80" height="62" rx="14" fill="#ffa55e"/><path d="M940 580 q-50 -70 -22 -104 q30 40 22 104z" fill="#5fcf80"/><path d="M940 580 q50 -64 28 -96 q-34 34 -28 96z" fill="#3fb568"/>'
    # table (right side, Don Tic stands on it)
    s += f'<rect x="612" y="{TABLE_Y + 30}" width="30" height="{1506 - TABLE_Y - 30}" fill="#d9773f"/><rect x="1040" y="{TABLE_Y + 30}" width="30" height="{1506 - TABLE_Y - 30}" fill="#d9773f"/>'
    s += f'<rect x="590" y="{TABLE_Y + 30}" width="560" height="44" fill="#e88d5a"/>'
    s += f'<rect x="566" y="{TABLE_Y}" width="640" height="40" rx="20" fill="#ffb07a" stroke="{NAVY}" stroke-width="7"/>'
    return s
BG = background()

def cup(x, base, level=1.0):
    """Kids' cup with a straw. level: 0..1 juice."""
    g = f'<line x1="{x + 6:.1f}" y1="{base - 22:.1f}" x2="{x + 36:.1f}" y2="{base - 190:.1f}" stroke="{NAVY}" stroke-width="19" stroke-linecap="round"/><line x1="{x + 6:.1f}" y1="{base - 22:.1f}" x2="{x + 36:.1f}" y2="{base - 190:.1f}" stroke="#ff5d73" stroke-width="9" stroke-linecap="round"/>'
    g += f'<path d="M{x - 44:.1f} {base - 128:.1f} L{x + 44:.1f} {base - 128:.1f} L{x + 31:.1f} {base:.1f} L{x - 31:.1f} {base:.1f} Z" fill="#ffffff" opacity=".9" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>'
    h = 104 * level
    if h > 3:
        wt = 25 + 13 * (h + 6) / 128
        g += f'<path d="M{x - wt:.1f} {base - 6 - h:.1f} L{x + wt:.1f} {base - 6 - h:.1f} L{x + 25:.1f} {base - 6:.1f} L{x - 25:.1f} {base - 6:.1f} Z" fill="#ff9f1c"/>'
        g += f'<line x1="{x - wt + 6:.1f}" y1="{base - 6 - h + 5:.1f}" x2="{x + wt - 6:.1f}" y2="{base - 6 - h + 5:.1f}" stroke="#ffc96b" stroke-width="7" stroke-linecap="round"/>'
    return g

# ---------- character drawing (unchanged from pipeline/render.py: eyes, mouth, hand, Lumi's body) ----------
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

def lumi(t, sc, k_in):
    """Returns (body svg, arms svg, hands svg, held cup svg or '')."""
    name = sc["name"]; idx = scenes.index(sc)
    prev = scenes[idx - 1]["name"] if idx else name
    k = ease(k_in * 3)
    amp = ENV["lumi"][min(int(t * FPS), NF)]
    if name == "grita" and t < lines[0]["start"]: amp = .55          # mouth already open on frame 0
    mood = {"grita": "normal", "ring": "worried", "nada": "worried", "magia": "normal", "porfavor": "normal",
            "da": "happy" if k_in > .62 else "normal", "gracias": "happy", "final": "happy"}[name]
    ask = ease((t - (second_line("final") - .3)) / .4) if name == "final" else 0   # last line: back to the opening pose
    if ask > .5: mood = "normal"
    lift = ease((k_in - .62) / .25) if name == "da" else 0
    party = name == "final" and ask < .5
    bounce = abs(math.sin(t * (6.2 if party else 3.2))) * (34 if party else 9) + (26 * abs(math.sin(t * 13)) if name == "grita" else 0)
    sq = 1 + .035 * math.sin(t * 6.4)
    bx = LBX; by = 1500 - bounce
    lean_to = {"grita": 9, "ring": -6, "nada": 3, "magia": 2, "porfavor": 4, "da": 6, "gracias": 2, "final": 0}
    lean = lerp(lean_to[prev], lean_to[name], k) + 9 * ask + 2 * math.sin(t * 2.1)
    (lx0, ly0), (rx0, ry0) = HANDS_END.get(prev, HANDS[prev]) if prev != name else HANDS[name]; (lx1, ly1), (rx1, ry1) = HANDS[name]
    lx, ly, rx, ry = lerp(lx0, lx1, k), lerp(ly0, ly1, k), lerp(rx0, rx1, k), lerp(ry0, ry1, k)
    if name == "grita": ly += 34 * math.sin(t * 13); rx += 16 * math.sin(t * 13 + 1); ry += 10 * math.sin(t * 11)
    if name == "nada": ly += 8 * math.sin(t * 4); ry += 8 * math.sin(t * 4 + 2); lx -= 10 * math.sin(t * 2); rx += 10 * math.sin(t * 2)
    if name == "porfavor": ly += 5 * math.sin(t * 5); ry += 5 * math.sin(t * 5)
    if name == "da": lx, ly, rx, ry = lerp(lx, 420, lift), lerp(ly, 1245, lift), lerp(rx, 556, lift), lerp(ry, 1245, lift)
    if name == "gracias": ry += 6 * math.sin(t * 5)
    if name == "final":
        ly -= 24 * abs(math.sin(t * 6.2)) * (1 - ask); ry -= 20 * abs(math.sin(t * 6.2 + .6)) * (1 - ask)
        lx, ly, rx, ry = lerp(lx, 190, ask), lerp(ly, 1280, ask), lerp(rx, 540, ask), lerp(ry, 1232, ask)
    blink = ((t + 1.3) % 2.9) < .11
    g = f'<g transform="translate({bx:.1f},{by:.1f}) rotate({lean:.2f}) scale({1 / sq:.3f},{sq:.3f}) translate({-bx:.1f},{-1500})">'
    g += f'<ellipse cx="{bx}" cy="1505" rx="150" ry="22" fill="#000" opacity=".12"/>'
    g += f'<circle cx="{bx}" cy="1085" r="{250 + 12 * math.sin(t * 3):.1f}" fill="#fff6b8" opacity=".35"/>'
    g += f'<rect x="{bx - 120}" y="1440" width="240" height="62" rx="31" fill="#ff8a3d" stroke="{NAVY}" stroke-width="8"/><rect x="{bx - 26}" y="1230" width="52" height="220" rx="20" fill="#ffa55e" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<path d="M{bx - 120} 930 Q{bx} 890 {bx + 120} 930 L{bx + 200} 1225 Q{bx} 1275 {bx - 200} 1225 Z" fill="#ffd23f" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M{bx - 96} 955 Q{bx - 40} 935 {bx + 10} 938" fill="none" stroke="#fff3b0" stroke-width="16" stroke-linecap="round"/>'
    look = {"grita": (.9, .5), "ring": (.9, .2), "nada": (.6, .9), "magia": (.9, .3), "porfavor": (.9, .2), "da": (.8, .7)}.get(name, (.8 * ask, .3 * ask))
    g += eyes(bx, 1075, 62, 44, mood, blink, look)
    g += f'<circle cx="{bx - 120}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/><circle cx="{bx + 120}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/>'
    g += mouth(bx, 1160, 64, amp, mood)
    g += '</g>'
    arms = ""
    for sx, hx, hy in ((-1, lx, ly), (1, rx, ry)):
        ax, ay = bx + sx * 30, 1300 - bounce
        d = f'M{ax:.1f} {ay:.1f} Q{(ax + hx) / 2 + sx * 40:.1f} {(ay + hy) / 2 + 70:.1f} {hx:.1f} {hy:.1f}'
        arms += f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="30" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#ffa55e" stroke-width="17" stroke-linecap="round"/>'
    held = ""
    if name == "da" and lift > 0: held = cup(lerp(606, (lx + rx) / 2, lift), lerp(TABLE_Y, ly + 46, lift), 1.0)
    if name == "gracias": held = cup(lerp(488, rx + 22, k), lerp(1291, ry + 52, k), lerp(1.0, .55, ease((k_in - .5) * 3)))
    if name == "final": held = cup(rx + 22, ry + 52, lerp(.55, .0, ease(k_in * 2.2)))
    return g, arms, hand(lx, ly) + hand(rx, ry), held

def dontic(t, sc, k_in, cupx):
    """Don Tic, the wise twin-bell alarm clock. Clock hands form his moustache. See kids/pipeline/characters.md."""
    name = sc["name"]; idx = scenes.index(sc)
    amp = ENV["dontic"][min(int(t * FPS), NF)]
    ringing = name == "ring" and k_in < .78
    blown = name == "grita"
    mood = {"grita": "worried", "ring": "worried", "nada": "normal", "magia": "normal", "porfavor": "normal", "da": "normal",
            "gracias": "normal", "final": "happy" if amp < .12 else "normal"}[name]
    if name in ("porfavor", "gracias") and t > SC[name]["lines"][1]["end"] - .2: mood = "happy"   # proud of Lumi
    shake = 9 * math.sin(t * 55) if ringing else 0
    party = name == "final"
    bob = abs(math.sin(t * (6.2 if party else 2.6) + 1)) * (26 if party else 6)
    rot = (7 if blown else 0) + (3 * math.sin(t * 40) if ringing else 2.2 * math.sin(t * 1.9))
    x, y = DX + shake, DY - bob
    g = f'<ellipse cx="{DX}" cy="{TABLE_Y + 4}" rx="118" ry="14" fill="#000" opacity=".12"/>'
    g += f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f})">'
    # legs + feet
    for sx in (-1, 1):
        g += f'<rect x="{sx * 60 - 13}" y="100" width="26" height="50" fill="#1f9f84" stroke="{NAVY}" stroke-width="7"/><ellipse cx="{sx * 64}" cy="150" rx="40" ry="15" fill="#ffb347" stroke="{NAVY}" stroke-width="7"/>'
    # hammer + bells
    hx = 26 * math.sin(t * 60) if ringing else 0
    g += f'<line x1="0" y1="-120" x2="{hx:.1f}" y2="-172" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/><circle cx="{hx:.1f}" cy="-176" r="15" fill="#ff5d73" stroke="{NAVY}" stroke-width="6"/>'
    for sx in (-1, 1):
        br = sx * 30 + (8 * math.sin(t * 58 + sx) if ringing else 0)
        g += f'<g transform="translate({sx * 78},-112) rotate({br:.1f})"><rect x="-7" y="-14" width="14" height="30" fill="{NAVY}"/><path d="M-54 -12 A54 54 0 0 1 54 -12 Z" fill="#ffc94d" stroke="{NAVY}" stroke-width="8" stroke-linejoin="round"/><path d="M-32 -30 A34 34 0 0 1 -6 -52" fill="none" stroke="#ffe9a8" stroke-width="9" stroke-linecap="round"/></g>'
    # body + face
    g += f'<circle r="128" fill="#27c2a0" stroke="{NAVY}" stroke-width="9"/><path d="M-104 -34 A110 110 0 0 1 -42 -100" fill="none" stroke="#8eeed9" stroke-width="13" stroke-linecap="round"/>'
    g += f'<circle r="99" fill="#fff8e7" stroke="{NAVY}" stroke-width="6"/>'
    for tx, ty in ((0, -84), (-85, 2), (85, 2), (-60, 62), (60, 62)):
        g += f'<circle cx="{tx}" cy="{ty}" r="6" fill="{NAVY}"/>'
    g += eyes(0, -28, 38, 27, mood, ((t + 1.9) % 3.7) < .1, (-.9, .1))
    g += f'<circle cx="-70" cy="24" r="15" fill="#ff9a8a" opacity=".7"/><circle cx="70" cy="24" r="15" fill="#ff9a8a" opacity=".7"/>'
    g += mouth(0, 54, 40, amp, mood)
    # moustache = clock hands (hour: short + thick, minute: long + thin); they spin while he rings
    spin = t * 900 if ringing else 4 * math.sin(t * 3)
    g += f'<g transform="translate(0,14)"><line x1="0" y1="0" x2="-44" y2="18" transform="rotate({spin:.1f})" stroke="{NAVY}" stroke-width="12" stroke-linecap="round"/><line x1="0" y1="0" x2="56" y2="15" transform="rotate({-spin * 1.7:.1f})" stroke="{NAVY}" stroke-width="8" stroke-linecap="round"/><circle r="9" fill="#ffc94d" stroke="{NAVY}" stroke-width="5"/></g>'
    g += '</g>'
    # arms + glove hands (world coordinates)
    pose = {"grita": ((700, 1150), (975, 1160)), "ring": ((752, 1062), (908, 1062)), "nada": ((690, 1290), (972, 1290)),
            "magia": ((672, 1085), (972, 1265)), "porfavor": ((668, 1175), (972, 1265)), "da": ((690, 1290), (972, 1290)),
            "gracias": ((742, 1262), (918, 1262)), "final": ((678, 1070), (984, 1070))}
    prev = scenes[idx - 1]["name"] if idx else name
    k = ease(k_in * 4)
    (lx, ly), (rx, ry) = [(lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)) for p0, p1 in zip(pose[prev], pose[name])]
    if ringing: lx += shake; rx += shake
    if name == "magia": ly += 10 * math.sin(t * 6)
    if name == "porfavor": lx += 8 * math.sin(t * 4)
    if name == "final": ly -= 22 * abs(math.sin(t * 6.2)); ry -= 22 * abs(math.sin(t * 6.2 + .7))
    if name == "da" and cupx is not None and cupx < 760:      # pushes the cup towards Lumi
        kp = ease((760 - cupx) / 60) * (1 - ease((k_in - .7) / .2))
        lx, ly = lerp(lx, cupx + 82, kp), lerp(ly, 1272, kp)
    arms = ""
    for sx, hx_, hy_ in ((-1, lx, ly), (1, rx, ry)):
        ax, ay = x + sx * 116, y + 28
        d = f'M{ax:.1f} {ay:.1f} Q{(ax + hx_) / 2 + sx * 26:.1f} {(ay + hy_) / 2 + 34:.1f} {hx_:.1f} {hy_:.1f}'
        arms += f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="24" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#27c2a0" stroke-width="12" stroke-linecap="round"/>'
    hands = ""
    if name == "magia" and k > .8:  # raised finger
        hands += f'<line x1="{lx:.1f}" y1="{ly - 20:.1f}" x2="{lx:.1f}" y2="{ly - 66:.1f}" stroke="{NAVY}" stroke-width="30" stroke-linecap="round"/><line x1="{lx:.1f}" y1="{ly - 20:.1f}" x2="{lx:.1f}" y2="{ly - 66:.1f}" stroke="#fff" stroke-width="17" stroke-linecap="round"/>'
    for hx_, hy_ in ((lx, ly), (rx, ry)):
        hands += f'<circle cx="{hx_:.1f}" cy="{hy_:.1f}" r="34" fill="#fff" stroke="{NAVY}" stroke-width="6"/>'
    return arms + g + hands if name == "ring" else g + arms + hands

def table_cup(t, sc, k_in):
    """Cup position while it is on the table: (x, base_y) or None when Lumi holds it."""
    name = sc["name"]
    if name == "grita":
        a = ENV["lumi"][min(int(t * FPS), NF)]
        return 668 + 5 * a * math.sin(t * 45), TABLE_Y - 10 * a * abs(math.sin(t * 22))
    if name == "ring":
        k = ease((k_in - .12) / .5)                      # hops away and hides behind Don Tic
        return lerp(668, 962, k), TABLE_Y - (26 * abs(math.sin(t * 17)) if 0 < k < 1 else 0)
    if name in ("nada", "magia", "porfavor"): return 962, TABLE_Y
    if name == "da":
        if k_in > .62: return None
        return lerp(962, 606, ease((k_in - .1) / .46)), TABLE_Y
    return None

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

SUBCOL = {"lumi": "#fff3a0", "dontic": "#b8f5e4"}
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

def pill(text, y, k, t, col):
    """Magic-word ribbon at the top of the screen."""
    s = back(k * 2.5); w = 150 + 47 * len(text); wob = 2 * math.sin(t * 3)
    g = f'<g transform="translate(540,{y}) rotate({wob:.2f}) scale({s:.3f})"><rect x="{-w / 2}" y="-70" width="{w}" height="140" rx="70" fill="#fff" stroke="{col}" stroke-width="12"/>'
    g += f'<text x="0" y="29" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="82" fill="{NAVY}">{text}</text>'
    g += star(-w / 2 + 4, -52, 34 + 5 * math.sin(t * 7), t * 2, "#ffd23f") + star(w / 2 - 2, 48, 28 + 5 * math.sin(t * 7 + 2), -t * 2, "#ffd23f")
    return g + '</g>'

def frame_svg(t):
    sc = sc_at(t); name = sc["name"]; k_in = (t - sc["start"]) / (sc["end"] - sc["start"])
    zoom, cx, cy = cam_at(t)
    body, arms, hands, held = lumi(t, sc, k_in)
    tc = table_cup(t, sc, k_in)
    world = BG
    behind = tc is not None and tc[0] > 730                 # cup passes behind Don Tic
    if tc and behind: world += cup(tc[0], tc[1])
    world += dontic(t, sc, k_in, tc[0] if tc else None)
    if tc and not behind: world += cup(tc[0], tc[1])
    world += body
    if name == "grita":                                     # shout waves from Lumi's mouth
        la = max(ENV["lumi"][min(int(t * FPS), NF)], .5 if t < lines[0]["start"] else 0)
        for i in range(3):
            rr = 70 + ((t * 260 + i * 60) % 180)
            world += f'<path d="M{LBX + 150 + rr * .9:.1f} {1150 - rr * .55:.1f} Q{LBX + 190 + rr * 1.15:.1f} 1150 {LBX + 150 + rr * .9:.1f} {1150 + rr * .55:.1f}" fill="none" stroke="#ff5d73" stroke-width="13" stroke-linecap="round" opacity="{cl(la * 1.6) * (1 - (rr - 70) / 180):.2f}"/>'
    if name == "ring" and k_in < .78:                       # ring marks around the bells
        for i, (ox, oy, rot) in enumerate(((-205, -210, -24), (205, -205, 24), (-10, -300, 0))):
            kk = .75 + .25 * math.sin(t * 24 + i * 2)
            world += f'<g transform="translate({DX + ox},{DY + oy}) rotate({rot}) scale({kk:.2f})"><text text-anchor="middle" font-family="Poppins" font-weight="700" font-size="62" fill="#ff5d73" stroke="#fff" stroke-width="5">¡RING!</text></g>'
    if name == "nada":                                      # where did the cup go?
        world += f'<ellipse cx="668" cy="{TABLE_Y - 4}" rx="46" ry="9" fill="none" stroke="#b9aef0" stroke-width="6" stroke-dasharray="14 12"/>'
        qk = back(k_in * 4)
        world += f'<g transform="translate(668,{TABLE_Y - 120 + 10 * math.sin(t * 6):.1f}) scale({qk:.2f})"><text text-anchor="middle" font-family="Poppins" font-weight="700" font-size="150" fill="#ff5d73" stroke="#fff" stroke-width="8">?</text></g>'
    world += arms + held + hands
    if name in ("porfavor", "gracias") and t > SC[name]["lines"][1]["start"]:   # sparkles when Lumi says the magic word
        t0 = SC[name]["lines"][1]["start"]
        for i in range(8):
            a = i * .785 + (t - t0) * .9; rr = 60 + 250 * ease((t - t0) / .7) + 14 * math.sin(t * 5 + i)
            world += star(LBX + rr * math.cos(a), 1100 + rr * math.sin(a) * .85, 20 + 7 * math.sin(t * 8 + i), t * 2 + i)
    if name == "gracias" and t > SC[name]["lines"][1]["start"]:
        t0 = SC[name]["lines"][1]["start"]
        for i in range(3):
            world += heart(LBX + 170 + i * 70, 960 - 90 * ease((t - t0 - i * .12) / .9) - i * 26, back((t - t0 - i * .12) * 3) * (1.1 + .2 * i))
    if name == "final":
        for i in range(12):
            a = i * .5236 + t * .7; rr = 400 + 36 * math.sin(t * 3 + i)
            world += star(560 + rr * math.cos(a), 1130 + rr * math.sin(a) * .8, 20 + 8 * math.sin(t * 7 + i), t * 2 + i, "#fff3a0" if i % 2 else "#ff8fa3")
    ui = ""
    if name == "porfavor": ui += pill("por favor", 290, (t - sc["lines"][0]["start"] - .5), t, "#ff5d73")
    if name == "gracias": ui += pill("gracias", 290, (t - sc["lines"][0]["start"] - 1.0), t, "#27c2a0")
    if name == "final":
        ui += pill("por favor", 250, (t - sc["lines"][0]["start"]), t, "#ff5d73") + pill("gracias", 420, (t - sc["lines"][0]["start"] - .9), t + 1, "#27c2a0")
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#d9d3fb"/>'
    svg += f'<g transform="translate(540,960) scale({zoom:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{ui}{subtitle(t)}</svg>'
    return svg

def render(i):
    cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
    return i

# ---------- audio: voice + original synthesized waltz + effects ----------
def tone(freq, dur, vol=.5, decay=5.0, h3=.25):
    n = int(SR * dur); x = np.arange(n) / SR
    a = (np.sin(2 * np.pi * freq * x) + h3 * np.sin(6 * np.pi * freq * x) + .15 * np.sin(4 * np.pi * freq * x)) * np.exp(-x * decay) * vol
    a[:int(SR * .008)] *= np.linspace(0, 1, int(SR * .008))
    return a.astype(np.float32)

def put(buf, a, tt):
    s = int(tt * SR)
    if s >= len(buf): return
    a = a[:len(buf) - s]; buf[s:s + len(a)] += a

def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32)
    for l in lines: put(mix, l["audio"], l["start"])
    # music: original 3/4 "kitchen waltz" in G major, quarter = .34 s, 8-bar loop
    G3, C4, D4, E4 = 196.0, 261.63, 293.66, 329.63
    N = {"g": 392.0, "a": 440.0, "b": 493.88, "c": 523.25, "d": 587.33, "e": 659.25, "f": 739.99, "G": 783.99, "A": 880.0}
    bars = [(G3, "bd", "d.b"), (E4 / 2, "gb", "e.G"), (C4 / 2, "ce", "A.e"), (D4 / 2, "af", "f.d"),
            (G3, "bd", "bGd"), (C4 / 2, "ce", "e.c"), (D4 / 2, "af", "afd"), (G3, "bd", "G..")]
    q = .34; mus = np.zeros(n, np.float32); tt = 0.0; bi = 0
    while tt < DUR:
        bass, chord, mel = bars[bi % 8]
        put(mus, tone(bass, .6, .8, 4.0, .1), tt)
        for beat in (1, 2):
            for c in chord: put(mus, tone(N[c], .22, .22, 9.0), tt + beat * q)
        for beat, m in enumerate(mel):
            if m != ".": put(mus, tone(N[m] * 2 if bi % 16 >= 8 and m in "gab" else N[m], .5, .5, 4.5), tt + beat * q)
        tt += 3 * q; bi += 1
    duck = np.ones(n, np.float32)                               # quieter under the bell effect
    s0 = int(SC["ring"]["start"] * SR); duck[s0:s0 + int(1.2 * SR)] = .4
    mix += mus * duck * .12
    # bell ring (Don Tic's alarm), soft
    x = np.arange(int(SR * 1.1)) / SR
    ring = (np.sin(2 * np.pi * 1760 * x) + .6 * np.sin(2 * np.pi * 2217 * x)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 24 * x))) * np.exp(-x * 2.2)
    put(mix, (ring * .07).astype(np.float32), SC["ring"]["start"] + .02)
    # sparkle arpeggio when Lumi says the magic words
    for nm in ("porfavor", "gracias"):
        t0 = SC[nm]["lines"][1]["end"] + .05
        for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)): put(mix, tone(f, .35, .13, 8.0, .1), t0 + i * .07)
    for s_ in scenes[1:]: put(mix, tone(988, .1, .1, 30.0), s_["start"])   # soft tick on scene change
    mix = mix[:int(DUR * SR)]
    sf.write(f"{OUT}/audio.wav", np.clip(mix, -1, 1), SR)

if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/preview_{ts}.png", output_width=W // 2, output_height=H // 2)
        print("scenes", [(s["name"], round(s["start"], 2), round(s["end"], 2)) for s in scenes], "dur", round(DUR, 2))
        print("lines", [(round(l["start"], 2), round(l["end"], 2)) for l in lines])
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
