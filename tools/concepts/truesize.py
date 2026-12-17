#!/usr/bin/env python3
"""TRUE SIZE concept: a Mercator map shows how big countries really are.

  python3 tools/concepts/truesize.py toon/concepts/episodes/<ID>.json <out_dir>

Episode JSON:
{
 "id": "CON_20261217_1_truesize-africa",
 "hook_lines": ["YOUR MAP", "LIED TO YOU"],          # 0-2.25 s, 2nd line yellow
 "mover": "GRL",                                      # optional: country slid to the target's latitude first
 "mover_to": [6, -36],                                # lat, lon where the mover lands
 "target": "AFRICA",                                  # a CONTINENT name or an ADM0_A3 code
 "fill": ["USA", "CHN", "IND", ...],                  # candidates, packed in this order; those that do not fit are skipped
 "names": {"USA": "USA"},                             # optional label overrides
 "max_fill": 10,
 "yt_title": "...", "intro": "...", "question": "...", "tags": [...], "hashtags": [...]
}
Map data: Natural Earth (public domain). Areas are computed on the sphere from the same polygons.
Output: <out>/<id>.mp4 (1080x1920, 30 fps), <id>_description.txt, <id>_report.json.
"""
import json, math, os, pathlib, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FONT = str(ROOT / "tools/evolution/fonts/Oswald-Bold.ttf")
GEO = HERE / "data/ne_50m_admin_0_countries.geojson"
W, H, FPS, SS = 1080, 1920, 30, 2
BEAT = 60 / 160
R_EARTH = 6371.0
PALETTE = [(239, 68, 68), (59, 130, 246), (34, 197, 94), (168, 85, 247), (236, 72, 153), (20, 184, 166),
           (250, 204, 21), (249, 115, 22), (99, 102, 241), (132, 204, 22), (244, 63, 94), (14, 165, 233)]
OCEAN, LAND, EDGE = (9, 24, 48), (44, 66, 99), (70, 96, 135)
TARGET_C, MOVER_C, YEL = (245, 166, 35), (80, 210, 255), (255, 214, 10)


# ---------- geometry ----------
def vec(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def lonlat(v):
    return np.degrees(np.arctan2(v[..., 1], v[..., 0])), np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1)))


def rot(axis, ang):
    a = axis / np.linalg.norm(axis); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


def move_matrix(src, dst, spin_deg=0.0):
    c, d = vec(*src), vec(*dst); ax = np.cross(c, d); s = np.linalg.norm(ax)
    R1 = np.eye(3) if s < 1e-9 else rot(ax, math.atan2(s, float(c @ d)))
    return rot(d, math.radians(spin_deg)) @ R1


def merc(lat):
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.clip(lat, -85, 85)) / 2)))


def ring_area_km2(lon, lat):  # Lambert cylindrical equal-area shoelace
    x, y = np.radians(lon), np.sin(np.radians(lat))
    return abs(0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)) * R_EARTH ** 2


class Shape:
    def __init__(self, polys, name):
        self.name = name
        self.polys = [[vec(r[:, 0], r[:, 1]) for r in p] for p in polys]
        self.area = sum(ring_area_km2(*p[0].T) - sum(ring_area_km2(*h.T) for h in p[1:]) for p in polys)
        allv = np.concatenate([p[0] for p in self.polys]); m = allv.mean(0); m /= np.linalg.norm(m)
        self.center = tuple(float(x) for x in lonlat(m))

    def rings(self, M=None, center_lon=None):
        out = []
        for p in self.polys:
            rr = []
            for r in p:
                v = r if M is None else r @ M.T
                lo, la = lonlat(v)
                if center_lon is not None:
                    lo = center_lon + ((lo - center_lon + 180) % 360 - 180)
                rr.append(np.stack([lo, merc(la)], 1))
            out.append(rr)
        return out


def load():
    feats = json.loads(GEO.read_text())["features"]; by = {}
    for f in feats:
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        polys = [[np.array(r, float) for r in p] for p in polys]
        by[f["properties"]["ADM0_A3"]] = (f["properties"], polys)
    return by


def main_polys(polys, keep=0.08):
    areas = [ring_area_km2(*p[0].T) for p in polys]; mx = max(areas)
    return [p for p, a in zip(polys, areas) if a >= keep * mx]


# ---------- packing ----------
class Raster:
    def __init__(self, box, res=0.4):
        self.x0, self.x1, self.y0, self.y1 = box; self.res = res
        self.w = int((self.x1 - self.x0) / res); self.h = int((self.y1 - self.y0) / res)

    def mask(self, rings_list):
        im = Image.new("L", (self.w, self.h), 0); d = ImageDraw.Draw(im)
        for rr in rings_list:
            for k, r in enumerate(rr):
                pts = [((x - self.x0) / self.res, (self.y1 - y) / self.res) for x, y in r[::2]]
                if len(pts) > 2:
                    d.polygon(pts, fill=0 if k else 1)
        return np.asarray(im, bool)


def pack(target_rings, fillers, box, max_fill, seed=1, hints=None):
    hints = hints or {}
    rs = Raster(box); tmask = rs.mask(target_rings); used = np.zeros_like(tmask); rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(tmask); placed = []
    for sh in fillers:
        if len(placed) >= max_fill:
            break
        best = None
        hint = hints.get(sh.name)
        for it in range(1400):
            if hint is not None and (best is None or it < 300):
                lat = hint[0] + rng.normal(0, 4); lon = hint[1] + rng.normal(0, 4); sp = hint[2] + rng.normal(0, 15)
            elif best is not None and it > 700:  # refine around the best
                lat = best[1][0] + rng.normal(0, 1.5); lon = best[1][1] + rng.normal(0, 1.5); sp = best[1][2] + rng.normal(0, 8)
            else:
                i = rng.integers(len(xs)); lon = rs.x0 + xs[i] * rs.res
                ym = rs.y1 - ys[i] * rs.res; lat = float(np.degrees(2 * np.arctan(np.exp(np.radians(ym))) - np.pi / 2)); sp = rng.uniform(-35, 35)
            M = move_matrix(sh.center, (lon, lat), sp)
            m = rs.mask(sh.rings(M, lon)); tot = m.sum()
            if tot == 0:
                continue
            bad = (m & ~tmask).sum() + 3 * (m & used).sum()
            score = bad / tot
            if best is None or score < best[0]:
                best = (score, (lat, lon, sp), m)
        if best and best[0] < 0.06:
            used |= best[2]; placed.append((sh, best[1], best[0]))
            print(f"  packed {sh.name}: bad {best[0]:.3f}", flush=True)
        else:
            print(f"  skip {sh.name}: bad {best[0]:.3f}", flush=True)
    return placed


# ---------- drawing ----------
def ease(t):
    t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(1, max(0, t)); return 1 - (1 - t) ** 3


_fonts = {}


def font(sz):
    if sz not in _fonts:
        _fonts[sz] = ImageFont.truetype(FONT, sz)
    return _fonts[sz]


def text(d, xy, s, sz, fill=(255, 255, 255), anchor="mm", stroke=None):
    f = font(int(sz * SS)); sw = stroke if stroke is not None else max(2, int(sz * SS * 0.09))
    d.text((xy[0] * SS, xy[1] * SS), s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))


def fit_size(s, sz, maxw):
    while font(int(sz * SS)).getlength(s) > maxw * SS and sz > 20:
        sz -= 2
    return sz


G = {}


def frame(i):
    S = G; t = i / FPS; cam = S["cam"](t)
    cx, cy, sc = cam
    def P(r):
        return [((x - cx) * sc * SS + W * SS / 2, (H * 0.55 - (y - cy) * sc) * SS) for x, y in r]
    im = Image.new("RGB", (W * SS, H * SS), OCEAN); d = ImageDraw.Draw(im)
    # graticule
    for lo in range(-180, 181, 15):
        x = ((lo - cx) * sc + W / 2) * SS; d.line([(x, 0), (x, H * SS)], fill=(16, 36, 66), width=2)
    for la in range(-75, 90, 15):
        y = (H * 0.55 - (merc(la) - cy) * sc) * SS; d.line([(0, y), (W * SS, y)], fill=(16, 36, 66), width=2)
    for code, rr in S["world"]:
        if code == S["mover_code"] and S["mover_hidden"](t):
            col = (30, 48, 76)
        else:
            col = LAND
        for p in rr:
            for k, r in enumerate(p):
                d.polygon(P(r), fill=col if k == 0 else OCEAN, outline=EDGE)
    # target
    ta = S["target_alpha"](t)
    if ta > 0:
        tc = tuple(int(LAND[j] + (TARGET_C[j] - LAND[j]) * ta) for j in range(3))
        for p in S["target_rings"]:
            for k, r in enumerate(p):
                d.polygon(P(r), fill=tc if k == 0 else OCEAN, outline=(255, 230, 180), width=3 if k == 0 else 1)
    # mover (sliding on the sphere)
    mv = S["mover_state"](t)
    if mv is not None:
        rings, glow = mv
        for p in rings:
            for k, r in enumerate(p):
                d.polygon(P(r), fill=MOVER_C if k == 0 else OCEAN, outline=(255, 255, 255), width=int(3 + 3 * glow))
    # fillers
    labels = []
    for j, (sh, (lat, lon, sp), _) in enumerate(S["placed"]):
        t0 = S["fill_t0"] + j * S["fill_step"]
        if t < t0:
            continue
        u = ease_out((t - t0) / 0.6)
        src = sh.center; spin = sp * u
        clat = src[1] + (lat - src[1]) * u; clon = src[0] + (lon - src[0]) * u
        M = move_matrix(src, (clon, clat), spin)
        rr = sh.rings(M, clon); col = PALETTE[j % len(PALETTE)]
        for p in rr:
            for k, r in enumerate(p):
                d.polygon(P(r), fill=col if k == 0 else tc, outline=(255, 255, 255), width=3)
        if u > 0.85:
            big = max(rr, key=lambda p: len(p[0]))[0]
            xs = big[:, 0]; ys = big[:, 1]
            labels.append((S["names"].get(sh.name, sh.name), (np.mean(xs) - cx) * sc + W / 2, H * 0.55 - (np.mean(ys) - cy) * sc,
                           (xs.max() - xs.min()) * sc))
    for nm, x, y, wpx in labels:
        sz = fit_size(nm, 44, max(80, wpx * 0.9)); text(d, (x, y), nm, sz)
    # captions
    for (a, b, lines) in S["captions"]:
        if a <= t < b:
            pop = 1 + 0.18 * (1 - ease_out((t - a) / 0.25))
            y = 205
            for k, (s, col) in enumerate(lines):
                sz = fit_size(s, 118, 980) * pop; text(d, (W / 2, y), s, sz, fill=col); y += sz * 1.05
    for (a, b, s) in S["bottom"]:
        if a <= t < b:
            s2 = s(t) if callable(s) else s; text(d, (W / 2, 1790), s2, fit_size(s2, 70, 1000), fill=(255, 255, 255))
    im = im.resize((W, H), Image.LANCZOS)
    # punch zoom
    z = S["punch"](t)
    if z > 1.001:
        cw, ch = int(W / z), int(H / z); im = im.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    dx, dy = S.get("shake", lambda t: (0, 0))(t)
    if dx or dy:
        im = im.crop((20 + dx, 20 + dy, W - 20 + dx, H - 20 + dy)).resize((W, H), Image.BILINEAR)
    return im.tobytes()


def narrate(v2, names):
    """Kokoro TTS clips for the narrated (v2) edit. v2 = {voice, speed, lines: {hook, move, ratio, fill, end}, say_names}."""
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    voice, speed = v2.get("voice", "am_michael"), v2.get("speed", 1.12)
    clips, ln = {}, {}
    items = dict(v2["lines"])
    if v2.get("say_names", True):
        for j, n in enumerate(names): items[f"n{j}"] = n.title() if n not in ("USA", "UK") else {"USA": "the U.S.", "UK": "the U.K."}[n]
    for key, txt in items.items():
        a, sr = k.create(txt, voice=voice, speed=speed * (1.08 if key.startswith("n") else 1.0), lang="en-us"); a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.012)[0]; a = a[max(0, nz[0] - 60):nz[-1] + 400]
        clips[key] = a; ln[key] = len(a) / sr
    return {"clips": clips, "len": ln, "sr": sr}


def finish_v2(ep, out, tmp, eid, dur, vo, T, placed, tshape, mover, filled, tn, mn):
    import soundfile as sf
    sys.path.insert(0, str(ROOT / "tools/evolution")); import make2
    sr = vo["sr"]; track = np.zeros(int((dur + .5) * sr), np.float32)
    at = {"hook": 0.0, "move": T["T_HOOK"] + 0.1, "ratio": T["T_MOVE"] + 0.05, "fill": T["T_RATIO"] + 0.05, "end": T["T_END"] + 0.1}
    for j in range(T["n"]): at[f"n{j}"] = T["fill_t0"] + j * T["step"] + 0.5
    for key, a in vo["clips"].items():
        i = int(at[key] * sr); track[i:i + len(a)] += a[:len(track) - i]
    sf.write(str(tmp / "vo.wav"), track, sr)
    v2 = ep["v2"]
    subprocess.run([sys.executable, str(ROOT / "tools/evolution/music2.py"), str(tmp / "m.wav"), str(dur), v2.get("music", "cinematic"),
                    str(v2.get("seed", 1)), str(T["T_RATIO"] - 0.6)], check=True)
    ev = [("impact", 0.0), ("whip", T["T_HOOK"] + 0.05), ("riser", T["T_MOVE"]), ("impact", T["T_MOVE"]), ("slideup", T["T_RATIO"] + 0.3)]
    ev += [("pop", T["fill_t0"] + j * T["step"] + 0.55) for j in range(T["n"])] + [("ding", T["T_END"])]
    make2.synth_sfx(tmp / "sfx.wav", ev, dur)
    mp4 = out / f"{eid}_v2.mp4"
    fc = ("[1:a]aresample=44100,loudnorm=I=-16:TP=-2,asplit=2[v][key];"
          "[2:a]loudnorm=I=-15:TP=-2,volume=-13dB[m0];[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[m];"
          "[3:a]volume=-10dB,aformat=channel_layouts=stereo[w];"
          "[v]aformat=channel_layouts=stereo[vs];[vs][m][w]amix=inputs=3:normalize=0,alimiter=limit=0.85,"
          "loudnorm=I=-14.5:TP=-2:linear=true,aresample=44100[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp / "v.mp4"), "-i", str(tmp / "vo.wav"), "-i", str(tmp / "m.wav"), "-i", str(tmp / "sfx.wav"),
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(mp4)], check=True)
    rows = "\n".join(f"{ep.get('names', {}).get(sh.name, sh.name)}: {sh.area / 1e6:.2f}M km²" for sh, _, _ in placed)
    desc = (f"{ep['hook']}\n{ep['cta_line']}\n\n{ep['search']}\n\n{tn}: {tshape.area / 1e6:.2f}M km²\n{rows}\n"
            + (f"{mn}: {mover.area / 1e6:.2f}M km²\n" if mover else "") +
            "\nAreas are calculated on the globe from the map outlines (mainland shapes, small islands left out), so they are close to, not exactly, official figures. "
            "Countries are moved over the globe without changing their real size; the map uses the Mercator projection. "
            "Shapes are packed by a computer and may spill a little over the coast.\n\n"
            "Map data: Made with Natural Earth. Free vector and raster map data @ naturalearthdata.com (public domain).\n"
            "Narration: AI voice (Kokoro TTS). Music and sound effects: original, made for this video. Font: Oswald (SIL Open Font License).\n\n"
            + " ".join("#" + h for h in ["shorts"] + ep.get("hashtags", [])[:2]))
    (out / f"{eid}_v2_description.txt").write_text(desc)
    ebur = subprocess.run(["ffmpeg", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    hook = subprocess.run([sys.executable, str(ROOT / "tools/hook/hook_check.py"), str(mp4)], capture_output=True, text=True).stdout
    rep = {"id": eid + "_v2", "duration_s": round(dur, 2), "placed": [sh.name for sh, _, _ in placed], "filled_pct": round(filled * 100, 1),
           "target_km2": round(tshape.area), "mover_km2": round(mover.area) if mover else None, "timeline": {k: round(v, 2) for k, v in T.items()},
           "loudness": [l.strip() for l in ebur.strip().splitlines()[-12:] if l.strip().startswith(("I:", "Peak:"))],
           "hook_check": json.loads(hook) if hook.strip().startswith("{") else hook, "hook_check_pass": '"pass": true' in hook}
    (out / f"{eid}_v2_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


def init(state):
    global G
    G = state


def main():
    ep = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    eid = ep["id"]; by = load()
    world = []
    for code, (pr, polys) in by.items():
        if pr["CONTINENT"] == "Antarctica":
            continue
        world.append((code, Shape(polys, code).rings(None, 0)))
    tcodes = [c for c, (pr, _) in by.items() if pr["CONTINENT"] == ep["target"]] or [ep["target"]]
    tpolys = [p for c in tcodes for p in main_polys(by[c][1], 0.02)]
    tshape = Shape(tpolys, ep["target"]); trings = tshape.rings(None, 20)
    allx = np.concatenate([r[:, 0] for p in trings for r in p]); ally = np.concatenate([r[:, 1] for p in trings for r in p])
    box = (allx.min() - 1, allx.max() + 1, ally.min() - 1, ally.max() + 1)
    fillers = [Shape(main_polys(by[c][1], 0.08 if c not in ("USA", "FRA") else 0.9), c) for c in ep["fill"]]
    print("target area km2", round(tshape.area))
    best = None
    for seed in ep.get("seeds", [1, 2, 3, 4, 5, 6]):
        pl = pack(trings, fillers, box, ep.get("max_fill", 10), seed, ep.get("hints"))
        a = sum(sh.area for sh, _, _ in pl) + 5e6 * sum(1 for sh, _, _ in pl if sh.name in ep.get("must", []))
        print(f" seed {seed}: {[sh.name for sh, _, _ in pl]} score {a / 1e6:.1f}", flush=True)
        if best is None or a > best[0]:
            best = (a, pl)
    placed = best[1]
    filled = sum(sh.area for sh, _, _ in placed) / tshape.area
    mover = None
    if ep.get("mover"):
        mover = Shape(main_polys(by[ep["mover"]][1], 0.05), ep["mover"])
    # ---- timeline ----
    V2 = ep.get("v2"); vo = None
    T_HOOK, T_MOVE, T_RATIO, T_ZOOM = 2.25, 2.25 + 3.0, 2.25 + 3.0 + 1.5, 2.25 + 3.0 + 1.5 + 1.2
    step = 3 * BEAT
    if V2:   # narrated edit: every phase lasts as long as its line (STANDARD_v2)
        vo = narrate(V2, [ep.get("names", {}).get(sh.name, sh.name) for sh, _, _ in placed])
        dl = lambda k: vo["len"].get(k, 0)
        T_HOOK = max(1.5, dl("hook") + 0.12)
        T_MOVE = T_HOOK + max(2.6, dl("move") + 0.25)
        T_RATIO = T_MOVE + max(1.4, dl("ratio") + 0.2)
        T_ZOOM = T_RATIO + max(1.2, dl("fill") + 0.15)
        step = max(step, max([dl(f"n{j}") for j in range(len(placed))] or [0]) + 0.12)
    if mover is None:
        T_MOVE = T_RATIO = T_HOOK
        T_ZOOM = T_HOOK + 1.2
    fill_t0 = T_ZOOM
    T_END = fill_t0 + len(placed) * step + 0.6
    dur = T_END + (max(3.0, (vo["len"].get("end", 0) if vo else 0) + 1.0) if V2 else 3.4)
    wide = ep.get("wide_view", [-80, 62, -37, 84])  # lon0, lon1, lat0, lat1
    my0, my1 = merc(wide[2]), merc(wide[3])
    wcx = (wide[0] + wide[1]) / 2; wsc = min(W / (wide[1] - wide[0]), 1270 / (my1 - my0))
    wcy = (my0 + my1) / 2 - (1080 - H * 0.55) / wsc  # map spans y 445..1715 on screen
    zcx = (box[0] + box[1]) / 2; zcy = (box[2] + box[3]) / 2
    zsc = min(W * 0.94 / (box[1] - box[0]), H * 0.62 / (box[3] - box[2]))
    def cam(t):
        u = ease((t - (T_ZOOM - 1.2)) / 1.2) if mover is not None else ease((t - T_HOOK) / 1.2)
        k = math.exp(math.log(wsc) + (math.log(zsc) - math.log(wsc)) * u)
        return (wcx + (zcx - wcx) * u, wcy + (zcy - wcy) * u, k)
    ratio = tshape.area / mover.area if mover else 0
    def mover_state(t):
        if mover is None:
            return None
        if t < T_HOOK:
            return mover.rings(None, 0), 0.5 + 0.5 * math.sin(t * 2 * math.pi / (2 * BEAT))
        u = ease((t - T_HOOK) / 2.6)
        dst = (mover.center[0] + (ep["mover_to"][1] - mover.center[0]) * u, mover.center[1] + (ep["mover_to"][0] - mover.center[1]) * u)
        return mover.rings(move_matrix(mover.center, dst), dst[0]), 0.0
    target_alpha = lambda t: ease((t - 0.0) / 0.4)
    mn = ep.get("mover_name", "GREENLAND"); tn = ep.get("target_name", ep["target"].upper())
    caps = [(0, T_HOOK, [(ep["hook_lines"][0], (255, 255, 255)), (ep["hook_lines"][1], YEL)])]
    if mover is not None:
        caps += [(T_HOOK, T_MOVE, [(mn, (255, 255, 255)), ("AT ITS REAL SIZE", YEL)]),
                 (T_MOVE, T_ZOOM, [(f"{tn} IS", (255, 255, 255)), (f"{ratio:.0f}X BIGGER", YEL)])]
    caps += [(T_ZOOM, T_END, [("WHAT FITS", (255, 255, 255)), (f"INSIDE {tn}?", YEL)]),
             (T_END, dur + 1, [("AND THERE'S", (255, 255, 255)), ("STILL ROOM", YEL)])]
    def fill_now(t):
        a = 0.0
        for j, (sh, _, _) in enumerate(placed):
            a += sh.area * ease_out((t - fill_t0 - j * step) / 0.6)
        return f"{tn} FILLED: {a / tshape.area * 100:.0f}%"
    bottom = []
    if mover is not None:
        bottom += [(T_HOOK, T_ZOOM, f"{mn} {mover.area / 1e6:.1f}M KM²  vs  {tn} {tshape.area / 1e6:.1f}M KM²")]
    bottom += [(fill_t0, T_END, fill_now), (T_END, dur + 1, ep.get("end_bottom", "WHICH ONE SURPRISED YOU?"))]
    beats_punch = [0, 0.75, 1.5, T_HOOK, T_HOOK + 0.75, T_HOOK + 1.5, T_MOVE, T_RATIO] + [fill_t0 + j * step + 0.6 for j in range(len(placed))] + [T_END]
    def punch(t):
        z = 1.0
        for b in (beats_punch if not V2 else [0.55, T_MOVE, T_RATIO]):
            if 0 <= t - b < 0.3:
                z = max(z, 1 + 0.06 * (1 - (t - b) / 0.3))
        return z
    def shake(t):   # v2: landings shake the frame instead of zooming
        if not V2: return (0, 0)
        for b in [T_HOOK + (T_MOVE - T_HOOK) * 0.5] + [fill_t0 + j * step + 0.55 for j in range(len(placed))]:
            if 0 <= t - b < 0.22:
                a = 18 * (1 - (t - b) / 0.22); return (int(a * math.sin(t * 90)), int(a * math.cos(t * 70)))
        return (0, 0)
    state = dict(cam=cam, world=world, mover_code=ep.get("mover"), mover_hidden=lambda t: t >= T_HOOK, target_rings=trings,
                 target_alpha=target_alpha, mover_state=mover_state, placed=placed, fill_t0=fill_t0, fill_step=step,
                 names=ep.get("names", {}), captions=caps, bottom=bottom, punch=punch, shake=shake)
    tmp = out / f"{eid}_work"; tmp.mkdir(exist_ok=True)
    n = int(dur * FPS)
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                           "-color_trc", "bt709", str(tmp / "v.mp4")], stdin=subprocess.PIPE)
    only = os.environ.get("ONLY")  # e.g. "0,3.5,9" -> stills only
    if only:
        init(state)
        for s in only.split(","):
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(tmp / f"still_{s}.jpg", quality=85)
        ff.stdin.close(); ff.wait(); print("stills in", tmp); return
    with Pool(4, initializer=init, initargs=(state,)) as pool:
        for b in pool.imap(frame, range(n), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close(); ff.wait()
    if V2:
        return finish_v2(ep, out, tmp, eid, dur, vo, dict(T_HOOK=T_HOOK, T_MOVE=T_MOVE, T_RATIO=T_RATIO, T_ZOOM=T_ZOOM, T_END=T_END,
                         fill_t0=fill_t0, step=step, n=len(placed)), placed, tshape, mover, filled, tn, mn)
    # audio: music from the evolution kit + whooshes on each landing
    env = dict(os.environ, BPM="160", DROP=str(T_HOOK))
    subprocess.run([sys.executable, str(ROOT / "tools/evolution/music.py"), str(tmp / "m.wav"), str(dur), str(T_END)], check=True, env=env)
    sys.path.insert(0, str(ROOT / "tools/evolution")); import make as evo
    evo.sfx(tmp / "sfx.wav", [max(0.2, b) for b in beats_punch[3:]], dur)
    mp4 = out / f"{eid}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp / "v.mp4"), "-i", str(tmp / "m.wav"), "-i", str(tmp / "sfx.wav"),
                    "-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5[m];[2:a]volume=0.6,aformat=channel_layouts=stereo[w];[m][w]amix=inputs=2:normalize=0,alimiter=limit=0.8,loudnorm=I=-14.5:TP=-2.5:linear=true,aresample=44100[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(mp4)], check=True)
    rows = "\n".join(f"{ep.get('names', {}).get(sh.name, sh.name)}: {sh.area / 1e6:.2f}M km²" for sh, _, _ in placed)
    # caption v1 order: hook line, one CTA line, search line, data + required lines, 2-3 hashtags
    desc = (f"{ep['hook']}\n{ep['cta_line']}\n\n{ep['search']}\n\n{tn}: {tshape.area / 1e6:.2f}M km²\n{rows}\n"
            + (f"{mn}: {mover.area / 1e6:.2f}M km²\n" if mover else "") +
            "\nAreas are calculated on the globe from the map outlines (mainland shapes, small islands left out), so they are close to, not exactly, official figures. "
            "Countries are moved over the globe without changing their real size; the map uses the Mercator projection. "
            "Shapes are packed by a computer and may spill a little over the coast.\n\n"
            "Map data: Made with Natural Earth. Free vector and raster map data @ naturalearthdata.com (public domain).\n"
            "Music and sound effects: original, made for this video. Font: Oswald (SIL Open Font License).\n\n"
            + " ".join("#" + h for h in ["shorts"] + ep.get("hashtags", [])[:2]))
    (out / f"{eid}_description.txt").write_text(desc)
    ebur = subprocess.run(["ffmpeg", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    hook = subprocess.run([sys.executable, str(ROOT / "tools/hook/hook_check.py"), str(mp4)], capture_output=True, text=True).stdout
    rep = {"id": eid, "duration_s": round(dur, 2), "placed": [sh.name for sh, _, _ in placed], "filled_pct": round(filled * 100, 1),
           "target_km2": round(tshape.area), "mover_km2": round(mover.area) if mover else None,
           "loudness": [l.strip() for l in ebur.strip().splitlines()[-12:] if l.strip().startswith(("I:", "Peak:"))], "hook_check_pass": '"pass": true' in hook}
    (out / f"{eid}_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
