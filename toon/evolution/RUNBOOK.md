# Casa Lumi — "Evolution of X" Shorts (3 a day)

User decisions (ZOA Agency, 16 Dec 2026): Casa Lumi (YouTube channel `UCSc0lFid51mF2rCI-Gd5TJQ`, upload account `kids`)
now publishes **3 "evolution of X" videos a day** in the style of the user's reference video; the cartoon history story
task is stopped. Each video is a new, never-used object. Publish automatically until the user says stop.
Photos come from free archival sources (user chose this over paid AI image generation). Every photo's license is
checked and fully credited in the description.

**17 Dec 2026: v2 edit is mandatory (user: same melody, same zoom, no voice, no 3-second hook). Read `toon/STANDARD_v2.md`
first. Build with `tools/evolution/make2.py` (narrated, varied transitions, captions, rotating music). The old format below
is kept only as history; `make.py` is no longer used for new videos.**

Old format (made by `tools/evolution/make.py`, retired 17 Dec 2026):
- 1080x1920, 30 fps, 14–20 s. 7–11 eras of one object, oldest → newest.
- 0–2.25 s: hook title on the first era (3 lines, 2nd line yellow: e.g. "150 YEARS OF" / "CAMERAS" / "IN SECONDS"), impact hit + pulse zooms.
- Then 1.5 s per era on the beat (160 BPM), zoom-blur whoosh cuts; last era holds 3.75 s.
- Big yellow Oswald year with black outline in the middle; object centred; blurred photo background fills 9:16.
- Original synthesized music + whooshes. No voiceover (the reference has none).

## Steps

1. **Setup.** Clone `zoacollectioncompany-ops/15why-drafts` (main). `pip install numpy pillow` if missing; ffmpeg must exist.
2. **Slot.** Slots (publish_at, UTC): **12:30, 18:30, 00:30**. Read `fw_yt_call('/stats', {"account":"kids"})` (check channel id
   `UCSc0lFid51mF2rCI-Gd5TJQ`, else STOP) and `select publish_at… from fw_yt_uploads where account=3 order by created_at desc limit 10`.
   publish_at = the first slot time ≥ 60 min from now that no other Casa Lumi video already uses and that is ≥ 5 h from
   every other scheduled/published video. One video per run.
3. **Topic.** First `[ ]` in `toon/evolution/TOPICS.md` whose object is not in LOG.csv nor in any channel title from /stats.
   Mark it `[x] <EVO id>` (id = `EVO_<YYYYMMDD of publish date>_<slot 1|2|3>_<object>`), commit + push at once
   so parallel runs do not take the same topic (`git pull --rebase` on conflict, re-check).
4. **Era plan.** The video must run up to today: include a 2010s era and end on a 2024–2026 model (user, 17 Dec 2026).
   Web-search a reliable timeline of the object; choose 8–11 eras with a real, documented year for each
   (first commercial/introduced year of that model or type). Write down the source URL per era (for LOG).
5. **Photos.** Write `photo_requests/<EVO id>.json`:
   `{"id": "<EVO id>", "assets": [{"name": "y<year>", "query": "<short model or type name>", "orient": "portrait", "providers": ["commons", "openverse"], "n": 6}, …]}`
   Short, specific queries work best on Commons (e.g. "StarTAC", "Western Electric 302", "Penny-farthing"). Commit + push to main;
   the `fetch-photos` Action downloads into `photos/<EVO id>/` with `credits.json`. Poll `git pull` every 20 s up to 8 min.
   For eras with no good result send ONE more request `<EVO id>b` with other queries. If < 7 good eras after that, take the next topic.
6. **Choose.** Make a contact sheet (PIL) and LOOK at every candidate. A photo is usable only if: the object of that era is
   clearly the main subject and fully visible; no watermark, date stamp, big logo/text overlay or person's face as focus;
   ≥ 700 px on the short side of the crop; license in credits.json is CC0, Public domain, CC BY or CC BY-SA (never NC/ND).
   Check the Commons page title/description matches the era (model and year). If the photo shows a later model, change
   the year label to that model's year or drop it — never label a photo with a year it does not show.
7. **Episode file.** `toon/evolution/episodes/<EVO id>.json` (see the docstring of `tools/evolution/make.py`; example:
   `EVO_20261217_0_phones.json`). Crop each photo around the object (fractions). `yt_title` = "150 Years of Cameras in Seconds #shorts"
   style (≤ 60 chars, Title Case, no question mark; the span must match first → last year). `title_lines` the same words in 3 lines.
   `intro` one sentence, `question` one short viewer question, 4–6 tags, 2 hashtags.
   **v2 (required):** add `label` (short model name) to each era, `hook_line` (first line of the description) and a `v2` block:
   `hook_lines` (2 lines, a claim, not "N years of X"), `beats` (5–8 narration lines; every era appears once; eras in between
   flash by; each line one repeatable fact with a source; last line a question), `voice` am_michael, `speed` 1.08–1.15,
   `music` (not the style of the previous Casa Lumi video in LOG), `seed`, `twist_beat`. Write years in `say` as digits and
   give a `speak` version with the year in words. Example: `EVO_20261217_0_phones.json`.
8. **Build.** Setup Kokoro once (`toon/STANDARD_v2.md` Tools). `python3 tools/evolution/make2.py toon/evolution/episodes/<EVO id>.json /tmp/evo`.
   Use `<id>_v2.mp4` and `<id>_v2_description.txt` in step 9. The report must show `hook_check_pass: true`,
   18–30 s, words_per_s 2.5–3.1, I between −16 and −14 LUFS and true peak ≤ −1 dBTP. Extract one frame per era
   (`ffmpeg -ss <start+0.7>`) and look at them: object centred and not cut, year readable, no stray text. Fix crops and rebuild
   (max 2 rounds).
9. **Publish.** Copy to `toon/videos/<EVO id>.mp4`, commit + push main; raw.githubusercontent.com URL must return 200.
   `fw_yt_call('/health', {"account":"kids"})` connected true, `/whoami` channel id correct. Then
   `fw_yt_call('/upload', {account:'kids', episode:<EVO id>, path:'toon/videos/<EVO id>.mp4', title:<yt_title>,
   description:<contents of <EVO id>_description.txt>, tags:<tags>, category_id:'27', language:'en', made_for_kids:false,
   contains_synthetic_media:false, publish_at:<slot ISO>})` (use $d$…$d$ dollar quoting for the description). Read the
   response from `net._http_response`; then `/video` → madeForKids false, publishAt correct. Never upload the same video twice
   (if a call times out, check `fw_yt_uploads where episode=<EVO id>` first).
10. **Panel + log.** If `/mnt/project-files/` exists, copy the mp4 to `/mnt/project-files/panel/outputs/<EVO id>.mp4`.
    If the claude-artifacts db tools are available, `db_write` (slug `8e282e06-2d5b-4146-82c9-89a3d32f3cf7`, op merge,
    path `jobs/<EVO id>`) with {title, stages:["Konu","Fotoğraflar","Kurgu","Kontrol","Yayın"], stage, status
    (calisiyor/bitti/hata), progress, detail, output, updatedAt: epoch ms}; update it at each step if you can.
    Append a row to `toon/evolution/LOG.csv` (`date_utc,episode,topic,status,video_id,publish_at_utc,duration_s,eras,note`;
    note = era sources + problems) and push.

## Hard rules
- Only `fw_yt_call` with account `kids`. No other channel, no TikTok/Instagram, no Chrome, no paid tools or credits
  (Higgsfield, Vercel AI Gateway, fal, ElevenLabs…). Canva AI images are allowed but not needed.
- Never publish a video whose photo licenses are not all checked and credited, or whose checks failed. Log the reason.
- Do not touch the old cartoon files (`toon/episodes`, `toon/pipeline`), `kids/`, or other channels' folders.
- Do not message the user; results go to LOG.csv (and the panel). Never claim something happened that did not.
