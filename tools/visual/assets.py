#!/usr/bin/env python3
"""Get REAL PHOTOS and AI IMAGES (Canva export links) into the container.

The cloud container cannot reach Pexels/Openverse/Wikimedia/Canva download hosts, but GitHub
Actions can. This script writes photo_requests/<ID>.json, pushes it (the `fetch-photos`
workflow runs on that push, on whatever branch you are on), waits for photos/<ID>/credits.json
and pulls it.

  python3 tools/visual/assets.py <ID> --photo name="search words"[:portrait|landscape|square] ...
                                      --url name=<https url>[|source|license] ...  [--wait 480]

Example:
  python3 tools/visual/assets.py MM_20261209_A \
     --photo theater="movie theater popcorn counter" --photo crowd="cinema audience dark" \
     --url hero3d="https://export-download.canva.com/...jpg|Canva AI (generate-image)|Canva content license"

Result: photos/<ID>/<name>.jpg + photos/<ID>/credits.json (author, source, license, page URL).
Every used file MUST go into the run's asset/license log with these credits.
"""
import argparse, json, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[2]

def sh(*a, check=True):
    return subprocess.run(a, cwd=ROOT, check=check, capture_output=True, text=True).stdout.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--photo", action="append", default=[])
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--wait", type=int, default=480, help="seconds to wait for the workflow")
    a = ap.parse_args()
    req = {"id": a.id, "assets": [], "urls": {}}
    for p in a.photo:
        name, q = p.split("=", 1); orient = "portrait"
        if q.rsplit(":", 1)[-1] in ("portrait", "landscape", "square"):
            q, orient = q.rsplit(":", 1)
        req["assets"].append({"name": name, "query": q.strip('"'), "orient": orient})
    for u in a.url:
        name, rest = u.split("=", 1); parts = rest.split("|")
        req["urls"][name] = {"url": parts[0], "source": parts[1] if len(parts) > 1 else "direct URL",
                             "license": parts[2] if len(parts) > 2 else "see source"}
    out = ROOT / "photos" / a.id / "credits.json"
    if out.exists():
        print(out.read_text()); return
    f = ROOT / "photo_requests" / f"{a.id}.json"; f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(req, indent=1, ensure_ascii=False))
    branch = sh("git", "rev-parse", "--abbrev-ref", "HEAD")
    sh("git", "add", str(f)); sh("git", "commit", "-q", "-m", f"assets request {a.id}")
    for i in range(4):
        r = subprocess.run(["git", "push", "-q", "origin", branch], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0: break
        sh("git", "pull", "-q", "--rebase", "origin", branch, check=False); time.sleep(2 ** i)
    else:
        sys.exit("push failed: " + r.stderr)
    t0 = time.time()
    while time.time() - t0 < a.wait:
        time.sleep(20)
        sh("git", "fetch", "-q", "origin", branch, check=False)
        if subprocess.run(["git", "cat-file", "-e", f"FETCH_HEAD:photos/{a.id}/credits.json"], cwd=ROOT).returncode == 0:
            sh("git", "pull", "-q", "--rebase", "origin", branch)
            print(out.read_text()); return
    sys.exit(f"timeout: photos/{a.id}/credits.json did not arrive in {a.wait}s (continue without photos, note it in the log)")

if __name__ == "__main__":
    main()
