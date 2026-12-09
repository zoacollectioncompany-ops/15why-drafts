#!/usr/bin/env python3
"""SPLICE — drop 3D / photo / AI-image shots into a finished channel video without touching its audio.

  python3 tools/visual/splice.py MAIN.mp4 inserts.json OUT.mp4 [--grade]

inserts.json:
[
  {"start": 4.2, "end": 6.8, "clip": "shots/hero3d.mp4",
   "caption": [[4.2, 5.4, "YOUR POPCORN"], [5.4, 6.8, "COSTS 18¢", "#ffc83d"]],   # [t0, t1, text, optional colour] or one string
   "caption_y": 300,             # px from top (MM/15 WHY top captions ≈ 260–340, Truetoon bottom ≈ 1480)
   "source": "U.S. DOE, 2015",   # small pill at the bottom when the shot shows a number (accuracy rule)
   "flash": true}                # 3-frame white flash at entry (default true)
]
Rules: put inserts on scene boundaries the renderer reports (start of a scene → end of that scene), never on
t = 0 (frame 0 must stay the channel's hook frame), keep each insert 1.6–3.4 s, and caption it with the words
the narrator says in that range (key word in --accent colour). The clip is stretched/trimmed to fit.
--grade adds a light finishing pass to the whole video (contrast, saturation, vignette, fine grain).
"""
import json, os, subprocess, sys, tempfile

FONT = next((f for f in ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/opentype/inter/Inter-Black.otf",
                         os.path.expanduser("~/.fonts/Poppins-ExtraBold.ttf")] if os.path.exists(f)), None)
FONT_SMALL = next((f for f in ["/usr/share/fonts/opentype/inter/Inter-Bold.otf"] if os.path.exists(f)), FONT)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())

def esc(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%").replace(",", "\\,")

def main():
    if len(sys.argv) < 4: sys.exit(__doc__)
    main_v, ins_f, out = sys.argv[1:4]; grade = "--grade" in sys.argv
    inserts = json.load(open(ins_f)); D = dur(main_v)
    tmp = tempfile.mkdtemp(); args = ["ffmpeg", "-v", "error", "-y", "-i", main_v]; fc = []; last = "[0:v]"
    for k, it in enumerate(inserts):
        s, e = float(it["start"]), min(float(it["end"]), D)
        assert s >= 0.5, "insert may not cover frame 0 (hook frame)"
        cd = dur(it["clip"]); args += ["-i", it["clip"]]
        fc.append(f"[{k+1}:v]scale=1080:1920,setsar=1,fps=30,setpts=(PTS-STARTPTS)*{(e-s)/cd:.5f}+{s}/TB[c{k}]")
        fc.append(f"{last}[c{k}]overlay=0:0:eof_action=pass:enable='between(t,{s},{e})'[o{k}]"); last = f"[o{k}]"
        chain = []
        if it.get("flash", True):
            chain.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,{s},{s+0.1})'")
        caps = it.get("caption") or []
        if isinstance(caps, str): caps = [[s, e, caps]]
        y = it.get("caption_y", 300)
        for cap in caps:
            c0, c1, txt = cap[:3]; color = cap[3] if len(cap) > 3 else it.get("color", "white")
            if not FONT: continue
            words = txt.upper().split(); lines = [" ".join(words)]
            if len(lines[0]) > 15 and len(words) > 1:   # balance into two lines
                best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
                lines = [" ".join(words[:best]), " ".join(words[best:])]
            fs = min(96, int(1500 / max(len(l) for l in lines)))
            for li, line in enumerate(lines):
                chain.append(f"drawtext=fontfile='{FONT}':text='{esc(line)}':fontsize={fs}:fontcolor={color}:"
                             f"borderw={max(6, fs // 10)}:bordercolor=black@0.85:shadowx=0:shadowy=8:shadowcolor=black@0.5:"
                             f"x=(w-text_w)/2:y={y + li * int(fs * 1.12)}:enable='between(t,{c0},{c1})'")
        if it.get("source") and FONT_SMALL:
            chain.append(f"drawtext=fontfile='{FONT_SMALL}':text='{esc(it['source'])}':fontsize=30:fontcolor=white:box=1:boxcolor=black@0.55:"
                         f"boxborderw=14:x=(w-text_w)/2:y=h-330:enable='between(t,{s},{e})'")
        if chain:
            fc.append(f"{last}{','.join(chain)}[t{k}]"); last = f"[t{k}]"
    if grade:
        fc.append(f"{last}eq=contrast=1.05:saturation=1.12,vignette=angle=PI/5:mode=forward,noise=alls=4:allf=t[g]"); last = "[g]"
    args += ["-filter_complex", ";".join(fc), "-map", last, "-map", "0:a?", "-c:v", "libx264", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-preset", "medium",
             "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-movflags", "+faststart", out]
    subprocess.run(args, check=True); print("wrote", out)

if __name__ == "__main__":
    main()
