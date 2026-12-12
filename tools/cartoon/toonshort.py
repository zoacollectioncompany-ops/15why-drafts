#!/usr/bin/env python3
"""TOONSHORT - cloud version of the rick-style-short pipeline (skills/rick-style-short).

Flat 2D cartoon characters (toonchar.py) acting inside lit, painted 3D-look worlds (one background plate per
set: Canva AI render, Blender still or photo), with eased move-land-hold cameras, one-word captions at ~70 %
height, a narrator VO at -14 LUFS and one quiet music bed. No Blender, no GPU: ~3-6 min for a 60 s short on 4 CPUs.

  python3 toonshort.py EPISODE.py OUT.mp4 [--preview 1.0,7.5,22] [--frames a-b] [--jobs 4] [--reuse]

An EPISODE.py file defines (see examples/ice_king.py):
  FPS = 24
  BG = {"set": "path.jpg", ...}                          # 9:16 plates (any size, 1350x2400+ recommended)
  SETS = {"set": dict(light=200, key=(255,236,210), amb=(0.78,0.8,0.95), dof=1.2), ...}
      light = screen angle (deg) of the side the key light comes FROM-> the lit side of every card,
      cast shadows fall the other way. key/amb tint the cards so they sit in the plate's light.
  SHOTS = [dict(t0=0, t1=5.4, set="set", cam=[(t, cx, cy, h), ...], chars=[...], insert=None), ...]
      cam keys: absolute seconds; cx, cy = view centre (0-1 of the plate); h = view height share of the plate
      (1 = whole plate, 0.5 = 2x push). Between keys: smootherstep (move-land-hold). Repeat a key to hold.
      chars: dict(style, x, y, h, poses=[(t, pose)], talk=[(t0, t1)], prop=[(t, prop|None)],
                  walk=[(t0, t1, x0, x1)], dir=1, seed=n)   x, y = feet on the plate (0-1), h = card height share.
      insert: callable(t) -> RGBA plate-sized image drawn over the plate (readable props: newspaper, diary).
  WORDS = "timing.json" (words [{"w","s","e"}], dur)      VO = "vo.wav"     MUSIC = optional bed (wav, at least as long as the short) or None

Rules this tool enforces from the skill: cards always flat to camera, scene light on cards + violet cast shadows,
no freeze frames (every frame has camera drift + breathing/blinks), hard cuts only between sets (no dissolves,
no whips), captions = one spoken word, white bold, black outline, centred at 70 % height.
"""
import importlib.util, json, math, os, subprocess, sys, tempfile
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toonchar as tc

W, H = 1080, 1920
CAP_FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

def smoother(t): t = min(1.0, max(0.0, t)); return t * t * t * (t * (6 * t - 15) + 10)

def cam_at(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            k = smoother((t - a[0]) / max(1e-6, b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * k for i in (1, 2, 3))
    return keys[-1][1:]

def step_val(lst, t, default=None):
    v = default
    for tt, x in lst:
        if t >= tt: v = x
    return v

_BG = {}
def plate(ep, name):
    if name not in _BG:
        im = cv2.imread(ep.BG[name], cv2.IMREAD_COLOR)[:, :, ::-1]
        _BG[name] = im
    return _BG[name]

def view(img, cx, cy, h, dof):
    ih, iw = img.shape[:2]
    vh = h * ih; vw = vh * W / H
    s = H / vh
    x0 = cx * iw - vw / 2; y0 = cy * ih - vh / 2
    x0 = min(max(x0, 0), iw - vw); y0 = min(max(y0, 0), ih - vh)   # never show outside the plate
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    if dof: out = cv2.GaussianBlur(out, (0, 0), dof)
    return out, (x0, y0, s)

def caption(frame, word):
    if not word: return frame
    d = ImageDraw.Draw(frame)
    w = word.strip(".,:;!?\"'").upper() if False else word.strip(",:;\"")
    size = 112
    f = ImageFont.truetype(CAP_FONT, size)
    while d.textlength(w, font=f) > W * 0.86 and size > 60:
        size -= 6; f = ImageFont.truetype(CAP_FONT, size)
    d.text((W / 2, H * 0.70), w, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=11, stroke_fill=(10, 8, 14))
    return frame

VOENV = None
def vo_level(t):
    i = int(t * 50)
    return float(VOENV[i]) if VOENV is not None and 0 <= i < len(VOENV) else 0.0

def is_key(ep, word):
    w = word.strip(".,:;!?\"'").lower()
    return any(ch.isdigit() for ch in w) or w in {k.lower() for k in getattr(ep, "KEYS", [])}

_CAP = {}
def cap_img(text, key):
    """caption sprite: bold white (keywords yellow, bigger) + thick dark outline + soft drop shadow."""
    k = (text, key)
    if k in _CAP: return _CAP[k]
    size = 132 if key else 112
    f = ImageFont.truetype(CAP_FONT, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while tmp.textlength(text, font=f) > W * 0.84 and size > 60:
        size -= 6; f = ImageFont.truetype(CAP_FONT, size)
    tw = int(tmp.textlength(text, font=f)) + 80; th = size + 90
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((tw / 2, th / 2 + 10), text, font=f, fill=(0, 0, 0, 150), anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0, 150))
    from PIL import ImageFilter
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    fill = (255, 214, 64) if key else (255, 255, 255)
    d.text((tw / 2, th / 2), text, font=f, fill=fill, anchor="mm", stroke_width=13, stroke_fill=(16, 12, 22))
    _CAP[k] = im; return im

def back_ease(x):
    x = min(1.0, max(0.0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def caption2(frame, word, age, key=False, idx=0):
    text = word.strip(",:;\"")
    im = cap_img(text, key)
    sc = 0.55 + 0.45 * back_ease(age / 0.13)          # pop in with a small overshoot
    rot = ((idx % 2) * 2 - 1) * (3.0 if key else 0.0)
    w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc))
    spr = im.resize((w, h), Image.BILINEAR)
    if rot: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(spr, (int(W / 2 - spr.width / 2), int(H * 0.70 - spr.height / 2)))

EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_EMO = {}
def emoji_img(ch):
    if ch not in _EMO:
        f = ImageFont.truetype(EMOJI_FONT, 109); im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        _EMO[ch] = im.crop(im.getbbox())
    return _EMO[ch]

def icon_fx(frame, ic, t):
    """icon pop next to the caption (default: left/right edge at caption height, never over faces): (t0, emoji, dur, x, y) -> bounce in with a ray burst, gentle bob/wiggle, fade out."""
    t0, ch, dur = ic[0], ic[1], ic[2] if len(ic) > 2 else 1.4
    x = (ic[3] if len(ic) > 3 else 0.5) * W; y = (ic[4] if len(ic) > 4 else 0.585) * H
    age = t - t0
    if age < 0 or age > dur: return
    a = min(1.0, (dur - age) / 0.2)
    sc = back_ease(age / 0.22) * (1 + 0.03 * math.sin(age * 7))
    size = int(165 * sc)
    if size < 4: return
    em = emoji_img(ch); em = em.resize((size, int(size * em.height / em.width)), Image.LANCZOS)
    em = em.rotate(8 * math.sin(age * 5), resample=Image.BICUBIC, expand=True)
    if age < 0.45:                                     # ray burst behind the icon
        d = ImageDraw.Draw(frame); k = age / 0.45
        for r in range(10):
            ang = r * math.pi / 5 + 0.3
            r0 = 120 + 160 * k; r1 = r0 + 70 * (1 - k)
            col = (255, 226, 90, int(255 * (1 - k))) if r % 2 == 0 else (255, 255, 255, int(230 * (1 - k)))
            d.line([(x + r0 * math.cos(ang), y + r0 * math.sin(ang)), (x + r1 * math.cos(ang), y + r1 * math.sin(ang))], fill=col, width=12)
    if a < 1:
        al = em.split()[3].point(lambda v: int(v * a)); em.putalpha(al)
    frame.alpha_composite(em, (int(x - em.width / 2), int(y - em.height / 2 - 18 * math.sin(age * 3))))

def load_ep(path):
    spec = importlib.util.spec_from_file_location("ep", path); ep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ep); return ep

EP = None
def render_frame(args):
    fi, outdir = args
    ep = EP; t = fi / ep.FPS
    shot = next((s for s in ep.SHOTS if s["t0"] <= t < s["t1"]), ep.SHOTS[-1])
    S = ep.SETS[shot["set"]]
    cx, cy, h = cam_at(shot["cam"], t)
    # tiny continuous drift so no frame is ever dead still (moving hold)
    amp = 1.0 if shot.get("chars") else 3.0
    cx += amp * 0.002 * math.sin(t * 0.9); cy += amp * 0.0015 * math.sin(t * 0.7 + 1); h *= 1 - amp * 0.004 * math.sin(t * 0.5)
    base = plate(ep, shot["set"])
    if shot.get("insert"):
        ins = shot["insert"](t)
        pil = Image.fromarray(base).convert("RGBA").resize(ins.size); pil.alpha_composite(ins)
        base = np.asarray(pil.convert("RGB"))
    img, (x0, y0, s) = view(base, cx, cy, h, S.get("dof", 0) if shot.get("chars") else 0)
    frame = Image.fromarray(img).convert("RGBA")
    ih = base.shape[0]
    chars = sorted(shot.get("chars", []), key=lambda c: c["y"])
    for c in chars:
        if t < c.get("t0", -1) or t > c.get("t1", 1e9): continue
        x = c["x"]; walking = 0.0
        if c.get("walk") and t < c["walk"][0][0]: x = c["walk"][0][2]   # waits off-frame until its walk-in starts
        for (a, b, xa, xb) in c.get("walk", []):
            if t >= a: x = xa + (xb - xa) * min(1, (t - a) / (b - a))
            if a <= t < b: walking = (t - a) * 2.2
        pose, prev, tch = "idle", None, -9
        for tt, ps in c.get("poses", []):
            if t >= tt and ps != pose: prev, pose, tch = pose, ps, tt
        kb = smoother((t - tch) / c.get("blend", 0.33))   # pose change eases over ~8 frames (no limb jumps)
        prop = step_val(c.get("prop", []), t, None)
        talk = vo_level(t) if any(a <= t < b for a, b in c.get("talk", [])) else 0.0   # mouth follows the real VO loudness
        card = tc.draw(c["style"], pose, t, S["light"], talk, c.get("seed", 0), prop, walking, c.get("dir", 1), prev, kb)
        if getattr(ep, "LOOK", "3d") == "3d":
            card = tc.shade3d(card, S["light"], S.get("key", (255, 240, 220)), S.get("amb", (0.8, 0.82, 0.92)))
        else:
            card = tc.lit(card, S["light"], S.get("key", (255, 240, 220)), ambient=S.get("amb", (0.8, 0.82, 0.92)))
        ph = c["h"] * ih * s                       # card height on screen
        sc = ph / tc.H_PX
        cw, chh = int(tc.W_PX * sc), int(tc.H_PX * sc)
        if cw < 4 or chh < 4: continue
        fx = (x * base.shape[1] - x0) * s; fy = (c["y"] * ih - y0) * s
        if S.get("shadow", True):
            shd, pad = tc.shadow(card, S["light"], S.get("shadow_col", (70, 50, 120)), S.get("shadow_op", 0.42))
            shd = shd.resize((max(1, int(shd.width * sc)), max(1, int(shd.height * sc))))
            frame.alpha_composite(shd, (int(fx - shd.width / 2), int(fy - shd.height + 6 * sc)))
        card = card.resize((cw, chh), Image.LANCZOS)
        frame.alpha_composite(card, (int(fx - cw / 2), int(fy - chh + 30 * sc)))
    cur = None
    for i, w in enumerate(ep.WORDS_LIST):
        if w["s"] - 0.04 <= t < w["e"] + 0.02: cur = (i, w)
    for ic in getattr(ep, "ICONS", []):
        icon_fx(frame, ic, t)
    if cur:
        i, w = cur
        caption2(frame, w["w"], t - (w["s"] - 0.04), key=is_key(ep, w["w"]), idx=i)
    frame = frame.convert("RGB")
    frame.save(f"{outdir}/f{fi:05d}.png", compress_level=1)
    return fi

def init(path):
    global EP
    EP = load_ep(path)
    EP.WORDS_LIST = json.load(open(EP.WORDS))["words"]
    global VOENV
    try:   # VO loudness envelope at 50 Hz, 0..1, for the mouths
        import soundfile as sf
        a, sr = sf.read(EP.VO); a = a if a.ndim == 1 else a.mean(axis=1); hop = sr // 50
        rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, "same"))[::hop]
        VOENV = np.clip(rms / (np.percentile(rms[rms > 1e-4], 95) + 1e-9), 0, 1)
    except Exception as e:
        print("no VO envelope:", e)

def main():
    a = sys.argv[1:]; epf, out = a[0], a[1]
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else os.cpu_count()
    init(epf); ep = EP
    dur = json.load(open(ep.WORDS))["dur"]; nf = int(round(dur * ep.FPS))
    for sh in ep.SHOTS:   # camera gate: peak speed per move in frame widths / s (skill: normal <=0.3, swoop <=0.6)
        for a_, b_ in zip(sh["cam"], sh["cam"][1:]):
            if b_[0] <= a_[0]: continue
            dist = math.hypot(b_[1] - a_[1], b_[2] - a_[2] * 1) / min(a_[3], b_[3]) + abs(math.log(b_[3] / a_[3]))
            v = 1.875 * dist / (b_[0] - a_[0])
            if v > 0.6: print(f"CAMERA TOO FAST {sh['set']} {a_[0]:.2f}-{b_[0]:.2f}s: {v:.2f} fw/s")
    if "--preview" in a:
        ts = [float(x) for x in a[a.index("--preview") + 1].split(",")]
        d = os.path.splitext(out)[0] + "_preview"; os.makedirs(d, exist_ok=True)
        for t in ts: render_frame((int(t * ep.FPS), d))
        print("preview ->", d); return
    rng = range(nf)
    if "--frames" in a:
        x, y = a[a.index("--frames") + 1].split("-"); rng = range(int(x), int(y) + 1)
    d = os.environ.get("TOONSHORT_FRAMES") or tempfile.mkdtemp(prefix="toonshort_"); os.makedirs(d, exist_ok=True)
    with Pool(jobs, initializer=init, initargs=(epf,)) as p:
        todo = [(fi, d) for fi in rng if "--reuse" not in a or not os.path.exists(f"{d}/f{fi:05d}.png")]   # --reuse: keep frames already in TOONSHORT_FRAMES
        for i, _ in enumerate(p.imap_unordered(render_frame, todo, chunksize=4)):
            if i % 120 == 0: print("frame", i, "/", len(rng), flush=True)
    # sound: VO -14 LUFS, music bed -31 LUFS, limiter -> ~-14 integrated
    mix = os.path.join(d, "mix.wav")
    if getattr(ep, "MUSIC", None):
        fc = (f"[0:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,apad=whole_dur={dur}[v];"
              f"[1:a]aresample=48000,atrim=0:{dur},loudnorm=I=-31:TP=-9:LRA=7,afade=t=in:d=1.5,afade=t=out:st={dur - 2.5}:d=2.5,apad=whole_dur={dur}[m];"
              f"[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-12.2:TP=-1:LRA=7,alimiter=limit=0.75:level=false[o]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep.VO, "-i", ep.MUSIC, "-filter_complex", fc,
                        "-map", "[o]", "-t", str(dur), "-ar", "48000", mix], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ep.VO, "-af", f"loudnorm=I=-14:TP=-2:LRA=11,apad=whole_dur={dur}", "-t", str(dur), "-ar", "48000", mix], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(ep.FPS), "-start_number", str(rng.start), "-i", f"{d}/f%05d.png", "-i", mix,
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("done ->", out, "frames:", d)

if __name__ == "__main__":
    main()
