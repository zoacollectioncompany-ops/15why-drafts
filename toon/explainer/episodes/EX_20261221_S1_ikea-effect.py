#!/usr/bin/env python3
"""EX_20261221_S1 — The IKEA effect: people bid more for a box they built themselves (Norton, Mochon & Ariely).
Explainer v1 (method of the user's "Video explainer maker" agent, see toon/explainer/RUNBOOK.md):
5-7 scenes of 6-10 s, flat illustration, label chip at the top, caption band with one yellow key word,
soft 4-chord music made with code, Kokoro narration. Usage: python3 X.py OUT [tts] [--frame t1 t2 ...]"""
import sys, os, math, subprocess
import numpy as np, soundfile as sf, cairosvg
from multiprocessing import Pool
W, H, FPS, SR = 1080, 1920, 30, 24000
EP = "EX_20261221_S1_ikea-effect"
OUT = sys.argv[1]; os.makedirs(OUT + "/vo", exist_ok=True); os.makedirs(OUT + "/frames", exist_ok=True)
VOICE, SPEED, LANG = "am_michael", 1.15, "en-us"
# (scene, label chip, narration, key word shown in yellow)
SCENES = [
 ("hook",    "THE QUESTION",   ["Why does the wobbly shelf you built feel worth more than a perfect one?", "Your brain is playing a trick on you."], "WORTH"),
 ("build",   "THE EXPERIMENT", ["Researchers gave people a flat-pack storage box.", "Half built it themselves. The other half got one already built."], "BUILT"),
 ("bid",     "THE BID",        ["Then everyone bid money to keep their box.", "Builders offered 78 cents. The others, just 48."], "78"),
 ("origami", "ROUND TWO",      ["Next, people folded paper frogs and cranes.", "Strangers bid 5 cents for them. The folders bid 23."], "23"),
 ("answer",  "CASA LUMI",      ["It's called the IKEA effect.", "We overvalue the things we build ourselves."], "IKEA"),
 ("ask",     "YOUR TURN",      ["Send this to someone who builds everything themselves.", "Build it or buy it? Pick one."], "BUILD"),
]
SAY = {"78": "seventy eight", "48": "forty eight", "23": "twenty three", "5 cents": "five cents", "IKEA": "Ikea"}
if "tts" in sys.argv:
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    for i, (sc, lab, sents, kw) in enumerate(SCENES):
        for j, s in enumerate(sents):
            say = s
            for a, b in SAY.items(): say = say.replace(a, b)
            a, sr = k.create(say, voice=VOICE, speed=SPEED, lang=LANG); sf.write(f"{OUT}/vo/s{i}_{j}.wav", a, sr); print(i, j, round(len(a) / sr, 2))
    sys.exit()
# timeline: each sentence is one caption; scenes are the sum of their sentences
sents = []; scenes = []; t = 0.1
for i, (sc, lab, ss, kw) in enumerate(SCENES):
    s0 = t
    for j, s in enumerate(ss):
        a, _ = sf.read(f"{OUT}/vo/s{i}_{j}.wav"); a = a.astype(np.float32); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 300):nz[-1] + 900]; a = a / (np.abs(a).max() + 1e-6) * .9
        sents.append(dict(scene=i, text=s, start=t, end=t + len(a) / SR, audio=a)); t += len(a) / SR + .22
    t += .25 if i < len(SCENES) - 1 else 1.2
    scenes.append(dict(name=sc, label=lab, kw=kw, s0=s0 - (0.1 if i == 0 else .2), s1=None))
for i, s in enumerate(scenes): s["s1"] = scenes[i + 1]["s0"] if i < len(scenes) - 1 else t
scenes[0]["s0"] = 0
DUR = t; NF = int(DUR * FPS)
PUNCH = [.7, 1.5, 2.6, 3.3] + [sc["s0"] + .2 + x for sc in scenes[1:] for x in (1.5, 3.5) if sc["s0"] + .2 + x < sc["s1"] - .3]
NAVY = "#18213a"; CREAM = "#fbf3e2"; TEAL = "#2a7c74"; TEAL2 = "#1f5f59"; ORANGE = "#f6b26b"; SUN = "#ffd54a"; CORAL = "#ee6a5a"; SKIN = "#f3c8a2"; WOOD = "#9a6a3e"; WOOD2 = "#6d4a2a"; BLUE = "#4d7fd6"; PINK = "#f39a9a"; GREEN = "#5fae6b"
from PIL import ImageFont
_F = ImageFont.truetype(subprocess.run(["fc-match", "-f", "%{file}", "Poppins:extrabold"], capture_output=True, text=True).stdout.strip(), 100)
def tw(w, size): return _F.getlength(w) * size / 100
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def back(x):
    x = cl(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def pop(k, d=.35): return back(k / d) if k > 0 else 0
def T(s, x, y, size, fill=NAVY, anchor="middle", weight=800):
    return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" font-family="Poppins" font-weight="{weight}" font-size="{size}" fill="{fill}">{s}</text>'
def G(x, y, sc, inner, rot=0): return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({sc:.3f})">{inner}</g>' if sc > 0 else ""
OL = f'stroke="{NAVY}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"'
def person(x, y, s=1., t=0., coat=BLUE, hair="#5a3a22", hat=None, mood="smile", arm=0., look=0, bob=True, wig=False):
    b = 4 * math.sin(t * 3.2 + x) if bob else 0
    mouth = {"smile": f'<path d="M-16 8 Q0 24 16 8" fill="none" {OL}/>', "frown": f'<path d="M-16 20 Q0 6 16 20" fill="none" {OL}/>', "o": f'<ellipse cx="0" cy="14" rx="9" ry="11" fill="{NAVY}"/>', "flat": f'<path d="M-14 14 L14 14" {OL}/>'}[mood]
    head = f'<g transform="translate(0,{-230 + b:.1f})">'
    if wig: head += f'<circle cx="-62" cy="8" r="24" fill="#e8e4dc" {OL}/><circle cx="62" cy="8" r="24" fill="#e8e4dc" {OL}/>'
    head += f'<circle cx="0" cy="0" r="62" fill="{SKIN}" {OL}/>'
    if not wig: head += f'<path d="M-60 -14 Q-50 -66 0 -64 Q52 -66 60 -14 Q30 -38 -60 -14Z" fill="{hair}" {OL}/>'
    else: head += f'<path d="M-60 -10 Q-56 -66 0 -64 Q56 -66 60 -10 Q40 -40 0 -44 Q-40 -40 -60 -10Z" fill="#e8e4dc" {OL}/>'
    head += f'<circle cx="{-20 + look}" cy="-6" r="6" fill="{NAVY}"/><circle cx="{20 + look}" cy="-6" r="6" fill="{NAVY}"/>' + mouth
    if mood == "frown": head += f'<path d="M-34 -26 L-8 -18 M34 -26 L8 -18" {OL}/>'
    if hat == "top": head += f'<rect x="-46" y="-150" width="92" height="96" rx="6" fill="{NAVY}"/><rect x="-70" y="-62" width="140" height="16" rx="8" fill="{NAVY}"/>'
    head += '</g>'
    ar = -arm * 70
    body = f'<path d="M-70 -150 Q-78 0 -66 0 L66 0 Q78 0 70 -150 Q60 -178 0 -178 Q-60 -178 -70 -150Z" fill="{coat}" {OL}/>'
    body += f'<path d="M62 -140 Q{110:.0f} {-90 + ar:.0f} {96:.0f} {-40 + ar * 1.4:.0f}" fill="none" stroke="{NAVY}" stroke-width="24" stroke-linecap="round"/><path d="M62 -140 Q{110:.0f} {-90 + ar:.0f} {96:.0f} {-40 + ar * 1.4:.0f}" fill="none" stroke="{coat}" stroke-width="12" stroke-linecap="round"/>'
    body += f'<path d="M-30 -178 L0 -146 L30 -178" fill="#fff" {OL}/>'
    return G(x, y, s, body + head)
def room(wall=CREAM, stripe="#f1e5cc", floor=ORANGE):
    s = f'<rect x="-100" y="-100" width="1280" height="1500" fill="{wall}"/>' + "".join(f'<rect x="{x}" y="-100" width="40" height="1180" fill="{stripe}"/>' for x in range(-60, 1180, 110))
    return s + f'<rect x="-100" y="1060" width="1280" height="400" fill="{floor}"/><rect x="-100" y="1050" width="1280" height="16" fill="{WOOD2}"/>'
def window(x, y): return f'<rect x="{x}" y="{y}" width="190" height="200" rx="8" fill="#9fd3ea" {OL}/><path d="M{x + 95} {y} V{y + 200} M{x} {y + 100} H{x + 190}" {OL}/>'
def book(x, y, s=1., rot=0, col=CORAL, open_=0.):
    if open_ <= 0:
        inner = f'<rect x="-70" y="-95" width="140" height="190" rx="10" fill="{col}" {OL}/><rect x="-48" y="-60" width="96" height="40" rx="6" fill="{SUN}" {OL}/><path d="M-70 70 H70" {OL}/>'
    else:
        inner = f'<path d="M0 -80 Q-60 -100 -130 -80 V90 Q-60 70 0 90Z" fill="#fff" {OL}/><path d="M0 -80 Q60 -100 130 -80 V90 Q60 70 0 90Z" fill="#fff" {OL}/>' + "".join(f'<path d="M{sx * 25} {yy} H{sx * 105}" stroke="#c9c2b4" stroke-width="6"/>' for sx in (-1, 1) for yy in (-40, -10, 20, 50))
    return G(x, y, s, inner, rot)
def letter(x, y, s=1., rot=0): return G(x, y, s, f'<rect x="-90" y="-60" width="180" height="120" rx="8" fill="#fff" {OL}/><path d="M-90 -60 L0 10 L90 -60" fill="none" {OL}/><path d="M0 34 C-22 14 -36 34 0 52 C36 34 22 14 0 34Z" fill="{CORAL}"/>', rot)
def heart(x, y, s=1.): return G(x, y, s, f'<path d="M0 30 C-70 -20 -40 -80 0 -40 C40 -80 70 -20 0 30Z" fill="{CORAL}" {OL}/>')
def bubble(x, y, k, inner, w=300, h=200):
    return G(x, y, pop(k), f'<ellipse cx="0" cy="0" rx="{w / 2}" ry="{h / 2}" fill="#fff" {OL}/><circle cx="{-w * .3}" cy="{h * .62}" r="16" fill="#fff" {OL}/><circle cx="{-w * .4}" cy="{h * .8}" r="9" fill="#fff" {OL}/>' + inner)
def rays(cx, cy, c1, c2, t, n=18):
    s = f'<rect x="-100" y="-100" width="1280" height="1500" fill="{c1}"/>'
    for i in range(n):
        a = i * 2 * math.pi / n + t * .15; b = a + math.pi / n
        if i % 2 == 0: s += f'<path d="M{cx} {cy} L{cx + 2000 * math.cos(a):.0f} {cy + 2000 * math.sin(a):.0f} L{cx + 2000 * math.cos(b):.0f} {cy + 2000 * math.sin(b):.0f}Z" fill="{c2}"/>'
    return s
def hall(t):  # assembly hall: columns + benches
    s = f'<rect x="-100" y="-100" width="1280" height="1500" fill="#f4dcb8"/>'
    for x in (90, 380, 700, 990): s += f'<rect x="{x - 45}" y="80" width="90" height="980" fill="#fff6e6" {OL}/><rect x="{x - 65}" y="60" width="130" height="34" fill="#fff6e6" {OL}/>'
    s += f'<path d="M-100 60 H1180" {OL}/><rect x="-100" y="1060" width="1280" height="400" fill="{TEAL}"/>'
    return s
def shelf(x, y, s=1., wob=0., col=WOOD):
    inner = f'<rect x="-120" y="-200" width="22" height="300" fill="{WOOD2}" {OL}/><rect x="98" y="-200" width="22" height="300" fill="{WOOD2}" {OL}/>'
    for j, yy in enumerate((-190, -90, 10, 90)):
        r = wob * (6 if j % 2 else -5)
        inner += f'<g transform="rotate({r:.1f})"><rect x="-130" y="{yy}" width="260" height="24" rx="4" fill="{col}" {OL}/></g>'
    return G(x, y, s, inner, wob * 3)
def tag(x, y, s, txt, col=SUN, tc=NAVY, w=220):
    return G(x, y, s, f'<path d="M{-w/2} -50 H{w/2 - 30} L{w/2} 0 L{w/2 - 30} 50 H{-w/2}Z" fill="{col}" {OL}/><circle cx="{-w/2 + 26}" cy="0" r="9" fill="#fff" {OL}/>' + T(txt, 14, 20, 56, tc))
def boxk(x, y, s=1., built=1.):
    if built >= 1:
        inner = f'<path d="M-120 -40 L0 -90 L120 -40 L0 10Z" fill="#e2b77c" {OL}/><path d="M-120 -40 V110 L0 160 V10Z" fill="#c9965a" {OL}/><path d="M120 -40 V110 L0 160 V10Z" fill="#b5834b" {OL}/>'
    else:
        a = 1 - built; inner = ""
        for j, (dx, dy, r) in enumerate(((-150, 60, -20), (150, 40, 18), (-40, 140, 8), (90, 150, -10))):
            inner += f'<g transform="translate({dx * a:.0f},{dy * a:.0f}) rotate({r * a:.0f})"><rect x="-90" y="-20" width="180" height="40" rx="4" fill="#d9a868" {OL}/></g>'
    return G(x, y, s, inner)
def frog(x, y, s=1., col="#7fc68a"):
    return G(x, y, s, f'<path d="M-90 40 L-40 -50 L0 -10 L40 -50 L90 40 L0 70Z" fill="{col}" {OL}/><path d="M-40 -50 L0 70 L40 -50" fill="none" {OL}/><circle cx="-40" cy="-56" r="12" fill="#fff" {OL}/><circle cx="40" cy="-56" r="12" fill="#fff" {OL}/>')
def scene(i, t):
    sc = scenes[i]; n = sc["name"]; k = t - sc["s0"]; d = sc["s1"] - sc["s0"]; s = ""
    if n == "hook":
        s += rays(540, 700, SUN, "#ffe27a", t)
        s += shelf(220, 880, 1.0, math.sin(t * 5) * 1.2, WOOD) + shelf(860, 880, 1.0, 0, "#cfd8d6")
        s += person(540, 1200, 1.15, t, BLUE, mood="smile", arm=.6, look=-10)
        s += bubble(560, 600, k - .7, heart(0, 10, .9), 200, 180)
        s += tag(860, 560, pop(k - 1.5), "$", "#fff", NAVY, 160) + tag(230, 560, pop(k - 3.0), "$$$", SUN, NAVY, 220)
        s += G(540, 300, 1 + .03 * math.sin(t * 5), f'<rect x="-400" y="-100" width="800" height="200" rx="30" fill="#fff" {OL}/>' + T("YOUR WOBBLY SHELF", 0, -12, 66) + T("FEELS PRICELESS?", 0, 70, 78, CORAL))
    elif n == "build":
        s += room()
        s += person(190, 1120, 1.35, t, BLUE, mood="o" if k < 3 else "smile", arm=.5 + .3 * math.sin(t * 8) if 2.4 < k < 4.6 else 0, look=8)
        s += boxk(430, 950, .75, ease((k - 2.6) / 2.0))
        s += person(890, 1120, 1.35, t, TEAL, hair="#2b2b2b", mood="flat", look=-8)
        s += boxk(660, 950, .75 * pop(k - .6), 1)
        s += G(300, 500, pop(k - 2.4), f'<rect x="-150" y="-44" width="300" height="88" rx="44" fill="{SUN}" {OL}/>' + T("BUILDER", 0, 20, 48))
        s += G(800, 500, pop(k - 3.6), f'<rect x="-150" y="-44" width="300" height="88" rx="44" fill="#fff" {OL}/>' + T("READY", 0, 20, 48))
    elif n == "bid":
        s += f'<rect x="-100" y="-100" width="1280" height="1500" fill="{TEAL2}"/>'
        k2 = k - (sents[[x["scene"] for x in sents].index(i) + 1]["start"] - sc["s0"])
        for j, (lab, v, txt, col) in enumerate((("BUILDERS", .78, "78¢", SUN), ("OTHERS", .48, "48¢", "#cfd8d6"))):
            x = 310 + 460 * j; hh = 640 * v * ease((k2 - .2 - .9 * j) / .8)
            s += f'<rect x="{x - 120}" y="{1000 - hh:.0f}" width="240" height="{hh:.0f}" rx="14" fill="{col}" {OL}/>' + G(x, 1070, pop(k - .6 - .3 * j), T(lab, 0, 0, 50, "#fff"))
            if hh > 20: s += G(x, 1000 - hh - 70, pop(k2 - .4 - .9 * j), T(txt, 0, 0, 90, "#fff"))
        s += G(540, 260, pop(k - .2), f'<rect x="-280" y="-60" width="560" height="120" rx="24" fill="#fff" {OL}/>' + T("THEIR BID", 0, 26, 74))
        s += boxk(860, 300, .45 * pop(k - .9))
    elif n == "origami":
        s += room(CREAM, "#f1e5cc", TEAL)
        k2 = k - (sents[[x["scene"] for x in sents].index(i) + 1]["start"] - sc["s0"])
        s += frog(540, 560 + 10 * math.sin(t * 6), 1.6 * pop(k - .3))
        s += person(250, 1150, 1.3, t, "#7b5ea8", hair="#222", mood="flat", look=10)
        s += person(830, 1150, 1.3, t, BLUE, mood="smile", look=-10, arm=.7)
        s += tag(250, 640, pop(k2 - .1), "5¢", "#fff", NAVY, 180)
        s += tag(830, 640, pop(k2 - 1.4) * (1 + .05 * math.sin(t * 6)), "23¢", SUN, NAVY, 210)
        s += G(250, 300, pop(k2), f'<rect x="-160" y="-44" width="320" height="88" rx="44" fill="#fff" {OL}/>' + T("STRANGER", 0, 20, 46))
        s += G(830, 300, pop(k2 - 1.3), f'<rect x="-150" y="-44" width="300" height="88" rx="44" fill="{SUN}" {OL}/>' + T("FOLDER", 0, 20, 46))
    elif n == "answer":
        s += rays(540, 640, SUN, "#ffe27a", t)
        s += G(540, 520, pop(k - .15), f'<rect x="-420" y="-170" width="840" height="340" rx="30" fill="{CREAM}" {OL}/>' + T("THE", 0, -60, 90) + T("IKEA EFFECT", 0, 60, 116, CORAL), -2 + 1.5 * math.sin(t * 1.5))
        s += shelf(300, 1110, .9, math.sin(t * 5) * .8) + person(780, 1260, 1.2, t, BLUE, mood="smile", look=-8, arm=.6 if k > 1.8 else 0)
        if k > 1.8: s += heart(300, 780, pop(k - 1.8) * .8)
    elif n == "ask":
        s += room(CREAM, "#f1e5cc", TEAL)
        s += G(540, 380, pop(k - .15), f'<rect x="-440" y="-170" width="880" height="340" rx="30" fill="#fff" {OL}/>' + T("SEND THIS TO SOMEONE", 0, -60, 56) + T("WHO BUILDS", 0, 20, 80, CORAL) + T("EVERYTHING", 0, 105, 80, CORAL))
        k2 = k - (sents[-1]["start"] - sc["s0"])
        s += G(320, 820, pop(k2), f'<rect x="-150" y="-60" width="300" height="120" rx="60" fill="{GREEN}" {OL}/>' + T("BUILD", 0, 26, 66, "#fff"))
        s += G(760, 820, pop(k2 - .15), f'<rect x="-150" y="-60" width="300" height="120" rx="60" fill="{CORAL}" {OL}/>' + T("BUY", 0, 26, 66, "#fff"))
        s += person(540, 1300, 1.2, t, BLUE, mood="smile", arm=.8)
    return s
CAP_Y = 1600
def caption(t):
    cur = [x for x in sents if (x["start"] - .05 if x is not sents[0] else -1) <= t <= x["end"] + .2]
    if not cur: return ""
    se = cur[0]; kw = scenes[se["scene"]]["kw"]
    words = se["text"].upper().split(); lines_ = [[]]; size = 66
    for w in words:
        if tw(" ".join(lines_[-1] + [w]), size) > 900: lines_.append([])
        lines_[-1].append(w)
    p = cl((t - se["start"]) / (se["end"] - se["start"])); shown = int(p * len(words) + 1)
    o = ""; idx = 0; y0 = CAP_Y - (len(lines_) - 1) * 44
    for li, ln in enumerate(lines_):
        tot = tw(" ".join(ln), size); x = 540 - tot / 2
        for w in ln:
            col = SUN if w.strip(".,?!'").startswith(kw) else "#fff"
            op = 1 if idx < shown else .28
            o += f'<text x="{x:.0f}" y="{y0 + li * 88:.0f}" font-family="Poppins" font-weight="800" font-size="{size}" fill="{col}" opacity="{op}">{w}</text>'
            x += tw(w + " ", size); idx += 1
    return o
def chip(i, t):
    sc = scenes[i]; k = t - sc["s0"]; lab = sc["label"]; w = tw(lab, 40) + 70
    return G(540, 120, pop(k - .05, .25), f'<rect x="{-w / 2:.0f}" y="-36" width="{w:.0f}" height="72" rx="36" fill="#fff" {OL}/>' + T(lab, 0, 14, 40))
def cur_scene(t):
    for i, s in enumerate(scenes):
        if s["s0"] <= t < s["s1"]: return i
    return len(scenes) - 1
def frame_svg(t):
    i = cur_scene(t); sc = scenes[i]; k = t - sc["s0"]; d = sc["s1"] - sc["s0"]
    z = 1.0 + .04 * (k / d)  # slow push-in, no shake
    for it in PUNCH:  # soft punch-in zoom on beats (no shake, no flash)
        dd = t - it
        if 0 <= dd < .5: z += .07 * math.exp(-dd * 9)
    slide = 0 if i == 0 else (1 - ease(k / .3)) * 1080
    art = f'<g transform="translate({540 + slide:.1f},{700:.1f}) scale({z:.4f}) translate(-540,-700)">{scene(i, t)}</g>'
    clip = f'<defs><clipPath id="c"><rect x="0" y="0" width="{W}" height="1330"/></clipPath></defs>'
    bar = f'<rect x="0" y="0" width="{W * t / DUR:.0f}" height="12" fill="{SUN}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{clip}<rect width="{W}" height="{H}" fill="{NAVY}"/><g clip-path="url(#c)">{art}</g><rect x="0" y="1326" width="{W}" height="8" fill="{SUN}"/>{chip(i, t)}{caption(t)}{bar}</svg>'
def render(i): cairosvg.svg2png(bytestring=frame_svg(i / FPS).encode(), write_to=f"{OUT}/frames/f{i:05d}.png", output_width=W, output_height=H)
def build_audio():
    """Agent rule: slow loop of 4 chords, soft sine/triangle tones, 70-90 bpm, light pulse, 1 s fade in, 2 s fade out, peaks ~1/4 of full scale."""
    n = int(DUR * SR) + SR; mus = np.zeros(n, np.float32)
    def add(buf, a, at):
        i = int(at * SR); m = min(len(a), n - i)
        if m > 0 and i >= 0: buf[i:i + m] += a[:m]
    def tri(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; w = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * x))
        env = np.minimum(1, x / .08) * np.minimum(1, (d - x) / .3); return (w * env * vol).astype(np.float32)
    def pluck(f, d, vol):
        m = int(d * SR); x = np.arange(m) / SR; return (np.sin(2 * np.pi * f * x) * np.exp(-x * 4) * np.minimum(1, x / .004) * vol).astype(np.float32)
    bpm = 76; beat = 60 / bpm; bar = 4 * beat
    # Am - F - C - G (calm minor-to-major), 76 bpm
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    bass = [110.0, 87.3, 130.8, 98.0]; mel = [659.3, 523.3, 440.0, 523.3, 392.0, 440.0, 493.9, 392.0]
    tt = 0; b = 0
    while tt < DUR:
        c = chords[b % 4]
        for f in c: add(mus, tri(f, bar, .07), tt)
        add(mus, tri(bass[b % 4], bar, .12), tt)
        for q in range(4): add(mus, pluck(c[q % 3] * 2, beat * .9, .05 + (.02 if q == 0 else 0)), tt + q * beat)
        add(mus, pluck(mel[(2 * b) % 8], beat * 1.8, .05), tt + beat * 1.5); add(mus, pluck(mel[(2 * b + 1) % 8], beat * 1.8, .045), tt + beat * 3)
        tt += bar; b += 1
    e = int(DUR * SR); mus = mus[:e]; fi = SR; fo = 2 * SR
    mus[:fi] *= np.linspace(0, 1, fi); mus[e - fo:] *= np.linspace(1, 0, fo)
    mus = mus / (np.abs(mus).max() + 1e-9) * .25
    vo = np.zeros(e, np.float32)
    for x in sents: add(vo, x["audio"], x["start"])
    duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(SR // 4) / (SR // 4), "same"); mus *= (1 - .45 * np.minimum(1, duck * 3))
    sf.write(f"{OUT}/music.wav", mus, SR); sf.write(f"{OUT}/audio.wav", vo + mus, SR)
if __name__ == "__main__":
    if "--frame" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frame") + 1:]: cairosvg.svg2png(bytestring=frame_svg(float(ts)).encode(), write_to=f"{OUT}/p_{float(ts):05.1f}.png", output_width=432, output_height=768)
        print("DUR", round(DUR, 2), [(s["name"], round(s["s0"], 2), round(s["s1"], 2)) for s in scenes]); sys.exit()
    build_audio()
    with Pool(min(4, os.cpu_count() or 2)) as p: p.map(render, range(NF), chunksize=20)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{OUT}/frames/f%05d.png", "-i", f"{OUT}/audio.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-af", "loudnorm=I=-14.8:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"{OUT}/_pass1.mp4"], check=True)
    # second loudnorm pass on the audio only (one pass lands ~-16.4 LUFS)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/_pass1.mp4", "-c:v", "copy", "-af", "loudnorm=I=-14.8:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", f"{OUT}/{EP}.mp4"], check=True)
    print("done", DUR)
