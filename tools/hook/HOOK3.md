# İlk 3 saniye kuralı (hook3_v1)

Kullanıcı kararı, 29 Aralık 2026: "İlk 3 saniyede öyle bir tutmamız lazım ki izleyiciyi... Bu videonun onunla ilgili olduğunu düşünsün. Ya da bu bilgiyi öğrenmek zorunda kalsın... Yaptığım bütün shortlar buna göre olmalı." Money Mechanics, 15 WHY? ve Casa Lumi için ZORUNLU.
Bu kural görünümü, sesi, seriyi ve süreyi DEĞİŞTİRMEZ. Değişen: konu seçimi ve ilk iki cümle. Kanalın rehberiyle çelişirse açılış ve konu seçimi konusunda bu dosya geçerlidir.

## Dayanak
Aynı çizgi adam görünümü, aynı "Never…" kalıbı, YouTube Studio "izlemeye devam" oranı (29 Aralık 2026):
| İzleyicinin kendi yaptığı hareket | Oran | Yapmadığı hareket | Oran |
|---|---|---|---|
| Masaya para bırakmak (Japonya) | %57,5 | Kırmızı zarfa 400 yuan koymak (Çin) | %28,1 |
| Ekmeğe uzanmak (Portekiz) | %54,7 | Donmuş direği yalamak (15 WHY) | %22,5 |
| Öderken teşekkür etmek (Polonya) | %51,9 | | |
| Hapşırığı tutmak (15 WHY) | %49,4 | | |

Altı video: güçlü işaret, kanıt değil. Kuaishou kayıtlarında (KuaiRand, 1,14 milyon rastgele oynatma) terk en çok 1,2. saniyede; erişimle en güçlü ilişki 3. değil 7. saniyede kalanlarda. Bu yüzden hem 3 hem 7 saniye kuralı var.

1 Ocak 2027 ölçümü (Studio, 4–31 Aralık): hareketi izleyici yapıyorsa Kore %56,3; Japonya para tepsisi %54,2; Almanya %53,4; kolda uyumak %60,2; sivilce %57,7; göz ovuşturmak %51,9; pilavda çubuk %56,0; gece ıslık %52,7; çubuktan çubuğa %47,7. Kuralı geçtiği halde zayıf kalan iki video: kulak çubuğu %39,5 (uyarı zaten biliniyor, çizim cevabı 2. saniyede veriyor) ve İtalya %38,5 (başlık sonucu söylüyor). Nedenler yorumdur. Bu yüzden konu kapısına ikinci soru eklendi.
%57–60 kalan videolar da 1.100–1.350 izlenmede durdu: açılış gerekli, 10.000 için tek başına yeterli değil.

## 1. Konu kapısı (senaryodan önce)
"Sıradan bir ABD'li yetişkin bu hareketi son 30 günde kendisi yaptı mı?" Cevap net EVET değilse konu atlanır, sıradakine geçilir.
Geçer: ödemek, bahşiş, teşekkür, yemek, uyumak, kaşınmak, telefon, tırnak kesmek, ıslık. Geçmez: kırmızı zarf, düğünde takı, buzlu direk, yalnız o ülkede bulunan nesne.
Ülke yalnız sahnedir; hareket izleyicinindir.

İkinci soru: "İzleyici bu uyarıyı ya da cevabı zaten biliyor mu?" EVET ise konu, ancak bilinmeyen bir ayrıntı başlığa taşınabiliyorsa yapılır. Başlık ve ilk 6 saniyenin çizimi cevabı vermez.

**Yalnız Casa Lumi, "herkesin eşyası" türü** (yeşil ışık: 29 Aralık %57,6, 31 Aralık %57,7, 1 Ocak %57,8): kapı sorusu "Sıradan bir ABD'li yetişkin bunu son 30 günde gördü ya da kullandı mı?" olur. 1. cümle o eşya + Japonya'daki ters anlamı, 2. cümle bunun izleyiciye bedeli. Bölüm 2 ve 4'teki süre kuralları aynen geçer.

## 2. Saniye saniye
| An | Ne olur |
|---|---|
| 0,0 | Hareket sürerken başlar: el, nesne ve yüz büyük. Boş sahne, selam, logo, bekleme yok. Ekranda en çok 7 kelime |
| ~1,0 | Bir şey ters gider: karşıdakinin yüzü düşer ya da beden tepki verir. Herkesin gülümsediği açılış yok |
| 3,5'e kadar | İzleyici iki şeyi bilir: bunu BEN yapıyorum ve bana bir BEDELİ var. "you/your" söylenmiş olur |
| 6,0'dan önce | Neden SÖYLENMEZ ve ekranda GÖSTERİLMEZ. Cevap başlıkta ya da çizimde de verilmez |
| 5–8 | İkinci düğüm: yanlış ipucu ya da "dikkatli bak" anı |
| Son | Soru tam cevaplanır, izleyici doğrusunu öğrenir |

- 1. cümle en çok 8 kelime, soru değil. 2. cümle BEDELDİR, sahne kurmaz.
- 2. cümlede yasak: "It's Chinese New Year", "Dinner is…", "You sit down", "A 34-year-old man…", "Imagine", "Let's". Kişi, yıl, yer bilgisi gerekiyorsa 3. cümleden sonra gelir.
- Bedel gerçek ve kaynaklı olur, abartılmaz ("can", "usually"). Videonun ödemediği söz verilmez.
- Flaş, sarsıntı, zoom patlaması, whoosh, hook_strong ve hook_boost yine YOK.

## 3. Örnek
Zayıf: "Never put this number in a red envelope in China. It's Chinese New Year. You hand…"
Güçlü: "Never pay like this in Korea. You do it every day, and there it looks rude." Neden (tek el) 7. saniyede açılır.
15 WHY: "Never rub your eyes like this. You may be bending them." Casa Lumi: "In Japan, never stand your chopsticks like this. You just fed the dead."

## 4. Kontrol (yayından önce, zorunlu)
`script.py` içine:
```
HOOK3 = {"act": "ödeme yapmak", "who": "her gün kasada ödüyor", "cost": ("rude", 1), "reveal": ("other", 4)}
```
`cost` ve `reveal`: (kelime, 0'dan sayılan cümle numarası). Bölüm klasöründe, make_vo'dan sonra: `python3 <kök>/tools/hook/hook3_check.py .` → `"pass": true` olmadan video çizilmez.
Sonra 0; 0,5; 1; 1,5; 2; 3. saniye kareleri SESSİZ incelenir: hareket benim mi, bir şey ters mi gitti, cevap sızdı mı? En çok 2 düzeltme turu; geçmezse sıradaki konu.
Kayda `hook3_v1` ve konu kapısının tek cümlelik cevabı yazılır.

## 5. Ölçüm
Yalnız Studio "izlemeye devam" oranı, 48 saat ve 200+ görüntülenme sonrası. %50+ aynı tür hareketle 3 video daha; %30–50 konu kalır, açılış değişir; %30 altı o tür bırakılır. Hedef önce %60, sonra %70+.
Biçim 28 Ocak 2027'ye kadar sabittir; görünüm, seri ya da ses tek bir kötü video yüzünden değiştirilmez, kullanıcıya sorulmadan hiç değiştirilmez.

## 5b. Kapanış (kullanıcı onayı 1 Ocak 2027)
Money Mechanics ve 15 WHY? videoları sıradaki konuyu söyleyerek biter; söylenen konu sonraki videoda gerçekten yapılır. Kurallar: COUNTRY_SERIES.md ve BODY_SERIES.md "Kapanış", "Söz tutulur", "İlk kare" maddeleri. Söz kaydı: `mm/NEXT.json`, `tools/stickmoney/why/NEXT.json`. Casa Lumi'nin kapanışı değişmedi.
main'deki COUNTRY_SERIES.md ya da BODY_SERIES.md dosyasında "Kapanış (kullanıcı onayı" maddesi yoksa o dosyanın "## Format" bölümünü bu daldaki hâliyle değiştir (`git show FETCH_HEAD:<yol>`), konu tablosundaki YAPILDI satırlarını koru, video ile birlikte main'e commit'le.

## 6. Konu kapısından geçen sıra (1 Ocak 2027)
Kaynak kuralı aynı: yapmadan önce en az 2 sayfa açılır. Tutmazsa sıradaki. Kayıtta (LOG.csv, content_log.csv, data.json) olan konu atlanır. 3'ten az kalınca kapıdan geçen 5 yeni konu eklenir.
| Kanal | Sıra | Atlanan |
|---|---|---|
| Money Mechanics | Fransa bahşiş → Japonya sipariş etmeden gelen tabak (COUNTRY_SERIES 19, 20, 21) → Almanya Pfand şişesi → Hollanda kredi kartı → İsveç nakit → Birleşik Krallık barmene bahşiş → Almanya musluk suyu (COUNTRY_SERIES 14, 15, 16, 18, 17; iki Almanya araya girmesin diye bu sırayla) | Rusya boş cüzdan, Hindistan düğün parası, İran, Myanmar, Kamboçya |
| 15 WHY? | Boynunu çıtlatmak → tuvalette telefona bakmak → burnunu sert silmek → saatlerce çiş tutmak → tırnak yemek (ilk ikisinin kaynakları 1 Ocak'ta açıldı, BODY_SERIES 9 ve 12; kalanlar açılmadı; tırnak yemek bilinen uyarı olduğu için sonda) | Güneş tutulması, kontak lensle uyumak (herkes yapmıyor) |
| Casa Lumi | ✓ işareti "yanlış" demek → kendi içkini doldurmak → telefon kamerası sessize alınamaz → toplu yerde burun silmek → 🙏 emojisi → trende telefonla konuşmak | Okul temizliği, dördüncü kat, tuvalet terliği, kimono türü (yalnız Japonya'da yapılan) |

### Casa Lumi konu notları (sayfalar 1 Ocak 2027'de açıldı; üretimde yeniden aç)
"Eşya" ve "never" türleri dönüşümlüdür; "eşya" türü bu 3 videoyla sınanır, 48 saat ölçümü sonrası karar verilir.
| Konu | Tür | Doğrulanan | Dikkat | Kaynak |
|---|---|---|---|---|
| ✓ "yanlış" demek | eşya | Japonya'da doğru cevap ○; ✓ yanlış cevabı gösterebilir | "can mean wrong" de; × de kullanılır | nippon.com/en/guide-to-japan/cs00032 · w3.org/2006/Talks/fundamentos-web-ri/slides/Slide0550.html |
| Kendi içkini doldurmak | never | Başkasınınkini doldurursun, o da seninkini (oshaku); saygı ve yakınlık | Sofradaki ortak içki için geçerli, her içecek değil | japan.travel/en/us/blog/drinking-the-japanese-way · thetakeout.com/1752994/etiquette-mistake-japanese-restaurants |
| Kamera sessize alınamaz | eşya | Japonya'da satılan telefonlarda deklanşör sesi kapanmaz; neden gizli çekimi önlemek | "It's the law" DEME: Engadget yasa olmadığını, şirketlerin uygulaması olduğunu yazıyor, BGR ve Tokyo Weekender 2015 düzenlemesini gösteriyor. Yurt dışından gelen telefon etkilenmez | engadget.com/2016-09-30-japans-noisy-iphone-problem.html · bgr.com/2202551/why-you-cant-turn-off-camera-shutter-sound-on-japanese-iphones |
| Toplu yerde burun silmek | never | Kaba sayılır; hijyen ve dikkat çekmeme | "many people", herkes değil | roughguides.com/japan/customs-etiquette · japantoday.com (nose-blowing-and-face-masks) |
| 🙏 emojisi | eşya | Japonya'da teşekkür, rica ve özür; "high five" bir internet efsanesi | Dua anlamı da var, yanlış deme | dictionary.com/e/emoji/folded-hands-emoji · npr.org 2014/08/01/336884531 · blog.emojipedia.org/emojiology-folded-hands |
| Trende telefonla konuşmak | never | Konuşulmaz, telefon sessizde; yüksek sesli özel konuşma kaba | Uzun yol treninde vagon arası serbest | japan-guide.com/e/e2230.html · livejapan.com/en/article-a0002418 |
