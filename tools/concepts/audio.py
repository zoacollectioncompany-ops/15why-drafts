"""Shared audio for Casa Lumi concept videos: a different music style per video, whooshes, optional AI voiceover.

build(tmp, dur, drop, end, seed, sfx_times, vo=None, style=None) -> path of the final stereo wav
  vo: [[start_s, "sentence"], ...] spoken by Kokoro TTS (free, local; models in ~/tts_models, see toon/pipeline/RUNBOOK.md §0).
      With a voiceover the music sits lower (about -24 LUFS) under the voice (about -16 LUFS).
mux(video_mp4, wav, out_mp4) -> copies the video, AAC audio, final loudness -15 LUFS, true peak <= -1.5 dBTP.
"""
import os, pathlib, subprocess, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
STYLES = ["edm", "trap", "synthwave", "lofi", "epic", "funk", "chiptune"]


def pick_style(seed):
    """Style from the episode id's date+slot so the 3 videos of a day and consecutive days differ."""
    import re, datetime
    m = re.search(r"_(\d{8})_(\d)_", seed)
    if m:
        d = datetime.date(int(m.group(1)[:4]), int(m.group(1)[4:6]), int(m.group(1)[6:]))
        return STYLES[(d.toordinal() * 3 + int(m.group(2))) % len(STYLES)]
    return None


def make_vo(tmp, vo, dur, voice="am_michael", speed=1.1):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    D = os.path.expanduser("~/tts_models"); k = Kokoro(D + "/kokoro-v1.0.onnx", D + "/voices-v1.0.bin")
    SR = 24000; out = np.zeros(int(dur * SR) + SR, np.float32); last_end = 0.0; spans = []
    for t, line in vo:
        a, SR = k.create(line, voice=voice, speed=speed, lang="en-us"); a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.012)[0]; a = a[max(0, nz[0] - 120):nz[-1] + 600]
        t = max(t, last_end + 0.05); i = int(t * SR)
        if i + len(a) > len(out):
            raise SystemExit(f"voiceover line runs past the video end: {line!r}")
        out[i:i + len(a)] += a; last_end = t + len(a) / SR; spans.append((round(t, 2), round(last_end, 2), line))
    p = pathlib.Path(tmp) / "vo.wav"; sf.write(p, out[:int(dur * SR)], SR)
    return p, spans


def build(tmp, dur, drop, end, seed, sfx_times, vo=None, style=None, voice="am_michael"):
    tmp = pathlib.Path(tmp)
    style = style or pick_style(seed) or ""
    env = dict(os.environ, BPM="160", DROP=str(drop), SEED=seed, STYLE=style)
    subprocess.run([sys.executable, str(ROOT / "tools/evolution/music.py"), str(tmp / "m.wav"), str(dur), str(end)], check=True, env=env)
    sys.path.insert(0, str(ROOT / "tools/evolution")); import make as evo
    evo.sfx(tmp / "sfx.wav", [max(0.2, t) for t in sfx_times], dur)
    spans = []
    if vo:
        vp, spans = make_vo(tmp, vo, dur, voice)
        fc = ("[0:a]loudnorm=I=-24:TP=-3[m];[1:a]volume=0.35,aformat=channel_layouts=stereo[w];"
              "[2:a]loudnorm=I=-16:TP=-2,aformat=sample_rates=44100:channel_layouts=stereo[v];"
              "[m][w][v]amix=inputs=3:normalize=0,alimiter=limit=0.85[a]")
        ins = ["-i", str(tmp / "m.wav"), "-i", str(tmp / "sfx.wav"), "-i", str(vp)]
    else:
        fc = "[0:a]loudnorm=I=-14:TP=-1.5[m];[1:a]volume=0.5,aformat=channel_layouts=stereo[w];[m][w]amix=inputs=2:normalize=0,alimiter=limit=0.85[a]"
        ins = ["-i", str(tmp / "m.wav"), "-i", str(tmp / "sfx.wav")]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", fc, "-map", "[a]", "-ar", "44100", str(tmp / "mix.wav")], check=True)
    return tmp / "mix.wav", style, spans


def mux(video, wav, out):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video), "-i", str(wav), "-filter_complex",
                    "[1:a]loudnorm=I=-14.5:TP=-2:LRA=11,aresample=44100[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
