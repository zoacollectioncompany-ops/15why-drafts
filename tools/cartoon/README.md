# tools/cartoon — Cartoon Shorts (rick-style-short) cloud pipeline

Skill + research kit: `skills/rick-style-short/` (SKILL.md = original Windows/Blender version, CLOUD.md = how we run it here).

| File | What |
|---|---|
| `make_vo.py` | Kokoro narrator VO + word clock `timing.json` (checks 55-66 s, ~3.7 w/s) |
| `music_bed.py` | placeholder calm bed (replace with one licensed real track when possible) |
| `toonchar.py` | 2D cartoon characters (styles, poses, mouth chatter, scene light, cast shadow) |
| `toonshort.py` | whole short from plates + shots + VO: eased camera, characters, inserts, one-word captions, -14 LUFS mix, camera speed gate |
| `examples/ice_king.py` | worked example (Frederic Tudor, 1806 ice to Martinique), plates in `photos/CS_TEST_ice-king/` |
