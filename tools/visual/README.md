# tools/visual — Görsel kalite v3/v2 araç seti (tüm kanallar)
Kurallar: depo kökündeki `VISUAL_STANDARD.md`. Bu klasör yalnızca araçlar.

| Araç | Ne yapar | Süre |
|---|---|---|
| `setup.sh` | Blender 5 (bpy, Python 3.11 venv `/tmp/bpyenv`) + numpy/opencv kurar | ≈10–60 sn |
| `assets.py` | Gerçek fotoğraf (Pexels/Openverse/Wikimedia) ve Canva dışa aktarma linklerini GitHub Actions üzerinden `photos/<ID>/` içine indirir, lisans bilgisi `credits.json` | ≈1–3 dk |
| `motion_still.py` | Fotoğraf/YZ görselini hareketli 9:16 çekime çevirir: `push`, `pan`, `card`, `tilt3d` (+ ışık süpürmesi, toz/bokeh, grain) | ≈15 sn |
| `hero3d.py` | Gerçek 3D animasyon (Blender Cycles): `price_slam`, `versus_bars`, `coin_rain`, `stat_orbit` | ≈2–4 dk |
| `cinematic.py` | **v3 varsayılan**: sahne görselleri + ses + metin → bütün video; yavaş kamera, parlayan çizgi/etiket, kelime kelime altyazı (anahtar kelime kutulu), koyu sinematik renk | ≈4 dk / 30 sn |
| `splice.py` | Çekimleri bitmiş videoya sahne sınırlarında ekler, altyazı + kaynak etiketi basar, sesi aynen korur | ≈1 dk |

Örnek (8 Aralık 2026, MM holiday lights): Canva 3D ev görseli `push`, `versus_bars` $10 / 27¢, Wikimedia LED fotoğrafı `tilt3d`.
