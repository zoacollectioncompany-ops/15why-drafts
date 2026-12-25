#!/usr/bin/env python3
"""Narrator VO + word clock for toonshort (Kokoro TTS, free, local).

  python3 make_vo.py SCRIPT.py WORKDIR [--voice am_michael] [--speed 1.27] [--gap 0.2]

SCRIPT.py defines LINES = [sentence, ...] and optional SAY = {index: spoken text} (e.g. years written out).
Optional PHON = {wrong IPA: right IPA} fixes foreign words (print k.tokenizer.phonemize(text, "en-us") to see the IPA).
Writes WORKDIR/vo.wav and WORKDIR/timing.json = {"words":[{"w","s","e","line"}], "lines":[{"i","s","e"}], "vo_end", "dur"}.
Word times are spread inside each sentence by letter weight (+ pauses at punctuation); good to ~0.1 s, enough for
one-word captions and pose timing. Target (skill rule 21): 55-66 s at ~3.7 words/s, speech from 0.00 s,
~0.75 s moving hold after the last word. Tune --speed until the printout says so.
Setup once: pip install kokoro-onnx soundfile; models in ~/tts_models (see toon/pipeline/RUNBOOK.md §0).
"""
import importlib.util, json, os, re, sys
import numpy as np, soundfile as sf

def arg(n, d): return type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d

def main():
    sp, work = sys.argv[1], sys.argv[2]; os.makedirs(work, exist_ok=True)
    spec = importlib.util.spec_from_file_location("s", sp); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    LINES, SAY = m.LINES, getattr(m, "SAY", {}); PHON = getattr(m, "PHON", {})
    voice, speed, gap = arg("--voice", "am_michael"), arg("--speed", 1.27), arg("--gap", 0.2)
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    def speak(text):
        if not PHON: return k.create(text, voice=voice, speed=speed, lang="en-us")
        ph = k.tokenizer.phonemize(text, "en-us")
        for x, y in PHON.items(): ph = ph.replace(x, y)
        return k.create(ph, voice=voice, speed=speed, is_phonemes=True)
    SR = 24000; t = 0.0; segs = []; words = []
    for i, l in enumerate(LINES):
        a, SR = speak(SAY.get(i, l)); a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.012)[0]; a = a[max(0, nz[0] - 120):nz[-1] + 600]; d = len(a) / SR
        ws = l.split(); wt = [max(2, len(re.sub(r"[^A-Za-z0-9]", "", w))) + (3 if w[-1] in ",.:?!" else 0) for w in ws]
        if i in SAY:   # weight digits by how they are spoken
            for j, w in enumerate(ws):
                if re.search(r"\d", w): wt[j] = 3 * len(re.sub(r"\D", "", w)) + 6
        tot = sum(wt); c = 0.0
        for w, x in zip(ws, wt):
            s = t + 0.03 + (d - 0.06) * c / tot; c += x; e = t + 0.03 + (d - 0.06) * c / tot
            words.append({"w": w, "s": round(s, 3), "e": round(e, 3), "line": i})
        segs.append((t, a)); t += d + (gap if i < len(LINES) - 1 else 0)
    end = t; total = end + 0.75
    out = np.zeros(int(total * SR) + 10, np.float32)
    for s, a in segs: o = int(s * SR); out[o:o + len(a)] += a
    sf.write(f"{work}/vo.wav", out, SR)
    json.dump({"words": words, "lines": [{"i": i, "s": round(s, 3), "e": round(s + len(a) / SR, 3)} for i, (s, a) in enumerate(segs)],
               "vo_end": round(end, 3), "dur": round(total, 3)}, open(f"{work}/timing.json", "w"))
    wps = len(words) / end
    print(f"words {len(words)}  vo {end:.1f}s  total {total:.1f}s  {wps:.2f} w/s  ->", "OK" if 55 <= total <= 66 and 3.4 <= wps <= 4.0 else "ADJUST --speed/--gap")

if __name__ == "__main__":
    main()
