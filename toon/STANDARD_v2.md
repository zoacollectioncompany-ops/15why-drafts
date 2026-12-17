# Casa Lumi edit standard v2 (17 Dec 2026)

Why: the user (ZOA Agency, 17 Dec 2026) said the videos all use the same melody and the same zoom effects, look bad,
do not grab attention in the first 3 seconds, and need a voice. They asked for viral-channel research and better videos.
Every new Casa Lumi video follows this standard. The old silent edit (`make.py`, truesize without `v2`) is retired.

## Research behind it (17 Dec 2026, web; YouTube itself could not be opened from the cloud)
- A hook has about 1 s; speak in the first 0.5 s, captions from the first word; a slow zoom on a still with music only is the
  weakest opening (vidIQ viral hooks guide; virvid.ai "first 3 seconds" guide).
- Shorts that keep 70–90 % of viewers past the swipe do best; below 60 % rarely take off (Paddy Galloway, 5,400 Shorts study).
- Strong hook shapes: "Did you know…", "X vs Y…", a direct indignant claim ("Your map lied to you"; TikTok @vankovajaja ~5M).
- Evolution/map hits move fast through items (~0.5 s) and hold only on the 3–4 the voice talks about.
- Narration 150–175 words/min (2.5–2.9 words/s), cut gaps over 0.3 s, talk about highlights, not every year.
- Duck the music under the voice; a pattern interrupt (music break + riser) before the twist; never reuse one loop.
- Hits pick a surprising angle with a payoff; templated "X across the years" slideshows stay under 1K views.

## Rules (checked by the tools)
1. **Voice from 0.00 s.** English AI narrator (Kokoro TTS `am_michael`, free, local), 2.5–3.0 words/s. Line 1 is the hook,
   5–9 words, a claim or surprise ("This was a phone. Seriously.", "Your map has been lying to you.", "In 1922, you
   listened to the radio with headphones."). Never "Today we look at…".
2. **Frame 0 = the most striking picture + 2-line hook text** (top third, 2nd line yellow). No title card over a still.
3. **Something changes at least every 1.8 s** (`hook_check_pass: true`): cuts, slides, "second angle" reframes, shakes.
4. **Variety:** no transition and no camera move twice in a row. Transitions: slide, slide-up, whip pan, pop, spin, flash cut.
   Moves: push, pull, pan left/right, rise, drift. Zoom-blur on every cut is not used any more.
5. **Narrate highlights:** 5–8 short lines; the eras in between flash by (0.6 s). Each line has one fact a viewer would
   repeat (price, nickname, first-ever). Every fact must come from a reliable page (note it in LOG).
6. **Captions:** burned in, word by word (≤ 3 words on screen, active word yellow), above the bottom YouTube UI.
7. **Music:** original, one of `marimba | cinematic | funk | lofi | synth` with a seed; do not use the same style as the
   previous Casa Lumi video. It breaks for one bar before the twist line and comes back fuller. Ducked under the voice.
8. **SFX match the move:** whoosh on slides, pop on reveals, riser into the twist, impact on frame 0, ding on the end.
9. **Ending:** the last line is a question that sends the viewer back ("Which one did you own first?").
10. **Up to today (user, 17 Dec 2026):** an evolution video always ends in the present: the last era is a model from
    2024–2026 (current year), the line before it covers the 2010s. Ask for those photos in the first photo request.
11. **Sound to the last frame:** the music comes back up after the last word and plays to the end (no silent tail).
12. **Length:** 18–30 s. Loudness −16…−14 LUFS, true peak ≤ −1 dBTP.

## Tools
- Evolution: `python3 tools/evolution/make2.py <episode.json> <out>` (episode needs a `v2` block, see the docstring and
  `toon/evolution/episodes/EVO_20261217_0_phones.json`). Output `<id>_v2.mp4`, `<id>_v2_description.txt`, `<id>_v2_report.json`.
- True size / map myth: `python3 tools/concepts/truesize.py <episode.json> <out>` with a `v2` block
  (`{"voice","speed","music","seed","lines":{"hook","move","ratio","fill","end"}}`; country names are spoken as they land).
  Example: `toon/concepts/episodes/CON_20261218_truesize-africa.json`. Output `<id>_v2.mp4` etc.
- Setup once per run: `pip install --break-system-packages kokoro-onnx soundfile` and the two model files in `~/tts_models`
  (`toon/pipeline/RUNBOOK.md` §0 has the curl lines).
- Speed race has no v2 yet: Wednesdays use TRUE SIZE v2 until `speedrace.py` gets a `v2` mode.
