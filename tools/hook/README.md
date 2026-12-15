# tools/hook — first 5 seconds

- `hook_check.py VIDEO` measures visual events in 0–5 s (cuts, punch-ins, big moves; captions alone don't count). PASS = first event ≤1.0 s, ≥3 events, no static stretch ≥1.8 s.
- `hook_boost.py IN OUT [--headline "A|B"] [--gentle] [--beat 1.2]` adds a snap-in zoom at 0, a jump zoom every beat until ~5 s, whoosh/hit SFX under the voice, and an optional top headline. Re-encodes once (~10 s per minute of video on 4 cores). After 5 s the framing is untouched.

Rules: ../../HOOK_STANDARD.md
