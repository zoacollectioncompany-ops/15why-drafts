#!/usr/bin/env python3
"""Build one "evolution of X" Short, version 2 (narrated, varied edit).

  python3 tools/evolution/make2.py toon/evolution/episodes/<EP>.json <out_dir>

Uses the same episode file as make.py (eras, photos, crops, credits, tags) plus a "v2" block:
 "v2": {
   "hook_lines": ["THIS WAS", "A PHONE"],          # on-screen hook, top third, from frame 0 (2nd line yellow)
   "beats": [ {"say": "This was a phone. Seriously.", "eras": [0]},   # narration line + the eras shown under it
              {"say": "Then they moved onto walls...", "eras": [1, 2], "speak": "optional pronunciation"} ...],
   "voice": "am_michael", "speed": 1.12,              # Kokoro TTS (free, local)
   "music": "marimba", "seed": 3,                     # marimba | cinematic | funk | lofi | synth
   "twist_beat": 4                                    # music breaks before this beat and comes back fuller
 }
Rules it enforces (see toon/evolution/STANDARD_v2.md): voice starts at 0.0 s, hook text on frame 0, every era shown,
no transition or camera move used twice in a row, captions word by word, 18-32 s.
Output: <out_dir>/<id>_v2.mp4, <id>_v2_description.txt, <id>_v2_report.json
"""
import json, os, re, subprocess, sys, pathlib, wave, hashlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from make import credit_for, LIC_URL, OK_LIC  # noqa: E402

FAST = 0.62          # seconds for an era that is only flashed past
MOVES = ["push", "panL", "rise", "pull", "panR", "drift"]
TR_FAST = ["flash", "slide", "slideup"]
TR_HI = ["pop", "whip", "spin", "slide", "slideup"]


def sh(*a): subprocess.run(a, check=True)


def tts(beats, voice, speed, work):
    from kokoro_onnx import Kokoro
    import soundfile as sf
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    clips = []
    for i, b in enumerate(beats):
        a, sr = k.create(b.get("speak", b["say"]), voice=voice, speed=speed, lang="en-us"); a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.012)[0]; a = a[max(0, nz[0] - 60):nz[-1] + 500]
        clips.append(a)
    return clips, sr


def word_clock(text, s0, d, line):
    ws = text.split(); wt = [max(2, len(re.sub(r"[^A-Za-z0-9]", "", w))) + (3 if w[-1] in ",.:?!" else 0) for w in ws]
    for j, w in enumerate(ws):
        if re.search(r"\d", w): wt[j] = 3 * len(re.sub(r"\D", "", w)) + 6
    tot = sum(wt); c = 0.0; out = []
    for w, x in zip(ws, wt):
        s = s0 + 0.02 + (d - 0.05) * c / tot; c += x; e = s0 + 0.02 + (d - 0.05) * c / tot
        out.append({"w": w, "s": round(s, 3), "e": round(e, 3), "line": line})
    return out


def synth_sfx(path, events, dur, sr=44100):
    rng = np.random.default_rng(5); out = np.zeros(int((dur + 1) * sr))
    def put(sig, t):
        i = max(0, int(t * sr)); j = min(len(out), i + len(sig)); out[i:j] += sig[:j - i]
    def lp_noise(n, cut0, cut1, up=True):
        x = rng.standard_normal(n); y = np.zeros(n); acc = 0.0; cut = np.linspace(cut0, cut1, n) if up else np.linspace(cut1, cut0, n)
        for i in range(n): acc += cut[i] * (x[i] - acc); y[i] = acc
        return y
    for kind, t in events:
        if kind in ("slide", "slideup", "whip"):
            n = int((.22 if kind == "whip" else .32) * sr); tt = np.arange(n) / n
            put(lp_noise(n, .05, .6 if kind == "whip" else .35) * np.sin(np.pi * tt) ** 1.4 * (.9 if kind == "whip" else .6), t - n / sr * .55)
        elif kind == "pop":
            n = int(.12 * sr); tt = np.arange(n) / sr
            put(np.sin(2 * np.pi * (420 + 900 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 38) * .7, t)
        elif kind == "spin":
            n = int(.45 * sr); tt = np.arange(n) / n
            put(lp_noise(n, .02, .5) * tt ** 2 * .7, t - .4)
        elif kind == "flash":
            n = int(.18 * sr); tt = np.arange(n) / sr
            put((rng.standard_normal(n) * np.exp(-tt * 60) * .5 + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 25) * .6), t)
        elif kind == "impact":
            n = int(.6 * sr); tt = np.arange(n) / sr
            put(np.sin(2 * np.pi * (48 + 90 * np.exp(-tt * 22)) * tt) * np.exp(-tt * 6) * .9 + rng.standard_normal(n) * np.exp(-tt * 35) * .3, t)
        elif kind == "ding":
            n = int(1.2 * sr); tt = np.arange(n) / sr
            put(sum(np.sin(2 * np.pi * f * tt) * g for f, g in ((1568, .5), (2349, .25), (3136, .12))) * np.exp(-tt * 3.5) * .45, t)
        elif kind == "riser":
            n = int(1.0 * sr); tt = np.arange(n) / n
            put(lp_noise(n, .01, .4) * tt ** 3 * .6, t - 1.0)
    out = out[:int(dur * sr)]; out = out / (np.max(np.abs(out)) + 1e-9) * .7
    w = wave.open(str(path), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()


def mix_filter(dur, vo_end, first_input=1):
    """Voice + ducked music + SFX. Every loudnorm input is padded (single-pass loudnorm drops the last ~3 s of a
    stream otherwise: the 17 Dec "sound cuts in the last seconds" bug). Music comes back up after the last word."""
    i = first_input
    return (f"[{i}:a]aresample=44100,apad=pad_dur=4,loudnorm=I=-16:TP=-2,aresample=44100,asplit=2[v][key];"
            f"[{i + 1}:a]apad=pad_dur=4,loudnorm=I=-15:TP=-2,aresample=44100,volume=-13dB[m0];"
            f"[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350,"
            f"volume='if(gt(t,{vo_end + 0.15:.2f}),2.4,1)':eval=frame[m];"
            f"[{i + 2}:a]apad=pad_dur=4,volume=-10dB,aformat=channel_layouts=stereo[w];"
            f"[v]aformat=channel_layouts=stereo[vs];[vs][m][w]amix=inputs=3:normalize=0,alimiter=limit=0.85,apad=pad_dur=4,"
            f"loudnorm=I=-14.5:TP=-2:linear=true,aresample=44100,atrim=0:{dur:.3f},afade=t=out:st={dur - 0.35:.3f}:d=0.35[a]")


def main():
    ep = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    eid = ep["id"]; eras = ep["eras"]; v2 = ep["v2"]; beats = v2["beats"]
    shown = sorted({i for b in beats for i in b["eras"]})
    if shown != list(range(len(eras))):
        raise SystemExit(f"every era must be shown once in beats; shown {shown}")
    credits = []
    for e in eras:
        c = credit_for(e["photo"]); lic = c.get("license", "")
        if not any(lic.startswith(x) or x in lic for x in OK_LIC) or "NC" in lic or "ND" in lic:
            raise SystemExit(f"license not allowed for {e['photo']}: {lic}")
        credits.append(c)
    work = out / f"{eid}_v2work"; work.mkdir(exist_ok=True)
    clips, sr = tts(beats, v2.get("voice", "am_michael"), v2.get("speed", 1.12), work)
    gap = v2.get("gap", 0.16)
    # timeline
    t = 0.0; segs = []; words = []; vo_place = []; rng = np.random.default_rng(int(hashlib.md5(eid.encode()).hexdigest()[:6], 16))
    mv_pool = MOVES[:]; rng.shuffle(mv_pool)
    last_tr = None; twist = v2.get("twist_beat", -1); change_at = -1
    for bi, (b, a) in enumerate(zip(beats, clips)):
        d = len(a) / sr; vo_place.append((t, a)); words += word_clock(b["say"], t, d, bi)
        if bi == twist: change_at = t
        k = len(b["eras"]); need = FAST * (k - 1) + 0.95
        span = max(d + gap, need) + (1.3 if bi == len(beats) - 1 else 0)
        st = t
        if segs and b["eras"][0] == eras.index(next(e for e in eras if str(ROOT / e["photo"]) == segs[-1]["img"])) and k == 1:
            segs[-1]["end"] = round(st + span, 3); t = st + span; continue   # same era continues under the next line
        for j, ei in enumerate(b["eras"]):
            dur = FAST if j < k - 1 else span - FAST * (k - 1)
            fast = j < k - 1
            if not segs: tr = None
            else:
                pool = [x for x in (TR_FAST if fast else TR_HI) if x != last_tr]
                tr = pool[int(rng.integers(0, len(pool)))]
            last_tr = tr
            mv = mv_pool[len(segs) % len(mv_pool)]
            e = eras[ei]
            sg = {"img": str(ROOT / e["photo"]), "crop": e.get("crop", [0, 0, 1, 1]), "year": e["year"], "what": e.get("label", ""),
                  "start": round(st, 3), "end": round(st + dur, 3), "move": mv, "trans": tr, "reframes": []}
            segs.append(sg); st += dur
        t = st
    for i, sg in enumerate(segs):   # long holds get "second angle" cuts (tight / wide), the hook one early
        d = sg["end"] - sg["start"]
        if i == 0:
            sg["reframes"] = [round(x, 3) for x in np.arange(0.55, d - 0.5, 0.95)]
        elif d > 2.3:
            sg["reframes"] = [round(sg["start"] + d * .55, 3)]
    dur = t
    # hook segment: first era, no year until the hook ends
    hook_until = round(len(clips[0]) / sr + 0.05, 3)
    spec = {"duration": dur, "font": str(HERE / "fonts" / "Oswald-Bold.ttf"), "font2": "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
            "hook": {"lines": [[x, [255, 214, 10, 255] if i == 1 else [255, 255, 255, 255]] for i, x in enumerate(v2["hook_lines"])], "until": hook_until},
            "segs": segs, "words": words}
    (work / "spec.json").write_text(json.dumps(spec, indent=1))
    sh(sys.executable, str(HERE / "render2.py"), str(work / "spec.json"), str(work / "v.mp4"))
    # audio: voice, music (ducked), sfx
    vo = np.zeros(int((dur + .2) * sr), np.float32)
    for s0, a in vo_place: i = int(s0 * sr); vo[i:i + len(a)] += a[:len(vo) - i]
    import soundfile as sf
    sf.write(str(work / "vo.wav"), vo, sr)
    style = v2.get("music", "marimba")
    sh(sys.executable, str(HERE / "music2.py"), str(work / "m.wav"), str(dur), style, str(v2.get("seed", 1)), str(change_at))
    ev = [("impact", 0.0)] + [(s["trans"], s["start"]) for s in segs[1:]]
    if change_at > 0: ev.append(("riser", change_at))
    ev.append(("ding", segs[-1]["start"] + 0.05))
    synth_sfx(work / "sfx.wav", ev, dur)
    mp4 = out / f"{eid}_v2.mp4"
    vo_end = vo_place[-1][0] + len(clips[-1]) / sr
    fc = mix_filter(dur, vo_end, 1)
    sh("ffmpeg", "-loglevel", "error", "-y", "-i", str(work / "v.mp4"), "-i", str(work / "vo.wav"), "-i", str(work / "m.wav"), "-i", str(work / "sfx.wav"),
       "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(mp4))
    # description
    lines = []
    for e, c in zip(eras, credits):
        lic = c.get("license", ""); url = LIC_URL.get(lic, "")
        lines.append(f"{e['year']} – {e['what']}: photo by {c.get('author', 'unknown').strip()}, {lic}{(' ' + url) if url else ''}, via {c.get('source', 'Wikimedia Commons')}: {c.get('page', '')}")
    desc = (f"{ep.get('hook_line') or ep.get('intro', '')}\n\n{ep.get('question', '')}\n\n"
            "Photo credits (cropped, resized, background blurred, color adjusted and text added by Truetoon). "
            "Each adapted photo is shared under the same license as its original:\n" + "\n".join(lines) +
            "\n\nNarration: AI voice (Kokoro TTS). Music and sound effects: original, made for this video.\nFonts: Oswald, Inter (SIL Open Font License).\n\n"
            + " ".join("#" + x.replace(" ", "") for x in ["shorts", "history", "evolution"] + ep.get("hashtags", [])))
    desc = desc.replace("<", "").replace(">", "")
    (out / f"{eid}_v2_description.txt").write_text(desc)
    ebur = subprocess.run(["ffmpeg", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    hook = subprocess.run([sys.executable, str(ROOT / "tools/hook/hook_check.py"), str(mp4)], capture_output=True, text=True).stdout
    rep = {"id": eid + "_v2", "duration_s": round(dur, 2), "eras": len(eras), "music": style, "voice": v2.get("voice", "am_michael"),
           "voice_start_s": 0.0, "words": len(words), "words_per_s": round(len(words) / (vo_place[-1][0] + len(clips[-1]) / sr), 2),
           "transitions": [s["trans"] for s in segs[1:]], "moves": [s["move"] for s in segs],
           "loudness": [l.strip() for l in ebur.strip().splitlines()[-12:] if l.strip().startswith(("I:", "Peak:"))],
           "hook_check": json.loads(hook) if hook.strip().startswith("{") else hook, "hook_check_pass": '"pass": true' in hook}
    (out / f"{eid}_v2_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in rep.items() if k != "hook_check"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
