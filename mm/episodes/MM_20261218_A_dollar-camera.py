"""MM_20261218_A - "The Dollar Camera That Sold Kodak Film" (Kodak Brownie, 1900: $1 camera aimed at kids, 15-cent six-exposure film). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261218_A_dollar-camera_script.py. Plates: photos/MM_20261218_A/ (Canva AI; park new, the rest reused).
Run from the repo root:  WORK=/home/claude/work18 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261218_A_dollar-camera.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work18")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261218_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("park", "store", "office", "adoffice", "philly", "postoffice", "workshop")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "park":       dict(light=40, key=(255, 232, 190), amb=(0.88, 0.84, 0.74), dof=1.1, shadow_col=(60, 70, 40)),
    "store":      dict(light=200, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "office":     dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice":   dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "philly":     dict(light=40, key=(255, 230, 190), amb=(0.88, 0.80, 0.70), dof=1.1, shadow_col=(70, 50, 40)),
    "postoffice": dict(light=200, key=(255, 222, 170), amb=(0.86, 0.74, 0.60), dof=1.3, shadow_col=(60, 34, 30)),
    "workshop":   dict(light=60, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
}
tc.STYLES["eastman"] = dict(body=(36, 48, 92), accent=(244, 236, 220), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.05, face=0)
tc.STYLES["brownell"] = dict(body=(120, 70, 44), accent=(246, 240, 226), hat="cap", hatc=(70, 60, 50), size=0.95, wide=1.2, face=6, apron=True)
tc.STYLES["boy"] = dict(body=(60, 120, 170), accent=(250, 230, 200), hat="cap", hatc=(200, 60, 50), size=0.72, wide=1.0, face=3)
tc.STYLES["girl"] = dict(body=(200, 80, 110), accent=(250, 230, 200), hat="bonnet", hatc=(250, 230, 120), size=0.70, wide=1.0, face=2)
tc.STYLES["dad"] = dict(body=(70, 66, 72), accent=(236, 232, 222), hat="tophat", hatc=(50, 48, 52), size=1.0, wide=1.2, face=5)
tc.STYLES["lady"] = dict(body=(150, 60, 96), accent=(250, 230, 200), hat="bonnet", hatc=(236, 222, 190), size=0.9, wide=1.05, face=2)
tc.STYLES["clerk"] = dict(body=(86, 112, 64), accent=(240, 230, 210), hat="none", hatc=(0, 0, 0), size=0.95, wide=1.25, face=8, apron=True)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
BOX = (40, 36, 40, 255); FILM = (246, 196, 40, 255)
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "camera":   # small black box camera with a lens
        d.rounded_rectangle([x - 50 * q, y - 96 * q, x + 50 * q, y - 6 * q], 8, fill=BOX, outline=INK, width=6)
        d.ellipse([x - 22 * q, y - 72 * q, x + 22 * q, y - 28 * q], fill=(150, 170, 190, 255), outline=INK, width=5)
        d.ellipse([x - 9 * q, y - 59 * q, x + 9 * q, y - 41 * q], fill=(30, 40, 60, 255))
        d.rectangle([x + 26 * q, y - 112 * q, x + 44 * q, y - 96 * q], fill=(120, 120, 126, 255), outline=INK, width=3)
    elif prop == "film":   # yellow film box
        d.rectangle([x - 34 * q, y - 70 * q, x + 34 * q, y - 6 * q], fill=FILM, outline=INK, width=6)
        d.rectangle([x - 34 * q, y - 46 * q, x + 34 * q, y - 30 * q], fill=(200, 40, 40, 255))
    elif prop == "photo":
        d.rectangle([x - 46 * q, y - 92 * q, x + 46 * q, y - 6 * q], fill=PAPER, outline=INK, width=6)
        d.rectangle([x - 34 * q, y - 80 * q, x + 34 * q, y - 26 * q], fill=(150, 130, 100, 255))
        d.ellipse([x - 12 * q, y - 70 * q, x + 12 * q, y - 46 * q], fill=(230, 214, 180, 255))
    elif prop == "coin":
        d.ellipse([x - 40 * q, y - 86 * q, x + 40 * q, y - 6 * q], fill=(214, 214, 220, 255), outline=INK, width=6)
        d.text((x, y - 46 * q), "$1", font=ImageFont.truetype(SANS_B, int(36 * q)), fill=(70, 70, 80, 255), anchor="mm")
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


ins_old = make_insert("office", W("$25.", 2, lead=0.15), "KODAK'S FIRST CAMERA (1888)", "...", "$25", "MOSTLY FOR WEALTHY HOBBYISTS")
ins_price = make_insert("store", W("Film", 9, lead=0.15), "THE BROWNIE (1900)", "$1", "$1 + 15¢", "CAMERA + A ROLL OF FILM")
ins_six = make_insert("store", W("six", 10, lead=0.15), "EACH ROLL OF FILM", "...", "6 PHOTOS", "THEN BUY ANOTHER ROLL")
ins_sales = make_insert("postoffice", W("ten", 12, lead=0.15), "BROWNIES SOLD", "150,000", "10 MILLION", "IN FIVE YEARS (FIRST YEAR: ~150,000 SHIPPED)")
ins_once = make_insert("store", W("Film", 18, lead=0.15), "CAMERA: SOLD ONCE", "$1", "AGAIN", "FILM: BOUGHT EVERY 6 PICTURES")

KEYS = ["camera", "dollar,", "kids.", "madness.", "rich", "hobbyists.", "Kodak,", "$25.", "money.", "Eastman", "Brownell,", "cheap",
        "Brownie.", "cartoon", "elves", "children's", "Brownie", "boys", "girls.", "clubs", "contests.", "one", "dollar.", "Film", "fifteen",
        "cents", "six", "150,000", "ten", "million", "odd", "Adults", "cheap", "pricier", "starter", "worked.", "once.", "again", "film.", "sell", "selling."]
ICONS = [  # (t0, emoji, dur, x, y) beside the caption, never on faces
    (W("kids.", 0), "\U0001F9D2", 1.3, .89, .70), (W("madness.", 1), "\U0001F92A", 1.2, .11, .70),
    (W("money.", 3), "\U0001F4B0", 1.2, .89, .70), (W("engineer,", 4), "\U0001F527", 1.2, .11, .70),
    (W("elves", 6), "\U0001F9DD", 1.3, .89, .70), (W("contests.", 8), "\U0001F3C6", 1.2, .11, .70),
    (W("odd", 13), "\U0001F928", 1.2, .89, .70), (W("pricier", 14), "\U0001F4F7", 1.2, .11, .70),
    (W("worked.", 16), "\u2705", 1.2, .89, .70), (W("film.", 19), "\U0001F39E\ufe0f", 1.3, .11, .70),
    (W("selling.", 21), "\U0001F4B5", 1.3, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d   # subject ~45 % of frame height
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
SHOTS = [
 # 1 hook: clerk hands a $1 camera to a kid in the store
 dict(t0=0, t1=T(1), set="store",
      cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("clerk", .34, .96, .44, poses=[(0, "give"), (W("dollar,", 0), "point")], prop=[(0, "camera"), (W("dollar,", 0), "coin")], seed=1),
             C("boy", .70, .96, .40, poses=[(0, "shock"), (W("kids.", 0), "proud")], prop=[(0, None), (W("kids.", 0), "camera")], dir=-1, seed=2)]),
 # 2 doubt: a rich dad laughs
 dict(t0=T(1), t1=T(2), set="philly",
      cam=[(T(1), .52, .70, .62), (T(2), .52, .70, .58)],
      chars=[C("dad", .36, .96, .46, poses=[(0, "laugh"), (W("rich", 1), "proud")], prop=[(W("rich", 1), "bag")], seed=3)]),
 # 3 Kodak's first camera cost $25: office, then INSERT
 dict(t0=T(2), t1=W("$25.", 2, lead=0.2), set="office",
      cam=[(T(2), .50, .68, .64), (W("$25.", 2, lead=0.2), .50, .70, .58)],
      chars=[C("eastman", .46, .96, .46, poses=[(0, "talk"), (W("camera", 2), "give")], prop=[(W("camera", 2), "camera")], talk=[(W("You", 2), W("camera", 2))], seed=4)]),
 INS(2, "office", ins_old, t0=W("$25.", 2, lead=0.2)),
 # 4 photos belonged to people with money
 dict(t0=T(3), t1=T(4), set="philly",
      cam=[(T(3), .50, .70, .60), (T(4), .50, .70, .64)],
      chars=[C("dad", .32, .96, .44, poses=[(0, "proud")], prop=[(0, "camera")], seed=3),
             C("lady", .70, .96, .42, poses=[(0, "proud")], prop=[(0, "photo")], dir=-1, seed=5)]),
 # 5 Eastman asks Brownell for a cheap camera
 dict(t0=T(4), t1=T(5), set="workshop",
      cam=[(T(4), .50, .68, .64), (W("cheap", 4, lead=0.3), .48, .70, .58), (T(5), .48, .70, .58)],
      chars=[C("eastman", .32, .96, .44, poses=[(0, "talk"), (W("cheap", 4), "point")], talk=[(W("George", 4), W("make.", 4))], seed=4),
             C("brownell", .70, .96, .44, poses=[(0, "idle"), (W("cheap", 4), "write")], prop=[(W("cheap", 4), "quill")], dir=-1, seed=6)]),
 # 6 the Brownie box
 dict(t0=T(5), t1=T(6), set="workshop",
      cam=[(T(5), .50, .70, .62), (T(6), .50, .70, .58)],
      chars=[C("brownell", .46, .96, .46, poses=[(0, "give"), (W("Brownie.", 5), "proud")], prop=[(0, "camera")], seed=6)]),
 # 7 named after cartoon elves from children's books
 dict(t0=T(6), t1=T(7), set="adoffice",
      cam=[(T(6), .50, .68, .64), (T(7), .50, .70, .58)],
      chars=[C("girl", .34, .96, .40, poses=[(0, "laugh")], prop=[(0, "paper")], seed=7),
             C("boy", .64, .96, .40, poses=[(0, "proud")], prop=[(0, "camera")], dir=-1, seed=2)]),
 # 8 ads to Brownie boys and girls
 dict(t0=T(7), t1=T(8), set="adoffice",
      cam=[(T(7), .50, .70, .60), (T(8), .50, .70, .62)],
      chars=[C("eastman", .32, .96, .44, poses=[(0, "talk"), (W("boys", 7), "point")], prop=[(0, "paper")], seed=4),
             C("girl", .64, .96, .40, poses=[(0, "shock"), (W("girls.", 7), "laugh")], dir=-1, seed=7)]),
 # 9 clubs and contests
 dict(t0=T(8), t1=T(9), set="park",
      cam=[(T(8), .50, .68, .64), (T(9), .50, .70, .58)],
      chars=[C("boy", .26, .96, .40, poses=[(0, "proud")], prop=[(0, "camera")], seed=2),
             C("girl", .52, .96, .40, poses=[(0, "laugh")], prop=[(0, "camera")], seed=7),
             C("lady", .78, .96, .42, poses=[(0, "idle"), (W("contests.", 8), "give")], prop=[(W("contests.", 8), "photo")], dir=-1, seed=5)]),
 # 10 price $1, film 15c: INSERT
 dict(t0=T(9), t1=W("Film", 9, lead=0.2), set="store",
      cam=[(T(9), .50, .66, .66), (W("Film", 9, lead=0.2), .50, .64, .70)],
      chars=[C("clerk", .50, .96, .44, poses=[(0, "give")], prop=[(0, "coin")], seed=1)]),
 INS(9, "store", ins_price, t0=W("Film", 9, lead=0.2), j=10),
 # 11 six pictures: INSERT
 dict(t0=T(10), t1=W("six", 10, lead=0.2), set="store",
      cam=[(T(10), .50, .68, .64), (W("six", 10, lead=0.2), .50, .70, .60)],
      chars=[C("clerk", .46, .96, .44, poses=[(0, "give")], prop=[(0, "film")], seed=1)]),
 INS(10, "store", ins_six, t0=W("six", 10, lead=0.2)),
 # 12 first year 150,000 shipped
 dict(t0=T(11), t1=T(12), set="postoffice",
      cam=[(T(11), .50, .68, .64), (T(12), .50, .70, .58)],
      chars=[C("clerk", .34, .96, .44, poses=[(0, "give")], prop=[(0, "camera")], seed=1),
             C("brownell", .70, .96, .44, poses=[(0, "shock"), (W("shipped.", 11), "laugh")], prop=[(0, "camera")], dir=-1, seed=6)]),
 # 13 ten million: INSERT
 dict(t0=T(12), t1=W("ten", 12, lead=0.2), set="postoffice",
      cam=[(T(12), .50, .70, .60), (W("ten", 12, lead=0.2), .50, .70, .58)],
      chars=[C("brownell", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "camera")], seed=6)]),
 INS(12, "postoffice", ins_sales, t0=W("ten", 12, lead=0.2)),
 # 14 adults bought them too
 dict(t0=T(13), t1=T(14), set="park",
      cam=[(T(13), .50, .68, .64), (T(14), .50, .70, .58)],
      chars=[C("dad", .32, .96, .44, poses=[(0, "idle"), (W("Adults", 13), "proud")], prop=[(W("Adults", 13), "camera")], seed=3),
             C("lady", .70, .96, .42, poses=[(0, "laugh")], prop=[(0, "camera")], dir=-1, seed=5)]),
 # 15 kept using the cheap Brownie
 dict(t0=T(14), t1=T(15), set="philly",
      cam=[(T(14), .50, .70, .62), (T(15), .50, .70, .58)],
      chars=[C("dad", .32, .96, .44, poses=[(0, "proud")], prop=[(0, "camera")], seed=3),
             C("clerk", .70, .96, .44, poses=[(0, "give"), (W("pricier", 14), "sad")], prop=[(0, "bag"), (W("pricier", 14), None)], dir=-1, seed=1)]),
 # 16 Kodak drops the books, starter camera
 dict(t0=T(15), t1=T(16), set="office",
      cam=[(T(15), .50, .68, .64), (T(16), .50, .70, .58)],
      chars=[C("eastman", .46, .96, .46, poses=[(0, "shrug"), (W("starter", 15), "point")], prop=[(0, "paper"), (W("starter", 15), "camera")], seed=4)]),
 # 17 the plan had already worked
 dict(t0=T(16), t1=T(17), set="office",
      cam=[(T(16), .50, .70, .62), (T(17), .50, .70, .58)],
      chars=[C("eastman", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "film")], seed=4)]),
 # 18 REVEAL: camera sold once
 dict(t0=T(17), t1=T(18), set="store",
      cam=[(T(17), .50, .70, .60), (W("once.", 17, lead=0.3), .48, .70, .56), (T(18), .48, .70, .56)],
      chars=[C("clerk", .32, .96, .44, poses=[(0, "talk"), (W("once.", 17), "give")], prop=[(W("once.", 17), "camera")], talk=[(W("You", 17), W("once.", 17))], seed=1),
             C("boy", .70, .96, .40, poses=[(0, "idle"), (W("once.", 17), "proud")], prop=[(W("once.", 17), "coin")], dir=-1, seed=2)]),
 # 19 film sold again: store, then INSERT
 dict(t0=T(18), t1=W("Film", 18, lead=0.2), set="store",
      cam=[(T(18), .50, .68, .64), (W("Film", 18, lead=0.2), .50, .70, .60)],
      chars=[C("clerk", .46, .96, .44, poses=[(0, "give")], prop=[(0, "film")], seed=1)]),
 INS(18, "store", ins_once, t0=W("Film", 18, lead=0.2)),
 # 20 ten million people buying film
 dict(t0=T(19), t1=T(20), set="park",
      cam=[(T(19), .50, .68, .64), (T(20), .50, .70, .58)],
      chars=[C("boy", .26, .96, .40, poses=[(0, "proud")], prop=[(0, "film")], seed=2),
             C("lady", .52, .96, .42, poses=[(0, "laugh")], prop=[(0, "film")], seed=5),
             C("dad", .78, .96, .44, poses=[(0, "give")], prop=[(0, "film")], dir=-1, seed=3)]),
 # 21 built to sell the film
 dict(t0=T(20), t1=T(21), set="office",
      cam=[(T(20), .50, .70, .60), (T(21), .48, .70, .56)],
      chars=[C("eastman", .46, .96, .46, poses=[(0, "give"), (W("film.", 20), "proud")], prop=[(0, "camera"), (W("film.", 20), "film")], seed=4)]),
 # 22 payoff
 dict(t0=T(21), t1=END + 1, set="park",
      cam=[(T(21), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("girl", .36, .96, .40, poses=[(0, "proud")], prop=[(0, "camera")], seed=7),
             C("clerk", .72, .96, .44, poses=[(0, "give"), (W("selling.", 21), "laugh")], prop=[(0, "film")], dir=-1, seed=1)]),
]
