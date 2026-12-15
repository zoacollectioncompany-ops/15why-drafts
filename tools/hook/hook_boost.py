#!/usr/bin/env python3
"""hook_boost.py — make the first 5 seconds of a finished Short move.

Usage:
  python3 tools/hook/hook_boost.py IN.mp4 OUT.mp4 [--beat 1.2] [--headline "LINE 1|LINE 2"]
                                    [--hl-until 3.5] [--no-sfx] [--sfx-db -9]

What it does (ILK 5 SANIYE standard, HOOK_STANDARD.md):
  * 0.00-0.45 s  snap-in: the frame starts zoomed in (1.2x) and eases out fast,
                 so frame 0 is already moving.
  * every BEAT s until ~5 s: a "jump zoom" (punch-in / punch-out + small
                 sideways shift) that reads as a camera cut on a still scene.
  * after 5 s    back to the original framing; nothing else changes.
  * SFX          a whoosh on 0.00 and a short hit on every beat, mixed under
                 the voice (default -9 dB), so the sound also "starts" at 0.
  * --headline   optional big top title for 0..HL_UNTIL s (for renders that
                 have no frame-0 title, e.g. Truetoon). "|" splits lines; the
                 last line is yellow.
  * --gentle     1.1x snap-in and 1.07x punches without sideways shift, for
                 renders whose title is already ~90 % wide (15 WHY quiz layout).
Video is re-encoded once (libx264 crf 18, 30 fps kept), audio AAC 192k.
Run tools/hook/hook_check.py on OUT afterwards; it must PASS.
"""
import argparse, os, subprocess, tempfile

FONT = next((f for f in ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
                         "/usr/share/fonts/opentype/inter/Inter-Black.otf"] if os.path.exists(f)), None)

# zoom level and x-shift (px, at 1080 width) per beat segment after the snap-in
LEVELS = [(1.07, 0), (1.14, -36), (1.02, 30), (1.11, 32), (1.0, 0)]
# --gentle: for renders whose top title already fills ~90 % of the width (15 WHY quiz layout)
GENTLE = [(1.0, 0), (1.07, 0), (1.0, 0), (1.07, 0), (1.0, 0)]


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", path], capture_output=True, text=True, check=True).stdout.split()
    return int(out[0]), int(out[1]), float(out[2])


def piecewise(beat, snap=0.45, start_zoom=1.2, levels=None):
    global LEVELS
    LEVELS = levels or LEVELS
    """ffmpeg expressions z(t), dx(t) built from nested if()s."""
    z0, _ = LEVELS[0]
    # snap-in: ease-out cubic from start_zoom to z0
    snap_z = f"({z0}+({start_zoom}-{z0})*pow(1-t/{snap},3))"
    z_expr, x_expr = "1", "0"
    edges = [beat * (i + 1) for i in range(len(LEVELS) - 1)]  # segment starts for LEVELS[1:]
    # later edges wrap earlier ones, so the latest matching edge wins
    for (lvl, dx), t0 in zip(LEVELS[1:], edges):
        z_expr = f"if(gte(t,{t0:.3f}),{lvl}+0.012*(t-{t0:.3f}),{z_expr})"
        x_expr = f"if(gte(t,{t0:.3f}),{dx},{x_expr})"
    z_expr = f"if(lt(t,{snap}),{snap_z},if(lt(t,{edges[0]:.3f}),{z0}+0.012*(t-{snap}),{z_expr}))"
    x_expr = f"if(lt(t,{edges[0]:.3f}),{LEVELS[0][1]},{x_expr})"
    # after the last edge the level is 1.0 -> force exactly 1 (no drift) to keep the rest untouched
    last = edges[-1]
    z_expr = f"if(gte(t,{last:.3f}),1,{z_expr})"
    return z_expr, x_expr, edges


def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def build(inp, out, beat, headline, hl_until, sfx, sfx_db, gentle=False):
    W, H, dur = probe(inp)
    z, dx, edges = piecewise(beat, start_zoom=1.1 if gentle else 1.2, levels=GENTLE if gentle else None)
    vf = (f"scale=w='2*trunc({W}*({z})/2)':h='2*trunc({H}*({z})/2)':eval=frame:flags=bicubic,"
          f"crop={W}:{H}:x='max(0,min(iw-{W},(iw-{W})/2+({dx})*iw/{W}))':y='(ih-{H})/2'")
    if headline and FONT:
        lines = [l.strip() for l in headline.split("|") if l.strip()]
        fs = int(W * 0.098)
        y0 = int(H * 0.13)
        for i, line in enumerate(lines):
            col = "#FFD23F" if (i == len(lines) - 1 and len(lines) > 1) else "white"
            vf += (f",drawtext=fontfile='{FONT}':text='{esc(line.upper())}':fontsize={fs}:fontcolor={col}:"
                   f"borderw=10:bordercolor=black@0.95:x=(w-text_w)/2:y={y0 + i * int(fs * 1.12)}:"
                   f"enable='lt(t,{hl_until})'")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", inp]
    if sfx:
        hits = [0.0] + edges
        parts, labels = [], []
        sr = 48000
        # whoosh at 0: pink noise, band-limited, fast swell
        parts.append(f"anoisesrc=color=pink:sample_rate={sr}:duration=0.5:amplitude=0.9,highpass=f=600,lowpass=f=7000,"
                     f"afade=t=in:d=0.04,afade=t=out:st=0.12:d=0.38,volume={sfx_db}dB[s0]")
        labels.append("[s0]")
        for i, t in enumerate(hits[1:], 1):
            ms = int(t * 1000)
            parts.append(f"aevalsrc='0.8*sin(2*PI*(90+260*exp(-t*28))*t)*exp(-t*16)+0.25*(random(0)*2-1)*exp(-t*60)':"
                         f"s={sr}:d=0.32,highpass=f=120,volume={sfx_db}dB,adelay={ms}|{ms}[s{i}]")
            labels.append(f"[s{i}]")
        fc = ";".join(parts) + ";" + "".join(labels) + \
            f"amix=inputs={len(labels)}:normalize=0:duration=longest,aformat=channel_layouts=stereo[sfx];" + \
            f"[0:a]aformat=channel_layouts=stereo:sample_rates={sr}[va];[va][sfx]amix=inputs=2:normalize=0:duration=first[a]"
        fc = f"[0:v]{vf}[v];" + fc
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-vf", vf, "-map", "0:v", "-map", "0:a?", "-c:a", "copy"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-r", "30", "-movflags", "+faststart"]
    if sfx:
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    cmd += [out]
    subprocess.run(cmd, check=True)
    return edges


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--beat", type=float, default=1.2, help="seconds between jump zooms (1.0-1.4)")
    ap.add_argument("--headline", default=None)
    ap.add_argument("--hl-until", type=float, default=3.5)
    ap.add_argument("--no-sfx", action="store_true")
    ap.add_argument("--sfx-db", type=float, default=-9.0)
    ap.add_argument("--gentle", action="store_true", help="smaller zooms, no sideways shift (wide titles)")
    a = ap.parse_args()
    e = build(a.inp, a.out, a.beat, a.headline, a.hl_until, not a.no_sfx, a.sfx_db, a.gentle)
    print("ok", a.out, "beats at", [0.0] + [round(x, 2) for x in e])
