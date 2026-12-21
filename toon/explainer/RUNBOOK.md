# Casa Lumi — EXPLAINER v1 (video ajanı yöntemi)

Kaynak: kullanıcının Claude Platform ajanı **"Video explainer maker"** (`agent_011khrfq2fQYBdAGGE9XpQiA`, masaüstü klasörü "VİDEO EXPERT CASA LUMİ"). Kullanıcı 21 Aralık 2026: "bu casa lumi için yaptığım video ajanı, bunu bağla kendine, bu şekilde üretim yapsın."
Bu dosya o ajanın sistem talimatını bizim hattımıza (ücretsiz, kodla çizim, Kokoro ses, otomatik YouTube yüklemesi) uyarlar. Ajanın kendisi videoyu yayınlamaz; burada §7 ile biz yayınlarız.
Örnek: `toon/explainer/episodes/EX_20261221_ben-franklin-effect.py` (ilk video, bu yöntemin referans renderer'ı).

Kanal: YouTube Casa Lumi (`UCSc0lFid51mF2rCI-Gd5TJQ`, hesap `kids`), İngilizce, genel izleyici, `made_for_kids` HER ZAMAN false.

## 0. Kurulum
`toon/pipeline/RUNBOOK.md` §0 ile aynı (numpy scipy soundfile cairosvg kokoro-onnx pillow, Kokoro modelleri, Poppins Bold/ExtraBold `~/.fonts`).

## 1. Araştırma (HER çalışmada, konu seçmeden önce) — ajan adım 1-5
1. Kanalı incele: `fw_yt_call('/stats',{"account":"kids"})` (son videolar, izlenmeler) + `toon/explainer/LOG.csv` + `toon/pipeline/LOG.csv`. Kanalın stilini, kitlesini, işlediği konuları çıkar.
2. Referans: Dark Truths "Intermittent Reinforcement explained in 114 seconds" (youtube.com/shorts/FpraP7mP4S8) ve kullanıcının ajanının ilk videosu (Zeigarnik etkisi: krem/turkuaz/turuncu düz çizim, üstte etiket çipi, altta lacivert altyazı bandı, sarı anahtar kelime).
3. WebSearch ile büyük açıklayıcı Short kanallarını ve yakın tarihli/iyi giden Short'ları ara; konu seçimi, kanca, anlatım, tempo, görsel yaklaşımı not et. Erişebildiğin veriyi (izlenme, tarih) link ile yaz; erişemediysen "erişilemedi" yaz, ASLA tahmin etme / uydurma.
4. Konu: kanalın kitlesine uygun, kanalda işlenmemiş, **"bir insan davranışı/psikoloji etkisi ya da şaşırtıcı bilim kavramı + onu kanıtlayan gerçek bir hikâye/deney"** (ör. Ben Franklin etkisi, Zeigarnik etkisi, IKEA etkisi, seyirci etkisi, çapa etkisi, placebo, Hawthorne). Başarılı örneklerden fikir ve yapı al, metin/görsel/görüntü KOPYALAMA.
5. Doğrula: her olgusal cümle için en az 2 güvenilir kaynak (birincil metin, üniversite, ansiklopedi, ciddi yayın). Desteklenemeyen iddia yok. Yalnızca kodla ürettiğin görsel ve müzik.
6. Araç/erişim eksikse açıkça LOG'a yaz; bitmemiş işi bitmiş gibi gösterme.

## 2. Storyboard — ajan adım 2
- 5-7 sahne (en çok 8), her sahne 5-10 sn, toplam **30-45 sn** (ajan kuralı 30-60 sn; Casa Lumi verisi kısa olanı destekliyor, 45 sn'yi geçme).
- Her sahne: üst etiket çipi (ör. THE TRICK / PLACE, YEAR / THE EXPERIMENT / THE RESULT / THE SCIENCE), 1-2 cümle anlatım, 1 sarı anahtar kelime, ne çizilip nasıl hareket ettiği.
- Açıklayıcı yapı: **ilk sahne soruyu sorar / kancayı atar, son bilgi sahnesi cevabı (etkinin adını) verir.** Sonra kısa "YOUR TURN" sahnesi: "Send this to someone who …" + 2 seçenekli tek kelimelik soru (growth_rules_v1).
- 0. kare: kanca başlığı kutusu ve iki karakter TAM görünür, ilk altyazı satırı 0. karede okunur.

## 3. Stil sayfası + çizim kütüphanesi — ajan adım 3
Referans renderer'ı kopyala: `cp toon/explainer/episodes/EX_20261221_ben-franklin-effect.py toon/explainer/episodes/<id>.py`. Korunacaklar (tüm videolar tek parça görünsün): palet (NAVY/CREAM/TEAL/ORANGE/SUN/CORAL), 7 px lacivert kontur, `person()` (iri yuvarlak kafa, basit gövde), `chip()`, `caption()` (cümle cümle, söylenen kelime parlak, anahtar kelime sarı, alt bant y≥1330), sahne geçişi (yatay kayma), yavaş itme-zoom, ilerleme çubuğu. Sarsıntı ve flaş YOK. Yeniden yazılacaklar: `SCENES`, `SAY` (rakam okunuşları), `scene()` dalları ve yeni dekor/nesne fonksiyonları.

## 4. Sahneleri yap + müzik — ajan "Build the scenes"
1. `python3 <id>.py OUT tts` → `python3 <id>.py OUT --frame 0 <her sahneden 1-2 an>` → PNG'leri Read ile AÇ.
2. Her sahne için kontrol: yazı kenardan taşmıyor, öğeler üst üste binmiyor, kontrast yeterli, karakter/etiket çakışmıyor.
3. Müzik (`build_audio`, ajan kuralı): yalnızca kodla, 4 akorluk yavaş döngü, yumuşak sinüs/üçgen ton, **70-90 bpm**, vuruşta hafif nabız, 1 sn fade-in, 2 sn fade-out, tepe tam ölçeğin ~1/4'ü, anlatım altında ducking. Her videoda akor dizisi/ton/tempo farklı olsun; LOG note'una `music: <akorlar> <bpm>` yaz.
4. Seslendirme: Kokoro `am_michael`, hız 1.15. Açıklama sonunda "Narration: AI voice."

## 5. Gözden geçirme — ajan "Review the video" + "Fix the flagged scene"
Render'dan önce tüm sahnelerin karelerini TEK bir kontakt sayfasında (ör. 5x2) yeni gözle incele ve en çok 1 sahneyi düzeltme için işaretle; varsa düzelt. Sonra `python3 <id>.py OUT` ile tek render (`toon/explainer/videos/<id>.mp4`).

## 6. Kalite kapısı — geçmeyen video YÜKLENMEZ
- ffprobe: H.264 + AAC, 1080x1920, 30 fps, 30-45 sn, < 50 MB. Ses −16…−14 LUFS, peak ≤ −1 dB.
- `python3 tools/hook/hook_check.py <mp4>` PASS (ilk görsel olay ≤1,0 sn).
- Tüm iddialar §1.5 kaynaklarıyla eşleşiyor; yazım doğru.
- 2 düzeltme turundan sonra geçmiyorsa: yükleme, LOG'a `failed`.

## 7. Yayın
`toon/pipeline/RUNBOOK.md` §7 ile AYNI (fw_yt_call, yalnız account `kids`, /health, /whoami = `UCSc0lFid51mF2rCI-Gd5TJQ`, /upload, /video doğrulama, madeForKids false, iki kez yükleme yok). Dosya yolu `toon/explainer/videos/<id>.mp4`.
- Başlık: merak sorusu ya da etki adı + somut hikâye, ≤60 karakter + " #shorts" (ör. "Why Asking a Favor Makes People Like You", "Ben Franklin's Trick to Turn an Enemy Into a Friend").
- Açıklama: 1 cümle özet, boş satır, "Follow for a new mind trick explained every day.", `Sources:` (başlık + URL, en az 2), "Narration: AI voice. Animation and music made with code.", 2-3 hashtag.
- Etiket 5-8 (psychology, explained, mind tricks, konuya özel). category_id 27, language en.
- Slot ve aralık kuralları görev promptunda (12:30 / 18:30 / 00:30 UTC, ≥5 saat ara).

## 8. Kayıt + rapor
`toon/explainer/LOG.csv` satırı (`date_utc,slot,episode,topic,status,video_id,publish_at_utc,duration_s,note`); note'a `explainer_v1`, araştırma özeti (2-3 link + erişilemeyen veri), kaynaklar, müzik, kontrol sonuçları, reviewer'ın işaretleyip düzeltilmeyen sahne varsa onu yaz. Commit + push (`toon/explainer/` altı). Kullanıcıya mesaj GÖNDERME (zamanlanmış görevler rapor vermez).
