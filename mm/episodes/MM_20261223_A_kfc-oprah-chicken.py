"""MM_20261223_A - "KFC Gave Away Free Chicken on Oprah and Ran Out" (2009 free Kentucky Grilled Chicken coupon). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261223_A_kfc-oprah-chicken_script.py. Plates: photos/MM_20261223_A/ (Canva AI kfcshop new, tvstudio code-drawn, the rest reused).
Run from the repo root:  WORK=/home/claude/work23 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261223_A_kfc-oprah-chicken.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work23")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261223_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("kfcshop", "tvstudio", "intersection", "office", "adoffice", "porch")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "kfcshop":      dict(light=160, key=(255, 228, 190), amb=(0.88, 0.80, 0.74), dof=1.3, shadow_col=(70, 30, 30)),
    "tvstudio":     dict(light=150, key=(255, 226, 180), amb=(0.80, 0.70, 0.74), dof=1.2, shadow_col=(40, 20, 40)),
    "intersection": dict(light=60, key=(255, 160, 140), amb=(0.70, 0.62, 0.70), dof=1.1, shadow_col=(20, 14, 24)),
    "office":       dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice":     dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "porch":        dict(light=60, key=(255, 220, 170), amb=(0.84, 0.76, 0.66), dof=1.2, shadow_col=(50, 36, 30)),
}
tc.STYLES["worker"] = dict(body=(186, 30, 40), accent=(244, 240, 232), hat="cap", hatc=(186, 30, 40), size=1.0, wide=1.05, face=0)
tc.STYLES["host"] = dict(body=(120, 60, 150), accent=(250, 230, 200), hat="none", hatc=(0, 0, 0), size=0.95, wide=1.05, face=2)
tc.STYLES["buyer"] = dict(body=(46, 92, 70), accent=(244, 236, 220), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.1, face=7)
tc.STYLES["fan"] = dict(body=(40, 110, 170), accent=(244, 236, 220), hat="cap", hatc=(240, 180, 40), size=0.95, wide=1.0, face=3)
tc.STYLES["exec"] = dict(body=(90, 92, 100), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=5)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
RED2 = (200, 34, 44, 255); WHITE = (250, 246, 238, 255)
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "bucket":   # striped chicken bucket
        q = q * 2.0
        d.polygon([(x - 40 * q, y - 70 * q), (x + 40 * q, y - 70 * q), (x + 30 * q, y + 10 * q), (x - 30 * q, y + 10 * q)], fill=WHITE, outline=INK)
        for k in (-24, 0, 24):
            d.polygon([(x + (k - 7) * q, y - 70 * q), (x + (k + 7) * q, y - 70 * q), (x + (k + 5) * q * .8, y + 10 * q), (x + (k - 5) * q * .8, y + 10 * q)], fill=RED2)
        for k in (-26, -4, 18):
            d.ellipse([x + k * q, y - 92 * q, x + (k + 26) * q, y - 66 * q], fill=(196, 124, 52, 255), outline=INK, width=3)
        d.line([(x - 40 * q, y - 70 * q), (x + 40 * q, y - 70 * q)], fill=INK, width=5)
    elif prop == "coupon":
        q = q * 1.8
        d.rectangle([x - 50 * q, y - 64 * q, x + 50 * q, y], fill=PAPER, outline=INK, width=4)
        for k in range(-46, 46, 12): d.line([(x + k * q, y - 60 * q), (x + (k + 6) * q, y - 60 * q)], fill=INK, width=2)
        d.text((x, y - 34 * q), "FREE", font=ImageFont.truetype(SANS_B, int(26 * q)), fill=RED2, anchor="mm")
    elif prop == "coupons":
        q = q * 1.8
        for r in range(3):
            o = r * 10 * q
            d.rectangle([x - 50 * q + o, y - 64 * q - o, x + 50 * q + o, y - o], fill=PAPER, outline=INK, width=4)
        d.text((x + 20 * q, y - 54 * q), "FREE", font=ImageFont.truetype(SANS_B, int(26 * q)), fill=RED2, anchor="mm")
    elif prop == "sign":
        q = q * 1.5
        d.rectangle([x - 38 * q, y - 70 * q, x + 38 * q, y], fill=WHITE, outline=INK, width=5)
        d.text((x, y - 50 * q), "SOLD", font=ImageFont.truetype(SANS_B, int(20 * q)), fill=RED2, anchor="mm")
        d.text((x, y - 22 * q), "OUT", font=ImageFont.truetype(SANS_B, int(20 * q)), fill=RED2, anchor="mm")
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




ins_new = make_insert("kfcshop", W("grilled", 2, lead=0.15), "KFC'S NEW MENU ITEM", "...", "GRILLED", "A HEALTHIER CHICKEN")
ins_24 = make_insert("tvstudio", W("24", 5, lead=0.15), "OPRAH.COM COUPON", "...", "24 HOURS", "TO PRINT A FREE MEAL")
ins_meal = make_insert("kfcshop", W("Two", 6, lead=0.15), "THE FREE MEAL", "...", "2 PIECES", "+ 2 SIDES + A BISCUIT")
ins_double = make_insert("adoffice", W("double", 7, lead=0.15), "KFC PLANNED FOR", "...", "2\u00d7", "THE CROWD OPRAH EXPECTED")
ins_dl = make_insert("office", W("10.5", 9, lead=0.15), "COUPONS DOWNLOADED", "...", "10.5 MILLION", "ABOUT")
ins_meals = make_insert("kfcshop", W("4", 12, lead=0.15), "IN TWO DAYS", "...", "4 MILLION", "FREE MEALS")
ins_plug = make_insert("adoffice", W("plug.", 16, lead=0.15), "KFC", "...", "STOPPED", "TAKING THE COUPON")
ins_rain = make_insert("porch", W("rain", 18, lead=0.15), "INSTEAD", "...", "RAIN CHECK", "BY MAIL + A FREE PEPSI")
ins_bite = make_insert("kfcshop", W("first", 20, lead=0.15), "WHAT KFC WAS BUYING", "...", "1ST BITE", "OF A NEW CHICKEN")
ins_half = make_insert("office", W("half", 22, lead=0.15), "GRILLED CHICKEN BUYERS", "...", "~HALF", "NEW OR RARE VISITORS")
ins_q = make_insert("kfcshop", W("Genius", 24, lead=0.1), "ONE WORD", "GENIUS OR DISASTER?", "GENIUS OR DISASTER?")

KEYS = ["Oprah", "free.", "cheapest", "ad", "KFC", "grilled", "chicken,", "months", "approval.", "coupon", "24", "hours,", "free", "meal.", "biscuit.", "double",
        "not", "enough.", "10.5", "million", "photocopied", "block.", "4", "meals.", "ran", "chicken.", "sold", "out", "closed.", "stopped", "plug.", "apologized",
        "YouTube.", "rain", "checks", "Pepsi.", "never", "meal.", "paying", "first", "bite.", "whatever", "took.", "half", "new", "rare", "mile.", "Genius", "disaster?", "One", "word."]
ICONS = [
    (W("free.", 0), "\U0001F357", 1.3, .89, .70), (W("history.", 1), "\U0001F4FA", 1.2, .11, .70),
    (W("approval.", 3), "\U0001F64F", 1.2, .89, .70), (W("meal.", 5), "\U0001F5A8\ufe0f", 1.2, .11, .70),
    (W("photocopied", 10), "\U0001F4C4", 1.2, .89, .70), (W("block.", 11), "\U0001F6B6", 1.3, .11, .70),
    (W("chicken.", 13), "\U0001F631", 1.2, .89, .70), (W("YouTube.", 17), "\U0001F3A5", 1.2, .11, .70),
    (W("took.", 21), "\U0001F4B8", 1.2, .89, .70), (W("mile.", 23), "\U0001F3C6", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
def S(i, st, chars, z0=.62, z1=.58, t1=None): a = T(i); b = t1 if t1 is not None else T(i + 1); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .70, z0), (b, .50, .70, z1)], chars=chars)
def PRE(i, st, word, chars): a = T(i); b = W(word, i, lead=0.2); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .68, .64), (b, .50, .70, .60)], chars=chars)
SHOTS = [
 # 1 hook: the exec hands a free coupon to the host on her stage while a chicken bucket waits
 dict(t0=0, t1=T(1), set="tvstudio", cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("exec", .34, .96, .46, poses=[(0, "give"), (W("free.", 0), "proud")], prop=[(0, "coupon")], seed=5),
             C("host", .72, .96, .44, poses=[(0, "shock"), (W("away", 0), "laugh")], prop=[(0, "bucket")], dir=-1, seed=2)]),
 S(1, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "laugh"), (W("cheapest", 1), "proud")], prop=[(0, "coupon")], seed=5)]),
 PRE(2, "kfcshop", "grilled", [C("worker", .46, .96, .46, poses=[(0, "talk"), (W("launched", 2), "give")], prop=[(0, "bucket")], talk=[(W("You", 2), W("launched", 2))], seed=1)]),
 INS(2, "kfcshop", ins_new, t0=W("grilled", 2, lead=0.2)),
 S(3, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "write"), (W("approval.", 3), "point")], prop=[(0, "paper")], seed=5)]),
 S(4, "tvstudio", [C("host", .46, .96, .46, poses=[(0, "talk"), (W("coupon", 4), "give")], prop=[(W("coupon", 4), "coupon")], talk=[(W("Then", 4), W("website.", 4))], seed=2)]),
 INS(5, "tvstudio", ins_24),
 INS(6, "kfcshop", ins_meal),
 PRE(7, "adoffice", "double", [C("exec", .46, .96, .46, poses=[(0, "point")], prop=[(0, "paper")], seed=5)]),
 INS(7, "adoffice", ins_double, t0=W("double", 7, lead=0.2)),
 S(8, "kfcshop", [C("worker", .46, .96, .46, poses=[(0, "shock")], prop=[(0, "bucket")], seed=1)]),
 INS(9, "office", ins_dl),
 S(10, "porch", [C("fan", .36, .96, .44, poses=[(0, "laugh")], prop=[(0, "coupons")], seed=3), C("buyer", .72, .96, .46, poses=[(0, "point")], prop=[(0, "coupons")], dir=-1, seed=4)]),
 S(11, "intersection", [C("buyer", .24, .96, .42, poses=[(0, "point")], prop=[(0, "coupon")], seed=4), C("fan", .52, .96, .42, poses=[(0, "laugh")], prop=[(0, "coupon")], seed=3),
                        C("buyer", .80, .96, .42, poses=[(0, "shock")], prop=[(0, "coupon")], dir=-1, seed=6)]),
 INS(12, "kfcshop", ins_meals),
 S(13, "kfcshop", [C("worker", .46, .96, .46, poses=[(0, "shock"), (W("chicken.", 13), "sad")], seed=1)]),
 S(14, "kfcshop", [C("worker", .40, .96, .46, poses=[(0, "give"), (W("closed.", 14), "sad")], prop=[(0, "sign")], seed=1)]),
 S(15, "kfcshop", [C("fan", .34, .96, .44, poses=[(0, "shock"), (W("stopped", 15), "sad")], prop=[(0, "coupon")], seed=3), C("worker", .72, .96, .46, poses=[(0, "point")], dir=-1, seed=1)]),
 INS(16, "adoffice", ins_plug),
 S(17, "office", [C("exec", .46, .96, .46, poses=[(0, "sad"), (W("video", 17), "talk")], talk=[(W("Its", 17), W("YouTube.", 17))], seed=5)]),
 PRE(18, "office", "rain", [C("exec", .46, .96, .46, poses=[(0, "give")], prop=[(0, "paper")], seed=5)]),
 INS(18, "porch", ins_rain, t0=W("rain", 18, lead=0.2)),
 S(19, "kfcshop", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("never", 19), "point")], prop=[(0, "bucket")], talk=[(W("You", 19), W("meal.", 19))], seed=5)]),
 PRE(20, "kfcshop", "first", [C("fan", .46, .96, .46, poses=[(0, "laugh")], prop=[(0, "bucket")], seed=3)]),
 INS(20, "kfcshop", ins_bite, t0=W("first", 20, lead=0.2)),
 S(21, "office", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("whatever", 21), "proud")], talk=[(W("The", 21), W("took.", 21))], seed=5)]),
 PRE(22, "kfcshop", "half", [C("buyer", .36, .96, .44, poses=[(0, "laugh")], prop=[(0, "bucket")], seed=4), C("fan", .72, .96, .44, poses=[(0, "laugh")], dir=-1, seed=3)]),
 INS(22, "office", ins_half, t0=W("half", 22, lead=0.2)),
 S(23, "office", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("mile.", 23), "proud")], prop=[(0, "bag")], talk=[(W("And", 23), W("mile.", 23))], seed=5)]),
 dict(t0=T(24), t1=END + 1, set="kfcshop", insert=ins_q, cam=[(T(24), .5, .50, .86), (END, .5, .50, .80)]),
]
