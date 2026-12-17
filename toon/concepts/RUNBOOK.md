# Casa Lumi — daily viral concept (3 videos a day)

User decision (ZOA Agency, 17 Dec 2026, card "3 slot da günün konsepti"): every day Casa Lumi gets a **different viral
concept**, and all 3 daily slots of that day use that day's concept (3 different topics). Based on the 17 Dec research of
viral faceless Shorts (see "Why these concepts"). Publish automatically until the user says stop. Never repeat a topic.

## Concept of the day (by the UTC date of `publish_at`)

| Day | Concept | Tool | Status |
|---|---|---|---|
| Mon | EVOLUTION of an object ("150 Years of Cameras in Seconds") | `toon/evolution/RUNBOOK.md` | ready |
| Tue | TRUE SIZE — what fits inside a big country/continent ("What Fits Inside Africa?") | `tools/concepts/truesize.py`, steps below | ready |
| Wed | SPEED RACE — 100 m race at real top speeds, real-time clock ("Usain Bolt vs Cheetah vs Sloth") | `tools/concepts/speedrace.py`, steps below | ready |
| Thu | SIZE TO SCALE — smallest → biggest line-up ("wait for the last one") | not built yet | fallback: TRUE SIZE |
| Fri | MAP MYTH — a country slides to its real size next to another (Greenland vs Africa, Alaska vs USA, UK vs …) | `truesize.py` with `mover` | ready |
| Sat | EVOLUTION | `toon/evolution/RUNBOOK.md` | ready |
| Sun | TRUE SIZE | `truesize.py` | ready |

When a concept is "not built yet", use its fallback. When the user or a later thread builds a tool, it updates this table.
Episode id: `CON_<YYYYMMDD of publish date>_<slot 1|2|3>_<concept>-<topic>` (EVOLUTION days keep the `EVO_` id of the evolution runbook).

## User feedback 17 Dec 2026 (applies to EVERY format, evolution included)
"Videoların hepsinde aynı ses var arkada. Ve çok titriyor efektlerden dolayı. Bundan sonrakileri hem farklı şarkılarla yap
hem de çok titremesin efektlerde. Aynı zamanda ilk 3 saniyede hala çok dikkat çekici yapmıyorsun. Ve bazı videolar için
arkaya konuşma koyabilirsin."
- **Music:** `tools/evolution/music.py` now has 7 styles (edm, trap, synthwave, lofi, epic, funk, chiptune) plus key and
  chord-progression changes. All tools pick the style from the date + slot in the episode id, so consecutive videos differ.
  Leave `music_style` out unless the topic clearly asks for a mood (e.g. `epic` for dinosaurs, `chiptune` for game consoles).
  Never use the same style as the previous Casa Lumi video (check the last LOG rows, they record `music_style`).
- **No shaking:** the tools no longer use zoom-blur punches or beat pulses. Do not add shakes, flashes, RGB splits or
  `tools/hook/hook_strong.py` to Casa Lumi videos. Movement comes from clean camera cuts and smooth moves only.
- **First 3 seconds:** every format opens on its most striking picture on frame 0 (evolution: the NEWEST model for 0.9 s,
  then a cut to the oldest; true size: the mover filling the screen, then a cut to the wide map; speed race: the race is
  already running in a close-up). Hook lines must be a bold claim or a direct question, ≤ 3 words per line.
  `hook_check_pass` must still be true.
- **Voiceover:** the **slot 2** video of each day gets an AI voiceover (`vo` in the episode: 4–8 short spoken lines,
  `[start_s, "text"]`, first line at 0.0 s, numbers written as words, only facts that are in the video, conversational,
  no "in this video"). Slots 1 and 3 stay music-only. Kokoro (free, local) speaks it; setup once:
  `pip install kokoro-onnx soundfile` and the two model files from toon/pipeline/RUNBOOK.md §0 into `~/tts_models`.
  The tool writes "Narration: AI voice." in the description. If Kokoro cannot be installed, make the video without `vo`
  and note it in the LOG. Listen check: the report's `vo` list must show every line placed before the video ends.
- Log `music_style` and `vo: yes/no` in the LOG note.

## Slots
Same as the evolution runbook step 2: 12:30, 18:30, 00:30 UTC, first free slot ≥ 60 min from now, ≥ 5 h from every other
Casa Lumi video (check `fw_yt_uploads where account=3` and `/stats`). The concept is the one of the publish date's weekday.

## TRUE SIZE / MAP MYTH steps (truesize.py)
1. Setup as in the evolution runbook (clone main, `pip install numpy pillow`, ffmpeg).
2. Topic: first `[ ]` in `toon/concepts/TOPICS_truesize.md` of the right type (Tue/Sun = FIT, Fri = MYTH). Mark it
   `[x] <id>` and push at once.
3. Facts: web-search the target's and every candidate country's official area (Wikipedia/CIA World Factbook). The video
   shows areas computed from the map; they must be within 10 % of the official ones, otherwise leave that country out.
4. Episode `toon/concepts/episodes/<id>.json` (example: `CON_20261218_truesize-africa.json`): `target` (a Natural Earth
   CONTINENT name such as "Africa", "South America", or an ADM0_A3 code such as "RUS", "BRA", "AUS", "USA", "CAN", "CHN"),
   `target_name`, `fill` (8–14 candidates, biggest first; famous countries the audience knows), optional `hints`
   {code: [lat, lon, spin]} for the 2–3 biggest, `must` (codes that have to fit), `seeds` [1,2,3,4], `max_fill` ≤ 11.
   MYTH days add `mover` (code), `mover_name`, `mover_to` [lat, lon] next to the target at its latitude.
   `hook_lines` 2 short lines (2nd yellow; e.g. "YOUR MAP" / "LIED TO YOU", "RUSSIA IS" / "NOT THAT BIG"),
   `yt_title` ≤ 60 chars no question mark ("What Really Fits Inside Russia #shorts"), and caption lines:
   `hook` (≤ 90 chars, does not repeat the title or give the answer), `cta_line` (one CTA of the day's type from
   `python3 tools/caption/caption_check.py --cta-for <publish date>` if that file exists, else share), `search`
   (3–5 search phrases), `hashtags` (2), `tags` (4–6).
5. Stills first: `ONLY=0.5,4,9,14,20 python3 tools/concepts/truesize.py <episode> /tmp/con` and LOOK at them: shapes
   inside the target (little spill), labels readable, no label on top of another, title not covering the map's key part.
   If a seed gives a poor fill, set `seeds` to the best one so the final render matches the stills.
6. Render: same command without ONLY. Report must show `hook_check_pass: true`, I between −16 and −14 LUFS, true peak
   ≤ −1 dBTP, `filled_pct` ≥ 50. Extract 4 frames from the mp4 and look at them. Max 2 fix rounds.
7. Publish exactly as evolution runbook step 9 (copy to `toon/videos/<id>.mp4` on main, `/health`, `/whoami`,
   `/upload` with account `kids`, category_id `27`, language `en`, made_for_kids false, contains_synthetic_media false,
   description = `<id>_description.txt`, then `/video` check). Never upload the same video twice.
8. Panel + log: copy the mp4 to `/mnt/project-files/panel/outputs/` if it exists, panel job as in the evolution runbook,
   and a row in `toon/concepts/LOG.csv` (`date_utc,episode,concept,topic,status,video_id,publish_at_utc,duration_s,note`).

## SPEED RACE steps (speedrace.py)
1. Setup as above. Topic: first `[ ]` in `toon/concepts/TOPICS_speedrace.md`; mark `[x] <id>` and push at once.
2. Racers: 5–8 that the audience knows, with one famous human or machine as the anchor and one very slow "joke" racer
   at the bottom. Web-search each top speed (km/h) from a reliable page (Wikipedia, Guinness, National Geographic,
   Britannica, official specs) and put the URL in `source`. Mix up the lane order so the winner is not obvious.
   `emoji` must be a single Noto Color Emoji character that shows that racer (check it in the stills).
3. Episode `toon/concepts/episodes/<id>.json` (see the docstring of `tools/concepts/speedrace.py`): `hook_lines`
   (e.g. "100 M RACE" / "WHO WINS?", "BOLT VS ANIMALS" / "WHO WINS?"), optional `mid_line`, `end_lines`, `max_race_s` 9–12,
   and the caption fields (`hook`, `cta_line`, `search`, `hashtags`, `tags`, `yt_title`) as in the TRUE SIZE step 4.
4. Stills `ONLY=1,3.5,6.5,11,16 python3 tools/concepts/speedrace.py <episode> /tmp/sr`, look: names readable, icons face
   right or front and match the name, results column readable. Then render without ONLY: `hook_check_pass: true`,
   I −16…−14 LUFS, peak ≤ −1. Publish, panel and LOG as TRUE SIZE steps 7–8.

## Hard rules
Same as `toon/evolution/RUNBOOK.md` (only `fw_yt_call` with account `kids`, no other channel, no paid tools, no
messages to the user, do not touch the cartoon or kids folders, never claim something happened that did not).
Map data is Natural Earth (public domain, credited in the description by the tool).

## Why these concepts (YouTube search, 17 Dec 2026)
- True size / maps: "How Many Countries Fit in the Pacific? (True Size)" 2.7M views in 1 day; "Russia vs Pluto Size" 5.8M in 3 days.
- Speed: "Speed Kings of the Animal Kingdom" 16M; "Top 5 Fastest Animals in the World" 21M.
- Size to scale: "Tallest statue size comparison" 58M; "Universe Size Comparison" 20M.
- Evolution: "Evolution of Venom" 35M; "Human Evolution in Under 60 Seconds" 4.7M.
- What's inside: "What's inside Nutella?" 31M; "What's Inside Apple's $129 USB-C Cable?" 2M in 2 days.
Price-over-time and "then vs now price" Shorts were weak (mostly < 1K), so they are not in the rotation.
