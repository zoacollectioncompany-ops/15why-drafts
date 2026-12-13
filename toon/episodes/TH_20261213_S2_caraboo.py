"""TH_20261213_S2 - "The Princess From an Island That Never Existed" (Princess Caraboo, Almondsbury 1817). cartoon_v2 (tools/cartoon).
Real names never voiced or shown. Script: TH_20261213_S2_caraboo_script.py. Plates: earlier Canva AI plates reused (Canva quota exceeded on 13 Dec), see inserts/TH_20261213_S2_caraboo_plates.json.
Run from the repo root:  WORK=/tmp/tt3 python3 tools/cartoon/toonshort.py toon/episodes/TH_20261213_S2_caraboo.py OUT.mp4"""
import json, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/tt3")
FPS = 24
PLATES = json.load(open(f"{ROOT}/toon/episodes/inserts/TH_20261213_S2_caraboo_plates.json"))
BG = {k: f"{ROOT}/{v}" for k, v in PLATES.items()}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "village": dict(light=-40, key=(255, 214, 150), amb=(0.62, 0.60, 0.74), dof=1.2),
    "harbour": dict(light=200, key=(255, 206, 140), amb=(0.50, 0.54, 0.72), dof=1.3, shadow_col=(20, 20, 50)),
    "mansion": dict(light=-60, key=(255, 232, 196), amb=(0.76, 0.72, 0.70), dof=1.4),
    "parlour": dict(light=200, key=(255, 206, 140), amb=(0.60, 0.50, 0.46), dof=1.4, shadow_col=(50, 26, 20)),
}
tc.STYLES["princess"] = dict(body=(46, 44, 58), accent=(214, 186, 120), hat="wrap", hatc=(34, 32, 44), size=0.92, wide=1.0, face=5)
tc.STYLES["sailor"] = dict(body=(52, 84, 140), accent=(240, 236, 226), hat="cap", hatc=(30, 40, 70), size=1.0, wide=1.15, face=3)
tc.STYLES["lady"] = dict(body=(150, 70, 110), accent=(250, 230, 200), hat="bonnet", hatc=(240, 226, 196), size=0.9, wide=1.05, face=2)
tc.STYLES["landlady"] = dict(body=(96, 116, 80), accent=(240, 230, 210), hat="bonnet", hatc=(226, 214, 186), size=0.9, wide=1.2, face=7)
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
    """INSERT: a generic 1817 news column describing the 'princess' (illustration, not a real page)."""
    global _NEWS
    if _NEWS is None:
        Wp, Hp = Image.open(BG["parlour"]).size; im = Image.new("RGBA", (Wp, Hp), (12, 10, 18, 170)); d = ImageDraw.Draw(im)
        s = Wp / 1350; x0, y0, x1, y1 = 170 * s, 280 * s, 1180 * s, 1480 * s
        d.polygon([(x0, y0 + 20 * s), (x1, y0), (x1 + 15 * s, y1), (x0 - 10 * s, y1 + 20 * s)], fill=(232, 220, 190, 255), outline=(40, 30, 30, 255))
        d.text((Wp / 2, y0 + 110 * s), "THE NEWS", font=font(SERIF_B, int(104 * s)), fill=(30, 24, 22), anchor="mm")
        d.line([(x0 + 40 * s, y0 + 190 * s), (x1 - 40 * s, y0 + 185 * s)], fill=(30, 24, 22), width=6)
        d.text((Wp / 2, y0 + 235 * s), "ENGLAND  ·  1817", font=font(SERIF, int(44 * s)), fill=(60, 50, 44), anchor="mm")
        d.text((Wp / 2, y0 + 400 * s), "A STRANGE", font=font(SERIF_B, int(120 * s)), fill=(150, 26, 30), anchor="mm")
        d.text((Wp / 2, y0 + 530 * s), "PRINCESS", font=font(SERIF_B, int(120 * s)), fill=(150, 26, 30), anchor="mm")
        for k, line in enumerate(["Wears a turban.", "Speaks an unknown", "language.", "Who is she?"]):
            d.text((Wp / 2, y0 + (700 + k * 86) * s), line, font=font(SERIF_B, int(66 * s)), fill=(30, 24, 22), anchor="mm")
        _NEWS = im
    return _NEWS

KEYS = ["turban", "language", "nobody", "single", "1817", "sailor", "translate", "princess", "Javasu", "overboard",
        "mansion", "royalty", "newspaper", "Bristol", "knew", "made", "children", "cobbler's", "Devon"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("language", 0), "❓", 1.2, .89, .70), (W("single", 1), "\U0001F937", 1.2, .11, .70),
    (W("sailor", 2), "⚓", 1.2, .89, .70), (W("princess,", 3), "\U0001F451", 1.3, .11, .70),
    (W("overboard.", 3), "\U0001F30A", 1.2, .89, .70), (W("royalty.", 4), "\U0001F48E", 1.2, .11, .70),
    (W("newspaper", 5), "\U0001F4F0", 1.2, .89, .70), (W("children.", 6), "\U0001F9D2", 1.2, .11, .70),
    (W("cobbler's", 7), "\U0001F45E", 1.3, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d

SHOTS = [
 # 1. hook: she walks down the village lane in her turban, talking gibberish; villagers stare -> shrug
 dict(t0=0, t1=L[2][0] - 0.05, set="village",
      cam=[(0, .46, .74, .60), (2.4, .50, .73, .58), (3.0, .50, .73, .58), (4.8, .52, .74, .64), (L[2][0], .52, .74, .64)],
      chars=[C("princess", .40, .96, .44, walk=[(0, 2.2, .30, .42)], poses=[(0, "talk"), (W("language", 0), "point"), (W("villagers", 1), "talk")], talk=[(0, L[0][1]), (L[1][0], L[1][1])], seed=11),
             C("townA", .74, .97, .42, poses=[(0, "idle"), (W("nobody", 0), "shock"), (W("understand", 1), "shrug")], dir=-1, seed=2),
             C("townB", .94, .93, .36, poses=[(0, "idle"), (W("language", 0), "shock"), (W("single", 1), "shrug")], dir=-1, seed=4)]),
 # 2. 1817: a sailor steps forward and says he can translate -> princess / Javasu / jumped overboard
 dict(t0=L[2][0] - 0.05, t1=L[4][0] - 0.05, set="harbour",
      cam=[(L[2][0], .50, .70, .66), (W("sailor", 2), .50, .72, .62), (W("translate.", 2), .48, .73, .60), (W("princess,", 3), .46, .73, .58),
           (W("Kidnapped", 3), .48, .72, .61), (L[4][0], .48, .72, .61)],
      chars=[C("princess", .36, .96, .42, poses=[(0, "idle"), (W("princess,", 3), "proud"), (W("jumping", 3), "shock")], seed=11),
             C("sailor", .62, .97, .44, walk=[(W("sailor", 2, lead=0.2), W("forward.", 2), .95, .62)], poses=[(0, "idle"), (W("translate.", 2), "point"), (W("She", 3), "talk"), (W("jumping", 3), "shock")],
               talk=[(L[3][0], L[3][1])], dir=-1, seed=6)]),
 # 3. the mansion: lives like royalty
 dict(t0=L[4][0] - 0.05, t1=L[5][0] - 0.05, set="mansion",
      cam=[(L[4][0], .50, .70, .68), (W("weeks,", 4), .50, .72, .64), (L[5][0], .50, .72, .63)],
      chars=[C("princess", .50, .96, .44, poses=[(0, "proud"), (W("royalty.", 4), "laugh")], prop=[(W("lived", 4), "glass")], seed=11),
             C("lady", .70, .97, .40, poses=[(0, "give"), (W("weeks,", 4), "laugh")], prop=[(0, "glass"), (W("lived", 4), None)], dir=-1, seed=5),
             C("hero", .31, .99, .42, poses=[(0, "proud"), (W("royalty.", 4), "laugh")], seed=1)]),
 # 4. INSERT: the newspaper description
 dict(t0=L[5][0] - 0.05, t1=L[6][0] - 0.05, set="parlour", insert=newspaper,
      cam=[(L[5][0], .5, .44, .92), (L[6][0], .5, .42, .84)]),
 # 5. a woman in Bristol reads it and knows that language
 dict(t0=L[6][0] - 0.05, t1=L[7][0] - 0.05, set="parlour",
      cam=[(L[6][0], .50, .70, .64), (W("knew", 6), .46, .72, .56), (W("made", 6), .46, .72, .56), (L[7][0], .50, .72, .62)],
      chars=[C("landlady", .44, .97, .46, poses=[(0, "carry"), (W("knew", 6), "shock"), (W("made", 6), "point"), (W("entertain", 6), "laugh")],
               prop=[(0, "paper"), (W("knew", 6), None)], talk=[(W("made", 6), L[6][1])], seed=7)]),
 # 6. payoff: the princess was a cobbler's daughter from Devon
 dict(t0=L[7][0] - 0.05, t1=END + 1, set="parlour",
      cam=[(L[7][0], .52, .72, .62), (W("cobbler's", 7), .52, .73, .56), (END, .52, .73, .555)],
      chars=[C("landlady", .36, .97, .44, poses=[(0, "point")], dir=1, seed=7),
             C("princess", .64, .96, .44, poses=[(0, "sad"), (W("cobbler's", 7), "shrug")], dir=-1, seed=11)]),
]
