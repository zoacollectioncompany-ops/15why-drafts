"""MM_20261213_A - "The Failed Rubber That Made Millions" (Silly Putty, 1943-1976). Money Mechanics, cartoon_v2 (tools/cartoon).
Real names and brands never voiced or shown. Script: MM_20261213_A_failed-rubber_script.py. Plates: photos/MM_20261213_A2/ (Canva AI).
Run from the repo root:  WORK=/home/claude/work13 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261213_A_failed-rubber.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work13")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261213_A2")
_sets = json.load(open(f"{PL}/plates.json")) if os.path.exists(f"{PL}/plates.json") else {}
BG = {k: f"{PL}/{_sets.get(k, k)}.jpg" for k in ("packroom", "lab", "toyshop", "newsroom", "space")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "packroom": dict(light=200, key=(255, 226, 176), amb=(0.86, 0.76, 0.64), dof=1.3),
    "lab":      dict(light=200, key=(255, 240, 214), amb=(0.80, 0.82, 0.86), dof=1.2),
    "toyshop":  dict(light=200, key=(255, 222, 170), amb=(0.86, 0.74, 0.60), dof=1.3),
    "newsroom": dict(light=-20, key=(255, 220, 160), amb=(0.84, 0.70, 0.56), dof=1.3, shadow_col=(60, 34, 40)),
    "space":    dict(light=0, dof=0),
}
tc.STYLES["adman"] = dict(body=(52, 64, 104), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.05, face=0)
tc.STYLES["chem1"] = dict(body=(236, 238, 240), accent=(120, 170, 210), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.15, face=2)
tc.STYLES["chem2"] = dict(body=(228, 232, 236), accent=(200, 90, 90), hat="cap", hatc=(60, 70, 90), size=0.95, wide=1.2, face=3)
tc.STYLES["shopkeep"] = dict(body=(120, 58, 50), accent=(246, 238, 220), hat="none", hatc=(0, 0, 0), size=0.95, wide=1.3, face=6, apron=True)
tc.STYLES["student1"] = dict(body=(40, 60, 120), accent=(245, 245, 245), hat="cap", hatc=(30, 40, 90), size=0.9, wide=1.0, face=4)
tc.STYLES["student2"] = dict(body=(150, 40, 50), accent=(245, 240, 230), hat="cap", hatc=(110, 30, 40), size=0.88, wide=1.05, face=5)
tc.STYLES["writer"] = dict(body=(110, 90, 70), accent=(240, 230, 200), hat="straw", hatc=(200, 170, 110), size=0.95, wide=1.1, face=7)
tc.STYLES["kid"] = dict(body=(230, 120, 60), accent=(255, 240, 200), hat="cap", hatc=(220, 60, 70), size=0.72, wide=1.0, face=8)
PINK = (244, 130, 170, 255)
_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "egg":
        d.ellipse([x - 48 * q, y - 120 * q, x + 48 * q, y + 4 * q], fill=(250, 90, 80, 255), outline=tc.INK, width=6)
        d.line([(x - 46 * q, y - 50 * q), (x + 46 * q, y - 54 * q)], fill=tc.INK, width=5)
        d.arc([x - 30 * q, y - 105 * q, x + 10 * q, y - 70 * q], 200, 300, fill=(255, 220, 210, 255), width=7)
    elif prop == "goo":
        d.polygon(tc.blob(x, y - 50 * q, 70 * q, 46 * q, 77, wob=0.12), fill=PINK, outline=tc.INK, width=6)
        d.arc([x - 40 * q, y - 80 * q, x + 10 * q, y - 50 * q], 190, 290, fill=(255, 220, 236, 255), width=8)
    elif prop == "stretch":
        k = 1 + 0.35 * (0.5 + 0.5 * math.sin(t * 6))
        d.polygon(tc.blob(x, y - 40 * q, 110 * q * k, 26 * q, 78, wob=0.10), fill=PINK, outline=tc.INK, width=6)
    elif prop == "tire":
        d.ellipse([x - 95 * q, y - 150 * q, x + 95 * q, y + 40 * q], fill=(40, 38, 44, 255), outline=tc.INK, width=7)
        d.ellipse([x - 45 * q, y - 100 * q, x + 45 * q, y - 10 * q], fill=(150, 150, 160, 255), outline=tc.INK, width=6)
    elif prop == "cash":
        for k in range(3):
            d.polygon([(x - 80, y - 50 + k * 18), (x + 70, y - 60 + k * 18), (x + 80, y - 10 + k * 18), (x - 70, y + k * 18)], fill=(150, 196, 130, 255), outline=tc.INK, width=5)
        d.ellipse([x - 22, y - 30, x + 22, y + 6], outline=(60, 100, 60, 255), width=5)
    elif prop == "catalog":
        d.polygon([(x - 90, y - 130), (x + 80, y - 140), (x + 90, y + 20), (x - 80, y + 30)], fill=(250, 236, 190, 255), outline=tc.INK, width=6)
        d.rectangle([x - 60, y - 110, x + 55, y - 60], fill=(220, 70, 60, 255), outline=tc.INK, width=4)
        for k in range(3): d.line([(x - 60, y - 40 + k * 22), (x + 55, y - 44 + k * 22)], fill=(90, 80, 70, 255), width=6)
    elif prop == "coin":
        d.ellipse([x - 40, y - 80, x + 40, y], fill=(220, 200, 120, 255), outline=tc.INK, width=6)
        d.text((x, y - 40), "$1", fill=tc.INK, anchor="mm", font=ImageFont.truetype(SANS_B, 40))
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def font(s): return ImageFont.truetype(SANS_B, s)
LOOK = "3d"
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
def plate_size(k): return Image.open(BG[k]).size

def card(d, Wp, y0, y1, title, big, col=(255, 214, 64)):
    d.rounded_rectangle([Wp * .08, y0, Wp * .92, y1], 60, fill=(24, 18, 34, 235), outline=(255, 214, 64, 255), width=14)
    d.text((Wp / 2, y0 + (y1 - y0) * .26), title, font=font(int(Wp * .060)), fill=(245, 240, 230), anchor="mm")
    d.text((Wp / 2, y0 + (y1 - y0) * .64), big, font=font(int(Wp * .15)), fill=col, anchor="mm", stroke_width=10, stroke_fill=(16, 12, 22))
_C = {}
def ins_price(t):
    """INSERT: one plastic egg, one ounce, one dollar price tag (lands on 'dollar')."""
    on = t >= W("$1", 9, lead=0.15)
    if on in _C: return _C[on]
    Wp, Hp = plate_size("packroom"); im = Image.new("RGBA", (Wp, Hp), (14, 10, 18, 150)); d = ImageDraw.Draw(im)
    cx, cy, r = Wp / 2, Hp * .50, Wp * .17
    d.ellipse([cx - r, cy - r * 1.3, cx + r, cy + r * 1.3], fill=(250, 90, 80, 255), outline=(16, 12, 22, 255), width=16)
    d.line([(cx - r, cy), (cx + r, cy - 8)], fill=(16, 12, 22, 255), width=12)
    d.polygon(tc.blob(cx, cy - 10, r * .7, r * .35, 5, wob=0.1), fill=PINK, outline=(16, 12, 22, 255), width=10)
    d.text((cx, cy - r * 1.6), "1 OUNCE", font=font(int(Wp * .07)), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(16, 12, 22))
    if on:
        tx, ty = cx + r * 1.05, cy + r * 0.9
        d.polygon([(tx - 40, ty), (tx + 260, ty - 50), (tx + 290, ty + 130), (tx - 10, ty + 180)], fill=(255, 214, 64, 255), outline=(16, 12, 22, 255), width=12)
        d.text((tx + 125, ty + 65), "$1", font=font(int(Wp * .11)), fill=(16, 12, 22), anchor="mm")
    _C[on] = im; return im
_O = {}
def ins_orders(t):
    """INSERT: '3 DAYS' -> '250,000 ORDERS' card."""
    on = t >= W("250,000.", 12, lead=0.15)
    if on in _O: return _O[on]
    Wp, Hp = plate_size("newsroom"); im = Image.new("RGBA", (Wp, Hp), (14, 10, 18, 140)); d = ImageDraw.Draw(im)
    card(d, Wp, Hp * .36, Hp * .62, "ORDERS IN 3 DAYS", "250,000" if on else "...")
    _O[on] = im; return im
_F = {}
def ins_fortune(t):
    on = t >= W("$140", 17, lead=0.15)
    if on in _F: return _F[on]
    Wp, Hp = plate_size("packroom"); im = Image.new("RGBA", (Wp, Hp), (14, 10, 18, 140)); d = ImageDraw.Draw(im)
    card(d, Wp, Hp * .36, Hp * .62, "HIS FORTUNE", "$140M" if on else "...")
    _F[on] = im; return im

KEYS = ["rubber", "eggs", "garbage", "war", "tires", "goo", "bounced", "shattered", "useless", "$2", "crayons", "borrowed", "ounce", "$1",
        "slow", "magazine", "250,000", "Moon", "chemists", "pay", "play", "dollar", "egg", "$140", "fortune"]
ICONS = [  # (t0, emoji, dur, x, y) one every 3-5 s, beside the caption
    (W("eggs.", 0), "\U0001F95A", 1.3, .89, .70), (W("garbage.", 1), "\U0001F5D1️", 1.2, .11, .70),
    (W("tires.", 2), "\U0001F6DE", 1.3, .89, .70), (W("goo", 3), "\U0001FA77", 1.2, .11, .70),
    (W("bounced,", 4), "\U0001F3C0", 1.2, .89, .70), (W("useless", 5), "\U0001F937", 1.3, .11, .70),
    (W("$2.", 6), "\U0001F4D6", 1.2, .89, .70), (W("crayons.", 7), "\U0001F58D️", 1.3, .11, .70),
    (W("borrowed", 8), "\U0001F4B5", 1.3, .89, .70), (W("slow.", 10), "\U0001F40C", 1.2, .11, .70),
    (W("magazine", 11), "\U0001F4F0", 1.3, .89, .70), (W("Moon.", 13), "\U0001F680", 1.4, .11, .70),
    (W("chemists?", 14), "\U0001F9EA", 1.2, .89, .70), (W("play", 16), "\U0001F3AE", 1.2, .11, .70),
    (W("$140", 17), "\U0001F4B0", 1.4, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d   # v2 rule: subject 40-60 % of frame height
T = lambda i: L[i][0] - 0.05
SHOTS = [
 # 1 hook: he stuffs pink goo into a plastic egg (MS, push in) -> "plan to sell garbage": a neighbour walks in laughing
 dict(t0=0, t1=T(2), set="packroom",
      cam=[(0, .50, .68, .60), (2.2, .48, .70, .55), (T(1), .48, .70, .55), (T(1) + 1.2, .52, .70, .62), (T(2), .52, .70, .62)],
      chars=[C("adman", .46, .95, .44, poses=[(0, "carry"), (W("stuffed", 0), "give"), (W("plan", 1), "proud")], prop=[(0, "goo"), (W("stuffed", 0), "egg")], seed=1),
             C("townA", .82, .97, .40, walk=[(L[1][0], L[1][0] + 1.1, 1.25, .82)], poses=[(0, "idle"), (W("garbage.", 1, lead=0.25), "laugh")], dir=-1, seed=2)]),
 # 2 "You see," wartime lab, chemists want fake rubber for tires -> pink goo instead
 dict(t0=T(2), t1=T(4), set="lab",
      cam=[(T(2), .50, .64, .66), (W("tires.", 2, lead=0.5), .50, .68, .58), (T(3), .50, .68, .58), (T(3) + 1.0, .46, .70, .54), (T(4), .46, .70, .54)],
      chars=[C("chem1", .36, .95, .44, poses=[(0, "talk"), (W("rubber", 2), "carry"), (W("goo", 3), "shock")], prop=[(W("rubber", 2), "tire"), (W("goo", 3), None)], talk=[(W("tried", 2), L[2][1])], seed=3),
             C("chem2", .70, .96, .42, poses=[(0, "idle"), (W("chemists", 3), "carry"), (W("goo", 3), "proud")], prop=[(W("chemists", 3), "goo")], dir=-1, seed=4)]),
 # 3 it stretched, bounced, snapped -> useless for tires (shrugs)
 dict(t0=T(4), t1=T(6), set="lab",
      cam=[(T(4), .52, .70, .52), (W("shattered", 4), .52, .70, .50), (T(5), .52, .69, .56), (W("nobody", 5), .52, .68, .60), (T(6), .52, .68, .60)],
      chars=[C("chem2", .40, .95, .44, poses=[(0, "carry"), (W("shattered", 4), "shock"), (W("useless", 5), "shrug")], prop=[(0, "stretch"), (W("shattered", 4), "goo"), (W("useless", 5), None)], seed=4),
             C("chem1", .70, .96, .44, poses=[(0, "laugh"), (W("useless", 5), "carry"), (W("nobody", 5), "sad")], prop=[(W("useless", 5), "tire")], dir=-1, seed=3)]),
 # 4 toy shop: catalog lists it for $2 -> outsold everything but crayons
 dict(t0=T(6), t1=T(8), set="toyshop",
      cam=[(T(6), .50, .66, .64), (W("$2.", 6, lead=0.5), .48, .70, .56), (T(7), .48, .70, .56), (W("except", 7), .52, .70, .60), (T(8), .52, .70, .60)],
      chars=[C("shopkeep", .38, .96, .44, poses=[(0, "give"), (W("outsold", 7), "proud"), (W("except", 7), "point")], prop=[(0, "catalog")], talk=[(W("outsold", 7), L[7][1])], seed=5),
             C("adman", .72, .96, .44, poses=[(0, "idle"), (W("outsold", 7), "shock")], dir=-1, seed=1)]),
 # 5 packroom: he borrows money, buys a batch, students walk in and pack
 dict(t0=T(8), t1=T(9), set="packroom",
      cam=[(T(8), .50, .68, .64), (W("students", 8), .52, .70, .60), (T(9), .52, .70, .60)],
      chars=[C("adman", .30, .95, .44, poses=[(0, "give"), (W("batch,", 8), "carry"), (W("hired", 8), "point")], prop=[(0, "cash"), (W("batch,", 8), "goo"), (W("hired", 8), None)], seed=1),
             C("student1", .62, .96, .40, walk=[(W("hired", 8), W("hired", 8) + 1.0, 1.2, .62)], poses=[(0, "idle"), (W("pack", 8), "carry")], prop=[(W("pack", 8), "egg")], dir=-1, seed=6),
             C("student2", .84, .97, .38, walk=[(W("students", 8), W("students", 8) + 1.0, 1.3, .84)], poses=[(0, "idle"), (W("ounce", 8), "carry")], prop=[(W("ounce", 8), "goo")], dir=-1, seed=7)]),
 # 6 INSERT: one ounce, one egg, $1 tag
 dict(t0=T(9), t1=T(10), set="packroom", insert=ins_price,
      cam=[(T(9), .5, .50, .86), (T(10), .5, .50, .80)]),
 # 7 toyshop: sales slow -> shopkeeper sighs, he shrugs
 dict(t0=T(10), t1=T(11), set="toyshop",
      cam=[(T(10), .50, .70, .60), (T(11), .50, .70, .57)],
      chars=[C("shopkeep", .36, .96, .44, poses=[(0, "sad")], seed=5), C("adman", .70, .96, .44, poses=[(0, "shrug")], dir=-1, seed=1)]),
 # 8 newsroom: one magazine writer types it up
 dict(t0=T(11), t1=T(12), set="newsroom",
      cam=[(T(11), .50, .66, .62), (T(12), .48, .70, .56)],
      chars=[C("writer", .48, .96, .46, poses=[(0, "write"), (W("mentioned", 11), "proud")], prop=[(W("mentioned", 11), "catalog")], seed=8)]),
 # 9 INSERT: 3 days -> 250,000 orders
 dict(t0=T(12), t1=T(13), set="newsroom", insert=ins_orders,
      cam=[(T(12), .5, .49, .86), (T(13), .5, .49, .80)]),
 # 10 space: the capsule circles the Moon (slow pull out)
 dict(t0=T(13), t1=T(14), set="space",
      cam=[(T(13), .50, .40, .60), (T(14), .50, .48, .82)]),
 # 11 lab: so how did a failed experiment beat the chemists? -> "You see," they judged it by what it could do
 dict(t0=T(14), t1=T(16), set="lab",
      cam=[(T(14), .50, .68, .64), (W("chemists?", 14), .50, .68, .60), (T(15), .50, .68, .60), (W("do.", 15, lead=0.6), .44, .70, .54), (T(16), .44, .70, .54)],
      chars=[C("chem1", .34, .95, .44, poses=[(0, "shrug"), (L[15][0], "point")], prop=[(L[15][0], "tire")], seed=3),
             C("chem2", .68, .96, .42, poses=[(0, "shock"), (W("judged", 15), "sad")], dir=-1, seed=4)]),
 # 12 toyshop: he judged by what someone would pay to play: a kid pays $1, gets an egg
 dict(t0=T(16), t1=T(17), set="toyshop",
      cam=[(T(16), .50, .68, .64), (W("play", 16), .52, .70, .56), (W("egg", 16, lead=0.4), .52, .71, .54), (T(17), .52, .71, .54)],
      chars=[C("adman", .30, .95, .44, poses=[(0, "point"), (W("pay", 16), "give"), (W("egg", 16), "proud")], prop=[(W("pay", 16), "egg"), (W("egg", 16), None)], talk=[], seed=1),
             C("kid", .64, .97, .32, walk=[(L[16][0], L[16][0] + 1.2, 1.15, .64)], poses=[(0, "idle"), (W("pay", 16), "give"), (W("egg", 16), "laugh")], prop=[(W("pay", 16), "coin"), (W("egg", 16), "egg")], dir=-1, seed=9)]),
 # 13 INSERT: his fortune $140M
 dict(t0=T(17), t1=T(18), set="packroom", insert=ins_fortune,
      cam=[(T(17), .5, .49, .86), (T(18), .5, .49, .80)]),
 # 14 payoff: "All built on garbage." he laughs among the eggs, push in
 dict(t0=T(18), t1=END + 1, set="packroom",
      cam=[(T(18), .50, .70, .60), (END, .50, .70, .52)],
      chars=[C("adman", .48, .95, .46, poses=[(0, "laugh")], prop=[(0, "egg")], seed=1)]),
]

for _s in SHOTS:   # keep character shots at a readable medium size (cam h >= 0.6) so heads and feet stay in frame
    if _s.get("chars"): _s["cam"] = [(t, cx, max(cy, 0.69), max(h, 0.60)) for (t, cx, cy, h) in _s["cam"]]
