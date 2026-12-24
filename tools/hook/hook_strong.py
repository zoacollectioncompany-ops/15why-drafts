#!/usr/bin/env python3
"""hook_strong.py — loud, clearly visible first-5-seconds treatment (hook v2).

Usage:
  python3 tools/hook/hook_strong.py IN.mp4 OUT.mp4 [--headline "LINE 1|LINE 2"] [--gentle]
                                     [--beat 1.0] [--window 5] [--sfx-db -5]

Why: hook_boost.py (v1) zooms 7-14 %, which reads as "no change" on a phone.
This version is built to be seen:
  * frame 0      clean and fully readable (it is the feed thumbnail): no flash, only a
                 small 1.06x zoom that settles in 0.35 s
  * every BEAT   whip-pan cut: the frame flies sideways with motion blur,
                 lands on a new framing (wide / tight 1.4x alternating), camera
                 shake and an RGB split on impact, a light flash on every 2nd cut
  * whole 0-5 s  slow push-in on each shot so nothing ever stands still
  * SFX          whoosh into every cut + hit on landing (default -5 dB, clearly
                 audible under the voice)
  * --headline   title drawn AFTER the camera moves, so it never gets cropped
                 and it settles in (scale 1.05 -> 1.0) without touching the edges
  * tight shots  also tilt down to the characters so a burned-in top title
                 leaves the frame cleanly instead of being half cut
  * --gentle     15 WHY quiz layout: tight 1.12x, no tilt, smaller whips
After WINDOW seconds the video is untouched. Only numpy + Pillow + ffmpeg.
Check with tools/hook/hook_check.py (must PASS).
"""
import argparse, os, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = next((f for f in ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
                         "/usr/share/fonts/opentype/inter/Inter-Black.otf"] if os.path.exists(f)), None)
FPS = 30


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-show_entries", "format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    return j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"])


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def camera(t, beat, gentle):
    """zoom, x-offset (fraction of W), whip amount (-1..1), shake amp (px), flash (0..1), rgb (px)"""
    tight = 1.12 if gentle else 1.4
    wide = 1.0 if gentle else 1.06
    whip_max = 0.18 if gentle else 0.32
    shot = int(t // beat)
    ts = t - shot * beat
    base = wide if shot % 2 == 0 else tight
    z = base * (1 + 0.035 * ts / beat)                       # slow push-in, never static
    if shot == 0:                                             # frame 0 is the thumbnail: keep it whole
        z = max(z, 1.0 + 0.06 * (1 - ease_out(ts / 0.35)))
    flash = 0.0
    whip, shake, rgb = 0.0, 0.0, 0
    d = 1 if shot % 2 == 0 else -1
    # whip out over the last 0.12 s of a shot, whip in over the first 0.12 s of the next
    if shot >= 1 and ts < 0.12:
        whip = -d * whip_max * (1 - ts / 0.12)
        shake = (10 if gentle else 22) * (1 - ts / 0.3)
        rgb = 0 if gentle else 9
        if shot % 2 == 0 and ts < 0.1:
            flash = max(flash, 0.35 * (1 - ts / 0.1))
    elif 0.12 <= ts < 0.3 and shot >= 1:
        shake = (10 if gentle else 22) * (1 - ts / 0.3)
    if beat - ts < 0.12:
        whip = (-d) * whip_max * ((0.12 - (beat - ts)) / 0.12)
    # tight shots frame the characters: push the top title fully out instead of half-cutting it
    yshift = 0.0 if (gentle or shot % 2 == 0) else 0.17
    return z, whip, shake, flash, rgb, yshift


def transform(img, W, H, z, xoff_px, yoff_px):
    # source rect of size W/z x H/z centred (+ offsets), scaled to W x H
    sw, sh = W / z, H / z
    cx = W / 2 - xoff_px / z
    cy = H / 2 - yoff_px / z
    if z >= 1:  # keep the source rect inside the frame (no black edges), except during whips
        cy = min(max(cy, sh / 2), H - sh / 2)
    x0, y0 = cx - sw / 2, cy - sh / 2
    a = 1 / z
    return img.transform((W, H), Image.AFFINE, (a, 0, x0, 0, a, y0), resample=Image.BICUBIC, fillcolor=(0, 0, 0))


def motion_blur_h(arr, length):
    if length < 3:
        return arr
    taps = min(int(length), 60)
    acc = np.zeros(arr.shape, np.uint32)
    for k in range(taps):
        acc += np.roll(arr, k - taps // 2, axis=1)
    return (acc // taps).astype(np.uint8)


def headline_layer(W, H, text):
    lines = [l.strip().upper() for l in text.split("|") if l.strip()]
    size = int(W * 0.105)
    f = ImageFont.truetype(FONT, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    while max(tmp.textlength(l, font=f) for l in lines) > W * 0.86 and size > 50:
        size -= 4; f = ImageFont.truetype(FONT, size)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = int(H * 0.11)
    for i, l in enumerate(lines):
        col = (255, 210, 63, 255) if (i == len(lines) - 1 and len(lines) > 1) else (255, 255, 255, 255)
        d.text((W / 2, y), l, font=f, fill=col, anchor="mt", stroke_width=12, stroke_fill=(10, 8, 14, 255))
        y += int(size * 1.12)
    return layer


def sfx_track(path_wav, hits, whooshes, dur, sr=48000, db=-5.0):
    n = int(dur * sr)
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(7)
    g = 10 ** (db / 20)

    def add(sig, t):
        i = int(t * sr)
        j = min(n, i + len(sig))
        if i < n and j > i:
            out[i:j] += sig[: j - i]

    # whoosh: band-passed noise with a rising-then-falling envelope (0.28 s)
    L = int(0.28 * sr)
    noise = rng.standard_normal(L).astype(np.float32)
    k = np.ones(24, np.float32) / 24
    noise = noise - np.convolve(noise, k, mode="same")       # crude high-pass
    env = np.sin(np.linspace(0, np.pi, L)) ** 2
    whoosh = 0.55 * noise * env
    # hit: pitch-dropping thump + click (0.3 s)
    tt = np.arange(int(0.3 * sr)) / sr
    hit = 0.9 * np.sin(2 * np.pi * (70 + 300 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 13)
    hit += 0.35 * rng.standard_normal(len(tt)) * np.exp(-tt * 70)
    for t in whooshes:
        add(whoosh, max(0.0, t))
    for t in hits:
        add(hit.astype(np.float32), t)
    out *= g
    stereo = np.stack([out, out], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(path_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


def build(inp, out, headline=None, gentle=False, beat=1.0, window=5.0, sfx_db=-5.0, hl_until=3.5):
    W, H, dur = probe(inp)
    window = min(window, dur)
    nfr = int(round(window * FPS))
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-t", f"{window}", "-i", inp, "-vf", f"fps={FPS}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)[:nfr]
    hl = headline_layer(W, H, headline) if (headline and FONT) else None
    rng = np.random.default_rng(3)
    work = os.path.splitext(out)[0] + "_hookwork"
    os.makedirs(work, exist_ok=True)
    head = os.path.join(work, "head.mp4")
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "17", "-pix_fmt", "yuv420p", head], stdin=subprocess.PIPE)
    for i, fr in enumerate(frames):
        t = i / FPS
        z, whip, shake, flash, rgb, ysh = camera(t, beat, gentle)
        sx = (rng.uniform(-1, 1) * shake) if shake > 0.5 else 0.0
        sy = (rng.uniform(-1, 1) * shake) if shake > 0.5 else 0.0
        img = transform(Image.fromarray(fr), W, H, z, whip * W + sx, sy - ysh * H * z)
        arr = np.asarray(img)
        if abs(whip) > 0.01:
            arr = motion_blur_h(arr, abs(whip) * W * 0.35)
        if rgb:
            arr = arr.copy()
            arr[..., 0] = np.roll(arr[..., 0], rgb, axis=1)
            arr[..., 2] = np.roll(arr[..., 2], -rgb, axis=1)
        if flash > 0.01:
            arr = (arr.astype(np.uint16) + ((255 - arr.astype(np.uint16)) * flash)).astype(np.uint8)
        if hl is not None and t < hl_until:
            s = 1.0 + 0.05 * (1 - ease_out(t / 0.25))
            layer = hl if s <= 1.001 else hl.resize((int(W * s), int(H * s)), Image.BICUBIC).crop(
                (int((W * s - W) / 2), int((H * s - H) * 0.11), int((W * s - W) / 2) + W, int((H * s - H) * 0.11) + H))
            base = Image.fromarray(arr).convert("RGBA")
            base.alpha_composite(layer)
            arr = np.asarray(base.convert("RGB"))
        enc.stdin.write(np.ascontiguousarray(arr).tobytes())
    enc.stdin.close(); enc.wait()
    beats = [beat * k for k in range(1, int(window / beat) + 1) if beat * k < window - 0.05]
    wav = os.path.join(work, "sfx.wav")
    sfx_track(wav, [0.0] + beats, [b - 0.2 for b in beats], dur, db=sfx_db)
    fc = (f"[1:v]trim=start={nfr / FPS},setpts=PTS-STARTPTS,fps={FPS}[rest];[0:v][rest]concat=n=2:v=1:a=0[v];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo[va];[2:a]aformat=sample_rates=48000:channel_layouts=stereo[sx];"
          f"[va][sx]amix=inputs=2:normalize=0:duration=first[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", head, "-i", inp, "-i", wav, "-filter_complex", fc,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    out], check=True)
    for f in (head, wav):
        os.remove(f)
    os.rmdir(work)
    return [0.0] + beats


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--headline")
    ap.add_argument("--gentle", action="store_true")
    ap.add_argument("--beat", type=float, default=1.0)
    ap.add_argument("--window", type=float, default=5.0)
    ap.add_argument("--sfx-db", type=float, default=-5.0)
    ap.add_argument("--hl-until", type=float, default=3.5)
    a = ap.parse_args()
    b = build(a.inp, a.out, a.headline, a.gentle, a.beat, a.window, a.sfx_db, a.hl_until)
    print("ok", a.out, "cuts at", [round(x, 2) for x in b])
