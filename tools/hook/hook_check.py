#!/usr/bin/env python3
"""hook_check.py — measure how "alive" the first seconds of a Short are.

Usage:  python3 tools/hook/hook_check.py VIDEO.mp4 [--window 5] [--json out.json]

It reads the first WINDOW seconds as small grey frames and finds "visual
events": a cut, a punch-in zoom, a big move (a frame-to-frame change well
above the caption-only noise). Word-by-word captions alone do not count.

PASS rules (ILK 5 SANIYE standard, HOOK_STANDARD.md):
  first_event_s   <= 1.0   something visibly changes in the first second
  events          >= 3     at least 3 visual events in 0-5 s
  longest_static  <= 1.8   no stretch of 1.8 s or more without an event
Exit code 0 = PASS, 1 = FAIL.
"""
import argparse, json, subprocess, sys
import numpy as np

W, H = 72, 128


def frames(path, window, fps):
    cmd = ["ffmpeg", "-loglevel", "error", "-t", str(window), "-i", path,
           "-vf", f"fps={fps},scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)


def analyse(path, window=5.0, fps=30, thresh=9.0, min_gap=0.35):
    f = frames(path, window, fps)
    diff = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))  # diff[i] = change into frame i+1
    events, last = [], -9.0
    for i, d in enumerate(diff):
        t = (i + 1) / fps
        if d >= thresh and t - last >= min_gap:
            events.append(round(t, 2)); last = t
    marks = [0.0] + events + [len(f) / fps]
    longest = max(b - a for a, b in zip(marks, marks[1:]))
    res = {
        "video": path, "window_s": window,
        "first_event_s": events[0] if events else None,
        "events": len(events), "event_times": events,
        "longest_static_s": round(longest, 2),
        "mean_motion": round(float(diff.mean()), 2),
    }
    res["pass"] = bool(events and events[0] <= 1.0 and len(events) >= 3 and longest <= 1.8)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--window", type=float, default=5.0)
    ap.add_argument("--json")
    a = ap.parse_args()
    r = analyse(a.video, a.window)
    print(json.dumps(r, indent=1))
    if a.json:
        open(a.json, "w").write(json.dumps(r, indent=1))
    sys.exit(0 if r["pass"] else 1)
