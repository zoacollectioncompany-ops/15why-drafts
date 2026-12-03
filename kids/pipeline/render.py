#!/usr/bin/env python3
"""Casa Lumi renderer v1: SVG-per-frame 2D cartoon -> PNG frames -> ffmpeg.
Usage: python3 pipeline/render.py ep01.json out  [--frame SECONDS  -> writes out/preview_<t>.png]
Everything here is original: characters (Lumi the lamp, Pompa the bubble), drawings, synthesized music."""
import sys, os, json, math, subprocess, wave, itertools
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool

W, H, FPS, SR = 1080, 1920, 30, 24000
ep = json.load(open(sys.argv[1])); OUT = sys.argv[2]
os.makedirs(OUT + "/frames", exist_ok=True)

# ---------- timeline from voice lines ----------
PRE = {"dirty": .35, "cookie": .5, "pompa": .9, "water": .5, "scrub": .4, "rinse": .5, "clean": .5}
POST = {"dirty": .7, "cookie": .9, "pompa": .6, "water": 1.1, "scrub": 4.6, "rinse": 1.3, "clean": 1.6}
lines = []; scenes = []; t = 0.0
for i, l in enumerate(ep["lines"]):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); assert sr == SR
    a = a.astype(np.float32); a = a / (np.abs(a).max() + 1e-6) * .9
    sc = l["scene"]
    if not scenes or scenes[-1]["name"] != sc:
        if scenes: t += POST[scenes[-1]["name"]]; scenes[-1]["end"] = t
        scenes.append({"name": sc, "start": t}); t += PRE[sc]
    else:
        t += .45
    lines.append({**l, "start": t, "end": t + len(a) / SR, "audio": a}); t += len(a) / SR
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
ENV = {"lumi": env_for("lumi"), "pompa": env_for("pompa")}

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

NAVY = "#1b2550"
CAM = {"dirty": (1.38, 430, 1130), "cookie": (1.0, 540, 1000), "pompa": (1.08, 580, 960), "water": (1.22, 600, 1180),
       "scrub": (1.5, 650, 1170), "rinse": (1.25, 610, 1180), "clean": (1.02, 540, 990)}
HANDS = {"dirty": ((265, 1300), (595, 1300)), "cookie": ((235, 1300), (505, 1215)), "pompa": ((270, 1320), (590, 1320)),
         "water": ((655, 1240), (735, 1240)), "scrub": ((665, 1250), (725, 1250)), "rinse": ((655, 1245), (735, 1245)),
         "clean": ((190, 1030), (670, 1030))}

def star(x, y, r, rot=0, fill="#fff3a0"):
    pts = []
    for i in range(8):
        a = rot + i * math.pi / 4; rr = r if i % 2 == 0 else r * .36
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'

def background():
    s = f'<rect x="-300" y="-300" width="1680" height="1900" fill="#bfe8e4"/>'
    for i in range(-2, 10):
        s += f'<line x1="{i * 180}" y1="-300" x2="{i * 180}" y2="1500" stroke="#a9dcd7" stroke-width="6"/>'
    for j in range(-1, 9):
        s += f'<line x1="-300" y1="{j * 180 + 60}" x2="1380" y2="{j * 180 + 60}" stroke="#a9dcd7" stroke-width="6"/>'
    s += '<rect x="-300" y="1500" width="1680" height="800" fill="#f3c98b"/><rect x="-300" y="1500" width="1680" height="26" fill="#e2b06b"/>'
    # mirror
    s += '<rect x="600" y="520" width="330" height="400" rx="60" fill="#fff" stroke="#7fc4d9" stroke-width="18"/><rect x="630" y="550" width="270" height="340" rx="40" fill="#dff6fb"/><path d="M660 640 L740 570" stroke="#fff" stroke-width="16" stroke-linecap="round"/>'
    # sink
    s += '<rect x="690" y="1330" width="70" height="200" fill="#e7eef5"/><path d="M540 1270 h370 a30 30 0 0 1 30 30 v10 a110 90 0 0 1 -110 90 h-210 a110 90 0 0 1 -110 -90 v-10 a30 30 0 0 1 30 -30z" fill="#ffffff" stroke="#c9d6e4" stroke-width="8"/>'
    s += '<path d="M840 1270 v-90 a55 55 0 0 0 -110 0 v22" fill="none" stroke="#9fb3c8" stroke-width="30" stroke-linecap="round"/><circle cx="880" cy="1262" r="20" fill="#ff6b6b"/>'
    # stool with plate
    s += '<rect x="90" y="1370" width="200" height="26" rx="13" fill="#c98a4b"/><rect x="110" y="1396" width="18" height="110" fill="#a86f38"/><rect x="252" y="1396" width="18" height="110" fill="#a86f38"/><ellipse cx="190" cy="1366" rx="80" ry="14" fill="#fff" stroke="#d7dde6" stroke-width="5"/>'
    return s
BG = background()

def cookie(x, y, r=46):
    s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#d9964b" stroke="#b87430" stroke-width="6"/>'
    for dx, dy in ((-16, -12), (14, -18), (4, 10), (-20, 16), (22, 12)):
        s += f'<circle cx="{x + dx * r / 46:.1f}" cy="{y + dy * r / 46:.1f}" r="{7 * r / 46:.1f}" fill="#5a3418"/>'
    return s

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

def hand(x, y, state, t, seed):
    s = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="46" fill="#ffe1ad" stroke="{NAVY}" stroke-width="7"/>'
    if state == "dirty":
        for i, (dx, dy, r) in enumerate(((-14, -10, 15), (16, 6, 12), (-4, 18, 10))):
            s += f'<circle cx="{x + dx}" cy="{y + dy}" r="{r}" fill="#8a5a2b"/>'
        for i in range(2):  # friendly little germs
            gx = x + (22 if i else -24) + 4 * math.sin(t * 5 + seed + i); gy = y - 30 + (i * 52) + 4 * math.cos(t * 4 + i)
            s += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="13" fill="#7bd66f" stroke="#3f9a3a" stroke-width="4"/><circle cx="{gx - 4:.1f}" cy="{gy - 2:.1f}" r="2.6" fill="{NAVY}"/><circle cx="{gx + 4:.1f}" cy="{gy - 2:.1f}" r="2.6" fill="{NAVY}"/>'
    elif state == "foam":
        for i in range(7):
            a = i * .9 + seed; rr = 16 + 7 * math.sin(t * 6 + i)
            s += f'<circle cx="{x + 34 * math.cos(a + t * 2):.1f}" cy="{y + 30 * math.sin(a + t * 2):.1f}" r="{rr:.1f}" fill="#ffffff" stroke="#cfe9f7" stroke-width="4"/>'
    elif state == "clean":
        s += star(x + 34, y - 36, 18 + 5 * math.sin(t * 6 + seed), t * 2)
    return s

def lumi(t, sc, k_in):
    """k_in: 0..1 progress inside the scene (for pose blend from previous scene)."""
    name = sc["name"]; idx = scenes.index(sc)
    prev = scenes[idx - 1]["name"] if idx else name
    k = ease(k_in * 3)
    amp = ENV["lumi"][min(int(t * FPS), NF)]
    mood = {"dirty": "worried", "cookie": "normal", "pompa": "worried", "water": "normal", "scrub": "normal", "rinse": "normal", "clean": "happy"}[name]
    bx = lerp(430 if prev not in ("water", "scrub", "rinse") else 470, 470 if name in ("water", "scrub", "rinse") else 430, k)
    bounce = abs(math.sin(t * (7 if name == "clean" else 3.2))) * (38 if name == "clean" else 10)
    sq = 1 + .035 * math.sin(t * 6.4)
    by = 1500 - bounce
    lean = {"cookie": -7, "water": 6, "scrub": 8, "rinse": 6}.get(name, 0) * k + 2 * math.sin(t * 2.1)
    (lx0, ly0), (rx0, ry0) = HANDS[prev]; (lx1, ly1), (rx1, ry1) = HANDS[name]
    lx, ly, rx, ry = lerp(lx0, lx1, k), lerp(ly0, ly1, k), lerp(rx0, rx1, k), lerp(ry0, ry1, k)
    if name == "dirty": ly += 10 * math.sin(t * 9); ry += 10 * math.sin(t * 9 + 1.5)
    if name == "cookie": lx += 14 * math.sin(t * 7)
    if name == "scrub": lx += 26 * math.sin(t * 15); rx -= 26 * math.sin(t * 15); ly += 8 * math.cos(t * 15)
    if name == "rinse": ly += 8 * math.sin(t * 10); ry += 8 * math.sin(t * 10 + 1)
    if name == "clean": ly -= 22 * abs(math.sin(t * 7)); ry -= 22 * abs(math.sin(t * 7 + .6))
    hs = {"dirty": "dirty", "cookie": "dirty", "pompa": "dirty", "water": "dirty" if k_in < .55 else "wet", "scrub": "foam", "rinse": "foam" if k_in < .35 else "wet", "clean": "clean"}[name]
    blink = (t % 2.9) < .11
    g = f'<g transform="translate({bx:.1f},{by:.1f}) rotate({lean:.2f}) scale({1 / sq:.3f},{sq:.3f}) translate({-bx:.1f},{-1500})">'
    # glow, base, neck
    g += f'<ellipse cx="{bx}" cy="1505" rx="150" ry="22" fill="#000" opacity=".12"/>'
    g += f'<circle cx="{bx}" cy="1085" r="{250 + 12 * math.sin(t * 3):.1f}" fill="#fff6b8" opacity=".35"/>'
    g += f'<rect x="{bx - 120}" y="1440" width="240" height="62" rx="31" fill="#ff8a3d" stroke="{NAVY}" stroke-width="8"/><rect x="{bx - 26}" y="1230" width="52" height="220" rx="20" fill="#ffa55e" stroke="{NAVY}" stroke-width="8"/>'
    # shade (head)
    g += f'<path d="M{bx - 120} 930 Q{bx} 890 {bx + 120} 930 L{bx + 200} 1225 Q{bx} 1275 {bx - 200} 1225 Z" fill="#ffd23f" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M{bx - 96} 955 Q{bx - 40} 935 {bx + 10} 938" fill="none" stroke="#fff3b0" stroke-width="16" stroke-linecap="round"/>'
    look = {"dirty": (0, .8), "cookie": (-.9, .5), "pompa": (.9, -.6), "water": (.8, .7), "scrub": (.7, .8), "rinse": (.7, .8)}.get(name, (0, 0))
    g += eyes(bx, 1075, 62, 44, mood, blink, look)
    g += f'<circle cx="{bx - 120}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/><circle cx="{bx + 120}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/>'
    g += mouth(bx, 1160, 64, amp, mood)
    g += '</g>'
    # arms + hands (drawn outside body transform so they reach world targets)
    for sx, hx, hy in ((-1, lx, ly), (1, rx, ry)):
        ax, ay = bx + sx * 30, 1300 - bounce
        g += f'<path d="M{ax:.1f} {ay:.1f} Q{(ax + hx) / 2 + sx * 40:.1f} {(ay + hy) / 2 + 70:.1f} {hx:.1f} {hy:.1f}" fill="none" stroke="{NAVY}" stroke-width="30" stroke-linecap="round"/><path d="M{ax:.1f} {ay:.1f} Q{(ax + hx) / 2 + sx * 40:.1f} {(ay + hy) / 2 + 70:.1f} {hx:.1f} {hy:.1f}" fill="none" stroke="#ffa55e" stroke-width="17" stroke-linecap="round"/>'
    g += hand(lx, ly, "clean" if hs == "wet" and name == "clean" else hs if hs != "wet" else "none", t, 0) + hand(rx, ry, hs if hs != "wet" else "none", t, 2)
    if name == "clean" and k_in > .45:
        g += cookie(lx, ly - 70, 50)
    return g, (lx, ly, rx, ry)

def pompa(t, sc, k_in):
    name = sc["name"]
    if name in ("dirty", "cookie"): return ""
    pop = back(k_in * 2.4) if name == "pompa" else 1
    amp = ENV["pompa"][min(int(t * FPS), NF)]
    px = {"pompa": 800, "water": 880, "scrub": 900, "rinse": 880, "clean": 800}[name] + 14 * math.sin(t * 1.7)
    py = {"pompa": 820, "water": 960, "scrub": 985, "rinse": 960, "clean": 800}[name] + 22 * math.sin(t * 2.3)
    r = 132 * pop * (1 + .03 * math.sin(t * 5))
    mood = "happy" if name == "clean" and amp < .12 else "normal"
    g = f'<g transform="translate({px:.1f},{py:.1f}) scale({pop:.3f}) translate({-px:.1f},{-py:.1f})">'
    g += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="132" fill="#8fd9ff" opacity=".88" stroke="#3aa6e0" stroke-width="9"/><circle cx="{px:.1f}" cy="{py:.1f}" r="112" fill="#c9efff" opacity=".7"/>'
    g += f'<path d="M{px - 86:.1f} {py - 44:.1f} Q{px - 70:.1f} {py - 96:.1f} {px - 18:.1f} {py - 104:.1f}" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/>'
    g += eyes(px, py - 12, 44, 30, mood, (t % 3.4) < .1, (-.8, .5))
    g += mouth(px, py + 46, 46, amp, mood)
    for i in range(3):
        g += f'<circle cx="{px - 150 + i * 44 + 8 * math.sin(t * 3 + i):.1f}" cy="{py + 150 - i * 30 + 10 * math.cos(t * 2.5 + i):.1f}" r="{16 + i * 6}" fill="#c9efff" stroke="#3aa6e0" stroke-width="5" opacity=".9"/>'
    return g + '</g>'

def badge(n, x, y, k):
    s = back(k * 3)
    return f'<g transform="translate({x},{y}) scale({s:.3f})"><circle r="92" fill="#ff5d73" stroke="#fff" stroke-width="12"/><text y="34" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="104" fill="#fff">{n}</text></g>'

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

def subtitle(t):
    l = line_at(t)
    if not l: return ""
    rows = wrap(l["text"])
    k = back((t - l["start"] + .05) * 6); s = f'<g transform="translate(540,1640) scale({k:.3f})">'
    col = "#fff3a0" if l["who"] == "lumi" else "#c9efff"
    for i, r in enumerate(rows):
        y = (i - (len(rows) - 1) / 2) * 104 + 30
        r = r.replace("&", "&amp;")
        s += f'<text x="0" y="{y:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="86" fill="none" stroke="{NAVY}" stroke-width="22" stroke-linejoin="round">{r}</text><text x="0" y="{y:.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="86" fill="{col}">{r}</text>'
    return s + '</g>'

def frame_svg(t):
    sc = sc_at(t); name = sc["name"]; k_in = (t - sc["start"]) / (sc["end"] - sc["start"]); idx = scenes.index(sc)
    s1, cx1, cy1 = CAM[name]; s0, cx0, cy0 = CAM[scenes[idx - 1]["name"]] if idx else CAM[name]
    kc = ease((t - sc["start"]) / .45)
    zoom = lerp(s0, s1, kc) * (1 + .025 * k_in); cx, cy = lerp(cx0, cx1, kc), lerp(cy0, cy1, kc)
    body, (lx, ly, rx, ry) = lumi(t, sc, k_in)
    world = BG
    if name != "clean" or k_in < .45: world += cookie(190, 1330)
    # water stream
    if name == "water" and k_in > .3 or name == "rinse" and k_in < .75:
        world += f'<rect x="716" y="1205" width="30" height="170" rx="12" fill="#6cc7ff" opacity=".9"/>'
        for i in range(4):
            yy = 1215 + ((t * 420 + i * 45) % 150)
            world += f'<rect x="724" y="{yy:.0f}" width="8" height="26" rx="4" fill="#e6f7ff"/>'
    world += body + pompa(t, sc, k_in)
    if name == "cookie":  # "no!" hint: germs wiggle near cookie
        world += f'<text x="190" y="{1215 + 8 * math.sin(t * 8):.0f}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="74" fill="#ff5d73" stroke="#fff" stroke-width="6">?</text>'
    if name == "scrub":
        n = int(cl((t - (sc["start"] + 2.6)) / (sc["end"] - sc["start"] - 3.0)) * 20)
        if n >= 1:
            pk = ((t * 20 / (sc["end"] - sc["start"] - 3.0)) % 1)
            world += f'<g transform="translate(695,1050) scale({1 + .18 * (1 - pk):.3f})"><circle r="74" fill="#fff" stroke="#3aa6e0" stroke-width="10"/><text y="30" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="84" fill="#1b2550">{n}</text></g>'
        for i in range(9):
            a = i * .7; rr = ((t * 60 + i * 37) % 170)
            world += f'<circle cx="{695 + math.cos(a) * rr:.1f}" cy="{1250 - rr * .9 + 20 * math.sin(a):.1f}" r="{10 + (i % 3) * 5}" fill="#fff" stroke="#bfe6fb" stroke-width="4" opacity="{1 - rr / 170:.2f}"/>'
    if name == "clean":
        for i in range(10):
            a = i * .628 + t * .8; rr = 330 + 40 * math.sin(t * 3 + i)
            world += star(430 + rr * math.cos(a), 1120 + rr * math.sin(a) * .9, 22 + 8 * math.sin(t * 7 + i), t * 2 + i)
    ui = ""
    if name == "water":
        ui += badge(1, 150, 330, k_in)
        if k_in > .5: ui += badge(2, 370, 330, (k_in - .5))
    if name == "scrub": ui += badge(3, 150, 330, k_in)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#bfe8e4"/>'
    svg += f'<g transform="translate(540,960) scale({zoom:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{ui}{subtitle(t)}</svg>'
    return svg

def render(i):
    cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
    return i

# ---------- audio: voice + original synthesized music + pops ----------
def note(freq, dur, vol=.5):
    n = int(SR * dur); x = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * x) + .35 * np.sin(4 * np.pi * freq * x)) * np.exp(-x * 7) * vol

def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32)
    for l in lines:
        a = l["audio"]; s = int(l["start"] * SR); mix[s:s + len(a)] += a
    # music: original bouncy pentatonic pattern, 120 bpm
    scale = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
    pat = [0, 2, 3, 2, 4, 3, 2, 0, 1, 3, 4, 3, 5, 4, 3, 1]; beat = .25
    mus = np.zeros(n, np.float32); i = 0; tt = 0.0
    while tt < DUR:
        a = note(scale[pat[i % 16]], .32, .5); s = int(tt * SR); mus[s:s + len(a)] += a[:max(0, n - s)]
        if i % 4 == 0:
            b = note(scale[pat[(i // 4 * 4) % 16] % 3] / 4, .5, .7); mus[s:s + len(b)] += b[:max(0, n - s)]
        i += 1; tt += beat
    mix += mus * .11
    for s_ in scenes[1:]:  # soft pop on scene change
        s = int(s_["start"] * SR); a = note(1318, .12, .35); mix[s:s + len(a)] += a
    mix = mix[:int(DUR * SR)]
    sf.write(f"{OUT}/audio.wav", np.clip(mix, -1, 1), SR)

if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/preview_{ts}.png", output_width=W // 2, output_height=H // 2)
        print("scenes", [(s["name"], round(s["start"], 2), round(s["end"], 2)) for s in scenes], "dur", round(DUR, 2))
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
