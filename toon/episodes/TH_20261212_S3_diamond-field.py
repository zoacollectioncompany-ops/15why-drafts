"""TH_20261212_S3 - "The Anthills That Exposed a Diamond Field" (Great Diamond Hoax, 1872). cartoon_v2 (tools/cartoon).
Real names never voiced or shown. Script: TH_20261212_S3_diamond-field_script.py. Plates: photos/TT_20261212_3/ (Canva AI).
Run from the repo root:  WORK=/tmp/df python3 tools/cartoon/toonshort.py toon/episodes/TH_20261212_S3_diamond-field.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/df")
FPS = 24
P = lambda n: f"{ROOT}/photos/TT_20261212_3/{n}.jpg"
BG = {k: P(k) for k in ("office", "jeweler", "london", "mesa")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "office":  dict(light=200, key=(255, 222, 168), amb=(0.86, 0.74, 0.62), dof=1.3),
    "jeweler": dict(light=210, key=(255, 210, 150), amb=(0.74, 0.60, 0.50), dof=1.4, shadow_col=(50, 26, 20)),
    "london":  dict(light=-120, key=(255, 236, 200), amb=(0.80, 0.80, 0.88), dof=1.2),
    "mesa":    dict(light=-50, key=(255, 236, 196), amb=(0.92, 0.82, 0.74), dof=1.1),
}
# extra cast (code-drawn, no real likenesses)
tc.STYLES["miner1"] = dict(body=(132, 92, 58), accent=(226, 206, 160), hat="cap", hatc=(74, 60, 48), size=0.95, wide=1.15, face=3)
tc.STYLES["miner2"] = dict(body=(150, 58, 48), accent=(236, 214, 170), hat="straw", hatc=(190, 150, 90), size=0.92, wide=1.2, face=4)
tc.STYLES["jeweler"] = dict(body=(46, 74, 60), accent=(240, 232, 214), hat="none", hatc=(0, 0, 0), size=0.95, wide=1.1, face=6, apron=False)
tc.STYLES["expert"] = dict(body=(80, 80, 96), accent=(230, 226, 216), hat="tophat", hatc=(60, 60, 70), size=1.0, wide=1.0, face=2)
tc.STYLES["geo"] = dict(body=(176, 150, 98), accent=(240, 232, 210), hat="straw", hatc=(214, 196, 150), size=1.0, wide=1.05, face=7)
_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "bag":
        d.ellipse([x - 70 * q, y - 40 * q, x + 70 * q, y + 90 * q], fill=(122, 78, 44, 255), outline=tc.INK, width=6)
        d.polygon([(x - 26 * q, y - 40 * q), (x + 26 * q, y - 40 * q), (x + 14 * q, y - 70 * q), (x - 14 * q, y - 70 * q)], fill=(140, 92, 52, 255), outline=tc.INK, width=5)
        for k, (gx, gy) in enumerate(((-12, -78), (14, -84), (0, -92))):
            g = (210, 240, 255, 255) if k != 1 else (230, 60, 80, 255)
            d.polygon([(x + (gx - 12) * q, y + gy * q), (x + gx * q, y + (gy - 14) * q), (x + (gx + 12) * q, y + gy * q), (x + gx * q, y + (gy + 12) * q)], fill=g, outline=tc.INK, width=3)
    elif prop == "cash":
        for k in range(3):
            d.polygon([(x - 80, y - 50 + k * 18), (x + 70, y - 60 + k * 18), (x + 80, y - 10 + k * 18), (x - 70, y + k * 18)], fill=(150, 196, 130, 255), outline=tc.INK, width=5)
        d.ellipse([x - 22, y - 30, x + 22, y + 6], outline=(60, 100, 60, 255), width=5)
    elif prop == "loupe":
        d.ellipse([x - 34, y - 70, x + 34, y - 2], fill=(220, 240, 255, 200), outline=tc.INK, width=8); d.line([(x, y - 2), (x, y + 40)], fill=tc.INK, width=12)
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
def font(p, s): return ImageFont.truetype(p, s)
LOOK = "3d"
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
def plate_size(k): return Image.open(BG[k]).size

def gem(d, x, y, r, col, lab=None):
    d.polygon([(x - r, y - r * .3), (x - r * .55, y - r * .8), (x + r * .55, y - r * .8), (x + r, y - r * .3), (x, y + r)], fill=col, outline=(20, 16, 26, 255), width=8)
    d.line([(x - r, y - r * .3), (x + r, y - r * .3)], fill=(20, 16, 26, 255), width=5)
    d.line([(x - r * .3, y - r * .55), (x - r * .05, y - r * .7)], fill=(255, 255, 255, 230), width=10)
    if lab: d.text((x, y + r + 70), lab, font=font(SERIF_B, 64), fill=(255, 248, 230), anchor="mm", stroke_width=8, stroke_fill=(20, 16, 26))
_GEMS = {}
def gems(t):
    """INSERT on the mesa: a diamond, a ruby, a sapphire side by side - each lands on its spoken word."""
    n = sum(t >= W(w, 7) for w in ("Diamonds,", "rubies", "sapphires,"))
    if n in _GEMS: return _GEMS[n]
    Wp, Hp = plate_size("mesa"); im = Image.new("RGBA", (Wp, Hp), (16, 10, 8, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([150, 820, Wp - 150, 1640], 50, fill=(60, 40, 30, 200), outline=(240, 210, 150, 255), width=10)
    spec = [(Wp * .25, (225, 245, 255, 255), "DIAMOND"), (Wp * .5, (220, 40, 70, 255), "RUBY"), (Wp * .75, (40, 80, 220, 255), "SAPPHIRE")]
    for k, (x, c, lab) in enumerate(spec[:n]): gem(d, x, 1180, 120, c, lab)
    _GEMS[n] = im; return im
_HOLES = {}
def holes(t):
    """INSERT on the mesa: tiny poked holes in the big anthill, a gem glinting at the bottom of each ('poked')."""
    on = t >= W("holes,", 8, lead=0.05)
    if on in _HOLES: return _HOLES[on]
    Wp, Hp = plate_size("mesa"); im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if on:
        for (hx, hy), c in zip(((260, 1990), (360, 1960), (300, 2050), (420, 2030)), ((225, 245, 255), (220, 40, 70), (40, 80, 220), (225, 245, 255))):
            d.ellipse([hx - 22, hy - 12, hx + 22, hy + 12], fill=(40, 22, 14, 255))
            d.polygon([(hx - 9, hy + 2), (hx, hy - 8), (hx + 9, hy + 2), (hx, hy + 9)], fill=c + (255,))
            d.line([(hx - 3, hy - 22), (hx - 3, hy - 36)], fill=(255, 255, 220, 255), width=4); d.line([(hx - 10, hy - 29), (hx + 4, hy - 29)], fill=(255, 255, 220, 255), width=4)
    _HOLES[on] = im; return im

KEYS = ["diamonds", "leather", "field", "West", "Tiffany", "150,000", "expert", "rich", "hundreds", "thousands", "London", "20,000",
        "scattered", "mesa", "1872", "geologist", "rubies", "sapphires", "Nature", "holes", "anthills"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("diamonds.", 0), "\U0001F48E", 1.3, .89, .70), (W("West.", 1), "\U0001F5FA️", 1.2, .11, .70),
    (W("$150,000.", 2), "\U0001F4B0", 1.3, .89, .70), (W("rich.", 3), "\U0001F929", 1.2, .11, .70),
    (W("dollars.", 4), "\U0001F4B8", 1.2, .89, .70), (W("London.", 5), "\U0001F1EC\U0001F1E7", 1.2, .11, .70),
    (W("mesa.", 6), "✨", 1.1, .89, .70), (W("Nature", 7), "\U0001F928", 1.2, .11, .70), (W("anthills.", 8), "\U0001F41C", 1.4, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d
G7 = W("Diamonds,", 7, lead=0.3)
SHOTS = [
 # 1. hook + claim: office - two miners show the bag; the businessman behind them is stunned
 dict(t0=0, t1=L[2][0] - 0.05, set="office",
      cam=[(0, .55, .70, .60), (1.6, .57, .69, .58), (2.4, .57, .69, .58), (L[1][0], .52, .71, .62), (W("West.", 1), .50, .72, .60), (L[2][0], .50, .72, .60)],
      chars=[C("miner2", .40, .96, .44, poses=[(0, "give"), (W("claimed", 1), "talk"), (W("field,", 1), "proud")], prop=[(0, "bag")], talk=[(L[1][0], L[1][1])], seed=2),
             C("miner1", .62, .97, .42, poses=[(0, "proud"), (W("diamonds.", 0), "laugh"), (W("West.", 1), "point")], dir=-1, seed=1),
             C("hero", .86, .95, .40, poses=[(0, "idle"), (W("raw", 0), "shock")], dir=-1, seed=5)]),
 # 2. jeweler: sample checked - verdict $150,000
 dict(t0=L[2][0] - 0.05, t1=L[3][0] - 0.05, set="jeweler",
      cam=[(L[2][0], .50, .68, .62), (W("Tiffany", 2), .48, .70, .58), (W("$150,000.", 2, lead=0.3), .46, .72, .55), (L[3][0], .46, .72, .55)],
      chars=[C("jeweler", .42, .97, .46, poses=[(0, "idle"), (W("Tiffany", 2), "talk"), (W("$150,000.", 2), "shock")], prop=[(0, "loupe")], talk=[(W("valued", 2), L[2][1])], seed=6),
             C("hero", .74, .97, .42, poses=[(0, "shrug"), (W("$150,000.", 2), "laugh")], dir=-1, seed=5)]),
 # 3. mesa: the expert walks in and calls it wonderfully rich
 dict(t0=L[3][0] - 0.05, t1=L[4][0] - 0.05, set="mesa",
      cam=[(L[3][0], .55, .64, .64), (W("called", 3), .58, .66, .58), (L[4][0], .58, .66, .57)],
      chars=[C("expert", .62, .93, .42, walk=[(L[3][0], L[3][0] + 1.2, 1.15, .62)], poses=[(0, "idle"), (W("wonderfully", 3), "proud")], talk=[(W("called", 3), L[3][1])], seed=9),
             C("miner1", .36, .94, .40, poses=[(0, "proud"), (W("rich.", 3), "laugh")], seed=1)]),
 # 4. office: investors pay the pair
 dict(t0=L[4][0] - 0.05, t1=L[5][0] - 0.05, set="office",
      cam=[(L[4][0], .50, .72, .60), (W("hundreds", 4), .52, .71, .56), (L[5][0], .52, .71, .555)],
      chars=[C("hero", .40, .96, .44, poses=[(0, "give")], prop=[(0, "cash")], seed=5),
             C("miner2", .64, .97, .42, poses=[(0, "idle"), (W("hundreds", 4), "laugh")], dir=-1, seed=2)]),
 # 5. "You see": London, months earlier - the pair buys rough gems
 dict(t0=L[5][0] - 0.05, t1=L[6][0] - 0.05, set="london",
      cam=[(L[5][0], .52, .66, .66), (W("bought", 5), .56, .70, .60), (W("London.", 5), .58, .71, .58), (L[6][0], .58, .71, .575)],
      chars=[C("miner1", .45, .95, .42, walk=[(L[5][0], L[5][0] + 1.3, -.15, .45)], poses=[(0, "idle"), (W("bought", 5), "laugh")], seed=1),
             C("miner2", .68, .96, .42, poses=[(0, "carry")], prop=[(0, "bag")], dir=-1, seed=2)]),
 # 6. mesa: they scatter the gems
 dict(t0=L[6][0] - 0.05, t1=G7, set="mesa",
      cam=[(L[6][0], .45, .74, .60), (W("mesa.", 6), .42, .74, .56), (L[7][0], .42, .72, .58), (W("geologist", 7), .52, .68, .62), (G7, .52, .68, .62)],
      chars=[C("miner2", .34, .95, .42, poses=[(0, "give"), (W("them", 6), "point"), (W("remote", 6), "give")], prop=[(0, "bag")], seed=2),
             C("geo", .70, .94, .42, walk=[(W("geologist", 7), W("geologist", 7) + 1.2, 1.15, .70)], poses=[(0, "idle"), (W("see", 7), "point")], dir=-1, seed=7)]),
 # 7. INSERT: diamond, ruby, sapphire - in one spot
 dict(t0=G7, t1=W("Nature", 7, lead=0.25), set="mesa", insert=gems,
      cam=[(G7, .5, .52, .86), (W("spot.", 7), .5, .52, .82), (W("Nature", 7, lead=0.25), .5, .52, .81)]),
 # 8. payoff: geologist frowns; push into the anthill with poked holes
 dict(t0=W("Nature", 7, lead=0.25), t1=END + 1, set="mesa", insert=holes,
      cam=[(W("Nature", 7, lead=0.25), .45, .74, .62), (L[8][0], .40, .78, .52), (W("holes,", 8, lead=0.3), .35, .81, .45), (END, .31, .83, .39)],
      chars=[C("geo", .52, .94, .44, poses=[(0, "shrug"), (W("Nature", 7), "talk"), (L[8][0], "shock")], talk=[(W("Nature", 7), L[7][1])], dir=-1, seed=7)]),
]
