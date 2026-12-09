# Truetoon — üretim ve yayın el kitabı

Kanal: YouTube (kanal id `UCSc0lFid51mF2rCI-Gd5TJQ`, yükleme hesabı `kids` — adı Casa Lumi'den Truetoon'a değişiyor; hesap adı ve guard aynı kalır). Konsept: "True stories from history. Animated." İngilizce, genel izleyici (ABD/İngiltere/Kanada/Avustralya), 28–40 sn dikey çizgi film Short; her video GERÇEK, şaşırtıcı bir tarih hikâyesi. ÇOCUK KANALI DEĞİL: `made_for_kids` HER ZAMAN false.
Günde 4 video: 4 ayrı görev (slot 1–4), her görev YALNIZCA 1 video üretir. 5 Aralık 2026'dan itibaren slot 1 ve 3 = YENİ hikâye (orijinal), slot 2 ve 4 = VARYASYON (bkz. §2b). Büyüme kuralları §4b zorunlu. Eski Casa Lumi (İspanyolca çocuk) işi BİTTİ; `kids/` klasörüne ve eski videolara dokunma.

## Slotlar (yayın saatleri UTC; ABD Doğu = UTC-5 kışın) — 6 saat arayla (kullanıcı onayı 5 Aralık 2026)
| Slot | Tür | publish_at (UTC) | ABD Doğu | ABD Batı | Not |
|---|---|---|---|---|---|
| 1 | orijinal | 12:30 | 07:30 | 04:30 | sabah yolculuğu, UK/Avrupa öğleden sonra |
| 2 | varyasyon | 18:30 | 13:30 | 10:30 | öğle arası |
| 3 | orijinal | 00:30 (ertesi gün) | 19:30 | 16:30 | akşam prime time |
| 4 | varyasyon | 06:30 | 01:30 | 22:30 | Avustralya akşamı (Sidney 17:30) |
Bu tablo, görev promptunda yazan eski yayın saatinin (17:00 / 22:30 / 01:30) YERİNE geçer. Kanalda iki yayın arası en az 6 saat olsun: yüklemeden önce `fw_yt_uploads` (account `kids`) son publish_at'ine bak; yeni publish_at ondan 6 saatten yakınsa, bir sonraki boş slot saatine kaydır ve LOG `note`'una yaz.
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
1. (Yalnızca orijinal slotlar 1 ve 3; varyasyon slotları §2b'ye gider.) `LOG.csv`'yi oku. TOPICS.md'de LOG'da OLMAYAN konulardan: slot 1 tek numaralıların, slot 3 çift numaralıların en küçüğünü al (böylece iki görev aynı konuyu seçemez). Konu §4b konu filtresine uymalı; uymayanı atla (LOG'a yazma, sadece geç).
2. Konuyu DOĞRULA (§3). Doğrulanamıyorsa ya da çocuk dışı/uygunsuz çıkarsa LOG'a `rejected` yaz, aynı kalandaki sonraki konuya geç (en çok 3 deneme).
3. TOPICS.md biterse ya da hepsi reddedilirse: web aramasıyla yeni 8 aday ekle (aynı biçimde, doğrulanmış kaynak linkiyle) ve commit et.
4. Aynı gün aynı hikâye türünü (savaş/dolandırıcılık/bilim/hayvan…) arka arkaya seçme; son 4 LOG satırından farklı tür tercih et.

## 2b. Varyasyon slotları (2 ve 4)
Amaç: tutan hikâyeyi farklı kancayla yeniden denemek (TikTok/Shorts algoritması aynı hikâyenin ikinci versiyonuna yeni test havuzu verir).
1. `select public.fw_yt_call('/stats','{"account":"kids"}'::jsonb);` ile kanal videolarının izlenmelerini oku (kanal id `UCSc0lFid51mF2rCI-Gd5TJQ` değilse DUR). Son 14 günde yayınlanmış, en az 48 saattir yayında olan ve EN ÇOK izlenen orijinal videoyu seç. LOG'da bu videonun 2'den fazla varyasyonu varsa bir sonrakini seç. Uygun video yoksa (veri yok/yeni) bugün yayınlanan en son orijinal videonun konusunu kullan; o da yoksa §2'deki gibi orijinal üret ve `note`'a "varyasyon kaynağı yok" yaz.
2. Aynı hikâyeyi ve aynı doğrulanmış kaynakları kullan (yeni olgu eklersen §3 aynen geçerli). DEĞİŞENLER: kanca cümlesi ve 0. kare (ilki iddia ise bu soru, ya da tersi; farklı kahraman pozu/nesne), sahne sırası (ör. sondan başla), renk paleti, müzik. Başlık farklı olmalı. Kopya video yasağı geçerli: aynı karelerle yeniden yükleme YOK; renderer yeni dosyada yeniden yazılır.
3. Bölüm kimliği: `TH_<YYYYMMDD>_S<slot>_<kisa-konu>-v<n>`; LOG'da `topic_no` kaynağın numarası, `note`'a `variant_of=<kaynak episode>` yaz.
4. Kanalda bir video 5.000+ izlenmeyi geçince: varyasyon slotları o videonun KALIBINI (hikâye türü + kanca biçimi) YENİ bir konuyla dener; kalıbı LOG `note`'una `winner_pattern=...` olarak yaz.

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

## 4b. Büyüme kuralları (kullanıcı onayı 5 Aralık 2026; §4 ile çelişirse bu geçerli)
Veri: en iyi Truetoon videosu Eiffel dolandırıcısı (≈1.200 izlenme); tüm kanallarda videolar ilk test havuzunda kalıyor, paylaşım/yorum sıfır. Kural seti bunu kırmak için:
- KONU FİLTRESİ: önce "bir kişi + inanılmaz yaptığı şey" (dolandırıcılar, sahtekârlar, tuhaf savaşlar, absürt yasalar, akıl almaz kaçışlar, şans eseri buluşlar). Tarihle, yıl sayısıyla ya da kavramla açılan soyut konular (antlaşma, ekonomi politikası) seçilmez.
- KANCA (0. kare): kişi + yaptığı inanılmaz şey çizimde ve metinde aynı anda; izleyiciye "you" ile bağla. Örnek: "This man sold the Eiffel Tower. Twice." / "Would you buy a tower from this man?" Yıl ya da yer adıyla açılış ("In 1859…") YASAK; yıl en erken 2. sahnede.
- İLK 2 SANİYE (7 Aralık 2026 analizi): kanca cümlesi en çok 7 kelime ve 2,0 sn'de biter; 1,0 sn'den önce ilk görsel olay (damga, zoom, karakter hareketi). Veri: kişi + inanılmaz eylem kancaları 800–1.270 izlenme aldı (Eiffel, Dancing, Bear corporal), yer/nesne ile açılanlar 6–104'te kaldı (Pig War, Radio trick, Marathon).
- PAYLAŞIM ANI: son sahneden önce seslendirme + ekranda tek satır: "Send this to someone who ___." (konuya uygun; ör. "…who trusts everyone").
- YORUM SORUSU: son soru 2 seçenekli ve tek kelimeyle cevaplanır (ör. "Genius or villain?"), ≤8 kelime.
- DÖNGÜ: son cümle ilk kareye bağlansın (video başa sarınca anlam devam etsin).
- KAYIT: LOG `note`'una `growth_rules_v1` yaz; `hook_type` sütununa claim/question. Başarı eşiği YouTube 3.000+ izlenme.

## 5. Üretim
1. `cp toon/episodes/TH_002_eiffel.py toon/episodes/<id>.py`. Yeniden yaz: başlık docstring, `LINES`, `EV`, `scene()` dalları, mekân/dekor/karakter çizimleri (yeni kıyafet/dekor için yeni fonksiyon; mevcut `person()` stilini koru: kalın lacivert kontur, düz canlı renk, iri yuvarlak kafa). `caption`, `frame_svg`, `build_audio`, ilerleme çubuğu, flaş/sarsıntı, loudnorm mantığı KORUNUR. Müzik tempo/nota dizisi her videoda farklı.
2. `python3 toon/episodes/<id>.py out tts` → sesler. `... out --frame <her sahneden 1–2 an ve 0.0>` → PNG'leri Read ile AÇ ve bak; düzelt. Sonra `python3 toon/episodes/<id>.py out` (render, birkaç dakika sürer; Pool(2)) → `toon/videos/<id>.mp4`.
3. Genel iyileştirme yaptıysan (hata düzeltmesi) TH_002'ye de işle.

## 5b. Görsel kalite v2 (kullanıcı 8 Aralık 2026: "3D animasyon, gerçek fotoğraf, Canva görselleri kullan, videolar daha ilgi çekici olsun") — ZORUNLU
Depo kökündeki `VISUAL_STANDARD.md`'yi oku ve uygula; bu bölüm ile görev promptundaki "görüntü kodla çizilir / Canva üretimi yok" satırlarının yerine geçer (kişi + doğrulama + yayın kuralları aynen).
- Kendi çizgi film renderer'ın (TH_002 tabanı) videonun omurgası ve 0. kare kaynağıdır. Render bittikten sonra en az 2 "vay" çekimi ekle (`tools/visual/`):
  1. Hikâyenin GERÇEK tarihî fotoğrafı/tablosu (Wikimedia Commons, kamu malı ya da CC BY/BY-SA) → `motion_still.py --mode tilt3d` → "This really happened" anı (dönüm noktası ya da sonuç sahnesi). Tarihî kişiyi YZ ile üretme; yalnızca gerçek portre.
  2. Mekânın 3D diorama görseli (Canva `generate-image`, istem: `3D Pixar-style diorama of {yer, yıl}, cinematic lighting, vertical, no text, no people faces`) → `motion_still.py --mode push --sweep --particles 30` → bağlam sahnesi.
  3. Hikâyede çarpıcı bir rakam varsa (ör. "sold it TWICE", "$70,000") `hero3d.py` `stat_orbit`/`price_slam`.
- Ekle: `python3 tools/visual/splice.py toon/videos/<id>.mp4 inserts.json toon/videos/<id>_v2.mp4` (sahne sınırlarında; altyazı `caption_y` 1480 = senin alt altyazı bandın; seslendirmenin o aralıktaki kelimeleri). Yayına `_v2` dosyası gider (adı `<id>.mp4` olarak değiştirilip commit edilir).
- Açıklamaya fotoğraf kaynak satırı: `Photos: <yazar> / <kaynak> / <lisans>`. LOG `note`'una `visual_v2` + çekim listesi.
- Canva ya da görsel indirme başarısızsa yayını durdurma: en az 1 Blender çekimiyle devam et, `note`'a `visual_v2: partial (<neden>)`.

## 6. Kalite kapısı (NANA) — geçmeyen video YÜKLENMEZ
- 0. kare ve her sahneden kare: kanca 0. karede okunuyor, yazım/büyük-küçük harf doğru, metin kırpılmıyor, altyazı karaktere/başlığa binmiyor, bozuk çizim yok.
- ffprobe: H.264 + AAC, 1080x1920, 30 fps, süre 28–40 sn, < 50 MB; ses -17…-15 LUFS (ffmpeg `loudnorm`/`ebur128` ile ölç); ses sessiz değil.
- Ses/anlatım anlaşılır; İngilizce doğru; tüm rakamlar §3 kaynaklarıyla eşleşiyor.
- Marka, logo, gerçek müzik, başka kanalın karakteri/başlığı yok.
- Görsel v2 (VISUAL_STANDARD §7): final dosyada ≥2 vay çekimi, eklemelerin üstünde altyazı okunuyor, YZ görselinde yazı/bozukluk yok, 1,2 sn'den uzun donuk kare yok.
- 2 düzeltme turundan sonra hâlâ geçmiyorsa: yükleme, LOG'a `failed` yaz, durumu raporla.

## 7. Yayın (kullanıcı onayı: 2 Aralık 2026 "her gün video paylaşsın, public paylaş, uygun saatlere göre planla"; 5 Aralık 2026 "günde 4 video, hepsi ayrı etkileşim saatlerinde"; 5 Aralık 2026 büyüme planı onayı: 2 orijinal + 2 varyasyon, 6 saat arayla)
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
