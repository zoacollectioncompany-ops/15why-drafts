#!/usr/bin/env python3
"""CAPTION_STANDARD v1 checker (see CAPTION_STANDARD.md in the repo root).

  python3 tools/caption/caption_check.py <captions>.json       -> PASS/FAIL report, exit 1 on FAIL
  python3 tools/caption/caption_check.py --cta-for 2026-12-17  -> CTA type for that publish date

The JSON shape is in CAPTION_STANDARD.md section 6. Platform fields a channel does not use can be left out.
"""
import datetime as dt
import json
import re
import sys

CTA_CYCLE = ("comment", "share", "follow")
CTA_WORDS = {
    "comment": re.compile(r"\?|\bdrop the year\b|\bone word\b|\bcomment\b", re.I),
    "share": re.compile(r"\bsend this\b|\bshare this\b|\bsend it\b", re.I),
    "follow": re.compile(r"\bfollow\b", re.I),
}
BAIT = re.compile(r"\blike if\b|\bcomment (yes|no|\d+)\b|\btag \d+ friends?\b|\bbad luck\b|\bfollow for follow\b|\bf4f\b|"
                  r"\bsmash (that|the) like\b|\banswer in (the )?comments\b", re.I)
GREETING = re.compile(r"^(hi\b|hey\b|hello\b|happy \w+day|in this video|today we|did you know\??$)", re.I)
TAG = re.compile(r"(?<![\w#])#\w+")
# field: (max chars, preview chars, hashtags min, hashtags max)
LIMITS = {
    "youtube_description": (5000, 100, 1, 3),
    "instagram": (2200, 125, 3, 5),
    "facebook": (63000, 80, 0, 2),
    "tiktok": (2200, 100, 3, 5),
}
REQUIRED = {
    "mm": {"youtube_description": ["Sources:", "Narration: AI voice", "not financial advice"],
           "instagram": ["Sources:", "Narration: AI voice", "not financial advice"]},
    "15why": {"youtube_description": ["Sources:"], "instagram": ["Sources:"], "facebook": ["Narration: AI voice"]},
    "truetoon": {"youtube_description": ["Sources:", "Narration: AI voice"]},
    "evolution": {"youtube_description": ["Photo credits"]},
}
TAIL_MARKERS = ("Sources:", "Photo credits")


def cta_for(day):
    d = dt.date.fromisoformat(day) if isinstance(day, str) else day
    return CTA_CYCLE[d.timetuple().tm_yday % 3]


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def first_line(text):
    for ln in text.splitlines():
        if ln.strip():
            return ln.strip()
    return ""


def body_of(text):
    for m in TAIL_MARKERS:
        text = text.split(m)[0]
    return text


def check(cap):
    errs, warns = [], []
    ch, cta = cap.get("channel"), cap.get("cta_type")
    hook, line = (cap.get("hook_line") or "").strip(), (cap.get("cta_line") or "").strip()
    if ch not in REQUIRED:
        errs.append(f"channel must be one of {sorted(REQUIRED)}")
    if cta not in CTA_CYCLE:
        errs.append("cta_type must be comment|share|follow")
    elif cap.get("date") and cta_for(cap["date"]) != cta:
        warns.append(f"cta_type {cta} differs from the cycle for {cap['date']} ({cta_for(cap['date'])}); log why")
    if not hook:
        errs.append("hook_line empty")
    else:
        if len(hook) > 90:
            errs.append(f"hook_line {len(hook)} chars > 90")
        if hook.startswith("#") or GREETING.match(hook):
            errs.append("hook_line starts with a hashtag or greeting")
        if cap.get("title") and norm(cap["title"].replace("#shorts", "")) == norm(hook):
            errs.append("hook_line repeats the title")
    if not line:
        errs.append("cta_line empty")
    elif cta in CTA_WORDS and not CTA_WORDS[cta].search(line):
        errs.append(f"cta_line does not read as a {cta} CTA: {line!r}")
    if BAIT.search(hook + " " + line):
        errs.append(f"engagement-bait phrase: {BAIT.search(hook + ' ' + line).group(0)!r}")

    fields = [f for f in LIMITS if cap.get(f) is not None]
    if not fields:
        errs.append("no platform caption fields")
    for f in fields:
        txt = cap[f] or ""
        mx, preview, tmin, tmax = LIMITS[f]
        if not txt.strip():
            errs.append(f"{f}: empty")
            continue
        if len(txt) > mx:
            errs.append(f"{f}: {len(txt)} chars > {mx}")
        fl = first_line(txt)
        if fl.startswith("#"):
            errs.append(f"{f}: starts with hashtags")
        if hook and norm(hook)[:40] not in norm(fl):
            errs.append(f"{f}: first line is not the hook_line")
        if f == "facebook" and len(hook) > preview:
            warns.append(f"facebook: hook {len(hook)} chars, preview shows ~{preview}")
        if line and norm(line) not in norm(txt[:400]):
            errs.append(f"{f}: cta_line missing from the top (first 400 chars)")
        body = body_of(txt).replace(line, "")
        for other in ("share", "follow"):
            if other != cta and CTA_WORDS[other].search(body):
                errs.append(f"{f}: a second CTA ({other}) besides {cta}")
        tags = {t.lower() for t in TAG.findall(txt)}
        if not tmin <= len(tags) <= tmax:
            errs.append(f"{f}: {len(tags)} hashtags (want {tmin}-{tmax})")
        if tags == {"#zoaagency"}:
            errs.append(f"{f}: only #ZOAAgency")
        b = BAIT.search(txt)
        if b:
            errs.append(f"{f}: engagement-bait phrase {b.group(0)!r}")
        for req in REQUIRED.get(ch, {}).get(f, []):
            if req.lower() not in txt.lower():
                errs.append(f"{f}: missing required line {req!r}")
    tk = cap.get("tiktok")
    if tk and tk.strip():
        nontag = TAG.sub("", tk).strip()
        if len(nontag) < 40:
            errs.append("tiktok: caption is (almost) only hashtags")
        if "," not in nontag:
            warns.append("tiktok: no search line (comma-separated keyword phrases)")
    pc = cap.get("pinned_comment")
    if cta == "comment" and (not pc or "?" not in pc):
        errs.append("pinned_comment must repeat the comment question on comment days")
    if pc and BAIT.search(pc):
        errs.append("pinned_comment: engagement-bait phrase")
    return errs, warns


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--cta-for":
        print(cta_for(sys.argv[2]))
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cap = json.load(open(sys.argv[1]))
    errs, warns = check(cap)
    print(json.dumps({"pass": not errs, "cta_type": cap.get("cta_type"), "errors": errs, "warnings": warns},
                     indent=1, ensure_ascii=False))
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
