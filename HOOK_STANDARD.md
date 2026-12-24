# İLK 5 SANİYE STANDARDI (hook v2)

> 15 Aralık 2026 (aynı gün): v1 (`hook_boost.py`, %7–14 zoom) kullanıcıya gösterildi, "hiçbir fark yok" dedi. **v2 = `hook_strong.py`**: her 1 sn'de hareket bulanıklıklı whip-pan kesme, geniş/yakın plan sırası, sarsıntı, RGB kayması, duyulur whoosh/vuruş sesleri (-5 dB). Aşağıdaki §3 v2 ile uygulanır; hook_boost yalnız yedek.

> 24 Aralık 2026: 0. karedeki beyaz flaş ve 1,7x zoom KALDIRILDI (0. kare Shorts akışında küçük resimdir; flaş görüntüyü ağartıyor, zoom başlığı kırpıyordu). 0. kare artık temiz ve okunur; hareket ilk kesmeyle (~0,9 sn) başlar.

Tarih: 15 Aralık 2026. Geçerli kanallar: Money Mechanics (A/B), 15 WHY? (A/B), Truetoon (1–4).
STORY_STANDARD.md §2 (sözlü kanca) aynen geçerli; bu dosya kancanın **görsel ve ses** tarafını ekler.

## 0. Neden
15 Aralık ölçümü (`tools/hook/hook_check.py`, ilk 5 sn):

| Video | İlk görsel değişim | 0–5 sn olay | En uzun durağan |
|---|---|---|---|
| MM 15 Ara "Nickel / Coca-Cola" | yok | 0 | 5,0 sn |
| MM 14 Ara "Mailed Bricks" | yok | 0 | 5,0 sn |
| MM 14 Ara B "Delta $11,000" | 3,43 sn | 1 | 3,4 sn |
| Truetoon 14 Ara S3 "Flying Boy" | yok | 0 | 5,0 sn |
| Truetoon 14 Ara S2 "Confidence Man" | yok | 0 | 5,0 sn |
| 15 WHY E029 | 1,37 sn | 2 | 2,7 sn |
| 15 WHY E013 (en çok izlenen) | 2,67 sn | 1 | 2,7 sn |

Yani açılışlar 3–5 sn boyunca aynı kare: iki karakter ayakta duruyor, kamera kıpırdamıyor, ses 0'da "başlamıyor".
Shorts/Reels/TikTok'ta kaydırma kararı ilk 1–2 sn'de veriliyor; durağan açılış = kaydırılma.

## 1. Üçlü kanca (0,00–3,0 sn), her videoda üçü birden
1. **Görsel kanca** (0. kare): ana karakter eylemin ortasında + kilit nesne büyük (karenin ≥%25'i). Kare 0'da en tuhaf / en uç an görünür (cevap değil, sonucun görüntüsü: asılı çocuk, havada para, kesilen ip).
2. **Yazı kancası** (0,00–3,5 sn, üstte): en fazla 7 kelime, 2 satır, son satır sarı. Seslendirmenin aynısı değil, **merak boşluğu**: "HE HUNG A BOY / FROM THE CEILING", "PAID $11,000 / TO NOT FLY". Truetoon dahil her kanalda zorunlu.
3. **Ses kancası** (0,00 sn): seslendirme 0,00'da başlar (STORY_STANDARD §2) + 0,00'da whoosh, her vuruşta kısa vuruş efekti (sesin altında, ≈-9 dB).

## 2. Hareket kuralları (0–5 sn)
- 0. kare temiz ve okunur: flaş, bulanıklık ya da kırpılmış başlık yok. Hareketi karakterin/nesnenin kendisi başlatır.
- **Her 1,0–1,4 sn'de bir görsel olay**: kesme, punch-in/punch-out zoom, kamera kayması ya da yeni insert. 0–5 sn'de en az 3 olay.
- 1,8 sn'den uzun durağan an yok.
- Altyazının kelime kelime değişmesi olay sayılmaz.
- Başlık ve önemli yazılar karenin ortadaki %84 genişliğinde kalır (zoom'lar kırpmasın).

## 3. Uygulama (render sonrası, her kanal)
```
python3 tools/hook/hook_strong.py OUT.mp4 OUT_hook.mp4 [--headline "LINE 1|LINE 2"] [--gentle]
python3 tools/hook/hook_check.py OUT_hook.mp4 --json out/hook_report.json   # PASS şart
```
- MM: kendi başlığı var, `--headline` verme.
- Truetoon: başlık yok, `--headline` ZORUNLU (§1.2 kuralıyla yaz).
- 15 WHY: üst başlık zaten ~%90 genişlikte, `--gentle` kullan.
- Yayına `OUT_hook.mp4` gider; kapak/thumbnail değişmez. Ses: efektler konuşmanın altında; ilk 5 sn biraz yükselir, gerisi değişmez. Süre: MM ve Truetoon 55–90 sn, 15 WHY 13–17 sn (STORY_STANDARD §9).
- hook_strong çalışmazsa (ör. Pillow/numpy yok) `hook_boost.py` ile devam et ve kayda `hook: v1_fallback` yaz.
- hook_check FAIL ise: beat'i 0,8'e indir ya da sahne kesmelerini ilk 5 sn'ye öne çek, tekrar çalıştır.
- Log'a `hook: v2` etiketi ve hook_report.json içindeki `event_times` yazılır.

## 4. Ölçüm
- YouTube Studio → Shorts "Stayed to watch / Swiped away" oranı ve IG/TikTok ilk 3 sn tutma. Hedef: kaydırılma ≤%40 (bugünkü IG ~%70 skip).
- Karşılaştırma: hook v1 öncesi son 7 gün vs sonrası ilk 7 gün, aynı yaşta (48 sa) izlenme medyanı.
- Görsel v3 A/B testi (11–24 Ara) iki kola da aynı hook katmanı uygulandığı için adil kalır; yalnız "öncesi/sonrası" karşılaştırmasında 15 Ara ayrım tarihi olarak not edilir.
