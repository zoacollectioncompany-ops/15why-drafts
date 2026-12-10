# GÖRSEL KALİTE STANDARDI v3 (sinematik) + v2 — tüm ofisler (8–10 Aralık 2026)

Kullanıcı (8 Aralık 2026): "Bütün videolarımın animasyonlarını daha iyi yap. 3 boyutlu animasyon şeklinde anlatabilirsin. Gerçek fotoğraflar kullanabilirsin. Canva'da görsel üretebilirsin. … Sayfalarım takipçi yakalamıyor, yeterince ilgi çekici değil. Bunu bütün ofislerime uygula."

**Kapsam:** Money Mechanics (Slot A/B), 15 WHY? (Slot A/B ve Türkçe sürüm), Truetoon (slot 1–4), İndirim Fenomeni ve bundan sonra açılacak her kanal.
**Öncelik:** Bu belge, görev promptlarındaki ve RUNBOOK/RULES dosyalarındaki "görüntü yalnızca kodla çizilir", "Canva üretimi yok", "yalnızca ofisin kendi çizimi" satırlarının YERİNE geçer. Şunlar AYNEN geçerli kalır: doğruluk/kaynak kuralları, 0. karede kanca, süre, ses, yayın ve hesap kuralları, büyüme kuralları (growth_rules_v1). Money Mechanics'te Higgsfield yine YASAK. Kredi harcayan video/ses araçları (Higgsfield, Kling, fal.ai, HeyGen, ElevenLabs) günlük görevlerde yine kullanılmaz; kullanıcı ayrıca onaylarsa açılır. **Canva YZ görsel üretimi artık serbest** (kullanıcı onayı 8 Aralık 2026).

## 0. v3 SİNEMATİK MOD — A/B TESTİ (kullanıcı 10 Aralık: "test edip kararı verelim")
**Test kuralı (11–24 Aralık 2026, Bangkok tarihi):** her kanalda her gün bir video v3, bir video eski stil (kanal renderer + v2 ekleri).
- MM: yalnız Slot A dönüşümlü (tek günler v3, çift günler çizgi film). Slot B 10–17 Aralık hikâye testinde olduğu için
  görsel testine girmez (iki test karışmasın), eski stilde kalır.
- 15 WHY: yalnız Slot B dönüşümlü (çift günler v3, tek günler eski stil). Slot A ve haftalık eski stil.
- Truetoon: yalnız slot 3 dönüşümlü (tek günler v3, çift günler eski stil). Diğer slotlar eski stil.
- Konu/kanca/süre kuralları iki kolda aynı; yalnız görsel değişir. Kayıtta `visual: v3_cinematic` ya da `visual: v2`
  ve `ab_test: visual_v3_2026-12` etiketi zorunlu. v3 üretimi başarısız olursa eski stile dön, `v3_failed (<neden>)` yaz.
- Ölçüm: her video yayından 72 saat sonra görüntülenme, ortalama izlenme %, TikTok tam izlenme %, beğeni+paylaşım,
  takipçi kazancı. Karar: v3 medyanı görüntülenmede ≥%20 ya da izlenme oranında ≥5 puan öndeyse v3 varsayılan olur.
Karar verilene kadar varsayılan eski stil; v3 yalnız yukarıdaki slotlarda.
Referans: kullanıcının gönderdiği Reel (@theneuroexplainer, 41 sn, 21.6K paylaşım). Kare kare incelendi:
- Her sahne **fotogerçekçi sinematik görsel** (makro yakın çekim, sığ alan derinliği, bokeh, karanlık-sıcak ışık),
  sahne başına 2–4,5 sn, hiçbir kare durağan değil (yavaş push/pull/pan).
- Açıklama sahneleri **koyu zemin üzerinde parlayan çizgiler**: anatomi/hologram, altın/turkuaz ışık çizgisi yol boyunca
  akar, düğüm noktaları yanar; küçük etiketler (ince çizgi + büyük harf etiket, ör. "DEODORANT FILM").
- Altyazı üst-ortada, 2–3 kelimelik parçalar, kelime kelime gelir: söylenmiş kelimeler gri-ince, **söylenen kelime
  beyaz-kalın**, anahtar kelime **seçim kutusu + köşe tutamaçları** ile işaretli.
- Koyu sinematik renk (sıcak ışık / soğuk gölge, vinyet, ince grain), logo/maskot yok, kanal adı çok küçük.
- Konu: ikinci tekil "senin" vücudun/evin/paran + gizli mekanizma; sonunda net tercih/eylem.

**Nasıl üretilir (tüm kanallar, tüm video):**
1. Senaryo + seslendirme her zamanki gibi (kanalın kendi TTS'i, süre/kanca kuralları aynı). Sahne sınırları ve
   mümkünse kelime zamanları (TTS word boundaries) alınır.
2. Her sahne için 1 Canva görseli (generate-image, PORTRAIT_9_16) → §4-A ile tam çözünürlük → `assets.py --url`.
   İstem şablonu: `Cinematic photoreal {özne}, {ortam}, dark moody film lighting, shallow depth of field, bokeh,
   vertical composition, no text, no logos`. Açıklama sahnesi için: `Scientific 3D visualization of translucent
   glowing {organ/mekanizma}, holographic x-ray look, thin glowing teal lines, dark near-black background, no text`.
   Aynı görsel en fazla 2 kez (farklı hareket + farklı etiketle), art arda asla.
3. `tools/visual/cinematic.py spec.json OUT.mp4` — görseller + ses + sahne metni → bitmiş 1080x1920 video
   (spec formatı dosyanın başında). Önce `--preview 1,5,9` ile kareleri kontrol et.
4. En az 2 sahnede `glow` (parlayan çizgi, noktalar görselin üstündeki gerçek yapıyı izler) veya `labels`
   (rakam/etiket) olmalı. Rakam gösteren sahnede `source` zorunlu.
5. Kare 0: kancanın ilk kelimesi 0,05 sn'de ekranda, en çarpıcı görsel ilk sahnede.

**Kanal ayarları:** MM → `brand "MONEY MECHANICS"`, accent `#ffc83d`, para/fatura nesneleri makro; rakamlar `labels.value`.
15 WHY → accent `#7fe9ff`, vücut/bilim sahneleri hologram şablonu, 13–17 sn. Truetoon → tarihi kişiler için YZ yok:
gerçek arşiv fotoğrafı (`assets.py --photo`) + cinematic `pan/push`, sahne/obje görselleri Canva; altyazı alt yerine üstte
olabilir. İndirim Fenomeni → gerçek ürün fotoğrafı + `labels` fiyat.
**Yedek:** Canva başarısız/limit → v2 (kanal renderer + §2 ekleri) ve kayda `visual: v2_fallback (<neden>)`.
Kayıt etiketi: `visual: v3_cinematic`, sahne başına görsel id listesi. Örnek: /mnt/project-files/gorsel-v3/.

## 1. Teşhis — videolar neden ilgi çekmiyordu (8 Aralık kareleri)
- Her sahnede aynı çöp adam, aynı "işaret etme" pozu (MM); karakterler sahne boyunca neredeyse kıpırdamıyor.
- Düz renk setler: ışık, gölge, derinlik, doku yok → "clip-art" görünümü; akışta profesyonel videoların yanında ucuz duruyor.
- Kamera sabit: sahne içinde 3–6 sn hiçbir şey büyümüyor/yaklaşmıyor.
- Konu küçük, ekranın yarısı boş duvar/zemin.
- Hiçbir "gerçek" an yok: gerçek yer, gerçek nesne, gerçek tarihî fotoğraf → izleyiciye "bu gerçekten oldu" hissi verilmiyor.
- 15 WHY? daha iyi (sevimli nesne karakterleri) ama nesneler düz zeminde süzülüyor; derinlik yok.

## 2. Her videoda zorunlu (GATE kontrol eder)
1. **En az 2 "vay" çekimi** (28–35 sn'lik videoda 2–3, en fazla süre %40'ı). Türler:
   - **A · 3D YZ kahraman görseli:** Canva `generate-image` ile 3D (Pixar tarzı) render görünümlü görsel → `motion_still.py --mode push|pan --sweep --particles 30` ile kamera hareketli çekim.
   - **B · Gerçek 3D animasyon:** `hero3d.py` (Blender) — videonun ana rakamı için `price_slam` (3D rakam düşer + para yağar), iki rakamı kıyaslıyorsa `versus_bars`, sayı/oran için `stat_orbit`, para birikimi için `coin_rain`. Videoda en fazla 2 Blender çekimi (her biri ≈2–4 dk render).
   - **C · Gerçek fotoğraf:** gerçek yer/nesne/olay/tarihî kanıt fotoğrafı → `motion_still.py --mode card|tilt3d` (3D eğimli fotoğraf kartı). Lisansı belgeli olmalı (bkz. §6).
2. **Hareketsiz kare yok:** hiçbir görüntü 1,2 sn'den uzun sabit durmaz (kamera itişi, kayma, karakter hareketi, vuruş). Her 2–3 sn'de bir görsel olay (mevcut kural) sürer.
3. **Konu ekranı doldurur:** ana nesne/karakter kare yüksekliğinin en az %40'ı; büyük boş duvar/zemin alanı yok.
4. **Kanalın kimliği korunur:** kanalın kendi karakteri/çizim dili videonun ana omurgası olarak kalır (MM çizgi film sunucusu, 15 WHY? nesne karakterleri, Truetoon karakterleri). Vay çekimleri araya girer; 0. kare (kanca karesi) her zaman kanalın kendi renderer'ından gelir.
5. **Altyazı sürer:** eklenen çekimlerin üstünde seslendirmenin o aralıktaki kelimeleri büyük harfle (splice `caption`); ekranda rakam varsa alt kısımda kaynak etiketi (`source`).
6. **Görsellerde yazı yok:** YZ görselinde harf/logo/marka/gerçek kişi yüzü olmaz (metin renderer'dan gelir). Bozuk el, anlamsız yazı, garip nesne varsa görseli kullanma; en fazla 1 kez yeniden üret.

## 3. Kanal tarifleri
**Money Mechanics** — Somut nesne + gizli para (büyüme kuralı) → nesnenin 3D kahraman görseli (A) kancadan hemen sonraki sahnede; ana rakam için `price_slam` ya da `versus_bars` (B); gerçek yer (havalimanı, sinema, süpermarket rafı) için foto kartı (C). Palet: koyu petrol/lacivert zemin, altın vurgu, kırmızı rakam.
Canva istemi: `3D Pixar-style render of {somut nesne}, {para detayı: coins / price tag / receipt}, soft studio lighting, shallow depth of field, dark teal background, vertical, no text, no logos`

**15 WHY? (İngilizce ve Türkçe)** — Sevimli 3D nesne/vücut görseli (A: "cute 3D render of {nesne} with a friendly face, macro, soft light, {seri rengi} background, no text"); olayın gerçek fotoğrafı (C, ör. suda buruşan parmaklar, çay+ıspanak) "gerçekten böyle" anı için `tilt3d`; oran/sayı varsa `stat_orbit` (B). Sağ üst sayaç, A/B/C şık sahnesi ve CHANNEL_BIBLE kuralları aynen.

**Truetoon** — Hikâyenin GERÇEK tarihî fotoğrafı/tablosu (C, Wikimedia Commons kamu malı) `tilt3d` ile "This really happened" anı — tarih kanalları için en güçlü güven anı; mekânın 3D diorama görseli (A: `3D Pixar-style diorama of {yer, yıl}, cinematic lighting, vertical, no text, no people faces`) açılış sonrası kuruluş çekimi olarak. Tarihî kişiyi YZ ile ÜRETME (sahte portre yok): kişi için yalnızca gerçek kamu malı portre ya da kanalın kendi çizgi karakteri.

**İndirim Fenomeni** — Ürünün gerçek fotoğrafı (yalnızca kullanım izni olan mağaza/üretici görseli ya da kendi çekimin) + indirimli fiyat için `price_slam` (B, ör. "₺499"); arka plan sahneleri Canva 3D (A). Fiyat/indirim kaynağı ve tarihi ekranda.

## 4. Araçlar (`tools/visual/`, depo: zoacollectioncompany-ops/15why-drafts)
```
bash tools/visual/setup.sh                                   # Blender (bpy) + numpy/opencv; ilk kez ≈1 dk
# A) Canva 3D görsel → tam çözünürlük
#    generate-image (aspectRatio PORTRAIT_9_16, istem §3) → get-generate-image-job → media id
#    create-design (format "Instagram Story", references [media id], brief: "A single full-bleed image filling the
#      whole page, edge to edge, using the supplied image only. No text, no logo, no extra elements, no borders.")
#    → get-create-design-async-job → export-design (jpg, quality 92, width 1080, height 1920) → indirme URL'si
# A+C) Görselleri konteynere al (Canva/Pexels/Wikimedia bu ortamdan erişilemez; GitHub Actions indirir):
python3 tools/visual/assets.py <RUN_ID> --url hero="<canva url>|Canva AI (generate-image)|Canva content license" \
        --photo place="<arama kelimeleri>" [--photo ...]      # tek istek, en fazla 6 görsel → photos/<RUN_ID>/
python3 tools/visual/motion_still.py photos/<RUN_ID>/hero.jpg shots/hero.mp4 --mode push --sweep --particles 30 --seconds 2.6
python3 tools/visual/motion_still.py photos/<RUN_ID>/place.jpg shots/place.mp4 --mode tilt3d --seconds 2.4
# B) Blender 3D
/tmp/bpyenv/bin/python tools/visual/hero3d.py spec.json shots/num.mp4 --preview   # 3 kareye BAK, sonra --preview'sız
# Hepsini bitmiş videoya ekle (ses dokunulmaz)
python3 tools/visual/splice.py video.mp4 inserts.json video_v2.mp4 --grade
```
- Ekleme yerleri sahne sınırlarıdır (renderer'ın sahne başlangıç/bitiş zamanları ya da `ffmpeg select='gt(scene,0.25)'`). t = 0 kapatılamaz (araç reddeder). Her ekleme 1,6–3,4 sn.
- Kanalın renderer'ı doğrudan görsel/klip kabul ediyorsa (ör. sahne arka planı olarak) splice yerine onu kullanmak serbest; kural aynı: hareketli, derinlikli, ekranı dolduran.
- `assets.py` istek dosyasını çalışılan dala push eder; Actions görselleri aynı dala commit eder → sonraki push'tan önce `git pull --rebase` (zaten kural). Canva indirme linkleri ≈12 saatte biter: dışa aktarınca hemen iste.
- Süre bütçesi: Canva görsel ≈1–2 dk, Actions ≈1–2 dk, motion_still ≈15 sn, hero3d ≈2–4 dk/çekim, splice ≈1 dk → çalışma başına ≈+10–15 dk.

## 5. Başarısızlıkta
Canva ya da Actions hata verirse yayını durdurma: yerel araçlarla devam et (hero3d + kanalın kendi animasyonu); en az 1 vay çekimi yine zorunlu. Kayda `visual_v2: partial (<neden>)` yaz. 2 düzeltme turu kuralı geçerli.

## 6. Lisans, beyan, kayıt
- Gerçek fotoğraflar yalnızca `credits.json`'da lisansı CC0 / kamu malı / CC BY / CC BY-SA / Pexels olanlar. CC BY ve BY-SA için açıklamaya `Photos: <yazar> / <kaynak> / <lisans>` satırı ZORUNLU. Lisanssız Google görseli, haber sitesi fotoğrafı, film karesi, marka logosu KULLANILMAZ.
- Canva YZ görselleri: asset/lisans kaydına `Canva AI (generate-image)`, media id ve design id yazılır. Gerçekçi görünen YZ görsel varsa YouTube "altered or synthetic" ve TikTok "AI-generated" beyanı AÇIK (anlatım sesi nedeniyle zaten açık).
- Kayıt: kanalın log satırına `visual_v2` işareti + çekim listesi (ör. `visual_v2: A hero push 3.4–6.1; B price_slam 9.0–11.8; C tilt3d 14.2–16.6`) — growth_rules_v1 ile birlikte önce/sonra karşılaştırması için.

## 7. Kalite kapısı ekleri (GATE / NANA)
Eklemeden SONRA final videodan kare çıkar ve bak: ≥2 vay çekimi var mı; 0. kare kanca karesi mi; ekleme üstündeki altyazı okunuyor mu; YZ görselinde yazı/logo/bozukluk var mı; rakamlı çekimde kaynak etiketi var mı; 1,2 sn'den uzun donuk kare var mı; ses kesintisiz mi (splice sesi kopyalar). Teknik kontroller (1080x1920, 30 fps, H.264+AAC, loudness, süre) final dosyada tekrar ölçülür.
