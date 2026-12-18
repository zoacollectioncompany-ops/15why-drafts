#!/usr/bin/env python3
"""Runs in GitHub Actions. For every photo_requests/<ID>.json without photos/<ID>/credits.json
(v2 adds "assets": [{"name","query","orient"}] and "urls": {name: url or {url,source,license}}),
find real photos (Pexels if PEXELS_API_KEY, else Openverse CC0/PDM/CC-BY, else Wikimedia Commons),
save photos/<ID>/hero.jpg, step0.jpg.. (max 1600px) and photos/<ID>/credits.json."""
import json, os, io, pathlib, requests
from PIL import Image
UA = {"User-Agent": "15WHY-photo-bot/1.0 (github.com/zoacollectioncompany-ops/15why-drafts)"}
ROOT = pathlib.Path(__file__).resolve().parent.parent

def pexels(q, orient):
    k = os.environ.get("PEXELS_API_KEY")
    if not k: return None
    r = requests.get("https://api.pexels.com/v1/search", params={"query": q, "orientation": orient, "per_page": 5}, headers={"Authorization": k, **UA}, timeout=20)
    return [{"url": p["src"]["large2x"], "author": p.get("photographer", ""), "source": "Pexels", "page": p.get("url", ""), "license": "Pexels License"} for p in r.json().get("photos", [])]

def openverse(q):
    r = requests.get("https://api.openverse.org/v1/images/", params={"q": q, "license": "cc0,pdm,by", "page_size": 12, "mature": "false", "category": "photograph"}, headers=UA, timeout=20)
    return [{"url": x["url"], "author": x.get("creator") or "unknown", "source": x.get("source", "Openverse"), "page": x.get("foreign_landing_url", ""), "license": f"{(x.get('license') or '').upper()} {x.get('license_version') or ''}".strip()} for x in r.json().get("results", []) if (x.get("width") or 0) >= 900]

def commons(q):
    import time
    for attempt in range(5):
        try:
            return _commons(q)
        except ValueError:
            time.sleep(10 * (attempt + 1))
    return []

def _commons(q):
    import time
    time.sleep(2)  # Commons throttles bursts from the Action runner (17-18 Dec: whole requests came back empty)
    r = requests.get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "generator": "search", "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 20, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1600, "format": "json"}, headers=UA, timeout=20)
    js = r.json()
    if r.status_code != 200 or "error" in js:
        print("  ! commons", q, r.status_code, str(js.get("error"))[:120])
        raise ValueError("commons error / rate limit")  # commons() retries with backoff
    pages = sorted((js.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        if ii.get("width", 0) >= 900 and any(t in lic for t in ["CC0", "Public domain", "PD", "CC BY"]):
            import re
            author = re.sub("<[^>]+>", "", (md.get("Artist") or {}).get("value", "unknown"))[:80]
            out.append({"url": ii.get("thumburl") or ii["url"], "author": author, "source": "Wikimedia Commons", "page": ii.get("descriptionurl", ""), "license": lic})
    return out

def candidates(q, orient, providers=None):
    fns = {"pexels": lambda: pexels(q, orient), "openverse": lambda: openverse(q), "commons": lambda: commons(q)}
    for fn in [fns[p] for p in (providers or ["pexels", "openverse", "commons"]) if p in fns]:
        try:
            for hit in (fn() or [])[:6]:
                yield hit
        except Exception as e:
            print("  !", q, e)

def save(url, dest, max_side=1600):
    r = requests.get(url, headers=UA, timeout=60); r.raise_for_status()
    im = Image.open(io.BytesIO(r.content)).convert("RGB"); im.thumbnail((max_side, max_side)); im.save(dest, "JPEG", quality=90)

for req in sorted((ROOT / "photo_requests").glob("*.json")):
    d = json.loads(req.read_text()); pid = d["id"]; out = ROOT / "photos" / pid
    if (out / "credits.json").exists(): continue
    out.mkdir(parents=True, exist_ok=True); credits = {"id": pid, "items": []}
    jobs = [("hero", d.get("hero"), "portrait")] + [(f"step{i}", q, "square") for i, q in enumerate(d.get("steps") or [])]
    if not d.get("hero"): jobs = jobs[1:]
    # v2 (VISUAL_STANDARD): named photo searches + direct URLs (e.g. Canva AI export links, which expire in ~12 h)
    jobs += [(a["name"], a["query"], a.get("orient", "portrait")) for a in d.get("assets") or []]
    opts = {a["name"]: a for a in d.get("assets") or []}  # optional per asset: "providers": [...], "n": save up to n candidates
    for name, u in (d.get("urls") or {}).items():
        try:
            save(u["url"] if isinstance(u, dict) else u, out / f"{name}.jpg", 2400)
            meta = u if isinstance(u, dict) else {}
            credits["items"].append({"slot": name, "file": f"{name}.jpg", "source": meta.get("source", "direct URL"), "license": meta.get("license", "see request"), "author": meta.get("author", "")}); print("  + url", name)
        except Exception as e:
            credits["items"].append({"slot": name, "file": None, "errors": [str(e)[:160]]}); print("  - url", name, e)
    for name, q, orient in jobs:
        if not q: credits["items"].append({"slot": name, "file": None}); continue
        done = None; errs = []; o = opts.get(name, {}); n = int(o.get("n", 1)); got = 0
        for hit in candidates(q, orient, o.get("providers")):
            try:
                fn = f"{name}.jpg" if got == 0 else f"{name}__{got}.jpg"
                save(hit["url"], out / fn); got += 1
                if got > 1: credits["items"].append({"slot": f"{name}__{got-1}", "file": fn, "query": q, **hit})
                done = done or hit
                if got >= n: break
            except Exception as e:
                errs.append(str(e)[:120])
        if done: credits["items"].append({"slot": name, "file": f"{name}.jpg", "query": q, **done}); print("  +", name, done["source"])
        else: credits["items"].append({"slot": name, "file": None, "query": q, "errors": errs[:3]}); print("  - none:", q)
    (out / "credits.json").write_text(json.dumps(credits, indent=1, ensure_ascii=False))
