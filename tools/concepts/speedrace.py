#!/usr/bin/env python3
"""SPEED RACE concept: racers run a 100 m race at their real top speed, in real time.

  python3 tools/concepts/speedrace.py toon/concepts/episodes/<ID>.json <out_dir>     (ONLY=0.5,4,9 for stills)

Episode JSON:
{
 "id": "CON_20261223_1_speedrace-animals",
 "hook_lines": ["100 M RACE", "WHO WINS?"],             # 2nd line yellow
 "distance_m": 100,
 "racers": [ {"name": "CHEETAH", "emoji": "🐆", "kmh": 104, "source": "<url>"}, ... ],   # 5-8 racers, real top speeds
 "max_race_s": 11,                                      # clock stops here; slower racers show the metres they made
 "yt_title": "...", "hook": "...", "cta_line": "...", "search": "...", "hashtags": ["animals", "speed"], "tags": [...]
}
Racer icons: Noto Color Emoji (SIL Open Font License). Each racer moves at a constant real top speed
(a simplification: real runners accelerate and cannot hold top speed); the description says so.
"""
import json, math, os, pathlib, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FONT = str(ROOT / "tools/evolution/fonts/Oswald-Bold.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
W, H, FPS = 1080, 1920, 30
BEAT = 60 / 160
YEL = (255, 214, 10)
LANE_C = [(37, 99, 235), (220, 38, 38), (22, 163, 74), (147, 51, 234), (234, 88, 12), (8, 145, 178), (219, 39, 119), (101, 163, 13)]
_f = {}


def font(sz):
    sz = int(sz)
    if sz not in _f:
        _f[sz] = ImageFont.truetype(FONT, sz)
    return _f[sz]


def text(d, xy, s, sz, fill=(255, 255, 255), anchor="mm"):
    d.text(xy, s, font=font(sz), fill=fill, anchor=anchor, stroke_width=max(2, int(sz * 0.09)), stroke_fill=(0, 0, 0))


def fit(s, sz, maxw):
    while font(sz).getlength(s) > maxw and sz > 20:
        sz -= 2
    return sz


def icon(ch, size):
    f = ImageFont.truetype(EMOJI, 109); im = Image.new("RGBA", (160, 160)); d = ImageDraw.Draw(im)
    d.text((80, 80), ch, font=f, embedded_color=True, anchor="mm"); im = im.crop(im.getbbox())
    k = size / max(im.size); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT)  # Noto animals face left; racers run right


def ease_out(t):
    t = min(1, max(0, t)); return 1 - (1 - t) ** 3


G = {}


def init(s):
    global G
    G = s


def frame(i):
    S = G; t = i / FPS; im = S["bg"].copy(); d = ImageDraw.Draw(im)
    rs = S["racers"]; n = len(rs); x0, x1 = S["x0"], S["x1"]; go = S["go"]
    rt = max(0.0, min(t - go, S["max_race"]))  # race clock
    order = sorted(range(n), key=lambda k: rs[k]["finish"])
    for k, r in enumerate(rs):
        y = S["lane_y"][k]
        dist = min(S["dist"], r["ms"] * rt)
        bob = 0 if rt <= 0 or dist >= S["dist"] else abs(math.sin(t * (6 + r["ms"] * 0.25))) * 10
        if t < go:
            bob = abs(math.sin(t * 2 * math.pi / (2 * BEAT))) * 8
        x = x0 + (x1 - x0) * dist / S["dist"]
        ic = S["icons"][k]; im.paste(ic, (int(x - ic.width), int(y - ic.height / 2 - bob)), ic)
        text(d, (40, y - S["lane_h"] / 2 + 26), r["name"], 34, anchor="lm")
        if r["finish"] <= rt + 1e-6:
            rank = order.index(k) + 1
            lab = f"#{rank}  {r['finish']:.2f}s"
            text(d, (x1 - 10, y - S["lane_h"] / 2 + 26), lab, 38, fill=YEL if rank == 1 else (255, 255, 255), anchor="rm")
        elif t >= S["t_end"]:
            text(d, (x1 - 10, y - S["lane_h"] / 2 + 26), f"ONLY {dist:.1f} M", 36, fill=(255, 140, 140), anchor="rm")
    # clock
    if t >= go - 0.01:
        text(d, (W / 2, 1800), f"{rt:05.2f} s", 96, fill=(255, 255, 255))
    # captions
    if t < go:
        cd = 3 - int(t / (go / 3)) if t > 0.05 else 3
        a = S["hook"]
        text(d, (W / 2, 190), a[0], fit(a[0], 120, 980)); text(d, (W / 2, 320), a[1], fit(a[1], 120, 980), fill=YEL)
        loc = t % (go / 3) / (go / 3); sz = 230 * (1.3 - 0.3 * ease_out(loc * 3))
        text(d, (W / 2, 1790), str(cd), sz, fill=YEL)
    elif t < S["t_end"]:
        lead = min(range(n), key=lambda k: rs[k]["finish"])
        msg = S["mid"]
        text(d, (W / 2, 250), msg, fit(msg, 110, 980), fill=YEL)
        if t - go < 0.6:
            text(d, (W / 2, 1100), "GO!", 300 * (1.4 - 0.4 * ease_out((t - go) / 0.3)), fill=YEL)
    else:
        e = S["end"]
        text(d, (W / 2, 190), e[0], fit(e[0], 110, 980)); text(d, (W / 2, 315), e[1], fit(e[1], 110, 980), fill=YEL)
    z = 1.0
    for b in S["punch"]:
        if 0 <= t - b < 0.3:
            z = max(z, 1 + 0.06 * (1 - (t - b) / 0.3))
    if z > 1.001:
        cw, ch = int(W / z), int(H / z); im = im.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    return im.tobytes()


def main():
    ep = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    eid = ep["id"]; dist = ep.get("distance_m", 100); rs = ep["racers"]; n = len(rs)
    if not 4 <= n <= 8:
        raise SystemExit("use 4-8 racers")
    max_race = ep.get("max_race_s", 11)
    for r in rs:
        r["ms"] = r["kmh"] / 3.6; r["finish"] = dist / r["ms"]
    go = 2.25
    last_fin = max([r["finish"] for r in rs if r["finish"] <= max_race] or [max_race])
    race_len = min(max_race, max(last_fin, 0)) + 0.4
    t_end = go + race_len; dur = t_end + 3.0
    top, bot = 430, 1680; lane_h = (bot - top) / n
    lane_y = [top + lane_h * (k + 0.62) for k in range(n)]
    x0, x1 = 130, 1000
    bg = Image.new("RGB", (W, H), (18, 24, 38)); d = ImageDraw.Draw(bg)
    for k in range(n):
        y0 = top + lane_h * k
        d.rectangle([0, y0, W, y0 + lane_h], fill=tuple(int(c * 0.35) + 20 for c in LANE_C[k % 8]))
        d.line([(0, y0), (W, y0)], fill=(255, 255, 255), width=3)
    d.line([(0, bot), (W, bot)], fill=(255, 255, 255), width=3)
    for xx, col in ((x0, (255, 255, 255)), (x1, None)):
        if col:
            d.line([(xx, top), (xx, bot)], fill=col, width=5)
    for yy in range(int(top), int(bot), 30):  # checkered finish line
        for j in range(2):
            c = (255, 255, 255) if ((yy - top) // 30 + j) % 2 == 0 else (0, 0, 0)
            d.rectangle([x1 + j * 15, yy, x1 + j * 15 + 15, yy + 30], fill=c)
    for m in range(10, dist, 10):
        xx = x0 + (x1 - x0) * m / dist; d.line([(xx, top), (xx, bot)], fill=(255, 255, 255, 60), width=1)
    icons = [icon(r["emoji"], min(130, lane_h * 0.62)) for r in rs]
    fins = sorted(r["finish"] for r in rs if r["finish"] <= max_race)
    punch = [0, 0.75, 1.5, go] + [go + f for f in fins]
    t = go + 0.75
    while t < go + (fins[0] if fins else race_len):
        punch.append(t); t += 0.75
    punch += [t_end]
    state = dict(bg=bg, racers=rs, x0=x0, x1=x1, go=go, max_race=race_len - 0.4 if last_fin >= max_race else max_race, dist=dist,
                 lane_y=lane_y, lane_h=lane_h, icons=icons, t_end=t_end, hook=ep["hook_lines"], mid=ep.get("mid_line", f"{dist} M AT TOP SPEED"),
                 end=ep.get("end_lines", ["THE SLOWEST ONE", "IS STILL RUNNING"]), punch=punch)
    state["max_race"] = min(max_race, race_len - 0.4)
    tmp = out / f"{eid}_work"; tmp.mkdir(exist_ok=True)
    only = os.environ.get("ONLY")
    if only:
        init(state)
        for s in only.split(","):
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(tmp / f"still_{s}.jpg", quality=85)
        print("stills in", tmp); return
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                           "-color_trc", "bt709", str(tmp / "v.mp4")], stdin=subprocess.PIPE)
    with Pool(4, initializer=init, initargs=(state,)) as pool:
        for b in pool.imap(frame, range(int(dur * FPS)), chunksize=8):
            ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
    env = dict(os.environ, BPM="160", DROP=str(go))
    subprocess.run([sys.executable, str(ROOT / "tools/evolution/music.py"), str(tmp / "m.wav"), str(dur), str(t_end)], check=True, env=env)
    sys.path.insert(0, str(ROOT / "tools/evolution")); import make as evo
    evo.sfx(tmp / "sfx.wav", [go] + [go + f for f in fins] + [t_end], dur)
    mp4 = out / f"{eid}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp / "v.mp4"), "-i", str(tmp / "m.wav"), "-i", str(tmp / "sfx.wav"),
                    "-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5[m];[2:a]volume=0.6,aformat=channel_layouts=stereo[w];[m][w]amix=inputs=2:normalize=0,alimiter=limit=0.8,loudnorm=I=-14.5:TP=-2.5:linear=true,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(mp4)], check=True)
    rows = "\n".join(f"{r['name'].title()}: {r['kmh']} km/h ({r['source']})" for r in sorted(rs, key=lambda r: -r["kmh"]))
    desc = (f"{ep['hook']}\n{ep['cta_line']}\n\n{ep['search']}\n\nTop speeds used:\n{rows}\n\n"
            f"Each racer runs {dist} m at its recorded top speed the whole way (real runners need time to speed up, and most animals "
            "cannot hold top speed for long), so finish times are a fun estimate, not race results.\n\n"
            "Icons: Noto Color Emoji (SIL Open Font License). Music and sound effects: original, made for this video. Font: Oswald (SIL Open Font License).\n\n"
            + " ".join("#" + h for h in ["shorts"] + ep.get("hashtags", [])[:2]))
    (out / f"{eid}_description.txt").write_text(desc)
    ebur = subprocess.run(["ffmpeg", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    hook = subprocess.run([sys.executable, str(ROOT / "tools/hook/hook_check.py"), str(mp4)], capture_output=True, text=True).stdout
    rep = {"id": eid, "duration_s": round(dur, 2), "finish": {r["name"]: round(r["finish"], 2) for r in rs},
           "loudness": [l.strip() for l in ebur.strip().splitlines()[-12:] if l.strip().startswith(("I:", "Peak:"))], "hook_check_pass": '"pass": true' in hook}
    (out / f"{eid}_report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
