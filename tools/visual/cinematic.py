#!/usr/bin/env python3
"""CINEMATIC v3 — build a whole 9:16 video in the "premium explainer Reel" look:
every scene is a cinematic still (Canva photoreal / 3D render / real photo) with slow camera motion,
glowing animated lines + labels drawn over it, a dark warm grade, and word-by-word captions
(grey medium words, the word being spoken in bold white, key words boxed with selection handles).

  python3 tools/visual/cinematic.py spec.json OUT.mp4 [--preview 0,4.2,9]   # --preview writes PNG stills only

spec.json
{
  "audio": "vo.m4a",                 # narration (+ music) track; any file with audio, e.g. the old render
  "duration": 31.3,                  # optional, defaults to audio length
  "brand": "MONEY MECHANICS",        # optional small tag at the top
  "accent": "#ffc83d",               # key-word / glow default colour
  "caption_y": 0.17,                 # caption centre as a fraction of height (reference ≈ 0.15–0.19)
  "scenes": [
    {"start": 0, "end": 3.37, "image": "img/hook.jpg",
     "move": "push",                 # push | pull | pan_up | pan_down | pan_left | pan_right | drift
     "focus": [0.5, 0.45],           # where push/pull aims (0–1)
     "text": "Your tree lights: ten dollars or 27 cents?",   # what the narrator says in this scene
     "keys": ["ten", "dollars", "27", "cents?"],             # words to box (match words in text, case-insensitive)
     "glow": [{"points": [[0.2,0.6],[0.5,0.55],[0.8,0.62]], "color": "#ffb340", "t0": 0.15, "t1": 0.7,
               "width": 7, "nodes": true}],                  # points 0–1 of the IMAGE (follow the camera); t0/t1 = share of scene
     "labels": [{"text": "OLD BULB", "value": "$10", "at": [0.3, 0.62], "anchor": [0.3, 0.5],
                 "t0": 0.3, "color": "#ffb340"}],          # small tag + optional big value; line from anchor
     "particles": 30,                # floating bokeh dust
     "words": [["Your", 0.05], ["tree", 0.3]],   # optional exact TTS word timings (else spread by length)
     "source": "U.S. DOE, Dec 2015"} # tiny source line at the bottom (accuracy rule for numbers)
  ]
}
Rules of thumb (see VISUAL_STANDARD.md §v3): 1 image per 2–4.5 s scene, never the same framing twice in a row,
every scene moves, at least 2 scenes carry glow lines or labels, captions are the narrator's exact words.
"""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F_MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

def ease(t): t = min(1, max(0, t)); return 0.5 - 0.5 * math.cos(math.pi * t)
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())

def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))

def grade(img):
    """dark cinematic grade: lift contrast, crush blacks a bit, warm highlights / teal shadows."""
    a = img.astype(np.float32) / 255
    a = np.clip((a - 0.5) * 1.12 + 0.47, 0, 1) ** 1.08
    lum = a.mean(axis=2, keepdims=True)
    a = a + (lum - 0.5) * np.array([0.05, 0.01, -0.05]) * 2   # warm highs, cool lows
    return np.clip(a * 255, 0, 255)

VIG = None
def vignette():
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
        VIG = np.clip(1 - 0.55 * np.clip(d - 0.45, 0, None) ** 1.4, 0.25, 1)[..., None].astype(np.float32)
        top = np.clip(1 - 0.45 * np.clip(1 - np.arange(H) / (H * 0.32), 0, 1), 0, 1)[:, None, None]  # darker top for captions
        VIG = VIG * top.astype(np.float32)
    return VIG

def camera(base, move, focus, t):
    e = ease(t); fx, fy = focus; bh, bw = base.shape[:2]
    if move == "pull": z = 1.16 - 0.14 * e
    elif move == "push": z = 1.02 + 0.14 * e
    else: z = 1.12
    cx, cy = 0.5 + (fx - 0.5) * (e if move == "push" else 1 - e if move == "pull" else 0.5), 0.5 + (fy - 0.5) * (e if move == "push" else 1 - e if move == "pull" else 0.5)
    d = 0.07 * (e - 0.5)
    if move == "pan_up": cy = 0.5 - d
    if move == "pan_down": cy = 0.5 + d
    if move == "pan_left": cx = 0.5 - d
    if move == "pan_right": cx = 0.5 + d
    if move == "drift": cx, cy, z = 0.5 + 0.03 * math.sin(2 * math.pi * t * 0.5), 0.5 + 0.02 * t, 1.08 + 0.04 * e
    cw, ch = bw / z, bh / z
    x0 = min(max(cx * bw - cw / 2, 0), bw - cw); y0 = min(max(cy * bh - ch / 2, 0), bh - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), M

def img2scr(M, base_shape, x, y):
    """glow points / label anchors are given as 0–1 of the IMAGE, so they stay glued to it while the camera moves."""
    bh, bw = base_shape[:2]; X, Y = x * bw, y * bh
    return (M[0, 0] * X + M[0, 2], M[1, 1] * Y + M[1, 2])

def polyline_upto(pts, frac):
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; L = sum(seg) or 1; target = L * frac; out = [pts[0]]; acc = 0
    for i, s in enumerate(seg):
        if acc + s >= target:
            r = (target - acc) / (s or 1); out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r)); return out, i
        out.append(pts[i + 1]); acc += s
    return out, len(pts) - 1

def draw_glow(fr, g, t, accent, tr):
    t0, t1 = g.get("t0", 0.1), g.get("t1", 0.7); frac = ease((t - t0) / max(0.01, t1 - t0))
    if t < t0: return fr
    pts = [tr(x, y) for x, y in g["points"]]; col = np.array(hexrgb(g.get("color", accent)), np.float32) / 255
    drawn, idx = polyline_upto(pts, frac); wdt = int(g.get("width", 7))
    lay = np.zeros((H // 2, W // 2), np.float32)
    p = np.int32([[x / 2, y / 2] for x, y in drawn])
    if len(p) > 1: cv2.polylines(lay, [p], False, 1.0, max(1, wdt // 2), cv2.LINE_AA)
    if g.get("nodes", True):
        for k, (x, y) in enumerate(pts):
            if k <= idx or frac >= 1: cv2.circle(lay, (int(x / 2), int(y / 2)), wdt + 3, 1.0, -1, cv2.LINE_AA)
    head = drawn[-1]
    if frac < 1: cv2.circle(lay, (int(head[0] / 2), int(head[1] / 2)), wdt + 2, 1.6, -1, cv2.LINE_AA)
    pulse = 0.85 + 0.15 * math.sin(t * 14)
    glow = cv2.GaussianBlur(lay, (0, 0), 14) * 2.2 + cv2.GaussianBlur(lay, (0, 0), 4) * 1.2 + lay * 0.9
    glow = cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * pulse
    core = cv2.resize(lay, (W, H))[..., None]
    return fr + glow * col * 255 * 0.9 + core * 255 * 0.55   # additive light + hot white core

def font(path, size, cache={}):
    k = (path, size)
    if k not in cache: cache[k] = ImageFont.truetype(path, size)
    return cache[k]

def draw_labels(ov, labels, t, accent, tr):
    d = ImageDraw.Draw(ov)
    for lb in labels:
        a = ease((t - lb.get("t0", 0.3)) / 0.12)
        if a <= 0: continue
        col = hexrgb(lb.get("color", "#ffffff")); x, y = lb["at"][0] * W, lb["at"][1] * H
        if lb.get("anchor"):
            ax, ay = tr(*lb["anchor"]); ex = ax + (x - ax) * a; ey = ay + (y - ay) * a
            d.line([(ax, ay), (ex, ey)], fill=(255, 255, 255, int(200 * a)), width=3)
            d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=col + (int(255 * a),))
        ft = font(F_SEMI, 34); tw = d.textlength(lb["text"], font=ft)
        d.text((x - tw / 2, y + 10), lb["text"], font=ft, fill=(255, 255, 255, int(235 * a)))
        if lb.get("value"):
            fv = font(F_BOLD, 96); vw = d.textlength(lb["value"], font=fv)
            d.text((x - vw / 2 + 3, y - 104 + 4), lb["value"], font=fv, fill=(0, 0, 0, int(120 * a)))
            d.text((x - vw / 2, y - 104 + 18 * (1 - a)), lb["value"], font=fv, fill=col + (int(255 * a),))

def chunk_words(text, max_words=3, max_chars=18):
    words = text.split(); chunks = []; cur = []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(cur + [w])) > max_chars): chunks.append(cur); cur = []
        cur.append(w)
        if w[-1] in ".,?!:;": chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks

def word_timeline(sc):
    """spread the scene's words over its time by character weight; returns list of chunks of (word, t_on)."""
    s, e = sc["start"], sc["end"]
    if sc.get("words"):   # exact TTS word timings [[word, t_on], ...] win over the estimate
        ws = sc["words"]; out = []; k = 0
        for ch in chunk_words(" ".join(w for w, _ in ws)):
            out.append([(w, float(ws[k + i][1])) for i, w in enumerate(ch)]); k += len(ch)
        return out
    words = sc.get("text", "").split()
    if not words: return []
    wts = [len(w) + 2 + (4 if w[-1] in ".,?!:;" else 0) for w in words]; tot = sum(wts); span = (e - s) * 0.94
    ons = []; acc = s + 0.05
    for w in wts: ons.append(acc); acc += span * w / tot
    out = []; k = 0
    for ch in chunk_words(sc["text"]):
        out.append([(w, ons[k + i]) for i, w in enumerate(ch)]); k += len(ch)
    return out

def norm(w): return "".join(c for c in w.lower() if c.isalnum() or c in "$%¢")

def draw_caption(ov, chunks, keys, tg, cy, accent, scene_end):
    d = ImageDraw.Draw(ov); cur = None
    for i, ch in enumerate(chunks):
        nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else scene_end
        if ch[0][1] <= tg < nxt: cur = ch
    if not cur: return
    fs = 70; fm, fb = font(F_MED, fs), font(F_BOLD, fs); sp = d.textlength(" ", font=fm)
    vis = [(w, on) for w, on in cur if tg >= on - 0.02]
    if not vis: return
    speaking = max(range(len(vis)), key=lambda i: vis[i][1])
    widths = [d.textlength(w, font=fb if (i == speaking or norm(w) in keys) else fm) for i, (w, _) in enumerate(cur)]
    total = sum(widths) + sp * (len(cur) - 1)
    lines = [list(range(len(cur)))]
    if total > W * 0.82 and len(cur) > 1: lines = [list(range(len(cur) - 1)), [len(cur) - 1]]
    y0 = cy * H - (len(lines) * fs * 1.25) / 2
    for li, idxs in enumerate(lines):
        lw = sum(widths[i] for i in idxs) + sp * (len(idxs) - 1); x = (W - lw) / 2; y = y0 + li * fs * 1.25
        for i in idxs:
            if i >= len(vis): x += widths[i] + sp; continue
            w, on = vis[i]; a = ease((tg - on) / 0.12); key = norm(w) in keys; bold = key or i == speaking
            f = fb if bold else fm; dy = 10 * (1 - a)
            col = (255, 255, 255) if bold else (165, 165, 170)
            if key:
                pad = 14; bx = [x - pad, y - 4 + dy, x + widths[i] + pad, y + fs * 1.12 + dy]
                d.rectangle(bx, outline=(255, 255, 255, int(230 * a)), width=2, fill=(255, 255, 255, int(28 * a)))
                for hx, hy in [(bx[0], bx[1]), (bx[2], bx[1]), (bx[0], bx[3]), (bx[2], bx[3])]:
                    d.rectangle([hx - 5, hy - 5, hx + 5, hy + 5], fill=hexrgb(accent) + (int(255 * a),))
            d.text((x + 2, y + dy + 3), w, font=f, fill=(0, 0, 0, int(110 * a)))
            d.text((x, y + dy), w, font=f, fill=col + (int(255 * a),))
            x += widths[i] + sp

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    spec = json.load(open(sys.argv[1])); out = sys.argv[2]
    preview = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")] if "--preview" in sys.argv else None
    D = spec.get("duration") or dur(spec["audio"]); accent = spec.get("accent", "#ffc83d"); cy = spec.get("caption_y", 0.17)
    scenes = spec["scenes"]; rng = np.random.default_rng(7)
    for sc in scenes:
        im = Image.open(sc["image"]).convert("RGB")
        sc["_base"] = grade(np.asarray(cover(im, int(W * 1.18), int(H * 1.18))))
        sc["_chunks"] = word_timeline(sc); sc["_keys"] = {norm(k) for k in sc.get("keys", [])}
        n = sc.get("particles", 0)
        sc["_parts"] = rng.uniform([0, 0, 3, 0.12], [W, H, 12, 0.45], size=(n, 4)) if n else None
    vig = vignette(); XF = 0.18
    def frame(tg):
        si = max(i for i, sc in enumerate(scenes) if sc["start"] <= tg or i == 0); sc = scenes[si]
        def render(sc, tg):
            t = (tg - sc["start"]) / max(0.01, sc["end"] - sc["start"])
            fr, M = camera(sc["_base"], sc.get("move", "push"), sc.get("focus", [0.5, 0.5]), t)
            tr = lambda x, y: img2scr(M, sc["_base"].shape, x, y); sc["_tr"] = tr
            for g in sc.get("glow", []): fr = draw_glow(fr, g, t, accent, tr)
            if sc["_parts"] is not None:
                ov = np.zeros((H // 4, W // 4), np.float32)
                for px, py, r, al in sc["_parts"]:
                    cv2.circle(ov, (int(px / 4), int(((py - 70 * t * r / 6) % H) / 4)), max(1, int(r / 4)), float(al), -1)
                fr = fr + 160 * cv2.resize(cv2.GaussianBlur(ov, (0, 0), 1.5), (W, H))[..., None] * np.array([1, 0.85, 0.6], np.float32)
            return fr, t
        fr, t = render(sc, tg)
        if si > 0 and tg - sc["start"] < XF:   # short dissolve from the previous scene
            pv, _ = render(scenes[si - 1], tg); m = ease((tg - sc["start"]) / XF); fr = pv * (1 - m) + fr * m
        fr = fr * vig + rng.normal(0, 4.5, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_labels(ov, sc.get("labels", []), t, accent, sc["_tr"])
        draw_caption(ov, sc["_chunks"], sc["_keys"], tg, cy, accent, sc["end"])
        d = ImageDraw.Draw(ov)
        if spec.get("brand"):
            fbt = font(F_SEMI, 26); bw = d.textlength(spec["brand"], font=fbt)
            d.text(((W - bw) / 2, 92), spec["brand"], font=fbt, fill=(255, 255, 255, 120))
        if sc.get("source"):
            fs_ = font(F_MED, 28); sw = d.textlength(sc["source"], font=fs_)
            d.text(((W - sw) / 2, H - 300), sc["source"], font=fs_, fill=(225, 225, 225, 170))
        o = np.asarray(ov).astype(np.float32); al = o[..., 3:4] / 255
        fr = np.clip(fr, 0, 255) * (1 - al) + o[..., :3] * al
        return np.clip(fr, 0, 255).astype(np.uint8)
    if preview:
        for tg in preview: Image.fromarray(frame(tg)).save(f"{out.rsplit('.', 1)[0]}_{tg:05.2f}.png"); print("still", tg)
        return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", spec["audio"], "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "22", "-maxrate", "7M", "-bufsize", "14M",
                           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{D:.3f}", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for i in range(int(round(D * FPS))):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("wrote", out, f"{D:.2f}s")

if __name__ == "__main__":
    main()
