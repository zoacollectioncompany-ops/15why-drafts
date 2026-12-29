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

## 1. Konu kapısı (senaryodan önce)
"Sıradan bir ABD'li yetişkin bu hareketi son 30 günde kendisi yaptı mı?" Cevap net EVET değilse konu atlanır, sıradakine geçilir.
Geçer: ödemek, bahşiş, teşekkür, yemek, uyumak, kaşınmak, telefon, tırnak kesmek, ıslık. Geçmez: kırmızı zarf, düğünde takı, buzlu direk, yalnız o ülkede bulunan nesne.
Ülke yalnız sahnedir; hareket izleyicinindir.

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

## 6. Konu kapısından geçen sıra (29 Aralık 2026)
Kaynak kuralı aynı: yapmadan önce en az 2 sayfa açılır. Tutmazsa sıradaki. 3'ten az kalınca kapıdan geçen 5 yeni konu eklenir.
| Kanal | Sıra | Atlanan |
|---|---|---|
| Money Mechanics | Kore tek elle ödeme (HAZIR) → İtalya hesaptaki "coperto" → Almanya bahşişi masaya bırakma → Japonya parayı kasiyerin eline verme | Rusya boş cüzdan, Hindistan düğün parası, İran, Myanmar, Kamboçya |
| 15 WHY? | Kulak çubuğu → burun çevresindeki sivilceyi sıkmak → göz ovuşturmak → bacak bacak üstüne atmak → tırnak yemek (son üçünün kaynağı henüz aranmadı) | Güneş tutulması, kontak lensle uyumak (herkes yapmıyor) |
| Casa Lumi | Pirince dik çubuk → çubuktan çubuğa yemek vermek → gece ıslık → gece tırnak kesmek → kendi içkini doldurmak | Okul temizliği, dördüncü kat, tuvalet terliği |

**Casa Lumi, karar bekleyen tür (29 Aralık 2026):** "Yeşil ışık mavi" türü (izleyicinin de her gün kullandığı şeyin Japonya'daki şaşırtıcı anlamı) 24 saatte %57,6 kaldı, 1.050 izlenme. 48 saat ölçümü 30 Aralık 12:30 UTC'de dolar; oraya kadar sıra yukarıdaki gibidir. %50 ve üstü kalırsa bu türden 3 konu "never do this" konularıyla dönüşümlü eklenir. Tek video: işaret, kanıt değil.
