# tools/hook — first 5 seconds

- `hook_check.py VIDEO` measures visual events in 0–5 s (cuts, punch-ins, big moves; captions alone don't count). PASS = first event ≤1.0 s, ≥3 events, no static stretch ≥1.8 s.
- `hook_strong.py IN OUT [--headline "A|B"] [--gentle] [--beat 1.0]` (hook v2, DEFAULT): clean, readable frame 0 (it is the feed thumbnail; no flash, 1.06x zoom only), a motion-blurred whip-pan cut every beat alternating wide/tight (tight shots tilt down so a burned-in title leaves cleanly), camera shake + RGB split on landing, audible whoosh/hit SFX (-5 dB), headline drawn after the camera move with a pop-in. numpy + Pillow + ffmpeg; ~30 s per video.
- `hook_boost.py` (v1, fallback only; too subtle on a phone) IN OUT [--headline "A|B"] [--gentle] [--beat 1.2]` adds a snap-in zoom at 0, a jump zoom every beat until ~5 s, whoosh/hit SFX under the voice, and an optional top headline. Re-encodes once (~10 s per minute of video on 4 cores). After 5 s the framing is untouched.

Rules: ../../HOOK_STANDARD.md
