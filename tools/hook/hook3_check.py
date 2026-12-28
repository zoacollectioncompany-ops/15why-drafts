#!/usr/bin/env python3
"""hook3_check.py: check a stick-figure episode against the first-3-seconds rule (HOOK3.md).

Usage: python3 tools/hook/hook3_check.py EPISODE_DIR

Reads EPISODE_DIR/script.py (LINES, HOOK3) and EPISODE_DIR/vo/timing.json (written by make_vo.py).
HOOK3 = {"act": ..., "who": ..., "cost": (word, line), "reveal": (word, line)}; lines count from 0.
It cannot judge the picture: look at the stills too. Exit code 0 = PASS, 1 = FAIL.
"""
import importlib.util, json, os, re, sys

COST_BY, YOU_BY, REVEAL_AFTER, LINE1_WORDS = 3.5, 3.5, 6.0, 8
SCENE = re.compile(r"^(it'?s |it is |there (is|are|was)|imagine|let'?s|say you|picture this|a (man|woman|\d)"
                   r"|an? \d|in \d{4}|dinner|you (sit|walk|arrive|visit|go)\b|scientists|researchers|one day)", re.I)
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def check(d):
    spec = importlib.util.spec_from_file_location("ep_script", os.path.join(d, "script.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    with open(os.path.join(d, "vo", "timing.json")) as f:
        words = json.load(f)["words"]
    h, lines, fails = getattr(m, "HOOK3", None), m.LINES, []
    if not h:
        return {"pass": False, "fails": ["script.py has no HOOK3"]}
    fails += [f"HOOK3 '{k}' is empty" for k in ("act", "who") if not str(h.get(k, "")).strip()]

    def when(key, edge):
        word, line = h.get(key) or ("", -1)
        t = next((w[edge] for w in words if w["line"] == line and norm(w["w"]) == norm(word)), None)
        if t is None:
            fails.append(f"HOOK3 '{key}': '{word}' is not in line {line}")
        return t

    cost, reveal = when("cost", "e"), when("reveal", "s")
    you = next((w["e"] for w in words if re.match(r"you(r|rs|rself|'\w+)?$", norm(w["w"]))), None)
    n = len(lines[0].split())
    if n > LINE1_WORDS: fails.append(f"line 1 has {n} words, max {LINE1_WORDS}")
    if "?" in lines[0]: fails.append("line 1 is a question")
    if SCENE.search(lines[1].strip()): fails.append("line 2 sets a scene instead of naming the cost")
    if cost is not None and cost > COST_BY: fails.append(f"cost lands at {cost:.2f} s, max {COST_BY}")
    if you is None or you > YOU_BY: fails.append(f"'you/your' not spoken by {YOU_BY} s")
    if reveal is not None and reveal < REVEAL_AFTER: fails.append(f"answer given at {reveal:.2f} s, min {REVEAL_AFTER}")
    return {"pass": not fails, "cost_s": cost, "you_s": you, "reveal_s": reveal, "line1_words": n, "fails": fails}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = check(sys.argv[1])
    print(json.dumps(r, indent=1, ensure_ascii=False))
    sys.exit(0 if r["pass"] else 1)
