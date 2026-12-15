"""TH_20261215_S2 - "The Locked Safe That Borrowed a Fortune" (Paris, 1881-1902). cartoon_v2 (tools/cartoon).
Real names never voiced or shown. Script: TH_20261215_S2_empty-safe_script.py. Plates: earlier Canva AI plates reused
(Canva AI credits exhausted on 15 Dec), see inserts/TH_20261215_S2_empty-safe_plates.json. Will + open-safe inserts drawn in code.
Run from the repo root:  WORK=/tmp/tt5 python3 tools/cartoon/toonshort.py toon/episodes/TH_20261215_S2_empty-safe.py OUT.mp4"""
import json, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/tt5")
FPS = 24
PLATES = json.load(open(f"{ROOT}/toon/episodes/inserts/TH_20261215_S2_empty-safe_plates.json"))
BG = {k: f"{ROOT}/{v}" for k, v in PLATES.items()}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "salon": dict(light=-40, key=(255, 214, 150), amb=(0.66, 0.58, 0.52), dof=1.3, shadow_col=(50, 28, 20)),
    "bank": dict(light=-60, key=(255, 226, 170), amb=(0.56, 0.56, 0.66), dof=1.3, shadow_col=(26, 24, 44)),
    "court": dict(light=-50, key=(255, 220, 170), amb=(0.64, 0.58, 0.54), dof=1.3, shadow_col=(50, 30, 20)),
    "study": dict(light=200, key=(255, 206, 140), amb=(0.60, 0.50, 0.46), dof=1.4, shadow_col=(50, 26, 20)),
}
tc.STYLES["dame"] = dict(body=(128, 36, 62), accent=(246, 226, 196), hat="bonnet", hatc=(60, 30, 44), size=0.92, wide=1.05, face=2)
tc.STYLES["banker"] = dict(body=(46, 46, 56), accent=(236, 232, 222), hat="tophat", hatc=(26, 24, 30), size=1.0, wide=1.2, face=3)
tc.STYLES["nephewA"] = dict(body=(70, 96, 130), accent=(236, 226, 206), hat="none", hatc=(40, 40, 40), size=0.95, wide=1.0, face=1)
tc.STYLES["nephewB"] = dict(body=(110, 98, 60), accent=(236, 226, 206), hat="cap", hatc=(60, 50, 40), size=0.95, wide=1.05, face=7)

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
def font(p, s): return ImageFont.truetype(p, s)
LOOK = "3d"
WL = TL["words"]
INK = (30, 25, 36, 255)
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead

_WILL = None
def will(t):
    """INSERT: a generic will (illustration, not the real document)."""
    global _WILL
    if _WILL is None:
        Wp, Hp = Image.open(BG["study"]).size; im = Image.new("RGBA", (Wp, Hp), (12, 10, 18, 160)); d = ImageDraw.Draw(im)
        s = Wp / 1350; x0, y0, x1, y1 = 190 * s, 300 * s, 1160 * s, 1480 * s
        d.polygon([(x0, y0 + 20 * s), (x1, y0), (x1 + 15 * s, y1), (x0 - 10 * s, y1 + 20 * s)], fill=(238, 226, 196, 255), outline=(60, 40, 30, 255))
        d.text((Wp / 2, y0 + 140 * s), "Last Will", font=font(SERIF_I, int(130 * s)), fill=(40, 30, 26), anchor="mm")
        d.line([(x0 + 80 * s, y0 + 240 * s), (x1 - 80 * s, y0 + 235 * s)], fill=(40, 30, 26), width=5)
        for k, line in enumerate(["I leave my", "whole fortune", "to the lady who", "saved my life."]):
            d.text((Wp / 2, y0 + (360 + k * 100) * s), line, font=font(SERIF_I, int(78 * s)), fill=(40, 30, 26), anchor="mm")
        d.text((Wp / 2, y0 + 860 * s), "SEALED IN THE SAFE", font=font(SERIF_B, int(70 * s)), fill=(150, 26, 30), anchor="mm")
        d.ellipse([Wp / 2 - 80 * s, y0 + 940 * s, Wp / 2 + 80 * s, y0 + 1100 * s], fill=(170, 30, 36, 255), outline=(90, 10, 16, 255), width=6)
        _WILL = im
    return _WILL

_SAFE = None
def opensafe(t):
    """INSERT: the safe opened - an old newspaper, an Italian coin, a trouser button appear on the words."""
    global _SAFE
    Wp, Hp = Image.open(BG["salon"]).size; s = Wp / 1350
    if _SAFE is None:
        im = Image.new("RGBA", (Wp, Hp), (10, 8, 14, 150)); d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = 230 * s, 420 * s, 1120 * s, 1500 * s
        d.rounded_rectangle([x0, y0, x1, y1], 40 * s, fill=(46, 62, 52, 255), outline=INK, width=10)          # safe body
        d.rectangle([x0 + 70 * s, y0 + 70 * s, x1 - 70 * s, y1 - 70 * s], fill=(18, 16, 20, 255), outline=INK, width=8)   # empty inside
        d.line([(x0 + 70 * s, y0 + 560 * s), (x1 - 70 * s, y0 + 560 * s)], fill=(60, 56, 60, 255), width=10)               # shelf
        d.polygon([(x1, y0), (x1 + 170 * s, y0 - 60 * s), (x1 + 170 * s, y1 + 60 * s), (x1, y1)], fill=(60, 80, 66, 255), outline=INK, width=10)  # open door
        d.ellipse([x1 + 40 * s, y0 + 420 * s, x1 + 140 * s, y0 + 520 * s], fill=(214, 176, 80, 255), outline=INK, width=6)                    # dial
        _SAFE = im
    im = _SAFE.copy(); d = ImageDraw.Draw(im); x0, y0 = 230 * s, 420 * s
    if t >= W("newspaper,", 8):
        d.polygon([(x0 + 140 * s, y0 + 430 * s), (x0 + 560 * s, y0 + 400 * s), (x0 + 580 * s, y0 + 545 * s), (x0 + 120 * s, y0 + 550 * s)], fill=(222, 210, 180, 255), outline=INK, width=6)
        for k in range(3): d.line([(x0 + 170 * s, y0 + (450 + k * 30) * s), (x0 + 530 * s, y0 + (430 + k * 30) * s)], fill=(90, 80, 70, 255), width=6)
    if t >= W("coin,", 8):
        d.ellipse([x0 + 610 * s, y0 + 440 * s, x0 + 760 * s, y0 + 548 * s], fill=(200, 200, 206, 255), outline=INK, width=6)
    if t >= W("button.", 8):
        cx, cy = x0 + 440 * s, y0 + 820 * s
        d.ellipse([cx - 110 * s, cy - 110 * s, cx + 110 * s, cy + 110 * s], fill=(70, 50, 40, 255), outline=INK, width=8)
        for dx, dy in ((-34, -34), (34, -34), (-34, 34), (34, 34)):
            d.ellipse([cx + (dx - 14) * s, cy + (dy - 14) * s, cx + (dx + 14) * s, cy + (dy + 14) * s], fill=INK)
    return im

KEYS = ["fortune", "locked", "safe.", "Nobody", "lending.", "millionaire", "train", "sealed", "nephews", "sued",
        "twenty", "queen", "1902,", "opened.", "no", "newspaper,", "coin,", "trouser", "button."]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("fortune", 0), "\U0001F4B0", 1.2, .89, .70), (W("Nobody", 1), "\U0001F512", 1.2, .11, .70),
    (W("train", 2), "\U0001F682", 1.2, .89, .70), (W("nephews", 3), "⚖️", 1.2, .11, .70),
    (W("queen", 5), "\U0001F451", 1.2, .89, .70), (W("ordered", 6), "\U0001F511", 1.2, .11, .70),
    (W("no", 7), "❌", 1.0, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d

SHOTS = [
 # 1. hook: she pats the locked safe while a banker hands her money
 dict(t0=0, t1=L[1][0] - 0.05, set="salon",
      cam=[(0, .64, .66, .60), (2.2, .64, .67, .58), (3.0, .64, .67, .58), (L[1][0], .65, .68, .56)],
      chars=[C("dame", .76, .97, .44, poses=[(0, "talk"), (W("showed", 0), "point")], talk=[(0, L[0][1])], dir=-1, seed=2),
             C("banker", .40, .98, .46, walk=[(0, 1.6, .44, .52)], poses=[(0, "give"), (W("all", 0), "idle")], prop=[(0, "paper"), (W("bankers,", 0), None)], seed=3)]),
 # 2. nobody looked inside; the bankers kept lending
 dict(t0=L[1][0] - 0.05, t1=L[2][0] - 0.05, set="bank",
      cam=[(L[1][0], .50, .70, .66), (W("bankers", 1), .50, .72, .62), (L[2][0], .50, .72, .62)],
      chars=[C("banker", .38, .97, .44, poses=[(0, "shrug"), (W("kept", 1), "give")], prop=[(W("kept", 1), "paper")], seed=3),
             C("dame", .62, .97, .42, poses=[(0, "proud"), (W("lending.", 1), "laugh")], dir=-1, seed=2)]),
 # 3. her story: an American millionaire saved on a train left her everything
 dict(t0=L[2][0] - 0.05, t1=W("papers", 2, lead=0.3), set="salon",
      cam=[(L[2][0], .55, .72, .62), (W("train", 2), .55, .73, .58), (W("papers", 2, lead=0.3), .55, .73, .58)],
      chars=[C("dame", .48, .97, .46, poses=[(0, "talk"), (W("saved", 2), "proud"), (W("everything,", 2), "point")], talk=[(L[2][0], L[2][1])], seed=2),
             C("banker", .72, .98, .44, poses=[(0, "idle"), (W("millionaire", 2), "shock")], dir=-1, seed=3)]),
 # 4. INSERT: the will, sealed in the safe
 dict(t0=W("papers", 2, lead=0.3), t1=L[3][0] - 0.05, set="study", insert=will,
      cam=[(W("papers", 2, lead=0.3), .5, .44, .90), (L[3][0], .5, .42, .84)]),
 # 5. the nephews fight the will in court; she sues them herself
 dict(t0=L[3][0] - 0.05, t1=L[5][0] - 0.05, set="court",
      cam=[(L[3][0], .48, .70, .68), (W("safe", 3), .48, .71, .66), (W("sued", 4), .48, .71, .66), (L[5][0], .48, .71, .66)],
      chars=[C("nephewA", .33, .97, .40, poses=[(0, "point"), (W("sued", 4), "shock")], seed=5),
             C("nephewB", .47, .97, .40, poses=[(0, "talk"), (W("shut.", 3), "shrug"), (W("sued", 4), "shock")], seed=6),
             C("dame", .63, .97, .44, poses=[(0, "idle"), (W("sued", 4), "point"), (W("going.", 4), "proud")], talk=[(L[4][0], L[4][1])], dir=-1, seed=2)]),
 # 6. twenty years like a queen
 dict(t0=L[5][0] - 0.05, t1=L[6][0] - 0.05, set="salon",
      cam=[(L[5][0], .55, .72, .64), (W("queen", 5), .57, .73, .58), (L[6][0], .57, .73, .58)],
      chars=[C("dame", .55, .97, .46, poses=[(0, "drink"), (W("queen", 5), "laugh")], prop=[(0, "glass")], seed=2)]),
 # 7. 1902: a court orders the safe opened
 dict(t0=L[6][0] - 0.05, t1=L[7][0] - 0.05, set="court",
      cam=[(L[6][0], .50, .71, .66), (W("ordered", 6), .50, .72, .64), (L[7][0], .50, .72, .64)],
      chars=[C("guard", .40, .97, .46, poses=[(0, "idle"), (W("ordered", 6), "point")], talk=[(W("court", 6), L[6][1])], seed=8),
             C("dame", .61, .97, .44, poses=[(0, "proud"), (W("ordered", 6), "shock")], dir=-1, seed=2)]),
 # 8. payoff: the open safe - newspaper, coin, trouser button
 dict(t0=L[7][0] - 0.05, t1=END + 1, set="salon", insert=opensafe,
      cam=[(L[7][0], .55, .44, .92), (W("Just", 8), .56, .44, .88), (END, .56, .45, .84)]),
]
