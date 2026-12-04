# Truetoon — üretim ve yayın el kitabı

Kanal: YouTube (kanal id `UCSc0lFid51mF2rCI-Gd5TJQ`, yükleme hesabı `kids` — adı Casa Lumi'den Truetoon'a değişiyor; hesap adı ve guard aynı kalır). Konsept: "True stories from history. Animated." İngilizce, genel izleyici (ABD/İngiltere/Kanada/Avustralya), 28–40 sn dikey çizgi film Short; her video GERÇEK, şaşırtıcı bir tarih hikâyesi. ÇOCUK KANALI DEĞİL: `made_for_kids` HER ZAMAN false.
Günde 4 video: 4 ayrı görev (slot 1–4), her görev YALNIZCA 1 video üretir. Eski Casa Lumi (İspanyolca çocuk) işi BİTTİ; `kids/` klasörüne ve eski videolara dokunma.

## Slotlar (yayın saatleri UTC; ABD Doğu = UTC-5 kışın)
| Slot | publish_at (UTC) | ABD Doğu | ABD Batı | Not |
|---|---|---|---|---|
| 1 | 12:30 | 07:30 | 04:30 | sabah yolculuğu, UK/Avrupa öğleden sonra |
| 2 | 17:00 | 12:00 | 09:00 | öğle arası |
| 3 | 22:30 | 17:30 | 14:30 | okul/iş çıkışı |
| 4 | 01:30 (ertesi gün) | 20:30 | 17:30 | akşam prime time |
`publish_at` = bu saatin, şu andan EN AZ 60 dk sonraki ilk gelişi. Saat yaz saatiyle kayarsa (Mart) aylık rapor önerir; kullanıcı onaylamadan değiştirme.

## 0. Kurulum
```
pip install --break-system-packages numpy scipy soundfile cairosvg kokoro-onnx pillow
mkdir -p ~/tts_models && cd ~/tts_models && curl -sL -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx && curl -sL -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
fc-list | grep -i Poppins   # yoksa Google Fonts'tan (OFL) indirip ~/.fonts'a koy, fc-cache -f
```
Depo: add_repo(owner `zoacollectioncompany-ops`, repo `15why-drafts`, access `push`) → `/home/claude/15why-drafts`. Truetoon dosyaları YALNIZCA `toon/` altında. `mm/`, `videos/`, `kids/` ve diğerlerine dokunma. Push reddedilirse `git pull --rebase` + tekrar push.

## 1. Dosyalar
- `toon/episodes/TH_002_eiffel.py` — REFERANS renderer (en yeni, kanıtlanmış). İçinde: `LINES` (sahne adı + metin), `EV` (sahne içi vuruş anları), Kokoro TTS (`am_michael`, hız 1.2, `tts` argümanı), `txt/badge/stamp/burst` yardımcıları, `sky/tower/person/bill/case/paper` çizimleri, `scene()` sahne dalları, kinetik kelime altyazısı (`caption`), ilerleme çubuğu, sentez müzik + SFX (`build_audio`), ffmpeg + loudnorm. Kullanım: `python3 X.py OUT tts` (sesleri üret) → `python3 X.py OUT --frame t1 t2 ...` (önizleme karesi) → `python3 X.py OUT` (tam render).
- `toon/pipeline/TOPICS.md` — konu adayları (numaralı). `toon/pipeline/LOG.csv` — üretilen/yayınlanan her video (kayıt; çakışmayı önler).
- `toon/episodes/<id>.py`, `toon/videos/<id>.mp4` — bölüm renderer'ı ve çıktı. Bölüm kimliği: `TH_<YYYYMMDD>_S<slot>_<kisa-konu>` (ör. `TH_20261206_S2_dancing-plague`).
- `toon/brand/` — profil ve banner.

## 2. Konu seçimi (ATLAS) — slotlar arası çakışma yok
1. `LOG.csv`'yi oku. TOPICS.md'de, numarası `slot` ile aynı kalanı veren (`numara % 4 == slot % 4`) ve LOG'da OLMAYAN, en küçük numaralı konuyu al. (Böylece 4 görev aynı konuyu seçemez.)
2. Konuyu DOĞRULA (§3). Doğrulanamıyorsa ya da çocuk dışı/uygunsuz çıkarsa LOG'a `rejected` yaz, aynı kalandaki sonraki konuya geç (en çok 3 deneme).
3. TOPICS.md biterse ya da hepsi reddedilirse: web aramasıyla yeni 8 aday ekle (aynı biçimde, doğrulanmış kaynak linkiyle) ve commit et.
4. Aynı gün aynı hikâye türünü (savaş/dolandırıcılık/bilim/hayvan…) arka arkaya seçme; son 4 LOG satırından farklı tür tercih et.

## 3. Doğrulama (VERITAS) — doğrulanmayan video YÜKLENMEZ
- Her olgusal cümle için EN AZ 2 bağımsız güvenilir kaynak aç (WebFetch): ansiklopedi/Smithsonian/BBC/Britannica/üniversite/arşiv. Wikipedia tek başına yeterli değil.
- Mit/rivayet olanı (yalnız eğlenceli anlatılan) "reportedly" diye çerçevele ya da konuyu at. Rakamı kaynakta gördüğün gibi yaz; uydurma ya da yuvarlayarak abartma yok.
- Kaynak listesi (başlık + URL) açıklamaya girer.

## 4. Senaryo (QUILL) — izlenme kuralları
- Süre 28–40 sn (hedef 30–36). 6–8 sahne, en çok ~85 kelime, kısa cümleler.
- 0. KARE: kanca metni ilk karede TAM okunur (boş sahne, açılış animasyonu, logo YOK). İlk cümle aynı zamanda kanca: şaşırtıcı iddia ya da soru; ilk 3 sn'de biter.
- İzleyici kaydırmasın: her 2–4 sn'de görsel olay (damga, patlama, kamera sarsıntısı, beyaz flaş kesme, karakter hareketi); ses vuruşları görsele oturur; kelime kelime altyazı.
- Hikâye sırası: kanca → bağlam → dönüm noktası → sonuç/şaşırtıcı son → TEK kısa soru (≤8 kelime, yorum çağrısı; ör. "Would you have fallen for it?").
- Ton: eğlenceli ama saygılı. Şiddet ayrıntısı, kan, ölüm şakası, trajedi eğlencesi, nefret/ayrımcılık, güncel siyaset, dini hakaret YOK. Gerçek ve yaşayan özel kişi yok; ölmüş tarihî kişiler serbest. 
- Tekrar yasağı: son 3 videodan farklı mekân, renk paleti, kamera düzeni, müzik tempo/melodisi. Kopya şablon video yayınlanmaz.

## 5. Üretim
1. `cp toon/episodes/TH_002_eiffel.py toon/episodes/<id>.py`. Yeniden yaz: başlık docstring, `LINES`, `EV`, `scene()` dalları, mekân/dekor/karakter çizimleri (yeni kıyafet/dekor için yeni fonksiyon; mevcut `person()` stilini koru: kalın lacivert kontur, düz canlı renk, iri yuvarlak kafa). `caption`, `frame_svg`, `build_audio`, ilerleme çubuğu, flaş/sarsıntı, loudnorm mantığı KORUNUR. Müzik tempo/nota dizisi her videoda farklı.
2. `python3 toon/episodes/<id>.py out tts` → sesler. `... out --frame <her sahneden 1–2 an ve 0.0>` → PNG'leri Read ile AÇ ve bak; düzelt. Sonra `python3 toon/episodes/<id>.py out` (render, birkaç dakika sürer; Pool(2)) → `toon/videos/<id>.mp4`.
3. Genel iyileştirme yaptıysan (hata düzeltmesi) TH_002'ye de işle.

## 6. Kalite kapısı (NANA) — geçmeyen video YÜKLENMEZ
- 0. kare ve her sahneden kare: kanca 0. karede okunuyor, yazım/büyük-küçük harf doğru, metin kırpılmıyor, altyazı karaktere/başlığa binmiyor, bozuk çizim yok.
- ffprobe: H.264 + AAC, 1080x1920, 30 fps, süre 28–40 sn, < 50 MB; ses -17…-15 LUFS (ffmpeg `loudnorm`/`ebur128` ile ölç); ses sessiz değil.
- Ses/anlatım anlaşılır; İngilizce doğru; tüm rakamlar §3 kaynaklarıyla eşleşiyor.
- Marka, logo, gerçek müzik, başka kanalın karakteri/başlığı yok.
- 2 düzeltme turundan sonra hâlâ geçmiyorsa: yükleme, LOG'a `failed` yaz, durumu raporla.

## 7. Yayın (kullanıcı onayı: 2 Aralık 2026 "her gün video paylaşsın, public paylaş, uygun saatlere göre planla"; 5 Aralık 2026 "günde 4 video, hepsi ayrı etkileşim saatlerinde")
Supabase projesi `lygrgfjhtkrbkwdgnqjb`, `execute_sql`; yanıtlar birkaç sn sonra `select status_code, content from net._http_response where id = <dönen id>`.
1. Videoyu `toon/videos/<id>.mp4` olarak commit + push; `https://raw.githubusercontent.com/zoacollectioncompany-ops/15why-drafts/main/toon/videos/<id>.mp4` 200 dönmeli. Push 403 verirse: yükleme YAPMA, videoyu SendUserFile ile gönder, LOG'a `push_failed` yaz, raporla.
2. `select public.fw_yt_call('/health','{"account":"kids"}'::jsonb);` → connected true (değilse `/ticket` ile giriş linki üret, rapora koy, yükleme yok).
3. `select public.fw_yt_call('/whoami','{"account":"kids"}'::jsonb);` → kanal id `UCSc0lFid51mF2rCI-Gd5TJQ` olmalı, değilse DUR.
4. `select public.fw_yt_call('/upload', jsonb_build_object('account','kids','episode','<id>','path','toon/videos/<id>.mp4','title',<başlık>,'description',<açıklama>,'tags',<jsonb dizi>,'category_id','27','language','en','made_for_kids',false,'contains_synthetic_media',false,'publish_at','<ISO UTC>'));` → ok true, channel_id doğru, privacy `private`, publish_at dolu.
5. `fw_yt_call('/video', jsonb_build_object('account','kids','video_id',<id>))` → status.publishAt doğru, `madeForKids` FALSE, uploadStatus doğrula. madeForKids true görünürse `/publish` ile `made_for_kids:false` düzelt ve tekrar doğrula; düzelmezse raporla.
6. Aynı videoyu İKİ KEZ yükleme; `/upload` zaman aşımına uğradıysa önce `select * from fw_yt_uploads where episode='<id>'`.
- Başlık: İngilizce, ≤70 karakter, merak uyandırır ama dürüst (clickbait yalan yok), sonda " #shorts". Açıklama: 1–2 cümle özet + boş satır + `Sources:` ve her kaynağın adı + URL'si + `Narration: AI voice. Animated retelling of a true story.` Etiket 5–8 (history, true story, animated history, konuya özel).
- ASLA `account` parametresiz ya da `mm`/başka hesapla çağırma. `fw_call` (TikTok), Windsor yazma eylemleri, Chrome KULLANMA. Eski videoların gizliliğine, kanal ayarlarına, yorumlara dokunma. Ücretli araç/kredi harcama yok.

## 8. Kayıt
`toon/pipeline/LOG.csv` satırı ekle (başlık satırı: `date_utc,slot,episode,topic_no,topic,status,video_id,publish_at_utc,duration_s,hook_type,note`) ve commit + push (`toon/` altı). Çakışma olursa `git pull --rebase`.

## 9. Rapor YOK (kullanıcı 5 Aralık 2026: "zamanlamalardan rapor gelmesin, ben sorarsam gönder")
Kullanıcıya mesaj ya da dosya GÖNDERME (SendUserMessage, SendUserFile kullanma). Sonucu LOG.csv'ye yaz: durum, video_id, yayın saati, süre ve sorun/neden `note` sütununda (hata, push_failed, rejected, failed dahil). Kullanıcı sorarsa LOG.csv ve `fw_yt_uploads`'tan raporlanır.
