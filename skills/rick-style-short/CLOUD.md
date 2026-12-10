# rick-style-short in the ZOA cloud content office (added 10 Dec 2026)

The original skill (SKILL.md) is built for a Windows PC with Blender 5.3 + an NVIDIA GPU, Poly Haven textures and
Freesound sounds, ~5 h of rendering per short. Our daily routines run in a cloud container where Poly Haven,
Freesound and Hugging Face are blocked and there is no GPU. So here the skill is used like this:

| Skill rule | Cloud version |
|---|---|
| Story (phase 1), script shape, 55-66 s, ~3.7 w/s, "You see," pivot, last word = payoff, never real names | **Unchanged.** Facts verified with sources in a SOURCES file. |
| Blender sets with Poly Haven textures, one sun | One painted 3D-look plate per set: Canva AI `generate-image` (PORTRAIT_9_16, "stylized 3D animated film background plate ... one strong sun, crisp shadows, no people, no text") → full-res via create-design + export (1620x2880) → `tools/visual/assets.py --url`. Check every plate for text Canva adds (crop around it). |
| 2D cards flat to camera, lit by the scene, real shadows | `tools/cartoon/toonchar.py`: bean body + white wonky head + stick limbs, per-set key-light gradient + violet cast shadow. |
| Eased move-land-hold camera, framing change every ~2 s | `tools/cartoon/toonshort.py` camera keys (smootherstep), built-in speed gate (warns > 0.6 fw/s). Hard cuts between sets only. |
| Lip-synced chatter, moving holds, blinks | Mouth chatter on 2s from the VO lines, breathing/sway/blinks every frame, camera micro-drift → freezedetect = 0. |
| VO -14 LUFS, one calm bed -31 LUFS, one real SFX per action | Kokoro TTS (`tools/cartoon/make_vo.py`), placeholder synth bed (`music_bed.py`) until a licensed track is added; no SFX yet (Freesound blocked). |
| One-word captions at ~70 % height | Built into toonshort. |
| motion_check / shimmer / camera gate | freezedetect + toonshort camera gate; the kit's Python checkers in `kit/` still run on rendered frames if needed. |

Run (≈4 min for 60 s on 4 CPUs):
```
python3 tools/cartoon/make_vo.py SCRIPT.py WORK --speed 1.27      # prints w/s + length, aim 55-66 s
python3 tools/cartoon/music_bed.py WORK/bed.wav 70
python3 tools/cartoon/toonshort.py EPISODE.py OUT.mp4 --preview 1,8,20   # check stills first
python3 tools/cartoon/toonshort.py EPISODE.py OUT.mp4
```
Worked example: `tools/cartoon/examples/ice_king.py` (test short, 10 Dec 2026, not published).
Daily task prompts are NOT switched to this style yet (MM story test until 17 Dec, visual v3 A/B 11-24 Dec).
