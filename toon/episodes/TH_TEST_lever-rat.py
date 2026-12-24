#!/usr/bin/env python3
"""TH_TEST_lever-rat — TEST video (24 Dec 2026, not for the daily slots): Olds & Milner's rats press a lever thousands of times an hour (McGill, Montreal, 1950s).
Format lock v2 story (29-34 s, subject + absurd act) restyled with the elements of the user's reference Short
(youtube.com/shorts/FpraP7mP4S8): dark purple room + one spotlight, live counter, two-option tags, one-word captions with red key words, "could you stop?" turn.
Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "TH_TEST_lever-rat"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.12, "en-us"
LINES = [
 ("hook",  "This rat pressed a lever thousands of times an hour."),
 ("lab",   "Montreal, the 1950s. Two scientists put a tiny wire into a rat's brain."),
 ("buzz",  "Every press sent a small buzz to its pleasure center."),
 ("fast",  "So it pressed more than twice a second."),
 ("food",  "Hungry rats ignored their food, just to keep pressing."),
 ("grid",  "They even crossed painful shocks just to reach the lever."),
 ("tired", "Some kept pressing until they were exhausted."),
 ("phone", "Sound familiar? Every swipe is a tiny lever."),
 ("ask",   "Could you stop? Yes or no?"),
]
EV = {"hook": [.1, .4, .7], "lab": [.05, .25, .5], "buzz": [.1, .6], "fast": [.1, .55], "food": [.1, .6], "grid": [.1, .55], "tired": [.15, .7], "phone": [.1, .6], "ask": [.1]}
KEY = {"SWIPE", "LEVER", "THOUSANDS", "WIRE", "PLEASURE", "TWICE", "IGNORED", "SHOCKS", "EXHAUSTED", "STOP?"}
SAY = {"lab": "Montreal, the nineteen fifties. Two scientists put a tiny wire into a rat's brain."}
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, tx) in enumerate(LINES):
        a, sr = k.create(SAY.get(sc, tx), voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/l{i:02d}.wav", a, sr); print(i, round(len(a) / sr, 2))
    sys.exit()
lines = []; t = 0.0
for i, (sc, tx) in enumerate(LINES):
    a, sr = sf.read(f"{OUT}/vo/l{i:02d}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
    lines.append(dict(scene=sc, text=tx, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + (.22 if i < len(LINES) - 1 else 2.3)
DUR = t; NF = int(DUR * FPS)
for i, l in enumerate(lines): l["s0"] = 0 if i == 0 else (lines[i - 1]["end"] + l["start"]) / 2
for i, l in enumerate(lines): l["s1"] = lines[i + 1]["s0"] if i < len(lines) - 1 else DUR
IMP = sorted(l["start"] + f * (l["end"] - l["start"]) for l in lines for f in EV[l["scene"]])
# ---------- palette: night lab, one warm spotlight ----------
INK = "#0f0b1a"; BG1 = "#2a2045"; BG2 = "#160f26"; LAMP = "#ffe9a8"; RED = "#ff4d5e"; GREEN = "#3ddc84"; AMBER = "#ffb84d"; FUR = "#b9b4c4"; FUR2 = "#8c869c"; PINK = "#ff9db5"; GLASS = "#9fc3ff"; STEEL = "#4b4566"
try:
    from PIL import ImageFont
    _fp = subprocess.run(["fc-match", "-f", "%{file}", "Poppins:bold"], capture_output=True, text=True).stdout.strip(); _F = ImageFont.truetype(_fp, 100)
except Exception: _F = None
def tw(w, size=100): return (_F.getlength(w) if _F else len(w) * 66) * size / 100
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def txt(s, x, y, size, fill="#fff", sw=0, anchor="middle", op=1):
    b = f'x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="Poppins" font-weight="800" font-size="{size}" opacity="{op:.2f}"'
    return (f'<text {b} fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round">{s}</text>' if sw else "") + f'<text {b} fill="{fill}">{s}</text>'
def tag(s, x, y, k, col, size=46):
    size = int(size * 1.25)  # ALWAYS/MAYBE-style pill
    if k <= 0: return ""
    w = tw(s, size) + 56; w = min(w, 980); size = min(size, int(size * 924 / max(1, tw(s, size)))); sc = back(k / .12)
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({sc:.3f})"><rect x="{-w/2:.0f}" y="-38" width="{w:.0f}" height="72" rx="14" fill="{col}" fill-opacity=".18" stroke="{col}" stroke-width="5"/>' + txt(s, 0, size * .36 - 2, size, col) + '</g>'
def room(t, lamp=1.):
    s = f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>'
    s += f'<radialGradient id="pool" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{LAMP}" stop-opacity=".45"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>'
    s += f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LAMP}" stop-opacity="{.30 * lamp:.2f}"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0.02"/></linearGradient></defs>'
    s += f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#bg)"/><rect x="-200" y="1380" width="{W + 400}" height="900" fill="{BG2}"/><rect x="-200" y="1380" width="{W + 400}" height="6" fill="#3b2f5e"/>'
    fl = 1 + .03 * math.sin(t * 9)
    s += f'<path d="M500 250 L580 250 L960 1420 L120 1420Z" fill="url(#cone)" opacity="{fl:.2f}"/><ellipse cx="540" cy="1400" rx="460" ry="70" fill="url(#pool)"/>'
    s += f'<rect x="537" y="-200" width="6" height="400" fill="#3b2f5e"/><path d="M470 250 Q540 170 610 250Z" fill="#3b2f5e" stroke="{INK}" stroke-width="6"/><ellipse cx="540" cy="252" rx="42" ry="12" fill="{LAMP}"/>'
    return s
def rat(x, y, s=1., t=0., pose="sit", flip=False, eyes="ok", tail=0.):
    bob = 6 * math.sin(t * 14) if pose == "press" else 0
    g = f'<g transform="translate({x:.0f},{y + bob:.0f}) scale({-s if flip else s:.3f},{s:.3f})">'
    tw_ = 30 * math.sin(t * 5 + tail)
    g += f'<path d="M-120 -20 Q-260 {-10 + tw_:.0f} -300 {-110 + tw_:.0f}" stroke="{PINK}" stroke-width="14" fill="none" stroke-linecap="round"/>'
    g += f'<ellipse cx="-20" cy="-90" rx="130" ry="95" fill="{FUR}" stroke="{INK}" stroke-width="8"/><ellipse cx="-10" cy="-60" rx="70" ry="55" fill="#d8d4e2"/>'
    g += f'<path d="M60 -130 Q150 -180 200 -110 Q170 -60 70 -60Z" fill="{FUR}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/><circle cx="204" cy="-110" r="12" fill="{PINK}" stroke="{INK}" stroke-width="5"/>'
    g += f'<circle cx="70" cy="-170" r="46" fill="{FUR2}" stroke="{INK}" stroke-width="8"/><circle cx="70" cy="-170" r="26" fill="{PINK}"/>'
    if eyes == "x": g += f'<path d="M122 -140 l20 20 M142 -140 l-20 20" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
    elif eyes == "wide": g += f'<circle cx="132" cy="-128" r="18" fill="#fff" stroke="{INK}" stroke-width="5"/><circle cx="136" cy="-128" r="8" fill="{INK}"/>'
    else: g += f'<circle cx="134" cy="-128" r="10" fill="{INK}"/><circle cx="137" cy="-131" r="3" fill="#fff"/>'
    g += f'<path d="M190 -104 l50 -12 M190 -100 l50 6" stroke="#e8e4f0" stroke-width="3"/>'
    if pose == "press": g += f'<path d="M110 -70 L{170:.0f} {-90 + bob * 2:.0f}" stroke="{FUR}" stroke-width="22" stroke-linecap="round"/><circle cx="172" cy="{-90 + bob * 2:.0f}" r="13" fill="{PINK}" stroke="{INK}" stroke-width="5"/>'
    else: g += f'<path d="M90 -40 l20 36" stroke="{FUR}" stroke-width="20" stroke-linecap="round"/>'
    g += f'<ellipse cx="-80" cy="0" rx="40" ry="14" fill="{PINK}" stroke="{INK}" stroke-width="5"/><ellipse cx="40" cy="0" rx="36" ry="13" fill="{PINK}" stroke="{INK}" stroke-width="5"/>'
    return g + '</g>'
def lever(x, y, down=0., glow=0.):
    a = -28 + 30 * down
    g = f'<g transform="translate({x:.0f},{y:.0f})"><rect x="-40" y="-120" width="80" height="120" rx="10" fill="{STEEL}" stroke="{INK}" stroke-width="7"/>'
    g += f'<g transform="translate(0,-90) rotate({a:.1f})"><rect x="-110" y="-12" width="110" height="24" rx="10" fill="#c9c3dc" stroke="{INK}" stroke-width="6"/></g>'
    g += f'<circle cx="0" cy="-40" r="16" fill="{GREEN if glow > 0 else "#2b2540"}" stroke="{INK}" stroke-width="5"/>'
    if glow > 0: g += f'<circle cx="0" cy="-40" r="{30 + 20 * glow:.0f}" fill="{GREEN}" opacity="{.35 * glow:.2f}"/>'
    return g + '</g>'
def cage(x, y, w=760, h=620):
    g = f'<g transform="translate({x:.0f},{y:.0f})"><rect x="{-w/2}" y="{-h}" width="{w}" height="{h}" rx="12" fill="{GLASS}" fill-opacity=".07" stroke="{GLASS}" stroke-opacity=".55" stroke-width="7"/>'
    g += f'<path d="M{-w/2 + 30} {-h + 30} l120 0 M{-w/2 + 30} {-h + 60} l60 0" stroke="#fff" stroke-opacity=".35" stroke-width="8" stroke-linecap="round"/>'
    return g + '</g>'
def wire(x, y, t):  # cable from the ceiling down to the rat's head
    w = 14 * math.sin(t * 3)
    return f'<path d="M1180 640 C {x + 420 + w:.0f} 700, {x + 60:.0f} {y - 260:.0f}, {x:.0f} {y:.0f}" stroke="{RED}" stroke-width="7" fill="none"/>'
def spark(x, y, k, r=60, col=GREEN):
    if k <= 0 or k > .35: return ""
    p = k / .35; return "".join(f'<path d="M{x + math.cos(a) * r * p * .5:.0f} {y + math.sin(a) * r * p * .5:.0f} L{x + math.cos(a) * r * (p + .3):.0f} {y + math.sin(a) * r * (p + .3):.0f}" stroke="{col}" stroke-width="7" stroke-linecap="round" opacity="{1 - p:.2f}"/>' for a in [i * math.pi / 4 + .3 for i in range(8)])
def bowl(x, y, full=True):
    g = f'<g transform="translate({x:.0f},{y:.0f})"><path d="M-80 -40 L80 -40 L60 0 L-60 0Z" fill="{AMBER}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
    if full: g += "".join(f'<circle cx="{-50 + i * 20}" cy="{-48 - (i % 2) * 10}" r="13" fill="#c98a3a" stroke="{INK}" stroke-width="4"/>' for i in range(6))
    return g + '</g>'
def grid_floor(x0, x1, y, t, on=True):
    g = "".join(f'<rect x="{x}" y="{y - 10}" width="14" height="20" fill="{STEEL}" stroke="{INK}" stroke-width="3"/>' for x in range(int(x0), int(x1), 34))
    if on: g += "".join(f'<path d="M{x0 + ((i * 97 + t * 400) % (x1 - x0)):.0f} {y - 14} l10 -26 l-14 8 l12 -30" stroke="{AMBER}" stroke-width="5" fill="none" opacity=".9"/>' for i in range(5))
    return g
def scientist(x, y, s, t, flip=False, arm=0.):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({-s if flip else s:.3f},{s:.3f})">'
    g += f'<rect x="-34" y="-120" width="28" height="120" fill="#1c1630"/><rect x="6" y="-120" width="28" height="120" fill="#1c1630"/>'
    g += f'<path d="M-70 -330 h140 l14 230 h-168Z" fill="#f2f0f7" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/><path d="M0 -330 v230" stroke="#c9c3dc" stroke-width="5"/>'
    g += f'<g transform="translate(64,-310) rotate({-20 - arm:.0f})"><rect x="-14" y="0" width="28" height="140" rx="14" fill="#f2f0f7" stroke="{INK}" stroke-width="6"/></g>'
    g += f'<g transform="translate(-64,-310) rotate(15)"><rect x="-14" y="0" width="28" height="140" rx="14" fill="#f2f0f7" stroke="{INK}" stroke-width="6"/></g>'
    g += f'<circle cx="0" cy="-400" r="66" fill="{INK}"/><circle cx="-20" cy="-404" r="8" fill="#fff"/><circle cx="22" cy="-404" r="8" fill="#fff"/>'
    return g + '</g>'
def phone(x, y, s, t, k):
    g = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f}) rotate({4 * math.sin(t * 30) if k > 0 else 0:.1f})"><rect x="-120" y="-220" width="240" height="440" rx="34" fill="#1c1630" stroke="{LAMP}" stroke-width="8"/><rect x="-96" y="-180" width="192" height="360" rx="14" fill="#2f2650"/>'
    for i in range(3):
        if k > i * .12: g += f'<rect x="-80" y="{-160 + i * 110}" width="160" height="80" rx="16" fill="{RED if i == 0 else "#5a4b8a"}"/><circle cx="-50" cy="{-120 + i * 110}" r="18" fill="#fff" opacity=".8"/>'
    return g + '</g>'
# ---------- live counter (top-left box, as in the reference) ----------
def count_at(t):
    tf = lines[-2]["end"]
    return int(0 if t <= .05 else (3200 * ease(cl(t / 2.6)) if t < 2.6 else 3200 + 4100 * ((t - 2.6) / (tf - 2.6)) ** 1.15 if t < tf else 7300))
def counter(t, l):
    if l["scene"] in ("phone", "ask"): return ""
    n = count_at(t); pulse = 1 + .05 * math.sin(t * 40)
    return f'<g transform="translate(70,150)"><rect x="0" y="0" width="420" height="140" rx="18" fill="#120c22" stroke="{GREEN}" stroke-width="5"/>' + txt("LEVER PRESSES", 26, 40, 28, GREEN, anchor="start") + f'<g transform="translate(26,112) scale({pulse:.3f},1)">' + txt(f"{n:,}", 0, 0, 74, "#fff", anchor="start") + '</g></g>'
# ---------- scenes ----------
def cur(t):
    for l in lines:
        if l["s0"] <= t < l["s1"]: return l
    return lines[-1]
def press(t, rate=4.): return max(0., math.sin(t * rate * math.pi * 2))
def scene(l, t):
    n = l["scene"]; lk = (t - l["start"]) / (l["end"] - l["start"]); e = EV[n]; s = room(t)
    if n == "hook":
        p = press(t, 3); s += cage(540, 1400) + lever(760, 1390, p, p) + rat(470, 1390, 1.15, t, "press", eyes="wide") + spark(760, 1350, (t * 3) % 1)

    elif n == "lab":
        s += cage(540, 1400) + rat(520, 1390, 1.0, t, "sit") + scientist(140, 1560, .9, t, arm=20) + scientist(940, 1560, .9, t, flip=True)
        if lk > e[1]: s += wire(560, 1220, t) + spark(560, 1220, (lk - e[1]) * 3, 50, RED)
        s += tag("MONTREAL · 1950s", 540, 560, lk - e[0], LAMP, 54) + tag("TINY WIRE IN BRAIN", 540, 690, lk - e[1], RED, 46)
    elif n == "buzz":
        p = press(t, 1.2); s += cage(540, 1400) + wire(470, 1220, t) + lever(760, 1390, p, p) + rat(470, 1390, 1.1, t, "press" if p > .2 else "sit", eyes="wide" if p > .5 else "ok")
        s += spark(470, 1230, (t * 1.2) % 1, 70, GREEN) + tag("PRESS = BUZZ", 540, 470, lk - e[0], GREEN, 56) + tag("PLEASURE CENTER", 540, 600, lk - e[1], LAMP, 46)
    elif n == "fast":
        p = press(t, 5); s += cage(540, 1400) + wire(470, 1220, t) + lever(760, 1390, p, p) + rat(470, 1390, 1.1, t, "press", eyes="wide")
        s += spark(760, 1350, (t * 5) % 1) + tag("2+ PRESSES", 540, 470, lk - e[0], GREEN, 60) + tag("EVERY SECOND", 540, 600, lk - e[1], GREEN, 52)
    elif n == "food":
        p = press(t, 4); s += cage(540, 1400) + wire(560, 1220, t) + bowl(230, 1390) + lever(860, 1390, p, p) + rat(560, 1390, 1.05, t, "press", eyes="wide")
        s += tag("FOOD", 230, 1040, lk - e[0], AMBER, 52) + tag("LEVER", 860, 1040, lk - e[0], GREEN, 52)
        if lk > e[1]: s += f'<path d="M150 1010 L310 1070" stroke="{RED}" stroke-width="14" stroke-linecap="round"/>' + tag("IGNORED", 540, 520, lk - e[1], RED, 60)
    elif n == "grid":
        xr = 200 + 460 * ease(cl(lk / .8)); s += cage(540, 1400) + grid_floor(150, 930, 1392, t) + lever(860, 1390, 0, 0) + rat(xr, 1380, 1.0, t, "sit", eyes="wide")
        s += tag("PAINFUL SHOCKS", 540, 470, lk - e[0], AMBER, 54) + tag("STILL WENT", 540, 600, lk - e[1], RED, 54)
    elif n == "tired":
        p = press(t, 1.2 - .8 * lk) * (1 - lk * .6); s += room(t, .6 - .3 * lk) + cage(540, 1400) + wire(470, 1250, t) + lever(760, 1390, p, p * .5) + rat(470, 1400, 1.05, t, "press" if lk < e[1] else "sit", eyes="x" if lk > e[1] else "ok")
        s += tag("UNTIL EXHAUSTED", 540, 470, lk - e[0], RED, 56)
        if lk > e[1]: s += txt("z", 640, 1150 - 30 * math.sin(t * 2), 70, LAMP, op=.8) + txt("z", 690, 1080 - 30 * math.sin(t * 2 + 1), 54, LAMP, op=.6)
    elif n == "phone":
        s += phone(540, 1100, .95, t, cl(lk * 2.5)) + tag("SWIPE = LEVER", 540, 500, lk - e[1], GREEN, 56)
        s += f'<path d="M{620 - 120 * ((t * 1.5) % 1):.0f} 1180 l0 -160" stroke="#fff" stroke-width="16" stroke-linecap="round" opacity=".7"/>'
    elif n == "ask":
        k = lk - e[0]; s += phone(760, 1180, .6, t, 1) + lever(420, 1390, press(t, 2), 1) + rat(230, 1390, .6, t, "sit", eyes="wide")
        sc = back(cl(lk / .25)) * (1 + .03 * math.sin(t * 6)); s += f'<g transform="translate(540,470) scale({sc:.3f})">' + txt("COULD YOU", 0, -50, 100, "#fff") + txt("STOP?", 0, 70, 120, RED) + '</g>'
        s += tag("YES", 330, 700, k, GREEN, 70) + tag("NO", 750, 700, k, RED, 70)
    return s
def caption(l, t):  # one word at a time, key words red (as in the reference)
    if not (l["start"] - .03 <= t <= l["end"] + .15): return ""
    ws = l["text"].split(); wl = [len(w) + 2 for w in ws]; tot = sum(wl); p = cl((t - l["start"]) / (l["end"] - l["start"]), 0, .999) * tot; acc = 0
    for w, n in zip(ws, wl):
        if p < acc + n:
            u = w.upper().strip(",."); col = RED if u in KEY else "#fff"
            k = (p - acc) / tot * (l["end"] - l["start"]); sc = 1 + .18 * (1 - ease(k / .07)); size = min(118, int(118 * 900 / max(1, tw(u, 118))))
            return f'<g transform="translate(540,1700) scale({sc:.3f})">' + txt(u, 0, 40, size, col, 18) + '</g>'
        acc += n
    return ""
def frame_svg(t):
    l = cur(t); tl = t - l["s0"]; first = l["s0"] == 0
    z = 1.02 + .04 * (tl / (l["s1"] - l["s0"]))   # slow steady push, no punch/shake (user 24 Dec)
    cx, cy = 540, 1000
    if l["scene"] in ("hook", "lab"):   # still camera, hard cuts between wide and close framing on the beats
        nb = sum(1 for it in IMP if l["s0"] <= it <= t)
        if nb % 2 == 1:
            if l["scene"] == "hook": z = 1.45 + .03 * (tl / (l["s1"] - l["s0"])); cx, cy = 560, 1180
            else: z = 1.25 + .03 * (tl / (l["s1"] - l["s0"])); cx, cy = 540, 1020   # keep the place/date tags in frame
    fade = "" if first else f'<rect width="{W}" height="{H}" fill="{INK}" opacity="{.85 * (1 - ease(tl / .12)):.2f}"/>'
    hk = ""
    if l["scene"] == "hook":  # hook title stays fixed on screen (outside the camera cuts)
        hl = (t - l["start"]) / (l["end"] - l["start"])
        hk = txt("THIS RAT COULDN'T", 540, 470, 74, "#fff", 14) + txt("STOP PRESSING", 540, 570, 92, RED, 14) + tag("THOUSANDS / HOUR", 540, 700, hl - .55, AMBER, 50)
    bar = f'<rect x="0" y="{H - 10}" width="{W * t / DUR:.0f}" height="10" fill="{RED}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{BG2}"/><g transform="translate(540,1000) scale({z:.4f}) translate({-cx},{-cy})">{scene(l, t)}</g>{fade}{hk}{counter(t, l)}{caption(l, t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def build_audio():
    n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32); rng = np.random.default_rng(1954)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def pad(fs, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * f * 2.003 * x) for f in fs)
        return (w * np.minimum(1, x / .4) * np.minimum(1, (d - x) / .4).clip(0, 1) * vol).astype(np.float32)
    def tick(f, vol):
        m = int(.09 * SR); x = np.arange(m) / SR; return (np.sin(2 * np.pi * f * x) * np.exp(-x * 60) * vol).astype(np.float32)
    def kick(vol):
        m = int(.25 * SR); x = np.arange(m) / SR; return (np.sin(2 * np.pi * (120 * np.exp(-x * 18) + 45) * x) * np.exp(-x * 9) * vol).astype(np.float32)
    # soft ambient bed in D minor, NO percussion and no ticks (user 24 Dec: the "tak tak tak" was disturbing): slow pad + gentle bell-like melody
    beat = 60 / 72; chords = [(146.8, 174.6, 220.0), (116.5, 146.8, 174.6), (130.8, 164.8, 196.0), (110.0, 138.6, 164.8)]
    def bell(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; return ((np.sin(2 * np.pi * f * x) + .25 * np.sin(2 * np.pi * f * 2 * x)) * np.minimum(1, x / .08) * np.exp(-x * 1.6) * vol).astype(np.float32)
    mel = [587.3, 523.3, 440.0, 523.3, 466.2, 440.0, 392.0, 440.0]; tt = 0; b = 0
    while tt < DUR:
        add(mix, pad(chords[b % 4], beat * 4 + .5, .075), tt)
        for j in range(2): add(mix, bell(mel[(b * 2 + j) % 8], beat * 2.2, .05), tt + j * beat * 2)
        tt += beat * 4; b += 1
    mix *= .5; sfx = np.zeros(n, np.float32)
    # no beat clacks and no transition whooshes (user 24 Dec: transition sounds were bad)
    vo = np.zeros(n, np.float32)
    for l in lines: add(vo, l["audio"], l["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), "same"); mix *= (1 - .5 * np.minimum(1, duck * 3))
    out = vo + mix + sfx * .6; fo = int(1.2 * SR); e = int(DUR * SR); out[e - fo:e] *= np.linspace(1, .2, fo); sf.write(f"{OUT}/audio.wav", out[:e], SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(l["scene"], round(l["start"], 2), round(l["end"], 2)) for l in lines]); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
