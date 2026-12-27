# Casa Lumi — What If v1 (el kitabı)

Model: Jacob's Clips (@jacobclips9). 12 videonun incelemesi: https://claude.ai/artifact/V1VGSHevHhZ88LhP8kFR6k
Sistemi alıyoruz (soru başlığı, "sen", gizli para, küçük hata, ters köşe). Karakterini, metnini, çizimini ve hikâyelerini KOPYALAMIYORUZ.

## 0. Kurulum
```
pip install --break-system-packages bpy==5.1.2 skia-python kokoro-onnx soundfile scipy pillow fonttools
apt-get update && apt-get install -y libegl1 libgl1 libgles2
mkdir -p ~/tts_models ~/.fonts
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
curl -sL $B/kokoro-v1.0.onnx -o ~/tts_models/kokoro-v1.0.onnx; curl -sL $B/voices-v1.0.bin -o ~/tts_models/voices-v1.0.bin
G=https://raw.githubusercontent.com/google/fonts/main/ofl
curl -sL $G/lilitaone/LilitaOne-Regular.ttf -o ~/.fonts/LilitaOne-Regular.ttf; curl -sL "$G/montserrat/Montserrat%5Bwght%5D.ttf" -o ~/.fonts/Montserrat.ttf
```
bpy, Python 3.13 ister. Kurulamazsa hazır plakalar `toon/whatif/plates/` içindedir; onlarla devam et.

## 1. Konu
`TOPICS.md`'den LOG'da olmayan en üstteki satır. Her 3 videonun 2'si SIR türü. Kapı, hepsi EVET olmalı:
1. İlk cümlede büyük ve somut bir şey "senin" eline geçiyor (para, eşya, gizli yer) ya da büyük bir sırrın var.
2. Kimse bilmiyor ve onu hemen kullanamıyorsun; engel gerçek hayattan.
3. İzleyici "ben olsam şöyle yapardım" diye tartışabilir.
4. Başta görünen küçük bir ayrıntı sonda her şeyi değiştiriyor.
5. Belgelenmiş gerçek bir olaya ya da kurala dayanıyor; en az 2 güvenilir kaynağın sayfası açılıp okundu.
Jacob's Clips'in 12 konusunu, cümlelerini ve sonlarını kullanma. Suç tarifi verme; hikâye yakalanma ya da bedelle biter. Yaşayan özel kişi adı geçmez.

## 2. Metin (165–215 kelime, 55–75 sn)
- 0,0 sn: "What if you ..." (≤ 12 kelime). Başlık 0. karede tam okunur.
- Sonra: engel → 3 dikkatli adım (biri komik) → zaman atlaması (WEEK 1, MONTH 4) → "you finally feel safe" anı → soğuk kesme → ayrıntı geri gelir → son cümle.
- Kısa cümle, "you", şimdiki zaman. Son cümleden sonra CTA yok; görüntü başa bağlanır.

## 3. Görüntü
- `tools/whatif/sets.py`: 3D mekân plakaları. Hazır: living_night/day, desk_night, street_day, mansion_front, pool, office_day/night, court, table_top. Her video en az 2 YENİ mekân ekler (@plate fonksiyonu; önce `--scale 0.25 --samples 12` ile bak).
- `tools/whatif/engine.py`: karakter, poz, telefon, kart, ekran, damga, kamera, altyazı, müzik. Referans bölüm: `episodes/WI_20261225_ten-million-by-mistake.py`; kopyala, LINES / SHOTS / çizim fonksiyonlarını değiştir.
- Kahraman her zaman `lumi` (sarı bere, turkuaz ceket). Yan karakter için CAST'e yeni giriş.
- 28–34 çekim, çoğu 1–3 sn. Geniş, yüz, el ve ekran planları sırayla gelir. Aynı plan iki kez üst üste gelmez.
- Yüz planında bel altı görünmesin: karakteri `legs=False` ile yalnız masa ya da su arkasında çiz.
- İlk 1 saniyede bir kesme olsun (hook_check bunu ister), başlık aynı yerde kalsın.
- Efekt sesi, vuruş, geçiş sesi, sarsıntı, beyaz flaş YOK (kullanıcı 24 Aralık). Yalnız yumuşak pad müzik ve telefon bildirimi.

## 4. Üretim
```
EP=toon/whatif/episodes/<id>.py; W=/tmp/<id>; mkdir -p $W; ln -sfn $PWD/toon/whatif/plates $W/plates
python3 tools/whatif/sets.py toon/whatif/plates <yeni mekân adları>
python3 $EP $W tts        # 55–75 sn
python3 $EP $W sheet      # her çekimden kare; aç ve bak (.75 ile çekim sonu)
python3 $EP $W render     # $W/out.mp4
```

## 5. Kalite kapısı (geçmeyen yüklenmez, en çok 2 düzeltme turu)
0. kare başlık okunuyor; hiçbir yazı yüzü kapatmıyor; altyazı okunuyor; yazım doğru; `tools/hook/hook_check.py` PASS; 1080x1920, 30 fps, 55–80 sn, −16…−14 LUFS, tepe ≤ −1 dBTP; rakamlar kaynaklarla aynı.

## 6. Yayın
`toon/pipeline/RUNBOOK.md` §7 yolu, video yolu `toon/whatif/videos/<id>.mp4`. Başlık "What If You ..." 6–10 kelime, sonunda ` #shorts`.
Açıklama: 2 cümle özet + `Real:` paragrafı (gerçek olay, 2–3 cümle) + `Sources:` linkler + `Narration: AI voice. A fictional story based on real events.`
category_id 24. LOG: `toon/whatif/LOG.csv`.
