#!/usr/bin/env python3
"""MOTION STILL — turn a still (Canva AI image, real photo, archival picture) into a moving 9:16 shot.
No still ever sits frozen on screen: every shot has camera motion + depth + light.

  python3 tools/visual/motion_still.py IN.jpg OUT.mp4 --seconds 2.6 --mode push|pan|card|tilt3d
         [--from 0.5,0.45] [--to 0.5,0.55] [--grain 0.04] [--sweep] [--particles 40] [--seed 3]

Modes
  push    slow dolly-in (1.00→1.14) with ease, toward --to point (default centre). Best for Canva 3D-style heroes.
  pan     drift from --from to --to at 1.12 zoom (wide or tall images, landscapes, crowds).
  card    the image as a floating "photo card" (white border, soft shadow) over a blurred, darkened copy of
          itself; card rises in, slow push. Best for REAL / archival photos (Truetoon history, 15 WHY real-world proof).
  tilt3d  card with a real perspective tilt that swings (≈±10°) = 3D feel from a flat photo.
Extras: --sweep adds a soft light sweep across the frame; --particles N adds floating bokeh dust (depth cue);
grain + vignette are always on lightly. Output: 1080x1920, 30 fps, H.264, no audio (audio comes from the main video).
"""
import argparse, math, subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import cv2

W, H, FPS = 1080, 1920, 30

def ease(t): return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, t)))

def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))

def crop_zoom(arr, z, cx, cy):
    h, w = arr.shape[:2]; cw, ch = w / z, h / z
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def vignette():
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1 - 0.28 * np.clip(d - 0.55, 0, None) ** 1.5, 0, 1)[..., None].astype(np.float32)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--seconds", type=float, default=2.6); ap.add_argument("--mode", default="push")
    ap.add_argument("--from", dest="frm", default="0.5,0.5"); ap.add_argument("--to", default="0.5,0.5")
    ap.add_argument("--grain", type=float, default=0.02); ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--particles", type=int, default=0); ap.add_argument("--seed", type=int, default=3)
    a = ap.parse_args(); rng = np.random.default_rng(a.seed)
    n = int(round(a.seconds * FPS)); fx, fy = map(float, a.frm.split(",")); tx, ty = map(float, a.to.split(","))
    src = Image.open(a.inp).convert("RGB")
    vig = vignette()
    card_mode = a.mode in ("card", "tilt3d")
    if card_mode:
        bg = np.asarray(cover(src, W, H).filter(ImageFilter.GaussianBlur(38))).astype(np.float32) * 0.6
        cw = 1000; ch = int(cw * src.height / src.width)
        if ch > 1250: ch = 1250; cw = int(ch * src.width / src.height)
        card = Image.new("RGB", (cw + 36, ch + 36), "white"); card.paste(src.resize((cw, ch), Image.LANCZOS), (18, 18))
        card = np.asarray(card).astype(np.float32)
        shadow = Image.new("L", (W, H), 0); ImageDraw.Draw(shadow).rectangle(
            [(W - card.shape[1]) // 2 + 16, (H - card.shape[0]) // 2 + 34, (W + card.shape[1]) // 2 + 16, (H + card.shape[0]) // 2 + 34], fill=170)
        shadow = np.asarray(shadow.filter(ImageFilter.GaussianBlur(28))).astype(np.float32)[..., None] / 255
    else:
        base = np.asarray(cover(src, int(W * 1.0), int(H * 1.0))).astype(np.float32)
    parts = rng.uniform([0, 0, 4, 0.15], [W, H, 18, 0.55], size=(a.particles, 4)) if a.particles else None
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / max(1, n - 1); e = ease(t)
        if not card_mode:
            if a.mode == "pan": z, cx, cy = 1.12, fx + (tx - fx) * e, fy + (ty - fy) * e
            else: z, cx, cy = 1.0 + 0.14 * e, 0.5 + (tx - 0.5) * e, 0.5 + (ty - 0.5) * e
            fr = crop_zoom(base, z, cx, cy)
        else:
            fr = crop_zoom(bg, 1.05 + 0.05 * e, 0.5, 0.5)
            rise = 1 - ease(min(1, t / 0.25)); s = 0.94 + 0.08 * e
            hh, ww = card.shape[:2]; cxp, cyp = W / 2, H / 2 + 90 * rise
            if a.mode == "tilt3d":
                ang = math.radians(10 * math.sin(math.pi * (t - 0.5))); k = 0.18 * math.sin(ang)
                dx = ww * s / 2; dy = hh * s / 2
                dst = np.float32([[cxp - dx * (1 - k), cyp - dy * (1 + k)], [cxp + dx * (1 + k), cyp - dy * (1 - k)],
                                  [cxp + dx * (1 + k), cyp + dy * (1 - k)], [cxp - dx * (1 - k), cyp + dy * (1 + k)]])
            else:
                dx = ww * s / 2; dy = hh * s / 2
                dst = np.float32([[cxp - dx, cyp - dy], [cxp + dx, cyp - dy], [cxp + dx, cyp + dy], [cxp - dx, cyp + dy]])
            M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), dst)
            warped = cv2.warpPerspective(card, M, (W, H), flags=cv2.INTER_CUBIC)
            mask = cv2.warpPerspective(np.ones((hh, ww), np.float32), M, (W, H))[..., None]
            sh = np.roll(shadow, int(90 * rise), axis=0)
            fr = fr * (1 - 0.6 * sh); fr = fr * (1 - mask) + warped * mask
        if a.sweep:
            x0 = -0.4 * W + 1.8 * W * e; y, x = np.mgrid[0:H:8, 0:W:8]
            band = np.exp(-((x + 0.35 * y - x0) / 120.0) ** 2).astype(np.float32)
            fr = fr + 55 * cv2.resize(band, (W, H))[..., None]
        if parts is not None:
            ov = np.zeros((H, W), np.float32)
            for px, py, r, al in parts:
                yy = (py - 60 * t * (r / 10)) % H; cv2.circle(ov, (int(px), int(yy)), int(r), al, -1)
            ov = cv2.GaussianBlur(ov, (0, 0), 6); fr = fr + 140 * ov[..., None]
        fr = fr * vig + rng.normal(0, 255 * a.grain, (H, W, 1)).astype(np.float32)
        ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print("wrote", a.out, a.seconds, "s")

if __name__ == "__main__":
    main()
