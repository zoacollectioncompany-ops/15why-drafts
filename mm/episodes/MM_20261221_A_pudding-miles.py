"""MM_20261221_A - "The Pudding That Paid for a Million Miles" (David Phillips 1999: 12,150 Healthy Choice pudding cups -> 1,253,000 miles). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261221_A_pudding-miles_script.py. Plates: photos/MM_20261221_A/ (Canva AI; grocery new, the rest reused).
Run from the repo root:  WORK=/home/claude/work21 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261221_A_pudding-miles.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work21")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261221_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("grocery", "gate", "office", "adoffice", "workshop", "postoffice", "plane", "porch")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "gate":     dict(light=60, key=(255, 228, 180), amb=(0.86, 0.80, 0.72), dof=1.2, shadow_col=(50, 40, 36)),
    "workshop": dict(light=200, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "postoffice": dict(light=150, key=(255, 220, 165), amb=(0.84, 0.74, 0.62), dof=1.3, shadow_col=(56, 36, 30)),
    "office":   dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice": dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "grocery":  dict(light=120, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "porch":    dict(light=60, key=(255, 220, 170), amb=(0.84, 0.76, 0.66), dof=1.2, shadow_col=(50, 36, 30)),
    "plane":    dict(light=40, key=(255, 210, 160), amb=(0.88, 0.78, 0.70), dof=1.1, shadow_col=(60, 40, 40)),
}
tc.STYLES["engineer"] = dict(body=(52, 90, 150), accent=(244, 236, 220), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.1, face=0)
tc.STYLES["exec"] = dict(body=(90, 92, 100), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=5)
tc.STYLES["agent"] = dict(body=(176, 40, 50), accent=(246, 240, 226), hat="cap", hatc=(30, 40, 90), size=0.95, wide=1.0, face=2)
tc.STYLES["lady"] = dict(body=(150, 60, 96), accent=(250, 230, 200), hat="bonnet", hatc=(236, 222, 190), size=0.9, wide=1.05, face=2)
tc.STYLES["dad"] = dict(body=(70, 66, 72), accent=(236, 232, 222), hat="tophat", hatc=(50, 48, 52), size=1.0, wide=1.2, face=5)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
CHOC = (110, 64, 36, 255); LID = (236, 226, 200, 255); GREEN = (60, 140, 70, 255)
def _cup(d, cx, by, q):
    d.polygon([(cx - 26 * q, by - 46 * q), (cx + 26 * q, by - 46 * q), (cx + 20 * q, by), (cx - 20 * q, by)], fill=CHOC, outline=INK)
    d.rectangle([cx - 28 * q, by - 52 * q, cx + 28 * q, by - 44 * q], fill=LID, outline=INK, width=3)
    d.rectangle([cx - 16 * q, by - 34 * q, cx + 16 * q, by - 22 * q], fill=GREEN)
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "pudding":   # a stack of pudding cups held in front: 3 wide x 3 high
        q = q * 1.35
        for r in range(3):
            for c in range(3):
                _cup(d, x + (c - 1) * 56 * q, y + 20 * q - r * 54 * q, q)
    elif prop == "cup":
        _cup(d, x, y, q * 1.3)
    elif prop == "barcode":   # a torn-off barcode label
        d.rounded_rectangle([x - 52 * q, y - 70 * q, x + 52 * q, y - 6 * q], 6, fill=PAPER, outline=INK, width=5)
        for k in range(13):
            w = 3 if k % 3 else 6
            xx = x - 42 * q + k * 6.6 * q
            d.rectangle([xx, y - 60 * q, xx + w, y - 22 * q], fill=INK)
    elif prop == "tickets":   # two plane tickets, fanned
        for k, (dx, ang) in enumerate(((-18, 0), (18, 0))):
            ox = x + dx * q; oy = y - k * 14 * q
            d.rounded_rectangle([ox - 60 * q, oy - 78 * q, ox + 60 * q, oy - 6 * q], 8, fill=PAPER, outline=INK, width=6)
            d.rectangle([ox - 60 * q, oy - 78 * q, ox + 60 * q, oy - 60 * q], fill=(40, 90, 170, 255))
            d.text((ox, oy - 36 * q), "\u2708", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(34 * q)), fill=(40, 90, 170, 255), anchor="mm")
    elif prop == "suitcase":
        d.rounded_rectangle([x - 54 * q, y - 84 * q, x + 54 * q, y + 4 * q], 10, fill=(120, 64, 40, 255), outline=INK, width=6)
        d.rounded_rectangle([x - 18 * q, y - 100 * q, x + 18 * q, y - 84 * q], 5, outline=INK, width=6)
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



ins_deal = make_insert("adoffice", W("500", 3, lead=0.15), "HEALTHY CHOICE, 1999", "10 BARCODES", "500 MILES", "FOR EVERY 10 BARCODES MAILED IN")
ins_double = make_insert("postoffice", W("doubled.", 4, lead=0.15), "MAILED BY THE EARLY DEADLINE", "500", "1,000 MILES", "PER 10 BARCODES")
ins_per = make_insert("office", W("not", 6, lead=0.15), "WHAT THE OFFER COUNTED", "...", "BARCODES", "NOT DOLLARS SPENT")
ins_cup = make_insert("grocery", W("25", 8, lead=0.15), "ONE PUDDING CUP", "...", "25\u00a2", "AT A DISCOUNT GROCERY CHAIN")
ins_total = make_insert("grocery", W("12,150", 11, lead=0.15), "THE PUDDING HAUL", "...", "12,150 CUPS", "FOR ABOUT $3,140")
ins_tax = make_insert("office", W("$815.", 15, lead=0.15), "TAX WRITE-OFF FOR THE DONATION", "...", "$815", "THE PUDDING WENT TO CHARITY")
ins_miles = make_insert("plane", W("1,253,000", 17, lead=0.15), "MILES CREDITED", "...", "1,253,000", "FREQUENT FLYER MILES")
ins_cost = make_insert("adoffice", W("two", 19, lead=0.15), "WHAT HEALTHY CHOICE PAID AIRLINES", "...", "~2\u00a2 / MILE", "BY SNOPES' ACCOUNT")
ins_ratio = make_insert("plane", W("$25,000", 20, lead=0.15), "THE MILES VS THE PUDDING", "$3,000", "~$25,000", "IN MILES, FOR ABOUT $3,000 OF PUDDING")

KEYS = ["twelve", "thousand", "pudding.", "strangest", "1999,", "Healthy", "Choice", "airline", "miles.", "ten", "barcodes", "500", "doubled.", "David", "Phillips,", "math.",
        "barcode,", "dollar.", "cheapest", "25", "cents", "ten", "stores", "sixty", "cases.", "12,150", "$3,140.", "peel.", "Salvation", "Army", "volunteers", "barcodes",
        "$815.", "deadline.", "1,253,000", "lifetime", "gold", "two", "cents", "$25,000", "$3,000", "cheapest", "barcode.", "Twelve", "thousand", "One", "million", "miles."]
ICONS = [
    (W("pudding.", 0), "\U0001F36E", 1.3, .89, .70), (W("ever.", 1), "\U0001F928", 1.2, .11, .70),
    (W("miles.", 2), "\u2708\ufe0f", 1.2, .89, .70), (W("math.", 5), "\U0001F9EE", 1.2, .11, .70),
    (W("cheapest", 7), "\U0001F50E", 1.2, .89, .70), (W("weekend.", 9), "\U0001F6D2", 1.2, .11, .70),
    (W("peel.", 12), "\U0001F62B", 1.2, .89, .70), (W("banks.", 13), "\U0001F91D", 1.2, .11, .70),
    (W("deadline.", 16), "\U0001F4EE", 1.2, .89, .70), (W("Airlines.", 18), "\U0001F947", 1.3, .11, .70),
    (W("barcode.", 21), "\U0001F4A1", 1.3, .89, .70), (W("miles.", 22), "\U0001F4B8", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
def S(i, st, chars, z0=.62, z1=.58, t1=None): a = T(i); b = t1 if t1 is not None else T(i + 1); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .70, z0), (b, .50, .70, z1)], chars=chars)
def PRE(i, st, word, chars): a = T(i); b = W(word, i, lead=0.2); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .68, .64), (b, .50, .70, .60)], chars=chars)
SHOTS = [
 # 1 hook: the engineer at the grocery aisle with an armful of pudding cups, the clerk stares
 dict(t0=0, t1=T(1), set="grocery", cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("engineer", .36, .96, .46, poses=[(0, "give"), (W("pudding.", 0), "proud")], prop=[(0, "pudding")], seed=1),
             C("agent", .72, .96, .44, poses=[(0, "shock"), (W("cups", 0), "point")], dir=-1, seed=2)]),
 S(1, "grocery", [C("dad", .34, .96, .46, poses=[(0, "laugh")], seed=3), C("lady", .70, .96, .42, poses=[(0, "shock")], dir=-1, seed=4)]),
 S(2, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("airline", 2), "point")], prop=[(W("airline", 2), "tickets")], talk=[(W("You", 2), W("promotion", 2))], seed=5)]),
 PRE(3, "adoffice", "500", [C("exec", .46, .96, .46, poses=[(0, "give")], prop=[(0, "barcode")], seed=5)]),
 INS(3, "adoffice", ins_deal, t0=W("500", 3, lead=0.2)),
 PRE(4, "postoffice", "doubled.", [C("engineer", .46, .96, .46, poses=[(0, "give")], prop=[(0, "paper")], seed=1)]),
 INS(4, "postoffice", ins_double, t0=W("doubled.", 4, lead=0.2)),
 S(5, "workshop", [C("engineer", .46, .96, .46, poses=[(0, "write"), (W("math.", 5), "proud")], prop=[(0, "paper"), (W("math.", 5), None)], seed=1)]),
 PRE(6, "office", "not", [C("engineer", .46, .96, .46, poses=[(0, "point")], prop=[(0, "barcode")], seed=1)]),
 INS(6, "office", ins_per, t0=W("not", 6, lead=0.2)),
 S(7, "grocery", [C("engineer", .46, .96, .46, poses=[(0, "point"), (W("find.", 7), "shrug")], seed=1)]),
 PRE(8, "grocery", "25", [C("engineer", .46, .96, .46, poses=[(0, "give")], prop=[(0, "cup")], seed=1)]),
 INS(8, "grocery", ins_cup, t0=W("25", 8, lead=0.2)),
 S(9, "grocery", [C("engineer", .34, .96, .46, poses=[(0, "give")], prop=[(0, "pudding")], seed=1), C("agent", .72, .96, .44, poses=[(0, "shock")], dir=-1, seed=2)]),
 S(10, "grocery", [C("engineer", .34, .96, .46, poses=[(0, "talk"), (W("sixty", 10), "point")], talk=[(W("Then", 10), W("order", 10))], seed=1),
                   C("exec", .72, .96, .46, poses=[(0, "shock"), (W("cases.", 10), "write")], prop=[(W("cases.", 10), "paper")], dir=-1, seed=5)]),
 INS(11, "grocery", ins_total, t0=T(11)),
 S(12, "porch", [C("engineer", .46, .96, .46, poses=[(0, "give"), (W("peel.", 12), "sad")], prop=[(0, "pudding")], seed=1)], .62, .56),
 S(13, "workshop", [C("engineer", .32, .96, .46, poses=[(0, "give")], prop=[(0, "pudding"), (W("banks.", 13), None)], seed=1),
                    C("lady", .70, .96, .42, poses=[(0, "shock"), (W("banks.", 13), "proud")], prop=[(W("banks.", 13), "pudding")], dir=-1, seed=4)]),
 S(14, "workshop", [C("lady", .32, .96, .42, poses=[(0, "write")], prop=[(0, "barcode")], seed=4), C("dad", .70, .96, .46, poses=[(0, "write")], prop=[(0, "barcode")], dir=-1, seed=3)]),
 PRE(15, "office", "$815.", [C("engineer", .46, .96, .46, poses=[(0, "write")], prop=[(0, "paper")], seed=1)]),
 INS(15, "office", ins_tax, t0=W("$815.", 15, lead=0.2)),
 S(16, "postoffice", [C("engineer", .46, .96, .46, poses=[(0, "give"), (W("deadline.", 16), "proud")], prop=[(0, "barcode"), (W("deadline.", 16), None)], seed=1)]),
 PRE(17, "porch", "1,253,000", [C("engineer", .46, .96, .46, poses=[(0, "shock")], prop=[(0, "paper")], seed=1)]),
 INS(17, "plane", ins_miles, t0=W("1,253,000", 17, lead=0.2)),
 S(18, "gate", [C("engineer", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "suitcase"), (W("status", 18), "tickets")], seed=1)]),
 PRE(19, "adoffice", "two", [C("exec", .46, .96, .46, poses=[(0, "talk")], prop=[(0, "bag")], talk=[(W("You", 19), W("about", 19))], seed=5)]),
 INS(19, "adoffice", ins_cost, t0=W("two", 19, lead=0.2)),
 PRE(20, "gate", "$25,000", [C("engineer", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "tickets")], seed=1)]),
 INS(20, "plane", ins_ratio, t0=W("$25,000", 20, lead=0.2)),
 S(21, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "shock"), (W("cheapest", 21), "sad")], prop=[(0, "barcode")], seed=5)]),
 dict(t0=T(22), t1=END + 1, set="plane", cam=[(T(22), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("engineer", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "tickets")], seed=1)]),
]
