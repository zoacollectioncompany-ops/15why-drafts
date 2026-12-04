# Casa Lumi — üretim ve yayın el kitabı

Kanal: YouTube "Casa Lumi" (kanal id `UCSc0lFid51mF2rCI-Gd5TJQ`). İspanyolca, 2–6 yaş, 30–45 sn dikey çizgi film kısası; her bölüm TEK iyi alışkanlık.
Kadro (özgün): Lumi (gece lambası, ses `ef_dora` hız 0.9), Pompa (sabun köpüğü, `em_alex` hız 0.85), Don Tic (çalar saat, ses `em_santa` hız 0.8), Bruno (çöp kovası, ses `em_alex` hız 0.86 + senaryo satırında `"pitch": 0.84`). Karakter sayfaları: `kids/pipeline/characters.md`.
Günde 2 bölüm: Slot A ve Slot B ayrı görevlerdir; her görev YALNIZCA 1 bölüm üretir.

## 0. Kurulum
```
pip install --break-system-packages numpy scipy soundfile cairosvg kokoro-onnx pillow
mkdir -p ~/tts_models && cd ~/tts_models && curl -sL -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx && curl -sL -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
fc-list | grep -i "Poppins"   # Poppins Bold yoksa Google Fonts'tan (OFL) indirip ~/.fonts'a koy, fc-cache -f
```
Depo: add_repo(owner `zoacollectioncompany-ops`, repo `15why-drafts`, access `push`) → `/home/claude/15why-drafts`. Casa Lumi dosyaları YALNIZCA `kids/` altında. `mm/`, `videos/` ve diğer klasörlere dokunma. Push reddedilirse `git pull --rebase` + tekrar push.

## 1. Dosyalar
- `kids/pipeline/render.py` — Bölüm 1'in (el yıkama) TAM çalışan renderer'ı; referans uygulama. Zaman çizelgesi seslendirme sürelerinden çıkar; sahne başına kamera (CAM), karakter çizimi (`eyes`, `mouth`, `hand`, `lumi`, `pompa`), ses zarfından dudak eşlemesi, `subtitle`, kodla sentezlenen müzik (`note`, `build_audio`), ffmpeg + loudnorm. `--frame t1 t2 ...` önizleme karesi yazar.
- `kids/pipeline/tts.py` — Kokoro ile satır satır WAV (`out/vo/lNN.wav`). Satırda isteğe bağlı `"pitch"` (ör. 0.84) sesi kalınlaştırır; konuşma hızı `speed` ile aynı kalır.
- `kids/episodes/<id>.json` — senaryo (örnek: `CL_20261203_manos.json`).
- `kids/episodes/<id>.py` — o bölümün renderer'ı (aşağıya bak).
- `kids/pipeline/characters.md` — karakter sayfaları (renkler, oranlar). Yeni karakter çizdiysen buraya ekle; sonraki bölümlerde AYNI görünmeli.
- `kids/videos/<id>.mp4` — yayınlanan video.

## 2. Yeni bölüm nasıl üretilir
render.py bölüm 1'e özeldir (sahne adları, PRE/POST süreleri, CAM, arka plan = banyo, kurabiye, su, sayaçlar). Her yeni bölüm için:
1. `kids/episodes/<id>.json` yaz (lines: scene, who, voice, speed, text).
2. `cp kids/pipeline/render.py kids/episodes/<id>.py` ve bölüme özel kısımları YENİDEN yaz: sahne adları + PRE/POST, CAM, `background()` (yeni mekân), sahne nesneleri, `frame_svg` içindeki sahne dalları, el/kol durumları, müzik melodisi (her bölümde farklı nota dizisi/tempo). Karakter çizim fonksiyonlarını (göz, ağız, gövde oranları, renkler) DEĞİŞTİRME; yalnızca poz/ifade parametrelerini kullan. Don Tic ve Bruno ilk kez gerekiyorsa aynı çizim dilinde (iri göz, yuvarlak hat, düz canlı renk, lacivert kontur) çiz ve characters.md'ye kaydet.
3. `python3 kids/pipeline/tts.py kids/episodes/<id>.json out/vo` (renderer sesleri `out/vo/lNN.wav` yolundan okur) → `python3 kids/episodes/<id>.py kids/episodes/<id>.json out --frame <her sahneden 1-2 an>` → kareleri Read ile AÇ ve bak → düzelt → tam render (`python3 kids/episodes/<id>.py kids/episodes/<id>.json out`).
4. Genel bir iyileştirme yaptıysan (hata düzeltmesi, yeni yardımcı fonksiyon) render.py'ye de işle ve commit et.

Şablon yasağı: mekân, kanca tipi, kamera düzeni, müzik ve hikâye kurgusu son 3 bölümden farklı olmalı; aynı niş arka arkaya iki bölümde kullanılmaz (Slot A/B dahil). YouTube birbirinin kopyası videolarla dolu kanalların gelirini kapatıyor.

## 3. Senaryo (QUILL)
30–45 sn, en çok 60 kelime, Latin Amerika İspanyolcası, kısa cümleler. 0–2 sn: sorun ilk karede + ünlem. 2–12 sn: yanlış davranış ve komik sonucu. 12–30 sn: yardımcı karakter doğrusunu gösterir (tek ders, en çok 3 adım). 30–40 sn: mutlu son + kısa nakarat; son kare ilk kareye bağlanır. Logo/giriş yok. 5–8 sahne.

## 4. Kalite ve çocuk güvenliği kapısı (NANA) — geçmeyen bölüm YÜKLENMEZ
- Her sahneden kare çıkar ve gözle bak: bozuk çizim, taşan/kesilen yazı, İspanyolca yazım hatası (¡ ¿ aksanlar), ilk kare sorunu gösteriyor mu.
- Ses: her `out/vo/*.wav` dosyasının süresi > 0.4 sn ve sessiz değil; toplam süre 28–50 sn; ffprobe: H.264 + AAC, 1080x1920, 30 fps, < 50 MB; ses ~ -16…-12 LUFS.
- Korkutucu/üzücü sahne, şiddet, alay, utandırma yok. Çocuğun taklit edebileceği tehlikeli davranış GÖSTERİLMEZ. Bilgi doğru olmalı (el yıkama ≥ 20 sn, diş fırçalama 2 dk; emin değilsen güvenilir kaynağı aç ya da rakam verme).
- Ürün, marka, logo, gerçek kişi, başka kanalın karakteri/ismi/müziği yok. Var olan şarkı/melodi/söz yok.
- "Abone ol / beğen / yorum yap" çağrısı yok (çocuklara özel içerik).
- 2 düzeltme turundan sonra hâlâ geçmiyorsa: yükleme, durumu raporla.

## 5. Yayın (kullanıcı onayı: 2 Aralık 2026 — "her gün 2 video, public paylaş, gizli olmasın, uygun kitlenin saatlerine göre planla")
Saatler (başlangıç varsayımı; aylık rapor kanal verisine göre günceller; data.js `schedule` alanı farklıysa ONU kullan):
- Slot A → `publish_at` = aynı gün 13:00 UTC (Meksika 07:00, Kolombiya/Peru 08:00, Arjantin 10:00, İspanya 14:00).
- Slot B → `publish_at` = aynı gün 23:00 UTC (Meksika 17:00, Kolombiya/Peru 18:00, Arjantin 20:00, ABD Doğu 18:00).
- Hesaplanan saat şu andan 20 dakikadan yakınsa ya da geçmişse `publish_at` = şimdi + 30 dk.

Adımlar (Supabase projesi `lygrgfjhtkrbkwdgnqjb`, execute_sql; yanıtlar birkaç sn sonra `select status_code, content from net._http_response where id = <dönen id>`):
1. Videoyu `kids/videos/<id>.mp4` olarak commit + push. `https://raw.githubusercontent.com/zoacollectioncompany-ops/15why-drafts/main/kids/videos/<id>.mp4` 200 dönmeli.
2. `select public.fw_yt_call('/health','{"account":"kids"}'::jsonb);` → connected true. Değilse yükleme; `fw_yt_call('/ticket','{"account":"kids"}')` ile giriş linki üret ve rapora koy.
3. `select public.fw_yt_call('/whoami','{"account":"kids"}'::jsonb);` → kanal id `UCSc0lFid51mF2rCI-Gd5TJQ` olmalı. Değilse DUR.
4. `select public.fw_yt_call('/upload', jsonb_build_object('account','kids','episode','<id>','path','kids/videos/<id>.mp4','title',<başlık>,'description',<açıklama>,'tags',<jsonb dizi>,'language','es','contains_synthetic_media',false,'publish_at','<ISO UTC>'));`
   → yanıtta ok true, channel_id doğru, privacy `private`, publish_at dolu olmalı. (YouTube o saatte kendisi herkese açık yapar.)
5. `fw_yt_call('/video', jsonb_build_object('account','kids','video_id',<id>))` → status.publishAt, status.madeForKids true, uploadStatus doğrula.
6. Aynı bölümü İKİ KEZ yükleme. `/upload` zaman aşımına uğradıysa önce `select * from fw_yt_uploads where episode='<id>'` ile bak.
- ASLA `account` parametresiz ya da `mm` ile çağırma (onlar başka kanallar). `/publish` yalnızca publish_at çalışmadıysa ve hesaplanan yayın saati geldiyse kullanılır. Eski videoların gizliliğine, kanal ayarlarına, yorumlara dokunma.
- Başlık: İspanyolca, ≤ 70 karakter, sonda " #shorts". Açıklama 2–3 cümle. 3–6 etiket.

## 6. Ofis sayfası ve kayıt
Ofis artifact'i: claude-artifacts slug `cfbf9e58-9e9c-4087-8f7f-71ad3217a211`. index.html'e dokunma. get_artifact → read_file data.js → güncelle → publish_files (mode patch, base_version güncel sürüm) yalnızca data.js. Güncellenecekler: updated_at, status, bölümün state'i (`scheduled` + video_id + publish_at + slot; başarısızsa `blocked` + note), agents[].state/task, Slot A'da trend_log (son 14 gün) ve `stats_log`'a bugünün satırı ({date, subscribers, views, videos} — `fw_yt_call('/stats','{"account":"kids"}')`; en çok son 120 satır). Strateji, hedefler (`goals`), kararlar ve kaynak alanlarını koru.
