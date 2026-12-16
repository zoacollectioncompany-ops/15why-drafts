# CAPTION + CTA STANDARDI v1 (kullanıcı 16 Aralık 2026: "Caption'ları da güzel yaz, kanalların CTA taktiğini uygula hepsinde")

**Kapsam:** Money Mechanics, 15 WHY?, Casa Lumi / Truetoon (evrim videoları dahil); YouTube açıklaması, Instagram caption'ı, Facebook Reels açıklaması, TikTok caption'ı ve sabit yorum. Bu dosya görev promptlarındaki, RUNBOOK'lardaki ve CHANNEL_BIBLE'daki **caption / açıklama / sabit yorum / etiket** kurallarıyla çelişirse bu dosya geçerlidir. Kaynak satırları, "Narration: AI voice", yatırım tavsiyesi uyarısı ve fotoğraf lisans atıfları **aynen kalır** (bu dosya onları kaldırmaz, yalnız yerlerini belirler).

**Videonun kendisi değişmez.** `STORY_STANDARD.md` §4 geçerli: videoda outro, CTA, "follow", yorum sorusu YOK. CTA yalnızca **metinde** (caption, açıklama, sabit yorum) olur.

## 1. Neden
- 14 günde tüm kanallarda ~3 yorum, sıfır paylaşım (cross-channel analizi, 5 ve 7 Aralık). Videolar ilk test havuzunda (YT ~1.000, TikTok 140–480, IG 100–600) kalıyor; yorum ve paylaşım sinyali yok.
- MM TikTok caption'ları boş ya da yalnız "#ZOAAgency" çıktı. Açıklamalar kanca değil özetle başlıyor; YouTube'da "…more" öncesi ilk ~100 karakter, Instagram'da ~125, Facebook'ta ~80 karakter görünür.

## 2. Her caption'ın iskeleti (sırası sabit)
1. **KANCA SATIRI** (≤ 90 karakter, FB için ≤ 80): merak boşluğu açar; başlığı tekrar ETMEZ, videonun cevabını VERMEZ. Selamlama, etiket, emoji ile başlamaz. Somut nesne/kişi/rakam içerir.
   - İyi: "A company paid $1 for a nickel it could never change." · "Your mom said gum stays 7 years. She had a source." · "1876 to today: the phone shrank 40 times."
   - Kötü: "In this video we explain…" · "Did you know?" · "#shorts #history" · başlığın aynısı.
2. **BAĞLAM SATIRI** (1–2 kısa cümle, isteğe bağlı): bir somut detay daha, cevabı yine vermeden.
3. **TEK CTA SATIRI** — §3'teki günün CTA tipi. Caption'da tek CTA; ikinci istek (beğen + takip et + paylaş) YOK.
4. **ARAMA SATIRI** (TikTok ve YouTube): insanların yazacağı 3–5 doğal anahtar kelime öbeği, virgülle ("why coca cola cost 5 cents, nickel coke, soda price history").
5. **ZORUNLU SATIRLAR**: kanalın kaynak/atıf/yapay zekâ/uyarı satırları (aşağıdaki kanal tablosu).
6. **ETİKETLER** en sonda: Instagram ve TikTok 3–5, YouTube 2–3 (#shorts dahil), Facebook 0–2. `#ZOAAgency` tek başına asla caption değildir; kullanılacaksa ekstra etiket olarak.

## 3. CTA taktiği — 3'lü döngü (ölçülebilir test)
CTA tipi **yayın tarihine göre** seçilir: `python3 tools/caption/caption_check.py --cta-for YYYY-MM-DD` (yılın günü mod 3). Aynı gün aynı kanalın tüm platformları aynı tipi kullanır.

| Tip | Amaç | Kalıp (kanal sesine göre yeniden yaz) |
|---|---|---|
| `comment` | yorum | **Tek kelimeyle cevaplanan 2 seçenekli soru.** "Genius or scam? One word." · "True or false? Answer before the end." · "Which year was your first one?" |
| `share` | paylaşım (DM) | **Belirli bir kişiyi tarif et.** "Send this to the friend who still buys extended warranties." · "Send this to whoever told you this myth." |
| `follow` | takip / seri | **Bir sonrakinin vaadi.** "Follow — tomorrow: the soda company that sued its own bottlers." · "Follow for a new evolution every day." |

Kurallar:
- `comment` günlerinde **sabit yorum aynı soruyu sorar** ve iki seçeneği verir ("Genius or scam? 👇"). `share` / `follow` günlerinde sabit yorum kaynak yorumudur (MM, Truetoon) ya da kısa bir ek olgu (15 WHY).
- `follow` CTA'sında "yarın" vaadi YALNIZCA gerçekten sırada olan konu biliniyorsa yazılır (konu bankası/TOPICS'teki sıradaki); bilinmiyorsa seri vaadi ("a new one every day").
- YASAK (TikTok/Meta "engagement bait" cezası): "Like if…", "Comment YES", "Tag 3 friends", "Share or bad luck", "Follow for follow", sahte aciliyet. Cevabı yalnız yorumda veren ("answer in comments") caption YOK; cevap videoda.
- CTA satırı videonun sorusuyla tutarlı olur; videoda olmayan bir şey vaat etmez.

## 4. Kanal tablosu
| Kanal | Ton | Kanca satırı | CTA notu | Zorunlu satırlar |
|---|---|---|---|---|
| **Money Mechanics** | sakin, zeki, hafif alaycı | gerçek kişi/şirket + tuhaf eylem + nesne ya da şaşırtıcı rakam | `comment`: taraf tutturan ("Genius or greedy?"); `share`: "the friend who…" + para alışkanlığı | `Sources:` + her kaynak adı ve URL'si · `Narration: AI voice. Educational content, not financial advice.` |
| **15 WHY?** | meraklı, arkadaşça, "you" serbest | efsane/inanç cümlesi ("Everyone says X. We checked.") | `comment`: "True or false? One word." — cevap videonun sonunda; `share`: "Send this to whoever told you this." | `Sources:` satırları (YouTube/IG) · FB: `Follow 15 Seconds of why?` + `Narration: AI voice.` |
| **Truetoon / Casa Lumi hikâye** | hikâye anlatıcısı | kişi + absürt eylem, 1 cümle | `comment`: "Genius or crazy?"; `share`: "Send this to the friend who'd try this." | `Sources:` + URL'ler · `Narration: AI voice. Animated retelling of a true story.` |
| **Casa Lumi evrim** | nostaljik, hızlı | zaman aralığı + değişimin büyüklüğü ("1839 → today: …") | `comment`: "Which one did you own first? Drop the year." ; `share`: "Send this to someone who still has the [eski model]." ; `follow`: "Follow for a new evolution every day." | Fotoğraf atıf bloğu (make.py yazar), müzik/font satırı |

## 5. Platform ayarları
- **YouTube açıklaması:** satır 1 kanca, satır 2 CTA (ikisi birlikte ilk ~150 karakterde), sonra arama satırı, sonra zorunlu satırlar, en sonda 2–3 etiket. Başlık kuralları `STORY_STANDARD.md` §5'te (değişmedi).
- **Instagram:** kanca + bağlam + CTA ilk 3 satırda (boş satırla ayrılmış); kaynaklar ve 3–5 etiket en altta. Link tıklanmaz; "link in bio" yalnızca bio'da gerçekten ilgili bir link varsa yazılır.
- **Facebook Reels:** kanca ≤ 80 karakter; CTA; zorunlu satırlar; 0–2 etiket.
- **TikTok:** ≤ 300 karakter görünür kısım: kanca + CTA + arama satırı + 3–5 etiket (+ "Sources in comments."). Boş ya da yalnız etiketli caption YOK. Direct post yoksa (gelen kutusu taslağı) caption kayıtta tek kod bloğunda, yapıştırmaya hazır durur.
- **Sabit yorum:** `comment` günü → aynı soru + iki seçenek; diğer günler → kaynak listesi (MM/Truetoon) ya da ek olgu (15 WHY). Yorum *cevabı* göndermek hâlâ yasak (görev kuralları).

## 6. Kontrol (yayından önce ZORUNLU)
`platform_captions.json` (ya da evrim için `<id>_captions.json`) şu alanlarla yazılır:
```json
{"channel": "mm|15why|truetoon|evolution", "date": "YYYY-MM-DD", "cta_type": "comment|share|follow",
 "title": "...", "hook_line": "...", "cta_line": "...",
 "youtube_description": "...", "instagram": "...", "facebook": "...", "tiktok": "...", "pinned_comment": "..."}
```
Kanalda olmayan platform alanı atlanır (Casa Lumi yalnız YouTube). Sonra:
`python3 tools/caption/caption_check.py <dosya>.json` → **PASS şart**. FAIL ise metni düzelt (en fazla 2 tur); geçmezse eski usul caption'la yayınla ve kayda `caption_v1_failed (<neden>)` yaz.

## 7. Kayıt ve ölçüm
- Kayda (content_log.csv `note`, data.json bölüm kaydı, LOG.csv `note`) `caption_v1`, `cta: <tip>` yaz.
- Analiz adımında (MM 5b, haftalık analiz) aynı yaşta (72 saat) videoları CTA tipine göre karşılaştır: izlenme başına yorum (comment), paylaşım (share), takipçi artışı (follow). En az 3'er video birikmeden kazanan ilan etme. Kazanan netleşirse döngüyü kullanıcıya sorarak değiştir.
