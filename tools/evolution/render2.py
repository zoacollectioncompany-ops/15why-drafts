# usage: render2.py spec.json out.mp4   (v2 renderer: varied moves + transitions, captions, year odometer)
"""Spec (written by make2.py):
{duration, font, font2,
 hook: {lines: [[text, rgba], ...], until: s},
 segs: [{img, crop, year, what, start, end, move, trans, reframes: [t, ...]}],
 words: [{w, s, e}]                       # word clock of the narration (captions)
}
move  : push | pull | panL | panR | rise | drift
trans : slide | slideup | whip | pop | flash | spin   (first segment: none)
"""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
W, H, FPS = 1080, 1920, 30
DUR = spec["duration"]; F = int(round(DUR * FPS))
FONT, FONT2 = spec["font"], spec.get("font2", spec["font"])
YEL = (255, 214, 10, 255); WHITE = (255, 255, 255, 255); INK = (10, 10, 10, 255)
segs = spec["segs"]; TR = 0.24


def cover(p, crop):
    src = Image.open(p).convert("RGB")
    s = max(W / src.width, H / src.height); bg = src.resize((round(src.width * s), round(src.height * s)), Image.BILINEAR)
    x = (bg.width - W) // 2; y = (bg.height - H) // 2; bg = bg.crop((x, y, x + W, y + H))
    bg = bg.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.5).astype(np.uint8))
    c = src.crop((int(crop[0] * src.width), int(crop[1] * src.height), int(crop[2] * src.width), int(crop[3] * src.height)))
    s = min(W * 0.96 / c.width, 1250 / c.height); fg = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    a = np.full((fg.height, fg.width), 255, np.float32); f = 40
    ramp = lambda n: np.clip(np.arange(n) / f, 0, 1)
    a *= np.minimum(ramp(fg.width), ramp(fg.width)[::-1])[None, :]
    a *= np.minimum(ramp(fg.height), ramp(fg.height)[::-1])[:, None]
    # soft drop shadow so the object stands off the background
    sh = Image.new("L", (W, H), 0); sh.paste(Image.fromarray((a * 0.8).astype(np.uint8)), ((W - fg.width) // 2 + 14, int(H * 0.53 - fg.height / 2) + 24))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, sh)
    bg.paste(fg, ((W - fg.width) // 2, int(H * 0.53 - fg.height / 2)), Image.fromarray(a.astype(np.uint8)))
    arr = np.asarray(bg).astype(np.float32); arr = (arr - 128) * 1.07 + 128
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.32 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    arr *= np.clip(v, 0.55, 1)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


imgs = [cover(s["img"], s.get("crop", [0, 0, 1, 1])) for s in segs]


def view(im, z=1.0, cx=.5, cy=.5, rot=0.0):
    z = max(z, 1.0 + abs(rot) * 0.012)
    m = (1 - 1 / z) / 2; cx = min(max(cx, .5 - m), .5 + m); cy = min(max(cy, .5 - m), .5 + m)
    th = math.radians(rot); c, s = math.cos(th), math.sin(th)
    a, b, d, e = c / z, s / z, -s / z, c / z
    cc = cx * W - (a * W / 2 + b * H / 2); f = cy * H - (d * W / 2 + e * H / 2)
    return im.transform((W, H), Image.AFFINE, (a, b, cc, d, e, f), resample=Image.BILINEAR)


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def move_params(sg, t):
    d = sg["end"] - sg["start"]; u = min(max((t - sg["start"]) / max(d, 1e-3), 0), 1); mv = sg.get("move", "push")
    z, cx, cy, rot = 1.0, .5, .5, 0.0
    if mv == "push": z = 1.0 + 0.10 * u
    elif mv == "pull": z = 1.12 - 0.10 * u
    elif mv == "panL": z, cx = 1.14, .56 - .12 * u
    elif mv == "panR": z, cx = 1.14, .44 + .12 * u
    elif mv == "rise": z, cy = 1.12, .56 - .10 * u
    elif mv == "drift": z, rot = 1.09, -1.6 + 3.2 * u
    if sum(1 for rt in sg.get("reframes", []) if t >= rt) % 2:   # hard cut to a tighter "second angle", next one cuts back
        z *= 1.32; cy = cy - 0.04
    return z, cx, cy, rot


def shot(k, t):
    return view(imgs[k], *move_params(segs[k], t))


def hblur(im, amt, axis=1):
    if amt < 2: return im
    a = np.asarray(im).astype(np.float32); acc = np.zeros_like(a); n = 7
    for i in range(n):
        acc += np.roll(a, int((i - n // 2) * amt / n), axis=axis)
    return Image.fromarray((acc / n).astype(np.uint8))


def transition(k, t):
    sg = segs[k]; s = (t - sg["start"]) / TR; tr = sg.get("trans")
    cur = shot(k, t); prev = shot(k - 1, sg["start"] - 1e-3)
    if tr == "slide" or tr == "slideup":
        e = ease(s); ax = 1 if tr == "slide" else 0; L = W if ax else H
        canvas = Image.new("RGB", (W, H)); off = int(L * (1 - e))
        if ax: canvas.paste(prev, (off - W, 0)); canvas.paste(cur, (off, 0))
        else: canvas.paste(prev, (0, off - H)); canvas.paste(cur, (0, off))
        return hblur(canvas, 90 * (1 - e) * (s < .85), axis=ax)
    if tr == "whip":
        if s < .5:
            p = view(imgs[k - 1], *move_params(segs[k - 1], sg["start"] - 1e-3))
            return hblur(Image.fromarray(np.roll(np.asarray(p), -int(W * .5 * s * 2), 1)), 140 * s * 2)
        q = (s - .5) * 2
        return hblur(Image.fromarray(np.roll(np.asarray(cur), int(W * .5 * (1 - q)), 1)), 140 * (1 - q))
    if tr == "pop":
        e = ease(s); sc = 0.62 + 0.45 * e - 0.07 * math.sin(math.pi * min(s, 1))
        base = Image.fromarray((np.asarray(prev).astype(np.float32) * (0.55 - 0.3 * e)).astype(np.uint8))
        small = cur.resize((max(1, int(W * sc)), max(1, int(H * sc))), Image.BILINEAR)
        base.paste(small, ((W - small.width) // 2, (H - small.height) // 2))
        if s < 0.12: base = Image.blend(base, Image.new("RGB", (W, H), (255, 255, 255)), 0.6)
        return base
    if tr == "spin":
        e = ease(s); im = view(imgs[k], 1.35 - 0.3 * e, .5, .5, 14 * (1 - e))
        return im.filter(ImageFilter.GaussianBlur(10 * (1 - e))) if e < .8 else im
    if tr == "flash":
        return Image.blend(cur, Image.new("RGB", (W, H), (255, 255, 255)), max(0, 0.75 * (1 - s * 1.6)))
    return cur


_fc = {}
def font(p, sz):
    if (p, sz) not in _fc: _fc[(p, sz)] = ImageFont.truetype(p, sz)
    return _fc[(p, sz)]


def draw_lines(L, lines, y, size, scale=1.0):
    d = ImageDraw.Draw(L); fs = int(size * scale); f = font(FONT, fs)
    for txt, col in lines:
        bb = d.textbbox((0, 0), txt, font=f, stroke_width=int(fs * .08)); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) / 2 - bb[0]
        d.text((x + 7, y + 11 - bb[1]), txt, font=f, fill=(0, 0, 0, 140), stroke_width=int(fs * .08), stroke_fill=(0, 0, 0, 140))
        d.text((x, y - bb[1]), txt, font=f, fill=tuple(col), stroke_width=int(fs * .08), stroke_fill=INK)
        y += th * 1.16
    return y


cache = {}
def hook_layer(sc):
    key = ("H", sc)
    if key not in cache:
        L = Image.new("RGBA", (W, H)); draw_lines(L, spec["hook"]["lines"], H * .085, 150, sc); cache[key] = L
    return cache[key]


def year_layer(txt, what, sc):
    key = ("Y", txt, what, sc)
    if key not in cache:
        L = Image.new("RGBA", (W, H)); y = draw_lines(L, [[txt, YEL]], H * .075, 210, sc)
        if what:
            d = ImageDraw.Draw(L); fs2 = 46; f = font(FONT2, fs2); w = what.upper()
            while d.textlength(w, font=f) > W * .86 and fs2 > 28: fs2 -= 2; f = font(FONT2, fs2)
            bb = d.textbbox((0, 0), w, font=f); tw = bb[2] - bb[0]; x = (W - tw) / 2
            d.rounded_rectangle((x - 22, y + 4, x + tw + 22, y + 4 + (bb[3] - bb[1]) + 34), 18, fill=(0, 0, 0, 165))
            d.text((x - bb[0], y + 21 - bb[1]), w, font=f, fill=WHITE)
        cache[key] = L
    return cache[key]


# caption chunks: <= 3 words, cut at punctuation
words = spec.get("words", []); chunks = []; cur = []
for i, w in enumerate(words):
    cur.append(i)
    if len(cur) == 3 or w["w"][-1] in ",.?!:" or i == len(words) - 1 or (i + 1 < len(words) and words[i + 1].get("line") != w.get("line")):
        chunks.append(cur); cur = []


def caption_layer(t):
    for ch in chunks:
        s, e = words[ch[0]]["s"], words[ch[-1]]["e"] + 0.08
        if s - 0.02 <= t < e:
            act = max([i for i in ch if words[i]["s"] <= t + 0.02] or [ch[0]])
            pop = round(min(1, 0.86 + (t - s) / 0.12 * 0.14), 2)
            key = ("C", tuple(ch), act, pop)
            if key not in cache:
                L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); fs = int(96 * pop); f = font(FONT, fs)
                toks = [words[i]["w"].upper().strip() for i in ch]; sp = d.textlength(" ", font=f)
                tw = sum(d.textlength(x, font=f) for x in toks) + sp * (len(toks) - 1)
                while tw > W * .92 and fs > 50:
                    fs -= 6; f = font(FONT, fs); sp = d.textlength(" ", font=f); tw = sum(d.textlength(x, font=f) for x in toks) + sp * (len(toks) - 1)
                x = (W - tw) / 2; y = H * .70
                for i, tok in zip(ch, toks):
                    col = YEL if i == act else WHITE
                    d.text((x + 6, y + 9), tok, font=f, fill=(0, 0, 0, 150), stroke_width=int(fs * .09), stroke_fill=(0, 0, 0, 150))
                    d.text((x, y), tok, font=f, fill=col, stroke_width=int(fs * .09), stroke_fill=INK)
                    x += d.textlength(tok, font=f) + sp
                cache[key] = L
            return cache[key]
    return None


def year_text(k, t):
    y = segs[k]["year"]; since = t - segs[k]["start"]
    if k == 0 or since > 0.32: return y
    p = segs[k - 1]["year"]
    if not (p.isdigit() and y.isdigit()): return y
    return str(int(round(int(p) + (int(y) - int(p)) * ease(since / 0.32))))


p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
HU = spec["hook"]["until"]
for fi in range(F):
    t = fi / FPS
    k = max(i for i, s in enumerate(segs) if s["start"] <= t + 1e-9)
    fr = transition(k, t) if (k > 0 and t - segs[k]["start"] < TR) else shot(k, t)
    fr = fr.convert("RGBA")
    if t < HU:
        sc = round(min(1.0, 0.7 + t / 0.15 * 0.3) + (0.05 * math.sin(math.pi * min(t / 0.3, 1)) if t < .3 else 0), 2)
        fr.alpha_composite(hook_layer(sc))
    else:
        since = t - max(segs[k]["start"], HU)
        sc = round(0.8 + 0.2 * ease(since / 0.16) + (0.08 * math.sin(math.pi * since / 0.22) if since < .22 else 0), 2)
        fr.alpha_composite(year_layer(year_text(k, t), segs[k].get("what", ""), sc))
    c = caption_layer(t)
    if c is not None: fr.alpha_composite(c)
    # thin progress bar at the very top
    a = np.asarray(fr.convert("RGB")).copy(); a[0:10, :int(W * t / DUR)] = (255, 214, 10)
    p.stdin.write(a.tobytes())
p.stdin.close(); p.wait()
print("video done")
