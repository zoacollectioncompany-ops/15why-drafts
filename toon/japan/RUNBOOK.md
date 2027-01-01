# Casa Lumi: Japonya'nın tuhaf kuralları (japan_rules_v1)

Kullanıcı kararı, 26 Aralık 2026: Money Mechanics'in çöp adam animasyonu Casa Lumi'de de kullanılır; konu Japonya'da günlük hayatın şaşırtan kuralları. What If v1'in yerine geçer. Hedef: video başına 10.000+ izlenme.
Dayanak (24 Aralık taraması, 11.819 Short): 10 bin abone altı kanallarda 10.000+ izlenen video oranı "Japan" başlıklarında %12 (99 video, 30 kanal), "What if" başlıklarında %1 (179 video), genelde %6. Bu bir ilişkidir, garanti değildir.

## Format
- Tek kural, tek neden. 22–32 sn, 75–100 kelime, Kokoro am_michael, `--speed 1.2 --gap 0.16`. make_vo'nun "ADJUST" uyarısı (55–66 sn) burada geçersiz.
- İlk cümle: gündelik bir şey + beklenmedik anlamı ("In Japan, this robe says you're dead."). Soru yok, 10 kelimeyi geçmez.
- İskelet: iddia → "sen" masumca yaparsın → herkesin tepkisi → "You see," + hatanın ne olduğu → gerçek neden → doğrusu → rahatlatan espri → "Follow, before your next mistake in Japan." (ses + ekran).
- Hatanın tam ne olduğu ilk 5 saniyede söylenmez; merak 7. saniyeye kadar taşınır.
- Kahraman Lumi (bereli). Siyah-lacivert dünya; renkli tek şey konunun nesnesi, o da turuncu. Money Mechanics'in yeşil parası ve siyah zemini burada kullanılmaz.
- 1,5–3 sn'de bir yeni plan; ilk 5 sn'de iki kesme arası en çok 1,8 sn. Sarsıntı, ani zoom, whoosh, vurmalı müzik, beyaz flaş yok.
- Para konusu yapılmaz (Money Mechanics'e aittir).

## Doğruluk ve saygı
- En az 2 kaynak açılıp okunur, açıklamaya yazılır. Batıl inanç "people say / traditionally" diye anlatılır, gerçek gibi sunulmaz.
- Hata yapan hep Lumi'dir; Japonlarla, dinle, ölümle alay edilmez. Aksan taklidi, klişe yüz çizimi yok.
- Başka kanalların başlığı, metni, çizimi kopyalanmaz. Tarama yalnız konu talebini gösterir.

## Üretim
Bölüm klasörü `toon/japan/episodes/JP_<YYYYMMDD yayın>_<konu>/`, örnek: `JP_20261227_robe-of-the-dead`. Kökten T=tools/stickmoney.
1. `script.py`: LINES, SAY, PHON, DARK, BELLS. `python3 <kök>/tools/cartoon/make_vo.py script.py vo --speed 1.2 --gap 0.16`
2. `ep.js`: TITLE, KEY, mk(). Parçalar `tools/stickmoney/lib.js` ve `casa.js` (LUMI, wear, robe, folded, ghostHat, inn, tatami, lowtable, tag). Her videoda en az 1 yeni sahne ya da nesne.
3. `THEME=casa node <kök>/tools/stickmoney/rend.js still` → `st/` karelerine bak: başlık bereye değmesin, etiket kenardan taşmasın, kol yüzü ya da nesneyi kapatmasın, altyazı bacağa binmesin (yakın planda `desk(1345)`).
4. `THEME=casa <kök>/tools/stickmoney/make.sh out.mp4` (yaklaşık 20 sn). Beklenen −15…−14 LUFS, tepe ≤ −1 dB, `freeze_` satırı yok.
5. `tools/hook/hook_check.py out.mp4` → "pass": true. En çok 2 düzeltme turu.
6. `captions.json`: title, description, tags, category_id. Video `toon/japan/videos/<id>.mp4`.
7. Yayın yolu `toon/pipeline/RUNBOOK.md` §7, kayıt `toon/pipeline/LOG.csv` (note: `japan_rules_v1`).

## Değerlendirme
48 saatte 10.000+ → aynı türden 3 video daha. 48 saatte 1.500 altı ve Studio "izlemeye devam" oranı %50 altı → açılış türü değişir. 10 videoda 10.000 geçen yoksa konu değişir, kullanıcıya sorulur.
