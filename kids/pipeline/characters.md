# Casa Lumi — karakter sayfaları

Ortak çizim dili: iri gözler (`eyes`), yuvarlak hatlar, düz canlı renk, lacivert kontur (`NAVY #1b2550`), pembe yanaklar (`#ff9a8a`, opaklık .7). Göz ve ağız her karakterde `eyes()` / `mouth()` ile çizilir; yalnızca poz/ifade parametreleri değişir. Oranları ve renkleri DEĞİŞTİRME.

## Lumi (gece lambası) — kahraman
- Kaynak: `kids/pipeline/render.py` → `lumi()`. Ses: `ef_dora`, hız 0.9. Altyazı rengi `#fff3a0`.
- Abajur (baş): yamuk, üst genişlik 240, alt genişlik 400, yükseklik ~300; dolgu `#ffd23f`, parlama çizgisi `#fff3b0`. Çevresinde yumuşak ışık halesi (`#fff6b8`, opaklık .35, r≈250).
- Gözler: `eyes(bx, 1075, 62, 44, …)`; ağız: `mouth(bx, 1160, 64, …)`.
- Boyun: 52×220 `#ffa55e`; taban: 240×62 `#ff8a3d`. Kollar: lacivert 30 px + `#ffa55e` 17 px; eller: r=46 `#ffe1ad`.

## Pompa (sabun köpüğü) — hijyen yardımcısı
- Kaynak: `kids/pipeline/render.py` → `pompa()`. Ses: `em_alex`, hız 0.85. Altyazı rengi `#c9efff`.
- Gövde: r=132 daire `#8fd9ff` (opaklık .88), kontur `#3aa6e0`; iç daire r=112 `#c9efff`; sol üstte beyaz parlama yayı. Altında 3 küçük köpük.
- Gözler: `eyes(px, py-12, 44, 30, …)`; ağız: `mouth(px, py+46, 46, …)`. Havada süzülür (yavaş sinüs salınımı).

## Don Tic (çalar saat) — bilge, rutin/zaman/görgü yardımcısı
- İlk bölüm: `CL_20261203_B_porfavor` → `kids/episodes/CL_20261203_B_porfavor.py` → `dontic()`. Ses: `em_santa`, hız 0.8. Altyazı rengi `#b8f5e4`.
- Gövde: r=128 daire `#27c2a0`, lacivert kontur 9 px, sol üstte `#8eeed9` parlama yayı. Kadran: r=99 `#fff8e7`; saat işaretleri lacivert noktalar (12, 3, 9 ve alt çaprazlar).
- İmza ayrıntı: akrep ve yelkovan BIYIĞI oluşturur (burun = altın pim `#ffc94d`; akrep kısa-kalın sola, yelkovan uzun-ince sağa). Telaşlanınca (çalarken) bıyık kolları döner.
- Üstte iki altın zil (`#ffc94d`, ±30° eğik yarım kubbe) ve ortada kırmızı toplu tokmak (`#ff5d73`). Çalarken ziller ve tokmak titrer.
- Gözler: `eyes(0, -28, 38, 27, …)`; ağız: `mouth(0, 54, 40, …)`. Kısa bacaklar `#1f9f84`, ayaklar turuncu-altın elips `#ffb347`.
- Kollar: lacivert 24 px + `#27c2a0` 12 px; eller: beyaz eldiven r=34. Toplam yükseklik ~330 (Lumi'den kısa); masa/raf üstünde durur.

## Bruno (çöp kovası)
- Ofis kaydına göre ilk kez `CL_20261203_A_juguetes` (Slot A, 3 Aralık) çalışmasında çizildi; o çalışmanın depoya yazma izni olmadığı için karakter sayfası ve kaynak dosyası depoda YOK (dosyalar kullanıcıya sohbetten gönderildi). Bruno'lu bir bölümden önce o kaynak depoya eklenmeli; yoksa aynı çizim diliyle çizilip buraya kaydedilmeli.
