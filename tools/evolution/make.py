#!/usr/bin/env python3
"""Build one "evolution of X" Short from an episode file.

  python3 tools/evolution/make.py toon/evolution/episodes/<EP>.json <out_dir>

Episode JSON:
{
 "id": "EVO_20261217_1_cameras",
 "title_lines": ["150 YEARS OF", "CAMERAS", "IN SECONDS"],   # hook title, 2nd line is yellow
 "yt_title": "150 Years of Cameras in Seconds #shorts",
 "hook_line": "1839 to today: the camera shrank from a wooden box to a lens.",  # line 1 (CAPTION_STANDARD; old key "intro" still works)
 "question": "Which one did you own first? Drop the year.",   # CTA on comment days
 "share_line": "Send this to someone who still has a film camera.",  # CTA on share days (optional)
 "cta_type": "comment|share|follow",                          # optional; default = cycle from the publish date in the id
 "vo": [[0.0, "This is a camera today."], [0.95, "In 1839 it looked like this."]],  # optional AI voiceover (Kokoro), [start_s, text]
 "music_style": "edm|trap|synthwave|lofi|epic|funk|chiptune",  # optional; default changes per date+slot
 "tags": ["camera history", ...],
 "eras": [ {"year": "1839", "what": "Daguerreotype camera",
            "photo": "photos/<REQ_ID>/<slot>.jpg",              # downloaded by the fetch-photos Action
            "crop": [x0, y0, x1, y1]} , ... ]                   # fractions of the photo; object centred
}
Output: <out_dir>/<id>.mp4 (1080x1920, 30 fps, H.264 + AAC, -15..-14 LUFS, true peak <= -1 dBTP),
<out_dir>/<id>_description.txt (credits from photos/<REQ_ID>/credits.json) and <out_dir>/<id>_report.json.
Timing: 0-0.9 s the NEWEST era (hook), 0.9-2.25 s the first era under the hook title, then 1.5 s per era (beat-synced at 160 BPM), last era holds 3.75 s.
"""
import json, os, subprocess, sys, pathlib, wave
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIC_URL = {
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/", "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/", "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC BY 2.5": "https://creativecommons.org/licenses/by/2.5/", "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
}
OK_LIC = ("CC0", "Public domain", "PD", "CC BY")  # CC BY and CC BY-SA (any version); never NC / ND
FIRST, STEP, LAST, BPM = 2.25, 1.5, 3.75, 160


def sh(*a):
    subprocess.run(a, check=True)


def credit_for(photo):
    p = ROOT / photo
    cred = json.loads((p.parent / "credits.json").read_text())
    slot = p.stem
    for it in cred["items"]:
        if it.get("slot") == slot or it.get("file") == p.name:
            return it
    raise SystemExit(f"no credits entry for {photo}")


def sfx(path, times, dur, sr=44100):
    rng = np.random.default_rng(3); out = np.zeros(int(dur * sr))
    def whoosh(n):
        x = rng.standard_normal(n); tt = np.arange(n) / n; cut = 0.02 + 0.5 * np.sin(np.pi * tt) ** 2; y = np.zeros(n); acc = 0.0
        for i in range(n):
            acc += cut[i] * (x[i] - acc); y[i] = acc
        return y * np.sin(np.pi * tt) ** 1.5
    for t in times:
        n = int(.3 * sr); i = int((t - 0.17) * sr); out[i:i + n] += whoosh(n)[:len(out[i:i + n])] * 0.5
    n = int(.5 * sr); tt = np.arange(n) / sr  # impact at t=0
    out[:n] += np.sin(2 * np.pi * (50 + 80 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 7) * 0.9 + rng.standard_normal(n) * np.exp(-tt * 30) * 0.3
    out = out / np.max(np.abs(out)) * 0.6
    w = wave.open(str(path), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()


def main():
    ep = json.loads(pathlib.Path(sys.argv[1]).read_text()); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    eid = ep["id"]; eras = ep["eras"]; n = len(eras)
    if not 7 <= n <= 11:
        raise SystemExit("use 7-11 eras")
    starts = [0.0] + [FIRST + STEP * i for i in range(n - 1)]
    dur = starts[-1] + LAST
    # hook v3 (17 Dec feedback): open on the NEWEST era for 0.9 s, then cut to the oldest one under the title
    PREVIEW = 0.9
    credits = []
    for e in eras:
        c = credit_for(e["photo"]); lic = c.get("license", "")
        if not any(lic.startswith(x) or x in lic for x in OK_LIC) or "NC" in lic or "ND" in lic:
            raise SystemExit(f"license not allowed for {e['photo']}: {lic}")
        credits.append(c)
    title = ep["title_lines"]
    spec = {"duration": dur, "font": str(HERE / "fonts" / "Oswald-Bold.ttf"), "font_size": 200, "text_y": 0.47,
            "title": {"lines": [[t, [255, 214, 10, 255] if i == 1 else [255, 255, 255, 255]] for i, t in enumerate(title)],
                      "until": FIRST, "y": 0.07, "size": 135},
            "pulses": [],
            "eras": [{"img": str(ROOT / eras[-1]["photo"]), "year": eras[-1]["year"], "start": 0.0, "crop": eras[-1].get("crop", [0, 0, 1, 1])}] +
                    [{"img": str(ROOT / e["photo"]), "year": e["year"], "start": (PREVIEW if i == 0 else s), "crop": e.get("crop", [0, 0, 1, 1])}
                     for i, (e, s) in enumerate(zip(eras, starts))]}
    tmp = out / f"{eid}_work"; tmp.mkdir(exist_ok=True)
    (tmp / "spec.json").write_text(json.dumps(spec, indent=1))
    sh(sys.executable, str(HERE / "render.py"), str(tmp / "spec.json"), str(tmp / "v.mp4"))
    sys.path.insert(0, str(ROOT / "tools/concepts")); import audio
    wav, style, spans = audio.build(tmp, dur, FIRST, starts[-1], eid, [PREVIEW] + starts[1:], ep.get("vo"), ep.get("music_style"))
    mp4 = out / f"{eid}.mp4"; audio.mux(tmp / "v.mp4.video.mp4", wav, mp4)
    # description with full attribution
    lines = []
    for e, c in zip(eras, credits):
        lic = c.get("license", ""); url = LIC_URL.get(lic, "")
        lines.append(f"{e['year']} – {e['what']}: photo by {c.get('author', 'unknown').strip()}, {lic}{(' ' + url) if url else ''}, via {c.get('source', 'Wikimedia Commons')}: {c.get('page', '')}")
    # CAPTION_STANDARD v1 (ported from claude/project-thread-0faqcc): hook line, one CTA, search line, credits, 3 hashtags
    pub = eid.split("_")[1]
    try:
        sys.path.insert(0, str(ROOT / "tools" / "caption")); import caption_check as cc
    except ImportError:
        cc = None
    cta = ep.get("cta_type") or (cc.cta_for(f"{pub[:4]}-{pub[4:6]}-{pub[6:8]}") if cc else "share")
    hook = ep.get("hook_line") or ep.get("intro", "")
    cta_line = ep.get("cta_line") or {
        "comment": ep.get("question") or "Which one did you own first? Drop the year.",
        "share": ep.get("share_line") or "Send this to someone who still has one of these.",
        "follow": "Follow for a new evolution every day.",
    }[cta]
    search = ", ".join(t for t in ep.get("tags", []) if t.lower() != "shorts")[:160]
    tags3 = ["shorts", "evolution"] + ep.get("hashtags", [])[:1]
    desc = (f"{hook}\n{cta_line}\n\n{search}\n\n"
            "Photo credits (cropped, resized, background blurred, color adjusted and year text added by Truetoon). "
            "Each adapted photo is shared under the same license as its original:\n" + "\n".join(lines) +
            "\n\nMusic and sound effects: original, made for this video.\nFont: Oswald (SIL Open Font License).\n"
            + ("Narration: AI voice.\n" if ep.get("vo") else "") + "\n"
            + " ".join("#" + t.replace(" ", "") for t in tags3))
    desc = desc.replace("<", "").replace(">", "")
    (out / f"{eid}_description.txt").write_text(desc)
    caps = {"channel": "evolution", "date": f"{pub[:4]}-{pub[4:6]}-{pub[6:8]}", "cta_type": cta, "title": ep["yt_title"],
            "hook_line": hook, "cta_line": cta_line, "youtube_description": desc, "pinned_comment": cta_line if cta == "comment" else None}
    (out / f"{eid}_captions.json").write_text(json.dumps(caps, indent=1, ensure_ascii=False))
    cap_errs, cap_warns = cc.check(caps) if cc else ([], ["caption_check.py not found"])
    # checks
    ebur = subprocess.run(["ffmpeg", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    hook = subprocess.run([sys.executable, str(ROOT / "tools/hook/hook_check.py"), str(mp4)], capture_output=True, text=True).stdout
    rep = {"id": eid, "duration_s": dur, "eras": n, "desc_bytes": len(desc.encode()), "loudness": [l.strip() for l in ebur.strip().splitlines()[-12:] if l.strip().startswith(("I:", "Peak:"))],
           "hook_check_pass": '"pass": true' in hook, "music_style": style, "vo": spans,
           "cta_type": cta, "caption_check_pass": not cap_errs, "caption_errors": cap_errs, "caption_warnings": cap_warns}
    (out / f"{eid}_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
