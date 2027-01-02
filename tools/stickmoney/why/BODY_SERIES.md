# 15 WHY? beden serisi (body_never_v1)

Başlangıç: 26 Aralık 2026. Kullanıcı "15 why hep aynı, büyümüyor" dedi; hedef video başına 10.000+ izlenme.
Dayanak (YouTube Studio, "izlemeye devam"): beden bölümü E040 %47,7 (18 saatte ~1.100 izlenme), nesne bölümü E039 %28,4 (~370), 16–23 Aralık efsane soruları %21–35. Money Mechanics'in "Never…" çizgi adam videosu %57,6. Bunlar az sayıda video; işarettir, kanıt değildir.

**29 Aralık 2026'dan itibaren önce `tools/hook/HOOK3.md` (ilk 3 saniye kuralı, ZORUNLU): açılış, konu kapısı ve konu sırası oradadır. Vaka ya da çalışma 3. cümleden önce anlatılmaz.**

## Format
- Herkesin yaptığı TEK gündelik hareket + bedenin İÇİNDE olan şey + belgelenmiş gerçek bir vaka ya da çalışma.
- Açılış cümlesi: "Never <hareket>." (≤9 kelime, soru değil). Başlık aynı kalıp, 4–8 kelime, soru işareti yok.
- İskelet: yasak → bedenine ne olabileceği (2. cümle, "you") → gerçek kişi/çalışma ne yaşadı → "You see," + bedenin içinde ne oluyor → en çarpıcı an → dürüst ölçü (nadirse "It's rare") + ne yapmalı.
- 13–17 sn, 42–56 kelime, tek konu. Kokoro af_heart, `--speed 1.12 --gap 0.14`. Quiz yok.
- **Kapanış (kullanıcı onayı 1 Ocak 2027, ZORUNLU):** son cümle yarının konusudur: "Tomorrow: <konu, en çok 5 kelime>." Örnek: "Tomorrow: scrolling on the toilet." Ekranda `tomorrow(u,['SCROLLING','ON THE TOILET'])` (body.js). Toplam yine ≤56 kelime ve ≤17 sn; yer açmak için gövdeden kısalt. Yarının cevabı ve bedeli söylenmez.
- **Söz tutulur:** `tools/stickmoney/why/NEXT.json` son sözü tutar. Her çalışma (1) önce oradaki konuyu yapar, (2) bir sonraki konunun en az 2 kaynağını senaryoyu yazmadan ÖNCE açar, (3) onu kapanışta söyler, (4) NEXT.json'u bölümle aynı commit'te yeniler. Kaynak tutmazsa o konu söylenmez, sıradakine bakılır. Söz verilen konu yapılamazsa aynı hareketle ilgili başka doğrulanmış bir olgu anlatılır, kayda `next_changed: <neden>` yazılır.
- Görüntü: siyah zemin, beyaz çizgi adam, renkli tek şey KIRMIZI (bedenin içindeki şey). En az 3 plan içini gösteren röntgen (`bust()`) ya da o organa özel yakın plan olsun. 0. karede başlık + hareket + kırmızı birlikte görünür. 1–2 sn'de bir yeni plan. Sarsıntı, zoom patlaması, whoosh, hook_strong/hook_boost yok. Sayaç ve logo `over()` ile gelir.

## Doğruluk
- Her olgu için en az 2 kaynak AÇILIR (dergi, üniversite hastanesi, CDC/NHS, büyük haber kurumu). Vaka nadirse videoda söylenir. Yaş, yıl, sonuç uydurulmaz.
- Teşhis, tedavi, ilaç, kilo ve hamilelik konusu yok. Kan, yara ve ölüm görüntüsü yok. Korkutmak için abartma yok.
- Açıklamada: `Narration: AI voice. Educational content, not medical advice.`

## Konu sırası
"Kaynak bulundu" = arama sonucunda güvenilir kaynak var ama sayfa AÇILMADI; yapmadan önce en az 2'sini aç.
| # | Açılış | İçeride olan | Durum ve kaynak |
|---|---|---|---|
| 1 | Never hold in a sneeze like this | Hava boğazı yırtıp göğse sızdı (34 yaş, 2018) | YAPILDI, 2026-12-26 (E041): eurekalert.org/news-releases/702031, NPR 2018 |
| 2 | Never lick a metal pole in winter | Dilin nemi bir anda donar, çekince deri kopar | YAPILDI, 2026-12-27 (E042): PMC12870143, eurekalert.org/news-releases/1118538 |
| 3 | Never fall asleep on your arm like this | Radial sinir kol kemiğine sıkışır, bilek düşer (Saturday night palsy) | YAPILDI, 2026-12-28 (E043): JETem 2018 vaka (doaj caec7b37), NHS Borders radial neuropathy |
| 4 | Never stare at a solar eclipse | Retinada hilal biçiminde yanık | Kaynak bulundu: mountsinai.org 2017, npr.org 2017/12/07, aao.org |
| 5 | Never sleep in your contact lenses | Kornea enfeksiyonu, 6 vaka | Kaynak bulundu: cdc.gov/mmwr/volumes/67/wr/mm6732a2.htm, NPR 2016 |
| 6 | Never clean your ears like this | Kulak çubuğu kiri içeri iter, kulak zarını zedeleyebilir; ABD'de günde ~34 çocuk acile (1990–2010) | YAPILDI, 2026-12-29 (E044, hook3_v1): nationwidechildrens.org 2017, michiganmedicine.org |
| 7 | Never pop a pimple right here | Burun-ağız üçgeni; damarlar göz arkasındaki büyük toplardamar boşluğuna bağlanır (çok nadir) | YAPILDI, 2026-12-30 (E045, hook3_v1): health.clevelandclinic.org/danger-triangle, henryford.com 2026/01 |
| 8 | Never rub your eyes like this | Kornea incelip koni gibi öne çıkar (keratokonus); kronik ovuşturma bilinen risk etkeni | YAPILDI, 2026-12-31 (E046, hook3_v1): aao.org ask-ophthalmologist keratoconus-2, hopkinsmedicine.org keratoconus |
| 8b | Never cross your legs like this | Üstteki dizin altındaki peroneal sinir fibula başına bastırılır; uyuşma, nadiren düşük ayak | YAPILDI, 2027-01-01 (E047, hook3_v1): medlineplus.gov/ency/article/000791.htm, PMC3907345 (Paediatr Child Health 2013) |
| 9 | Never crack your own neck like this | Boyun atardamarında çok nadir yırtılma (vertebral arter diseksiyonu) | Kaynak açıldı (1 Oca): theconversation.com/can-popping-your-neck-cause-a-stroke-121676, livescience.com/65399-neck-cracking-stroke.html (28 yaş, Oklahoma, 2019). "Very rare" videoda söylenir; yırtık önceden var olmuş olabilir, "causes" deme |
| 10 | Never hold your pee for hours | Mesane gerilir, idrar yolu enfeksiyonu riski | Kapıdan geçti (31 Ara); kaynak henüz açılmadı |
| 11 | Never blow your nose this hard | Basınç kulağa ve sinüslere iter (nadir) | Kapıdan geçti (31 Ara); kaynak henüz açılmadı |
| 12 | Never sit on the toilet scrolling | Uzun oturuş, makat damarlarına baskı (hemoroid) | Kaynak açıldı (1 Oca): news.harvard.edu/gazette/story/2025/09 (does-this-cellphone-habit-raise-risk-of-hemorrhoids), PMC12407481: 125 kişi, telefon kullananda %46 daha yüksek risk. İlişki, neden kanıtı değil: "linked to" de |
| 13 | Never pick your nose like this | Burun içi Staph taşır, parmakla yayılır, burun içini yaralar | Kapıdan geçti (31 Ara); kaynak henüz açılmadı |

3'ten az konu kalınca 5 yeni konu bul, kaynağıyla ekle. Önce data.json'da daha önce işlenmediğini doğrula.

## Üretim
Klasör: `tools/stickmoney/why/E0XX_<konu>/`. Örnek: `E041_never-hold-a-sneeze`.
1. `script.py` (LINES, SAY, BELLS) → `python3 ../../../cartoon/make_vo.py script.py vo --voice af_heart --speed 1.12 --gap 0.14` ("ADJUST" uyarısı geçersiz).
2. `ep.js`: TITLE, KEY, mk(). Parçalar `../../lib.js` ve `../body.js`: bust (pres, leak, bulge, pinch, eyes, mouth), air, burst, man, room, glow. Yeni organ gerekince `body.js`'e yeni fonksiyon ekle; var olanı bozma.
3. `node ../../rend.js still` → `st/` karelerine gözle bak: taşan ya da yüze binen yazı, kenardan kesilen şekil, anlaşılmayan hareket yok.
4. `../../make.sh out.mp4`, sonra ses −15…−14 LUFS değilse `-c:v copy -af volume=<fark>dB` (E041'de −1,6 dB gerekti). `freeze_` satırı olmamalı.
5. `captions.json` → caption_check PASS.

## Karar kuralı
- 48 saatte 200+ görüntülenmede "izlemeye devam" %50+ → aynı tür hareketle 3 bölüm daha. %30 altı → o konu türünü bırak.
- Format 10 bölüm sabit. 10 bölümde hiçbiri 3.000'i geçmezse kayda `formula_review_needed` yaz.
