"""TH_20261214_S2 - "The Watch That Named the Con Man" (the original 'Confidence Man', New York 1849). cartoon_v2 (tools/cartoon).
Real names never voiced or shown. Script: TH_20261214_S2_confidence-man_script.py. Plates: earlier Canva AI plates reused
(Canva quota cooldown on 14 Dec), see inserts/TH_20261214_S2_confidence-man_plates.json.
Run from the repo root:  WORK=/tmp/tt4 python3 tools/cartoon/toonshort.py toon/episodes/TH_20261214_S2_confidence-man.py OUT.mp4"""
import json, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/tt4")
FPS = 24
PLATES = json.load(open(f"{ROOT}/toon/episodes/inserts/TH_20261214_S2_confidence-man_plates.json"))
BG = {k: f"{ROOT}/{v}" for k, v in PLATES.items()}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "street": dict(light=-50, key=(255, 222, 170), amb=(0.62, 0.62, 0.74), dof=1.2, shadow_col=(30, 26, 50)),
    "shop": dict(light=-40, key=(255, 206, 140), amb=(0.60, 0.50, 0.46), dof=1.4, shadow_col=(50, 26, 20)),
    "station": dict(light=200, key=(255, 220, 170), amb=(0.70, 0.62, 0.56), dof=1.4, shadow_col=(50, 30, 20)),
    "press": dict(light=-60, key=(255, 210, 150), amb=(0.60, 0.52, 0.48), dof=1.4),
}
tc.STYLES["victim"] = dict(body=(120, 84, 56), accent=(236, 226, 206), hat="cap", hatc=(70, 56, 44), size=0.95, wide=1.15, face=3)
tc.STYLES["gent"] = dict(body=(64, 92, 70), accent=(240, 232, 214), hat="none", hatc=(40, 40, 40), size=0.95, wide=1.05, face=1)

# extra prop: a gold pocket watch on a chain (drawn in code)
_draw_prop = tc.draw_prop
def _prop(d, prop, hand, sc, t):
    if prop != "watch": return _draw_prop(d, prop, hand, sc, t)
    x, y = hand; r = 34
    d.line([(x, y - r), (x - 18, y - r - 40), (x + 6, y - r - 70)], fill=(212, 170, 60, 255), width=6)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(222, 182, 70, 255), outline=tc.INK, width=6)
    d.ellipse([x - r + 10, y - r + 10, x + r - 10, y + r - 10], fill=(250, 244, 226, 255), outline=tc.INK, width=3)
    d.line([(x, y), (x, y - r + 16)], fill=tc.INK, width=4); d.line([(x, y), (x + r - 18, y + 4)], fill=tc.INK, width=4)
tc.draw_prop = _prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
def font(p, s): return ImageFont.truetype(p, s)
LOOK = "3d"
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead

_NEWS = None
def newspaper(t):
    """INSERT: a generic 1849 news column with the nickname (illustration, not a real page)."""
    global _NEWS
    if _NEWS is None:
        Wp, Hp = Image.open(BG["press"]).size; im = Image.new("RGBA", (Wp, Hp), (12, 10, 18, 170)); d = ImageDraw.Draw(im)
        s = Wp / 1350; x0, y0, x1, y1 = 170 * s, 280 * s, 1180 * s, 1480 * s
        d.polygon([(x0, y0 + 20 * s), (x1, y0), (x1 + 15 * s, y1), (x0 - 10 * s, y1 + 20 * s)], fill=(232, 220, 190, 255), outline=(40, 30, 30, 255))
        d.text((Wp / 2, y0 + 110 * s), "THE NEWS", font=font(SERIF_B, int(104 * s)), fill=(30, 24, 22), anchor="mm")
        d.line([(x0 + 40 * s, y0 + 190 * s), (x1 - 40 * s, y0 + 185 * s)], fill=(30, 24, 22), width=6)
        d.text((Wp / 2, y0 + 235 * s), "NEW YORK  ·  1849", font=font(SERIF, int(44 * s)), fill=(60, 50, 44), anchor="mm")
        d.text((Wp / 2, y0 + 380 * s), "ARREST OF THE", font=font(SERIF_B, int(84 * s)), fill=(30, 24, 22), anchor="mm")
        d.text((Wp / 2, y0 + 520 * s), "CONFIDENCE", font=font(SERIF_B, int(126 * s)), fill=(150, 26, 30), anchor="mm")
        d.text((Wp / 2, y0 + 650 * s), "MAN", font=font(SERIF_B, int(126 * s)), fill=(150, 26, 30), anchor="mm")
        for k, line in enumerate(["\"Have you confidence", "in me?\"  He asked,", "and took the watch."]):
            d.text((Wp / 2, y0 + (820 + k * 86) * s), line, font=font(SERIF, int(62 * s)), fill=(30, 24, 22), anchor="mm")
        _NEWS = im
    return _NEWS

KEYS = ["borrow", "watch.", "dumbest", "worked.", "1849.", "confidence", "trust", "no", "yes.", "never", "spotted", "grabbed",
        "hundred", "ten", "newspaper", "Confidence", "first", "con", "man."]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("gold", 0), "⌚", 1.2, .89, .70), (W("dumbest", 1), "\U0001F602", 1.2, .11, .70),
    (W("1849.", 2), "\U0001F5FD", 1.2, .89, .70), (W("confidence", 2), "\U0001F91D", 1.3, .11, .70),
    (W("never", 4), "\U0001F4A8", 1.2, .89, .70), (W("grabbed", 5), "\U0001F46E", 1.2, .11, .70),
    (W("dollars.", 6), "\U0001F4B0", 1.2, .89, .70), (W("newspaper", 7), "\U0001F4F0", 1.2, .89, .70),
    (W("con", 8), "\U0001F3A9", 1.3, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d

SHOTS = [
 # 1. hook: the well-dressed man walks up to a stranger and asks for his gold watch; stranger laughs
 dict(t0=0, t1=L[2][0] - 0.05, set="street",
      cam=[(0, .46, .74, .60), (2.4, .50, .73, .58), (3.4, .50, .73, .58), (5.4, .52, .74, .62), (L[2][0], .52, .74, .62)],
      chars=[C("hero", .38, .97, .46, walk=[(0, 2.0, .28, .38)], poses=[(0, "talk"), (W("borrow", 0), "point"), (W("worked.", 1), "proud")], talk=[(0, L[0][1])], seed=1),
             C("victim", .66, .97, .44, poses=[(0, "idle"), (W("gold", 0), "shock"), (W("dumbest", 1), "laugh")], prop=[(W("gold", 0), "watch")], dir=-1, seed=3)]),
 # 2. 1849: the question, asked to a gentleman in a shop -> he can't say no
 dict(t0=L[2][0] - 0.05, t1=L[4][0] - 0.05, set="shop",
      cam=[(L[2][0], .50, .70, .66), (W("He'd", 2), .50, .72, .62), (W("Have", 2), .48, .73, .60), (W("Saying", 3), .48, .73, .58), (L[4][0], .48, .73, .58)],
      chars=[C("hero", .36, .97, .44, poses=[(0, "idle"), (W("He'd", 2), "talk"), (W("watch", 2), "point"), (W("Saying", 3), "proud")], talk=[(W("Have", 2), L[2][1])], seed=1),
             C("gent", .62, .97, .44, poses=[(0, "idle"), (W("confidence", 2), "shock"), (W("Saying", 3), "shrug")], prop=[(0, "watch")], dir=-1, seed=5)]),
 # 3. people said yes; he walked off with the watch
 dict(t0=L[4][0] - 0.05, t1=L[5][0] - 0.05, set="street",
      cam=[(L[4][0], .50, .72, .64), (W("walked", 4), .52, .73, .62), (L[5][0], .54, .73, .62)],
      chars=[C("townB", .34, .96, .42, poses=[(0, "give"), (W("walked", 4), "laugh"), (W("never", 4), "shock")], prop=[(0, "watch"), (W("He", 4), None)], dir=1, seed=4),
             C("hero", .58, .97, .46, walk=[(W("walked", 4), W("back.", 4) + 0.4, .58, .92)], poses=[(0, "idle"), (W("He", 4), "carry")], prop=[(W("He", 4), "watch")], dir=-1, seed=1)]),
 # 4. a victim spots him on the street; a police officer grabs him
 dict(t0=L[5][0] - 0.05, t1=L[6][0] - 0.05, set="street",
      cam=[(L[5][0], .50, .72, .62), (W("police", 5), .52, .73, .60), (L[6][0], .52, .73, .60)],
      chars=[C("victim", .30, .97, .42, poses=[(0, "idle"), (W("spotted", 5), "point")], talk=[(W("spotted", 5), W("street,", 5) + 0.3)], seed=3),
             C("hero", .54, .97, .45, poses=[(0, "talk"), (W("grabbed", 5), "shock")], dir=-1, seed=1),
             C("guard", .76, .97, .47, walk=[(W("police", 5, lead=0.4), W("grabbed", 5), .92, .74)], poses=[(0, "idle"), (W("grabbed", 5), "point")], dir=-1, seed=8)]),
 # 5. the watch was worth $110
 dict(t0=L[6][0] - 0.05, t1=L[7][0] - 0.05, set="station",
      cam=[(L[6][0], .50, .70, .64), (W("worth", 6), .50, .72, .58), (L[7][0], .50, .72, .58)],
      chars=[C("guard", .40, .97, .46, poses=[(0, "carry"), (W("hundred", 6), "proud")], prop=[(0, "watch")], seed=8),
             C("hero", .64, .97, .44, poses=[(0, "sad")], dir=-1, seed=1)]),
 # 6. INSERT: the newspaper nickname
 dict(t0=L[7][0] - 0.05, t1=L[8][0] - 0.05, set="press", insert=newspaper,
      cam=[(L[7][0], .5, .44, .92), (L[8][0], .5, .42, .84)]),
 # 7. payoff: first known use -> "con man"
 dict(t0=L[8][0] - 0.05, t1=END + 1, set="street",
      cam=[(L[8][0], .52, .72, .62), (W("Today,", 8), .52, .73, .57), (END, .52, .73, .565)],
      chars=[C("hero", .40, .97, .46, poses=[(0, "shrug"), (W("con", 8), "proud")], seed=1),
             C("guard", .66, .97, .46, poses=[(0, "point"), (W("con", 8), "laugh")], dir=-1, seed=8)]),
]
