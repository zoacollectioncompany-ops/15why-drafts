"""MM_20261220_A - "The Vacuum That Gave Away Free Flights" (Hoover UK 1992: two free flights with any GBP 100+ purchase). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261220_A_free-flights_script.py. Plates: photos/MM_20261220_A/ (Canva AI; shop new, the rest reused).
Run from the repo root:  WORK=/home/claude/work20 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261220_A_free-flights.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work20")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261220_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("shop", "gate", "store", "office", "adoffice", "street", "plane", "porch")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "gate":     dict(light=60, key=(255, 228, 180), amb=(0.86, 0.80, 0.72), dof=1.2, shadow_col=(50, 40, 36)),
    "store":    dict(light=200, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "office":   dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice": dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "street":   dict(light=40, key=(255, 230, 190), amb=(0.88, 0.80, 0.70), dof=1.1, shadow_col=(70, 50, 40)),
    "shop":     dict(light=120, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "porch":    dict(light=60, key=(255, 220, 170), amb=(0.84, 0.76, 0.66), dof=1.2, shadow_col=(50, 36, 30)),
    "plane":    dict(light=40, key=(255, 210, 160), amb=(0.88, 0.78, 0.70), dof=1.1, shadow_col=(60, 40, 40)),
}
tc.STYLES["buyer"] = dict(body=(46, 92, 70), accent=(244, 236, 220), hat="cap", hatc=(40, 60, 50), size=1.0, wide=1.1, face=0)
tc.STYLES["exec"] = dict(body=(90, 92, 100), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=5)
tc.STYLES["agent"] = dict(body=(176, 40, 50), accent=(246, 240, 226), hat="cap", hatc=(30, 40, 90), size=0.95, wide=1.0, face=2)
tc.STYLES["lady"] = dict(body=(150, 60, 96), accent=(250, 230, 200), hat="bonnet", hatc=(236, 222, 190), size=0.9, wide=1.05, face=2)
tc.STYLES["dad"] = dict(body=(70, 66, 72), accent=(236, 232, 222), hat="tophat", hatc=(50, 48, 52), size=1.0, wide=1.2, face=5)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "tickets":   # two plane tickets, fanned
        for k, (dx, ang) in enumerate(((-18, 0), (18, 0))):
            ox = x + dx * q; oy = y - k * 14 * q
            d.rounded_rectangle([ox - 60 * q, oy - 78 * q, ox + 60 * q, oy - 6 * q], 8, fill=PAPER, outline=INK, width=6)
            d.rectangle([ox - 60 * q, oy - 78 * q, ox + 60 * q, oy - 60 * q], fill=(40, 90, 170, 255))
            d.text((ox, oy - 36 * q), "\u2708", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(34 * q)), fill=(40, 90, 170, 255), anchor="mm")
    elif prop == "vacuum":   # upright vacuum, handle in the hand
        q = q * 1.35
        d.line([(x, y - 30 * q), (x, y + 110 * q)], fill=(60, 60, 66, 255), width=int(14 * q))
        d.rounded_rectangle([x - 20 * q, y - 44 * q, x + 20 * q, y - 24 * q], 6, fill=(40, 40, 44, 255), outline=INK, width=4)
        d.rounded_rectangle([x - 48 * q, y + 100 * q, x + 48 * q, y + 300 * q], 30, fill=(196, 40, 48, 255), outline=INK, width=7)
        d.rounded_rectangle([x - 30 * q, y + 140 * q, x + 30 * q, y + 250 * q], 18, fill=(236, 226, 206, 255), outline=INK, width=4)
        d.rounded_rectangle([x - 74 * q, y + 296 * q, x + 74 * q, y + 336 * q], 12, fill=(60, 60, 66, 255), outline=INK, width=7)
    elif prop == "suitcase":
        d.rounded_rectangle([x - 54 * q, y - 84 * q, x + 54 * q, y + 4 * q], 10, fill=(120, 64, 40, 255), outline=INK, width=6)
        d.rounded_rectangle([x - 18 * q, y - 100 * q, x + 18 * q, y - 84 * q], 5, outline=INK, width=6)
    elif prop == "bag":
        d.ellipse([x - 60 * q, y - 110 * q, x + 60 * q, y + 10 * q], fill=(196, 160, 96, 255), outline=INK, width=7)
        d.polygon([(x - 26 * q, y - 104 * q), (x + 26 * q, y - 104 * q), (x, y - 128 * q)], fill=(170, 136, 80, 255), outline=INK)
        d.text((x, y - 50 * q), "\u00a3", font=ImageFont.truetype(SANS_B, int(54 * q)), fill=(70, 50, 20, 255), anchor="mm")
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



ins_deal = make_insert("shop", W("two", 3, lead=0.15), "HOOVER UK, AUGUST 1992", "SPEND \u00a3100", "2 FREE FLIGHTS", "RETURN TICKETS TO EUROPE")
ins_worth = make_insert("plane", W("\u00a3600.", 4, lead=0.15), "THE TWO TICKETS", "...", "~\u00a3600", "WHAT THE FLIGHTS WERE WORTH")
ins_usa = make_insert("plane", W("New", 6, lead=0.15), "FROM NOVEMBER 1992", "...", "NY / ORLANDO", "FOR THE PRICE OF A VACUUM")
ins_cheap = make_insert("shop", W("\u00a3119.", 7, lead=0.15), "CHEAPEST VACUUM THAT COUNTED", "...", "\u00a3119", "ENOUGH TO CLAIM 2 FLIGHTS")
ins_apps = make_insert("adoffice", W("300,000", 9, lead=0.15), "PEOPLE WHO APPLIED", "50,000?", "~300,000", "HOOVER EXPECTED ABOUT 50,000")
ins_van = make_insert("street", W("thirteen", 15, lead=0.15), "ONE ANGRY BUYER", "...", "13 DAYS", "A HOOVER VAN HELD IN HIS DRIVEWAY")
ins_profit = make_insert("shop", W("\u00a330", 17, lead=0.15), "PROFIT ON ONE VACUUM", "...", "~\u00a330", "WHAT HOOVER EARNED PER SALE")
ins_cost = make_insert("plane", W("\u00a3570.", 18, lead=0.15), "COST OF ONE BUYER WHO FLEW", "...", "~\u00a3570", "PAID BY HOOVER, PER CUSTOMER")
ins_ratio = make_insert("adoffice", W("twenty", 19, lead=0.15), "THE GIFT VS THE PROFIT", "\u00a330 vs \u00a3570", "~19\u00d7", "THE FREE GIFT COST MORE THAN THE SALE MADE")
ins_sold = make_insert("office", W("loss.", 21, lead=0.15), "1995", "...", "SOLD", "HOOVER EUROPE, SOLD AT A LOSS")

KEYS = ["two", "free", "plane", "tickets", "vacuum", "cleaners.", "too", "good", "1992,", "Hoover's", "British", "more", "vacuums.", "\u00a3100", "two", "flights", "Europe.",
        "\u00a3600.", "America.", "New", "York", "Orlando,", "\u00a3119.", "50,000", "300,000", "seven", "days", "want,", "tickets.", "Unused", "flooded",
        "hard", "Forms,", "deadlines,", "waits.", "Angry", "pressure", "van", "thirteen", "Three", "executives", "jobs.",
        "\u00a330", "profit.", "\u00a3570.", "twenty", "times", "more", "lost.", "1995,", "loss.", "Two", "free", "tickets.", "One", "expensive", "vacuum."]
ICONS = [
    (W("tickets", 0), "\u2708\ufe0f", 1.3, .89, .70), (W("true.", 1), "\U0001F928", 1.2, .11, .70),
    (W("vacuums.", 2), "\U0001F1EC\U0001F1E7", 1.2, .89, .70), (W("America.", 5), "\U0001F1FA\U0001F1F8", 1.2, .11, .70),
    (W("seven", 10), "\U0001F3ED", 1.2, .89, .70), (W("tickets.", 11), "\U0001F3AB", 1.2, .11, .70),
    (W("flooded", 12), "\U0001F4E6", 1.2, .89, .70), (W("Forms,", 13), "\U0001F4DD", 1.2, .11, .70),
    (W("pressure", 14), "\U0001F620", 1.2, .89, .70), (W("jobs.", 16), "\U0001F6AA", 1.2, .11, .70),
    (W("lost.", 20), "\U0001F4C9", 1.3, .89, .70), (W("vacuum.", 22), "\U0001F4B8", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
def S(i, st, chars, z0=.62, z1=.58, t1=None): a = T(i); b = t1 if t1 is not None else T(i + 1); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .70, z0), (b, .50, .70, z1)], chars=chars)
def PRE(i, st, word, chars): a = T(i); b = W(word, i, lead=0.2); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .68, .64), (b, .50, .70, .60)], chars=chars)
SHOTS = [
 # 1 hook: shop clerk hands two plane tickets to a buyer who is holding a new vacuum
 dict(t0=0, t1=T(1), set="shop", cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("buyer", .34, .96, .46, poses=[(0, "give"), (W("tickets", 0), "proud")], prop=[(0, "vacuum")], seed=1),
             C("agent", .70, .96, .44, poses=[(0, "give"), (W("vacuum", 0), "point")], prop=[(0, "tickets"), (W("vacuum", 0), None)], dir=-1, seed=2)]),
 S(1, "street", [C("dad", .34, .96, .46, poses=[(0, "laugh")], seed=3), C("lady", .70, .96, .42, poses=[(0, "shock")], dir=-1, seed=4)]),
 S(2, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("sell", 2), "point")], prop=[(W("sell", 2), "vacuum")], talk=[(W("You", 2), W("summer", 2))], seed=5)]),
 PRE(3, "shop", "two", [C("exec", .46, .96, .46, poses=[(0, "give")], prop=[(0, "bag")], seed=5)]),
 INS(3, "shop", ins_deal, t0=W("two", 3, lead=0.2)),
 PRE(4, "gate", "\u00a3600.", [C("buyer", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "tickets")], seed=1)]),
 INS(4, "plane", ins_worth, t0=W("\u00a3600.", 4, lead=0.2)),
 S(5, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "point"), (W("America.", 5), "proud")], prop=[(0, "tickets")], seed=5)]),
 dict(t0=T(6), t1=W("New", 6, lead=0.2), set="gate", cam=[(T(6), .50, .70, .62), (W("New", 6, lead=0.2), .50, .70, .61)],
      chars=[C("buyer", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "suitcase")], seed=1)]),
 INS(6, "plane", ins_usa, t0=W("New", 6, lead=0.2)),
 INS(7, "shop", ins_cheap),
 S(8, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("50,000", 8), "proud")], talk=[(W("Hoover", 8), W("apply.", 8))], seed=5)], t1=W("300,000", 9, lead=0.2)),
 INS(9, "adoffice", ins_apps, t0=W("300,000", 9, lead=0.2)),
 S(10, "shop", [C("agent", .34, .96, .44, poses=[(0, "give")], prop=[(0, "vacuum")], seed=2), C("exec", .70, .96, .46, poses=[(0, "shock"), (W("week", 10), "point")], dir=-1, seed=5)]),
 S(11, "shop", [C("dad", .32, .96, .46, poses=[(0, "give"), (W("tickets.", 11), "laugh")], prop=[(0, "vacuum")], seed=3),
                C("lady", .70, .96, .42, poses=[(0, "give"), (W("tickets.", 11), "proud")], prop=[(0, "vacuum"), (W("tickets.", 11), "tickets")], dir=-1, seed=4)]),
 S(12, "porch", [C("dad", .46, .96, .46, poses=[(0, "shrug")], seed=3)], .62, .56),
 S(13, "office", [C("buyer", .46, .96, .46, poses=[(0, "write"), (W("waits.", 13), "sad")], prop=[(0, "paper"), (W("waits.", 13), None)], seed=1)]),
 S(14, "street", [C("buyer", .32, .96, .46, poses=[(0, "point")], seed=1), C("lady", .70, .96, .42, poses=[(0, "shock"), (W("group.", 14), "point")], dir=-1, seed=4)]),
 PRE(15, "street", "thirteen", [C("dad", .46, .96, .46, poses=[(0, "point"), (W("van", 15), "proud")], seed=3)]),
 INS(15, "street", ins_van, t0=W("thirteen", 15, lead=0.2)),
 S(16, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "shock"), (W("jobs.", 16), "sad")], prop=[(0, "paper"), (W("jobs.", 16), None)], seed=5)]),
 PRE(17, "office", "\u00a330", [C("exec", .46, .96, .46, poses=[(0, "talk")], prop=[(0, "vacuum")], talk=[(W("You", 17), W("Hoover", 17))], seed=5)]),
 INS(17, "shop", ins_profit, t0=W("\u00a330", 17, lead=0.2)),
 PRE(18, "gate", "\u00a3570.", [C("buyer", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "tickets")], seed=1)]),
 INS(18, "plane", ins_cost, t0=W("\u00a3570.", 18, lead=0.2)),
 INS(19, "adoffice", ins_ratio, t0=T(19)),
 S(20, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "give"), (W("lost.", 20), "sad")], prop=[(0, "vacuum"), (W("lost.", 20), None)], seed=5)]),
 PRE(21, "office", "loss.", [C("exec", .46, .96, .46, poses=[(0, "write")], prop=[(0, "paper")], seed=5)]),
 INS(21, "office", ins_sold, t0=W("loss.", 21, lead=0.2)),
 dict(t0=T(22), t1=END + 1, set="shop", cam=[(T(22), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("buyer", .34, .96, .46, poses=[(0, "proud")], prop=[(0, "tickets")], seed=1), C("exec", .70, .96, .44, poses=[(0, "shrug")], dir=-1, seed=5)]),
]
