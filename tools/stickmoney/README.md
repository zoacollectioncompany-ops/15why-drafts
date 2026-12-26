# stickmoney: black-and-white stick figures, only the money has colour

Look for the Money Mechanics "culture and money" test (24 Dec 2026). Everything is drawn in code on a canvas.
Fonts: Dela Gothic One and Yusei Magic (Google Fonts, SIL OFL). Voice: Kokoro am_michael. Music and bells: synthesised in `audio.py`.

Run inside an episode folder:

1. `python3 ../../../cartoon/make_vo.py script.py vo --speed 1.2 --gap 0.16` (its 55-66 s warning does not apply here)
2. `node rend.js still 0 5 10` writes test frames to `st/`; `node rend.js 0 304 p0.mp4` renders frames 0-303 (run 4 ranges at once, then concat)
3. `python3 audio.py` writes `mix.wav`
4. Mux: `acompressor=threshold=-22dB:ratio=3:attack=4:release=120:makeup=1,volume=15dB,aresample=192000,alimiter=limit=0.76:attack=2:release=60:level=0,aresample=48000` gave -14.4 LUFS, -2.2 dBTP

`scene.html`: `man()` draws a character (outfit, face, IK arms, walk phase), `bill()` the money, `mk()` lists the shots timed to the voice.
Rules for this look: no shake, no punch zoom, no whoosh, no percussive music, dark first frame with the title on it.

## Shared engine (from 25 Dec 2026)
New episodes use the shared `lib.js`, `scene.html`, `rend.js`, `audio.py` and `make.sh`; the episode folder holds only `script.py`, `ep.js` and `captions.json`.
The Japan episode keeps its own copies. Rules, topic queue and steps: `COUNTRY_SERIES.md`.

## Casa Lumi theme (from 26 Dec 2026)
`THEME=casa` makes `rend.js` load `casa.js` after `lib.js`: night-blue world, orange as the only colour, Lumi and the robe helpers. Without THEME nothing changes for MM. Rules and topics: `toon/japan/`.
