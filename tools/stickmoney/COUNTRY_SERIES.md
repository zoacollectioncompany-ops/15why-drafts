# Ülke para kuralları serisi (country_money_v1)

Kullanıcı kararı, 25 Aralık 2026: Money Mechanics'te artık yalnız bu tarz yapılır; önceki para hikâyesi / çizgi film (cartoon_v2) formatı kapandı.
Dayanak: "Never Leave This on a Table in Japan" 12 saatte 1.275 YouTube izlenmesi ve 23 beğeni aldı (kanalın en yükseği). Tek videodur; kanıt değil, güçlü işarettir.

**29 Aralık 2026'dan itibaren önce `tools/hook/HOOK3.md` (ilk 3 saniye kuralı, ZORUNLU): açılış, konu kapısı ve konu sırası oradadır.**

## Format
- Tek ülke, tek para kuralı, tek neden. İkinci âdet eklenmez (kullanıcı ilk videoda "bir sürü konu değinilmiş" dedi).
- 22–32 sn, 75–105 kelime, Kokoro am_michael, `--speed 1.2 --gap 0.16`. make_vo'nun "ADJUST" uyarısı (55–66 sn) burada geçersiz.
- Açılış cümlesi: "Never <gündelik hareket> in <ülke>." İzleyicinin seyahatte gerçekten yapacağı bir hareket olmalı. Soru yok.
- İskelet: yasak → BEDELİ (2. cümle, "you") → ikinci düğüm → "You see," + gerçek neden → doğrusu ne → takip çağrısı.
- Son cümle hem seste hem ekranda: "Follow, so you don't get the next country wrong." (`follow()` kartı, tabelada yapılan son 2 ülke + NEXT ?).
- Görüntü: siyah zemin, beyaz çizgi adamlar, renkli tek şey yeşil para. Sarsıntı, ani zoom, whoosh, vurmalı müzik yok. 0. karede başlık + para + hareket birlikte görünür. 1,5–3 sn'de bir yeni plan.
- Başlık: "Never ... in <Country>" + " #shorts", 4–10 kelime. Ekran başlığı 2 satır (TITLE).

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
| 5 | Japonya | Never hand cash to a cashier in Japan | Para tepsiye konur | Hazır: japantimes.co.jp/news/2015/05/23/reference/change-trays, explore.com/1636072 |
| 6 | Hindistan | Never give a round number at an Indian wedding | 500 değil 501: sıfır son, bir başlangıç | Hazır: tribuneindia.com (7-reasons...599818), journeys.dartmouth.edu/folklorearchive (superstition-16) |
| 7 | İran | Never believe "it's free" in an Iranian shop | Taarof: nezaket reddi, yine de ödenir | Hazır: theculturalatlas.org/iranian-culture/iranian-culture-etiquette, theculturetrip.com (breakdown-tarof-iran-navigate) |
| 8 | İtalya | Never call this line on an Italian bill a tip | Coperto: oturma ücreti, bahşiş değil | Hazır: thelocal.it/20240612, solosophie.com/?p=31894 |
| 9 | Güney Kore | Never pay like this in Korea | İki el saygı işareti | VİDEO HAZIR, 2026-12-29 (`MM_20261229_A_never-pay-like-this-korea`): koreabybike.com/tips/culture/etiquette-in-korea, stripes.com/living/how-to-hand-it-to-you-1.64197 (köken iddiası tek kaynakta) |
| 10 | Almanya | Never leave the tip on the table in Germany | Tutar garsona söylenir | Hazır: berlin.de (tipping.en), ricksteves.com/travel-tips/money/tipping-in-europe. Japonya'ya çok benzer, en sona |
| 11 | Myanmar | Never fold a dollar before you go to Myanmar | Kırışık dolar reddedilir | 1 kaynak, 2013: npr.org/sections/money/2013/05/10/182309623. Güncelliğini doğrula |
| 12 | Kamboçya | Never accept a torn dollar in Cambodia | Yırtık dolar geri alınmaz | 1 kaynak: movetocambodia.com (cambodia-scams-us-dollar...). 11 ile art arda yapma |
| 13 | Rusya | Never pay a Russian cashier hand to hand | Para kötü enerji taşır inancı | 1 kaynak: rbth.com/articles/2010/09/08. 4 ve 5 ile aralık bırak |

Listede 3'ten az hazır konu kalınca aynı kapıdan geçen 5 yeni konu bul, kaynaklarını aç, buraya ekle.

## Üretim
Bölüm klasörü: `tools/stickmoney/episodes/MM_<YYYYMMDD>_A_<konu>/`. Örnek: `MM_20261226_A_never-say-thank-you-poland`.
1. `script.py`: LINES, SAY (rakam okunuşu), PHON (yabancı kelimenin IPA düzeltmesi; `Tokenizer().phonemize(...)` ile okunuşu kontrol et), DARK, BELLS.
2. `python3 ../../../cartoon/make_vo.py script.py vo --speed 1.2 --gap 0.16`
3. `ep.js`: TITLE, KEY (yeşil altyazı kelimeleri), CUR (para simgesi ve sayı), mk() (seslendirmeye bağlı planlar). Parçalar `../../lib.js` içinde: man, bill, say, strike, room, table, plate, desk, follow, env, lantern, altar.
4. `node ../../rend.js still` → `st/` karelerine bak: taşan yazı, kenardan kesilen nesne, aynalanmış para (flip'li kişinin elindeki parada `mir:1`), yüzü kapatan kol. Yakın planda `desk()` kullan ki altyazı gövdeye binmesin.
5. `../../make.sh out.mp4` (yaklaşık 30 sn). Beklenen: −15…−14 LUFS, tepe ≤ −1 dB, `freeze_` satırı yok.
6. `captions.json` (CAPTION_STANDARD v1) → caption_check PASS.
