"""MM_20261222_A - "Domino's 30-Minute Pizza Promise Ended With a $79 Million Verdict" (1993 Kinder verdict; guarantee dropped). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261222_A_dominos-30-minutes_script.py. Plates: photos/MM_20261222_A/ (Canva AI; pizzashop new, intersection code-drawn, the rest reused).
Run from the repo root:  WORK=/home/claude/work22 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261222_A_dominos-30-minutes.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work22")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261222_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("pizzashop", "intersection", "court", "lawoffice", "office", "adoffice", "porch")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "pizzashop":    dict(light=140, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "intersection": dict(light=60, key=(255, 120, 110), amb=(0.70, 0.62, 0.70), dof=1.1, shadow_col=(20, 14, 24)),
    "court":        dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "lawoffice":    dict(light=150, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "office":       dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice":     dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "porch":        dict(light=60, key=(255, 220, 170), amb=(0.84, 0.76, 0.66), dof=1.2, shadow_col=(50, 36, 30)),
}
tc.STYLES["driver"] = dict(body=(30, 84, 160), accent=(244, 240, 232), hat="cap", hatc=(200, 34, 44), size=1.0, wide=1.05, face=0)
tc.STYLES["buyer"] = dict(body=(46, 92, 70), accent=(244, 236, 220), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.1, face=7)
tc.STYLES["exec"] = dict(body=(90, 92, 100), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=5)
tc.STYLES["agent"] = dict(body=(176, 40, 50), accent=(246, 240, 226), hat="cap", hatc=(30, 40, 90), size=0.95, wide=1.0, face=2)
tc.STYLES["lady"] = dict(body=(150, 60, 96), accent=(250, 230, 200), hat="bonnet", hatc=(236, 222, 190), size=0.9, wide=1.05, face=2)
tc.STYLES["dad"] = dict(body=(70, 66, 72), accent=(236, 232, 222), hat="tophat", hatc=(50, 48, 52), size=1.0, wide=1.2, face=5)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
BOX = (236, 226, 204, 255); BLUE = (30, 84, 160, 255); RED2 = (200, 34, 44, 255)
def _box(d, cx, by, q):
    d.rectangle([cx - 64 * q, by - 16 * q, cx + 64 * q, by], fill=BOX, outline=INK, width=4)
    d.rectangle([cx - 20 * q, by - 13 * q, cx - 4 * q, by - 3 * q], fill=RED2); d.rectangle([cx + 4 * q, by - 13 * q, cx + 20 * q, by - 3 * q], fill=BLUE)
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "pizzas":   # a stack of pizza boxes
        q = q * 2.2
        for r in range(4): _box(d, x, y + 10 * q - r * 17 * q, q)
    elif prop == "pizza":
        _box(d, x, y, q * 2.2)
    elif prop == "clock":
        d.ellipse([x - 46 * q, y - 100 * q, x + 46 * q, y - 8 * q], fill=PAPER, outline=INK, width=6)
        d.line([(x, y - 54 * q), (x, y - 86 * q)], fill=INK, width=6); d.line([(x, y - 54 * q), (x + 24 * q, y - 54 * q)], fill=RED2, width=6)
    elif prop == "bag":
        d.ellipse([x - 60 * q, y - 110 * q, x + 60 * q, y + 10 * q], fill=(196, 160, 96, 255), outline=INK, width=7)
        d.polygon([(x - 26 * q, y - 104 * q), (x + 26 * q, y - 104 * q), (x, y - 128 * q)], fill=(170, 136, 80, 255), outline=INK)
        d.text((x, y - 50 * q), "$", font=ImageFont.truetype(SANS_B, int(54 * q)), fill=(70, 50, 20, 255), anchor="mm")
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
def font(s): return ImageFont.truetype(SANS_B, s)
LOOK = "3d"
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
def plate_size(k): return Image.open(BG[k]).size

def _fit(d, text, size, maxw):
    while size > 20 and d.textlength(text, font=font(size)) > maxw: size -= 4
    return font(size)
def card(d, Wp, y0, y1, title, big, col=(255, 214, 64), sub=None):
    d.rounded_rectangle([Wp * .08, y0, Wp * .92, y1], 60, fill=(24, 18, 34, 235), outline=(255, 214, 64, 255), width=14)
    mw = Wp * .76
    d.text((Wp / 2, y0 + (y1 - y0) * .22), title, font=_fit(d, title, int(Wp * .058), mw), fill=(245, 240, 230), anchor="mm")
    d.text((Wp / 2, y0 + (y1 - y0) * (.56 if sub else .62)), big, font=_fit(d, big, int(Wp * .14), mw), fill=col, anchor="mm", stroke_width=10, stroke_fill=(16, 12, 22))
    if sub: d.text((Wp / 2, y0 + (y1 - y0) * .84), sub, font=_fit(d, sub, int(Wp * .040), mw), fill=(245, 240, 230), anchor="mm")
def make_insert(plate, trig, title, before, after, sub=None):
    cache = {}
    def f(t):
        on = t >= trig
        if on in cache: return cache[on]
        Wp, Hp = plate_size(plate); im = Image.new("RGBA", (Wp, Hp), (14, 10, 18, 150)); d = ImageDraw.Draw(im)
        card(d, Wp, Hp * .34, Hp * .64, title, after if on else before, sub=sub if on else None)
        cache[on] = im; return im
    return f



ins_promise = make_insert("adoffice", W("thirty", 2, lead=0.15), "DOMINO'S DELIVERY PROMISE", "...", "30 MINUTES", "FROM ORDER TO YOUR DOOR")
ins_free = make_insert("pizzashop", W("free.", 3, lead=0.15), "A LATE PIZZA, AT FIRST", "...", "FREE")
ins_off = make_insert("pizzashop", W("$3", 4, lead=0.15), "A LATE PIZZA, LATER", "...", "$3 OFF")
ins_stores = make_insert("office", W("300", 5, lead=0.15), "DOMINO'S STORES IN THE 1980s", "~300", "2,000+", "AS THE PROMISE SPREAD")
ins_1993 = make_insert("office", W("5,400", 6, lead=0.15), "BY 1993", "...", "5,400 STORES", "IN MORE THAN 30 COUNTRIES")
ins_survey = make_insert("office", W("17", 8, lead=0.15), "COMPANY SURVEY OF DRIVERS", "...", "17%", "SAID THE DEADLINE STRESSED THEM")
ins_reck = make_insert("intersection", W("10", 9, lead=0.15), "SAME SURVEY", "...", "10%", "ADMITTED DRIVING RECKLESSLY")
ins_actual = make_insert("court", W("$750,000", 14, lead=0.15), "THE JURY, DECEMBER 1993", "...", "$750,000", "TO COVER HER DAMAGES")
ins_pun = make_insert("court", W("$78", 15, lead=0.15), "PUNITIVE DAMAGES", "...", "$78 MILLION", "MEANT TO PUNISH")
ins_drop = make_insert("adoffice", W("dropped", 17, lead=0.15), "4 DAYS LATER", "...", "DROPPED", "THE 30-MINUTE GUARANTEE")
ins_price = make_insert("pizzashop", W("$3.", 19, lead=0.15), "WHAT THE PROMISE CHARGED", "...", "$3", "PER LATE PIZZA")
ins_match = make_insert("court", W("matched", 21, lead=0.15), "THE $78 MILLION VERDICT", "...", "= 1 YEAR", "OF LATE-PIZZA DISCOUNTS (ONE REPORT)")
ins_q = make_insert("pizzashop", W("Fast", 22, lead=0.1), "ONE WORD", "FAST PIZZA OR SAFE ROADS?", "FAST PIZZA OR SAFE ROADS?")

KEYS = ["pizza", "race", "clock.", "best", "deal", "Domino's", "thirty", "minutes.", "free.", "$3", "off.", "300", "2,000.", "5,400", "ticking", "clock.",
        "17", "percent", "stressed", "10", "recklessly.", "red", "light.", "Jean", "Kinder.", "sued.", "jury", "$750,000", "$78", "million", "punish.",
        "stop", "policy.", "Four", "days", "dropped", "edge.", "$3.", "real", "cost", "road.", "matched", "year", "Fast", "pizza", "safe", "roads?", "One", "word."]
ICONS = [
    (W("clock.", 0), "\u23F1\ufe0f", 1.3, .89, .70), (W("town.", 1), "\U0001F355", 1.2, .11, .70),
    (W("free.", 3), "\U0001F381", 1.2, .89, .70), (W("2,000.", 5), "\U0001F4C8", 1.2, .11, .70),
    (W("clock.", 7), "\u23F0", 1.2, .89, .70), (W("light.", 10), "\U0001F6A6", 1.3, .11, .70),
    (W("sued.", 12), "\u2696\ufe0f", 1.2, .89, .70), (W("policy.", 16), "\U0001F6D1", 1.2, .11, .70),
    (W("edge.", 18), "\U0001F62C", 1.2, .89, .70), (W("road.", 20), "\U0001F697", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
def S(i, st, chars, z0=.62, z1=.58, t1=None): a = T(i); b = t1 if t1 is not None else T(i + 1); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .70, z0), (b, .50, .70, z1)], chars=chars)
def PRE(i, st, word, chars): a = T(i); b = W(word, i, lead=0.2); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .68, .64), (b, .50, .70, .60)], chars=chars)
SHOTS = [
 # 1 hook: the driver grabs a stack of pizza boxes while the manager points at the clock
 dict(t0=0, t1=T(1), set="pizzashop", cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("driver", .36, .96, .46, poses=[(0, "give"), (W("race", 0), "point")], prop=[(0, "pizzas")], seed=1),
             C("exec", .72, .96, .44, poses=[(0, "point"), (W("clock.", 0), "shock")], prop=[(0, "clock"), (W("clock.", 0), None)], dir=-1, seed=5)]),
 S(1, "porch", [C("buyer", .40, .96, .46, poses=[(0, "laugh")], prop=[(0, "pizza")], seed=3), C("driver", .74, .96, .44, poses=[(0, "proud")], dir=-1, seed=1)]),
 PRE(2, "adoffice", "thirty", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("promised", 2), "point")], prop=[(0, "pizza")], talk=[(W("You", 2), W("door", 2))], seed=5)]),
 INS(2, "adoffice", ins_promise, t0=W("thirty", 2, lead=0.2)),
 INS(3, "pizzashop", ins_free),
 INS(4, "pizzashop", ins_off),
 PRE(5, "porch", "300", [C("buyer", .46, .96, .46, poses=[(0, "laugh")], prop=[(0, "pizza")], seed=3)]),
 INS(5, "office", ins_stores, t0=W("300", 5, lead=0.2)),
 INS(6, "office", ins_1993),
 S(7, "pizzashop", [C("driver", .36, .96, .46, poses=[(0, "give"), (W("ticking", 7), "shock")], prop=[(0, "pizzas")], seed=1), C("exec", .72, .96, .44, poses=[(0, "point")], prop=[(0, "clock")], dir=-1, seed=5)]),
 PRE(8, "office", "17", [C("exec", .46, .96, .46, poses=[(0, "write")], prop=[(0, "paper")], seed=5)]),
 INS(8, "office", ins_survey, t0=W("17", 8, lead=0.2)),
 INS(9, "intersection", ins_reck),
 S(10, "intersection", [C("driver", .46, .96, .46, poses=[(0, "give"), (W("red", 10), "shock")], prop=[(0, "pizza")], seed=1)]),
 S(11, "intersection", [C("lady", .34, .96, .42, poses=[(0, "shock")], seed=4), C("driver", .72, .96, .46, poses=[(0, "shock"), (W("Kinder.", 11), "sad")], dir=-1, seed=1)]),
 S(12, "lawoffice", [C("lady", .34, .96, .42, poses=[(0, "sad"), (W("sued.", 12), "point")], seed=4), C("dad", .72, .96, .46, poses=[(0, "write")], prop=[(0, "paper")], dir=-1, seed=3)]),
 S(13, "court", [C("dad", .34, .96, .46, poses=[(0, "talk"), (W("answer.", 13), "point")], talk=[(W("In", 13), W("jury", 13))], seed=3), C("exec", .72, .96, .44, poses=[(0, "shock")], dir=-1, seed=5)]),
 INS(14, "court", ins_actual, t0=T(14)),
 INS(15, "court", ins_pun),
 S(16, "lawoffice", [C("dad", .46, .96, .46, poses=[(0, "talk"), (W("stop", 16), "point")], talk=[(W("Her", 16), W("policy.", 16))], seed=3)]),
 PRE(17, "adoffice", "dropped", [C("exec", .46, .96, .46, poses=[(0, "write")], prop=[(0, "paper")], seed=5)]),
 INS(17, "adoffice", ins_drop, t0=W("dropped", 17, lead=0.2)),
 S(18, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("edge.", 18), "sad")], talk=[(W("The", 18), W("over", 18))], seed=5)]),
 PRE(19, "pizzashop", "$3.", [C("exec", .46, .96, .46, poses=[(0, "give")], prop=[(0, "pizza")], seed=5)]),
 INS(19, "pizzashop", ins_price, t0=W("$3.", 19, lead=0.2)),
 S(20, "intersection", [C("driver", .46, .96, .46, poses=[(0, "give"), (W("road.", 20), "sad")], prop=[(0, "pizzas")], seed=1)]),
 PRE(21, "court", "matched", [C("dad", .46, .96, .46, poses=[(0, "point")], prop=[(0, "bag")], seed=3)]),
 INS(21, "court", ins_match, t0=W("matched", 21, lead=0.2)),
 dict(t0=T(22), t1=END + 1, set="pizzashop", insert=ins_q, cam=[(T(22), .5, .50, .86), (END, .5, .50, .80)]),
]
