# Ülke para kuralları serisi (country_money_v1)

Kullanıcı kararı, 25 Aralık 2026: Money Mechanics'te artık yalnız bu tarz yapılır; önceki para hikâyesi / çizgi film (cartoon_v2) formatı kapandı.
Dayanak: "Never Leave This on a Table in Japan" 12 saatte 1.275 YouTube izlenmesi ve 23 beğeni aldı (kanalın en yükseği). Tek videodur; kanıt değil, güçlü işarettir.

**29 Aralık 2026'dan itibaren önce `tools/hook/HOOK3.md` (ilk 3 saniye kuralı, ZORUNLU): açılış, konu kapısı ve konu sırası oradadır.**

## Format
- Tek ülke, tek para kuralı, tek neden. İkinci âdet eklenmez (kullanıcı ilk videoda "bir sürü konu değinilmiş" dedi).
- 22–32 sn, 75–105 kelime, Kokoro am_michael, `--speed 1.2 --gap 0.16`. make_vo'nun "ADJUST" uyarısı (55–66 sn) burada geçersiz.
- Açılış cümlesi: "Never <gündelik hareket> in <ülke>." İzleyicinin seyahatte gerçekten yapacağı bir hareket olmalı. Soru yok.
- İskelet: yasak → BEDELİ (2. cümle, "you") → ikinci düğüm → "You see," + gerçek neden → doğrusu ne → kapanış.
- **Kapanış (kullanıcı onayı 1 Ocak 2027, ZORUNLU)**, hem seste hem ekranda, hep aynı: "One country. One money rule. Every day. Follow. Next, <sıradaki ülke>." Ekranda `follow(u,p,[<yapılan son 2 ülke>],'<SIRADAKİ ÜLKE>')`.
- **Söz tutulur:** söylenen ülke, sonraki videoda gerçekten yapılan ülkedir. `mm/NEXT.json` son sözü tutar. Her çalışma (1) önce NEXT.json'daki ülkeyi yapar, (2) bir sonraki konunun en az 2 kaynağını senaryoyu yazmadan ÖNCE açar, (3) o ülkeyi kapanışta söyler, (4) NEXT.json'u video ile aynı commit'te yeniler. Kaynaklar tutmazsa o ülkenin adı söylenmez, sıradaki konuya bakılır. Söz verilen konu o gün yapılamazsa aynı ülkeden başka bir para kuralı yapılır ve kayda `next_changed: <neden>` yazılır.
- **İlk kare (kullanıcı onayı 1 Ocak 2027, ZORUNLU):** ülke adı en büyük yazıdır. ep.js'te `TITLE=['NEVER TAP THIS']` (hareket, tek satır, en çok 18 harf) ve `COUNTRY='AMERICA'` (yeşil plaka). Yapılan hata ~0,7. saniyede `wrong(x,y,r,k)` ile beyaz çarpı alır ve çarpı hatanın tam üstünde durur. Bayrak yok. Cevap 6. saniyeden önce çizilmez.
- Görüntü: siyah zemin, beyaz çizgi adamlar, renkli tek şey yeşil (para, ülke plakası, önemli sözcük). Sarsıntı, ani zoom, whoosh, vurmalı müzik yok. 0. karede başlık + para + hareket birlikte görünür. 1,5–3 sn'de bir yeni plan.
- Başlık: "Never ... in <Country>" + " #shorts", 4–10 kelime. Ekran başlığı: TITLE tek satır + COUNTRY plakası.

## Doğruluk ve saygı
- Kural için en az 2 kaynak AÇILIR (resmî turizm kurumu, büyük rehber, yerel gazete öncelikli). Genelleme yumuşatılır: "can", "usually". Kaynaklar açıklamaya yazılır.
- Halkla alay edilmez; şaşıran ya da hata yapan hep turisttir. Din, kutsal metin ve hükümdar konu edilmez.
- TAYLAND PARASINA BASMA konusu YAPILMAZ: krala hakaret yasası (3–15 yıl) nedeniyle yayınlayan için risk.
- Gerçek banknot, portre ya da bayrak taklit edilmez; `bill()` yalnız simge + sayı çizer.

## Konu sırası
"Hazır" = 25 Aralık 2026'da 2 kaynak açıldı. "1 kaynak" = yapmadan önce ikincisini aç. Aynı bölge ve aynı tür (ör. bahşiş) art arda gelmez.
| # | Ülke | Açılış | Neden | Durum ve kaynak |
|---|---|---|---|---|
| 1 | Polonya | Never say thank you when you pay in Poland | "Dziękuję" para üstü kalsın demek sayılır | YAPILDI, 2026-12-26 (YouTube BnsYjHU9PSY) |
| 2 | Çin | Never put this number in a red envelope in China | 4, "ölüm" kelimesine benzer; 8 iyi | YAPILDI, 2026-12-27 (YouTube pqjpkcVShGQ; kaynaklar China Highlights + Travel China Guide) |
| 3 | Portekiz | Never touch the bread first in Portugal | Masaya gelen couvert bedava değil; dokunmazsan genelde ödemezsin | YAPILDI, 2026-12-28 (YouTube Ne4ebpptp0Q) |
| 4 | Rusya | Never give an empty wallet in Russia | Boş cüzdan yoksulluk çeker; içine para konur | Hazır: theculturetrip.com (11-superstitions-russians-still-believe), news.itmo.ru/en/news/7301 |
| 5 | Japonya | Never hand cash to a cashier in Japan | Para tepsiye konur | YAPILDI, 2027-01-01 (YouTube H9ER0gkRBB8; "Never pay like this in Japan", hook3_v1) |
| 6 | Hindistan | Never give a round number at an Indian wedding | 500 değil 501: sıfır son, bir başlangıç | Hazır: tribuneindia.com (7-reasons...599818), journeys.dartmouth.edu/folklorearchive (superstition-16) |
| 7 | İran | Never believe "it's free" in an Iranian shop | Taarof: nezaket reddi, yine de ödenir | Hazır: theculturalatlas.org/iranian-culture/iranian-culture-etiquette, theculturetrip.com (breakdown-tarof-iran-navigate) |
| 8 | İtalya | Never call this line on an Italian bill a tip | Coperto: oturma ücreti, bahşiş değil | YAPILDI, 2026-12-30 (YouTube HijHlWqgaVs; "Never tip 20% in Italy", hook3_v1) |
| 9 | Güney Kore | Never hand over money with one hand in Korea | İki el saygı işareti | YAPILDI, 2026-12-29 (YouTube vyQdm75plp0; "Never pay like this in Korea", hook3_v1) |
| 10 | Almanya | Never leave the tip on the table in Germany | Tutar garsona söylenir | YAPILDI, 2026-12-31 (YouTube VVQdvDmWdK4; "Never tip like this in Germany", hook3_v1) |
| 11 | Myanmar | Never fold a dollar before you go to Myanmar | Kırışık dolar reddedilir | 1 kaynak, 2013: npr.org/sections/money/2013/05/10/182309623. Güncelliğini doğrula |
| 12 | Kamboçya | Never accept a torn dollar in Cambodia | Yırtık dolar geri alınmaz | 1 kaynak: movetocambodia.com (cambodia-scams-us-dollar...). 11 ile art arda yapma |
| 13 | Rusya | Never pay a Russian cashier hand to hand | Para kötü enerji taşır inancı | 1 kaynak: rbth.com/articles/2010/09/08. 4 ve 5 ile aralık bırak |
| 14 | Almanya | Never throw this bottle away in Germany | Pfand: tek kullanımlık şişe/kutuda €0,25 depozito, marketteki makineye iade (kapı: herkes şişe atıyor) | Hazır (30 Ara açıldı): allaboutberlin.com/guides/pfand-bottles, uni-wuppertal.de bottle-deposit-system-in-germany |
| 15 | Hollanda | Never count on your credit card in the Netherlands | Çoğu market/NS kredi kartı almaz; banka kartı (Maestro/PIN) ya da nakit (kapı: herkes kredi kartıyla ödüyor) | Hazır (30 Ara açıldı): dutchreview.com (why-credit-cards-not-accepted-in-netherlands), iamexpat.nl (why-your-foreign-bank-card-isnt-accepted-netherlands) |
| 16 | İsveç | Never count on cash in Sweden | Bazı dükkân, kafe, otobüs nakit almaz; kart ya da Swish (kapı: ABD'lilerin ~%70'i haftada nakit kullanıyor) | Hazır (30 Ara açıldı): npr.org/2019/02/11/691334123, riksbank.se (can-shops-refuse-to-accept-cash). Rakamı güncelle |
| 17 | Almanya | Never ask for free tap water in Germany | Restoranda musluk suyu çoğu yerde ücretli ya da istenmez (kapı: herkes restoranda su istiyor) | Hazır (30 Ara açıldı): mashed.com/2116502, the-berliner.com (do-berlin-restaurants-have-to-give-you-tap-wat). 10 ve 14 ile aralık bırak |
| 18 | Birleşik Krallık | Never tip the bartender in a British pub | Barmene bahşiş adet değil; "and one for yourself" denir, sipariş barda (kapı: herkes barmene bahşiş veriyor) | Hazır (30 Ara açıldı): countrywalkers.com/the-5-rules-of-pub-etiquette-in-england, matadornetwork.com/read/english-pub-rules |
| 19 | ABD | Never tap this tip button in America | Bazı ekranlar önerilen bahşişi vergi eklenmiş tutardan hesaplar | HAZIR VİDEO, 2027-01-01'de üretildi, yayın 2027-01-02. Kaynak: pos.toasttab.com/blog/on-the-line/do-you-tip-on-tax, support.toasttab.com (Calculate-tip-before-or-after-taxes), consumerreports.org/tipping/how-much-to-tip. "Always" deme: ayar restoranın |
| 20 | Fransa | Never add a tip in France yet | %15 servis yasa gereği fiyatın içinde ("service compris"); fazlası küçük ve isteğe bağlı | Hazır (1 Oca açıldı): afar.com/magazine/when-and-how-much-to-tip-in-france, connexionfrance.com (Make sense of leaving a tip in France). İtalya dersi: cevabı (servis dahil) başlıkta ve ilk 6 sn'de verme |
| 21 | Japonya | Never say "I didn't order this" in Japan | Otoshi: izakayada sipariş etmeden gelen küçük tabak, kişi başı ~300–700 yen, oturma ücreti yerine geçer | Hazır (1 Oca açıldı): soranews24.com/2025/06/21 (unasked-for restaurant appetizers), gurunavi.com/en/japanfoodie/2017/04/otoshi-faq.html. "Usually" de; bazı yerler başta reddetmeyi kabul eder |

Listede 3'ten az hazır konu kalınca aynı kapıdan geçen 5 yeni konu bul, kaynaklarını aç, buraya ekle.

## Üretim
Bölüm klasörü: `tools/stickmoney/episodes/MM_<YYYYMMDD>_A_<konu>/`. Güncel örnek (kapanış ve ilk kare dahil): `MM_20270102_A_never-tap-this-america`.
1. `script.py`: LINES, SAY (rakam okunuşu), PHON (yabancı kelimenin IPA düzeltmesi; `Tokenizer().phonemize(...)` ile okunuşu kontrol et), DARK, BELLS.
2. `python3 ../../../cartoon/make_vo.py script.py vo --speed 1.2 --gap 0.16`
3. `ep.js`: TITLE, COUNTRY, KEY (yeşil altyazı kelimeleri), CUR (para simgesi ve sayı), mk() (seslendirmeye bağlı planlar). Parçalar `../../lib.js` içinde: man, bill, say, strike, room, table, plate, desk, follow, wrong, env, lantern, altar.
4. `node ../../rend.js still` → `st/` karelerine bak: taşan yazı, kenardan kesilen nesne, aynalanmış para (flip'li kişinin elindeki parada `mir:1`), yüzü kapatan kol. Yakın planda `desk()` kullan ki altyazı gövdeye binmesin.
5. `../../make.sh out.mp4` (yaklaşık 30 sn). Beklenen: −15…−14 LUFS, tepe ≤ −1 dB, `freeze_` satırı yok.
6. `captions.json` (CAPTION_STANDARD v1) → caption_check PASS.
