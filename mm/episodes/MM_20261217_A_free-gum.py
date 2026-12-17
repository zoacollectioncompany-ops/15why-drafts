"""MM_20261217_A - "The Free Gum That Built Wrigley" (William Wrigley Jr., soap -> baking powder -> gum premiums, 1891-1910). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261217_A_free-gum_script.py. Plates: photos/MM_20261217_A/ (Canva AI; store new MAHd7_K-YQU, the rest reused).
Run from the repo root:  WORK=/home/claude/work17 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261217_A_free-gum.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work17")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261217_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("store", "postoffice", "street", "philly", "office", "adoffice")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "store":      dict(light=200, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "postoffice": dict(light=200, key=(255, 222, 170), amb=(0.86, 0.74, 0.60), dof=1.3, shadow_col=(60, 34, 30)),
    "street":     dict(light=40, key=(255, 230, 190), amb=(0.88, 0.80, 0.70), dof=1.1, shadow_col=(70, 50, 40)),
    "philly":     dict(light=40, key=(255, 230, 190), amb=(0.88, 0.80, 0.70), dof=1.1, shadow_col=(70, 50, 40)),
    "office":     dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice":   dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
}
tc.STYLES["wrigley"] = dict(body=(36, 48, 92), accent=(244, 236, 220), hat="tophat", hatc=(30, 28, 36), size=1.0, wide=1.05, face=0)
tc.STYLES["grocer"] = dict(body=(120, 70, 44), accent=(246, 240, 226), hat="none", hatc=(0, 0, 0), size=0.95, wide=1.3, face=6, apron=True)
tc.STYLES["lady"] = dict(body=(150, 60, 96), accent=(250, 230, 200), hat="bonnet", hatc=(236, 222, 190), size=0.88, wide=1.05, face=2)
tc.STYLES["worker"] = dict(body=(86, 112, 64), accent=(240, 230, 210), hat="cap", hatc=(70, 60, 90), size=0.92, wide=1.15, face=3)
tc.STYLES["father"] = dict(body=(70, 66, 72), accent=(236, 232, 222), hat="tophat", hatc=(50, 48, 52), size=0.98, wide=1.25, face=5)
tc.STYLES["adman"] = dict(body=(110, 40, 46), accent=(246, 240, 226), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=8)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
TIN = (196, 40, 44, 255); GUM = (64, 150, 84, 255); GUMY = (246, 206, 70, 255)
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop in ("gum", "can", "mail"): q *= 1.6
    if prop == "can":      # baking powder tin
        d.rounded_rectangle([x - 44 * q, y - 118 * q, x + 44 * q, y - 6 * q], 12, fill=TIN, outline=INK, width=6)
        d.rectangle([x - 44 * q, y - 92 * q, x + 44 * q, y - 50 * q], fill=PAPER, outline=INK, width=4)
        d.ellipse([x - 44 * q, y - 130 * q, x + 44 * q, y - 106 * q], fill=(170, 170, 176, 255), outline=INK, width=5)
    elif prop == "gum":    # two packs of gum
        for k, c in enumerate((GUM, GUMY)):
            o = k * 26 * q
            d.rounded_rectangle([x - 58 * q + o, y - 64 * q - o * .5, x + 22 * q + o, y - 22 * q - o * .5], 8, fill=c, outline=INK, width=5)
            d.line([x - 40 * q + o, y - 43 * q - o * .5, x + 4 * q + o, y - 43 * q - o * .5], fill=PAPER, width=int(6 * q))
    elif prop == "soap":
        d.rounded_rectangle([x - 54 * q, y - 54 * q, x + 54 * q, y - 6 * q], 16, fill=(236, 226, 196, 255), outline=INK, width=6)
        d.text((x, y - 30 * q), "SOAP", font=ImageFont.truetype(SANS_B, int(26 * q)), fill=(120, 90, 50, 255), anchor="mm")
    elif prop == "umbrella":
        d.pieslice([x - 110 * q, y - 190 * q, x + 110 * q, y - 10 * q], 180, 360, fill=RED, outline=INK, width=7)
        d.line([x, y - 100 * q, x, y + 40 * q], fill=INK, width=int(8 * q))
    elif prop == "mail":   # envelope with a gum pack
        d.rectangle([x - 70 * q, y - 90 * q, x + 70 * q, y - 6 * q], fill=PAPER, outline=INK, width=6)
        d.line([x - 70 * q, y - 90 * q, x, y - 44 * q, x + 70 * q, y - 90 * q], fill=INK, width=5)
        d.rounded_rectangle([x + 20 * q, y - 120 * q, x + 84 * q, y - 84 * q], 6, fill=GUM, outline=INK, width=4)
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

ins_two = make_insert("store", W("product", 10, lead=0.15), "THE FREE GIFT", "2 PACKS", "MORE POPULAR", "THAN THE BAKING POWDER")
ins_1893 = make_insert("office", W("1893.", 13, lead=0.15), "GUM BECOMES THE BUSINESS", "...", "1893", "SPEARMINT + JUICY FRUIT")
ins_ads = make_insert("adoffice", W("$1.5", 15, lead=0.15), "PANIC OF 1907: BORROWED $250,000", "$250,000", "$1.5M", "OF ADS (NORMAL PRICE)")
ins_mail = make_insert("postoffice", W("every", 16, lead=0.15), "FREE 4-STICK PACK MAILED TO", "...", "EVERY HOME", "WITH A TELEPHONE")
ins_sales = make_insert("office", W("$3", 17, lead=0.15), "WRIGLEY SALES", "$170,000", "$3M+", "A YEAR BY 1910")
ins_quote = make_insert("office", W("Everybody", 20, lead=0.1), "WILLIAM WRIGLEY JR.", "...", "SOMETHING EXTRA,", "\"EVERYBODY LIKES SOMETHING EXTRA, FOR NOTHING.\"")

KEYS = ["Chicago", "salesman", "free", "gum", "Two", "packs", "baking", "powder", "business", "Wrigley", "29,", "Philadelphia", "soap",
        "profit", "gifts", "red", "umbrellas", "gift", "dropped", "freebie", "again", "giveaway", "popular", "problem", "signal",
        "1893.", "Spearmint", "Juicy", "Fruit", "bigger", "grinders,", "display", "panic", "$250,000", "$1.5", "million", "mailed",
        "four-stick", "telephone.", "$170,000", "$3", "survey", "grab", "pay", "extra,", "nothing,", "never", "sell."]
ICONS = [  # (t0, emoji, dur, x, y) beside the caption, never on faces
    (W("free.", 0), "\U0001F381", 1.3, .89, .70), (W("business.", 1), "\U0001F914", 1.2, .11, .70),
    (W("Philadelphia", 3), "\U0001F682", 1.2, .89, .70), (W("profit", 4), "\U0001F4C9", 1.2, .11, .70),
    (W("umbrellas.", 5), "☂️", 1.3, .89, .70), (W("baking", 6), "\U0001F9C1", 1.2, .11, .70),
    (W("gum.", 8), "\U0001F36C", 1.2, .89, .70), (W("signal.", 11), "\U0001F4E1", 1.2, .11, .70),
    (W("panic", 15), "\U0001F631", 1.2, .89, .70), (W("survey", 18), "\U0001F4CB", 1.3, .11, .70),
    (W("pay", 19), "\U0001F4B5", 1.2, .89, .70), (W("sell.", 21), "\U0001F4A1", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d   # subject ~45 % of frame height
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
SHOTS = [
 # 1 hook: Wrigley mid-handout, gum packs out, can on the counter side; a customer reaching
 dict(t0=0, t1=T(1), set="store",
      cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("wrigley", .36, .95, .46, poses=[(0, "give"), (W("Two", 0), "give")], prop=[(0, "gum"), (W("Two", 0), "can")], seed=1),
             C("lady", .70, .96, .42, poses=[(0, "shock"), (W("Two", 0), "proud")], prop=[(0, None), (W("Two", 0), "gum")], dir=-1, seed=2)]),
 # 2 doubt: gum wasn't even his business
 dict(t0=T(1), t1=T(2), set="store",
      cam=[(T(1), .52, .70, .62), (T(2), .52, .70, .58)],
      chars=[C("grocer", .34, .96, .44, poses=[(0, "shrug"), (W("business.", 1), "point")], seed=3),
             C("wrigley", .72, .95, .44, poses=[(0, "proud")], prop=[(0, "gum")], dir=-1, seed=1)]),
 # 3 name
 dict(t0=T(2), t1=T(3), set="office",
      cam=[(T(2), .50, .68, .64), (T(3), .50, .70, .58)],
      chars=[C("wrigley", .46, .96, .46, poses=[(0, "proud")], seed=1)]),
 # 4 from Philadelphia to sell his father's soap
 dict(t0=T(3), t1=T(4), set="philly",
      cam=[(T(3), .50, .70, .60), (T(4), .50, .70, .64)],
      chars=[C("father", .32, .96, .44, poses=[(0, "give")], prop=[(0, "soap")], seed=4),
             C("wrigley", .70, .95, .44, poses=[(0, "idle"), (W("sell", 3), "give")], prop=[(W("sell", 3), "soap")], dir=-1, seed=1)]),
 # 5 store owners don't want soap
 dict(t0=T(4), t1=T(5), set="postoffice",
      cam=[(T(4), .50, .68, .64), (T(5), .50, .70, .58)],
      chars=[C("wrigley", .32, .95, .44, poses=[(0, "give")], prop=[(0, "soap")], seed=1),
             C("grocer", .72, .96, .44, poses=[(0, "shrug"), (W("profit", 4), "sad")], dir=-1, seed=3)]),
 # 6 free gifts like red umbrellas
 dict(t0=T(5), t1=T(6), set="postoffice",
      cam=[(T(5), .50, .70, .62), (T(6), .50, .70, .58)],
      chars=[C("wrigley", .32, .95, .44, poses=[(0, "talk"), (W("umbrellas.", 5), "give")], prop=[(W("umbrellas.", 5), "umbrella")], seed=1),
             C("grocer", .72, .96, .44, poses=[(0, "idle"), (W("umbrellas.", 5), "laugh")], dir=-1, seed=3)]),
 # 7 customers want baking powder more than soap
 dict(t0=T(6), t1=T(7), set="store",
      cam=[(T(6), .50, .68, .64), (T(7), .50, .70, .58)],
      chars=[C("lady", .34, .96, .42, poses=[(0, "point"), (W("baking", 6), "proud")], prop=[(W("baking", 6), "can")], seed=2),
             C("worker", .72, .96, .42, poses=[(0, "shock")], prop=[(0, "soap")], dir=-1, seed=5)]),
 # 8 he dropped soap, sold that
 dict(t0=T(7), t1=T(8), set="office",
      cam=[(T(7), .50, .70, .60), (T(8), .50, .70, .62)],
      chars=[C("wrigley", .46, .96, .46, poses=[(0, "shrug"), (W("sold", 7), "give")], prop=[(0, "soap"), (W("sold", 7), "can")], seed=1)]),
 # 9 baking powder needs a freebie: gum
 dict(t0=T(8), t1=T(9), set="office",
      cam=[(T(8), .48, .70, .62), (W("gum.", 8, lead=0.3), .48, .70, .56), (T(9), .48, .70, .56)],
      chars=[C("wrigley", .46, .96, .46, poses=[(0, "give"), (W("picked", 8), "proud")], prop=[(0, "can"), (W("picked", 8), "gum")], seed=1)]),
 # 10 it happened again
 dict(t0=T(9), t1=T(10), set="store",
      cam=[(T(9), .50, .70, .62), (T(10), .50, .70, .58)],
      chars=[C("lady", .24, .96, .42, poses=[(0, "laugh")], prop=[(0, "gum")], seed=2),
             C("worker", .50, .96, .42, poses=[(0, "proud")], prop=[(0, "gum")], seed=5),
             C("grocer", .76, .96, .42, poses=[(0, "shock")], prop=[(0, "can")], dir=-1, seed=3)]),
 # 11 giveaway more popular: store, then INSERT
 dict(t0=T(10), t1=W("product", 10, lead=0.2), set="store",
      cam=[(T(10), .50, .66, .66), (W("product", 10, lead=0.2), .50, .64, .70)],
      chars=[C("grocer", .50, .96, .44, poses=[(0, "shrug")], prop=[(0, "can")], seed=3)]),
 INS(10, "store", ins_two, t0=W("product", 10, lead=0.2)),
 # 12 a problem vs a signal
 dict(t0=T(11), t1=T(12), set="office",
      cam=[(T(11), .50, .68, .64), (W("Wrigley", 11, lead=0.3), .48, .70, .58), (T(12), .48, .70, .58)],
      chars=[C("adman", .30, .96, .42, poses=[(0, "sad")], seed=6),
             C("wrigley", .68, .95, .46, poses=[(0, "idle"), (W("signal.", 11), "point")], dir=-1, seed=1)]),
 # 13 left baking powder, gum is the business
 dict(t0=T(12), t1=T(13), set="office",
      cam=[(T(12), .50, .70, .62), (T(13), .50, .70, .58)],
      chars=[C("wrigley", .46, .96, .46, poses=[(0, "shrug"), (W("gum", 12), "proud")], prop=[(0, "can"), (W("gum", 12), "gum")], seed=1)]),
 # 14 INSERT 1893
 dict(t0=T(13), t1=W("1893.", 13, lead=0.2), set="office",
      cam=[(T(13), .50, .68, .64), (W("1893.", 13, lead=0.2), .50, .70, .60)],
      chars=[C("wrigley", .46, .96, .46, poses=[(0, "give")], prop=[(0, "gum")], seed=1)]),
 INS(13, "office", ins_1893, t0=W("1893.", 13, lead=0.2)),
 # 15 freebies for shops
 dict(t0=T(14), t1=T(15), set="postoffice",
      cam=[(T(14), .50, .68, .64), (T(15), .50, .70, .58)],
      chars=[C("wrigley", .32, .95, .44, poses=[(0, "give")], prop=[(0, "gum")], seed=1),
             C("grocer", .72, .96, .44, poses=[(0, "shock"), (W("display", 14), "laugh")], dir=-1, seed=3)]),
 # 16 panic of 1907: borrowed, ad office, then INSERT
 dict(t0=T(15), t1=W("$1.5", 15, lead=0.2), set="adoffice",
      cam=[(T(15), .50, .68, .64), (W("$1.5", 15, lead=0.2), .50, .70, .58)],
      chars=[C("wrigley", .32, .95, .44, poses=[(0, "give")], prop=[(0, "bag")], seed=1),
             C("adman", .72, .96, .44, poses=[(0, "shock"), (W("ads", 15), "proud")], prop=[(W("ads", 15), "paper")], dir=-1, seed=6)]),
 INS(15, "adoffice", ins_ads, t0=W("$1.5", 15, lead=0.2)),
 # 17 mailed four-stick packs
 dict(t0=T(16), t1=W("every", 16, lead=0.2), set="postoffice",
      cam=[(T(16), .50, .68, .64), (W("every", 16, lead=0.2), .50, .70, .58)],
      chars=[C("wrigley", .40, .95, .46, poses=[(0, "give")], prop=[(0, "mail")], seed=1),
             C("worker", .76, .96, .42, poses=[(0, "idle")], prop=[(0, "mail")], dir=-1, seed=5)]),
 INS(16, "postoffice", ins_mail, t0=W("every", 16, lead=0.2)),
 # 18 sales climb: street, then INSERT
 dict(t0=T(17), t1=W("$3", 17, lead=0.2), set="street",
      cam=[(T(17), .50, .70, .60), (W("$3", 17, lead=0.2), .50, .70, .58)],
      chars=[C("wrigley", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "bag")], seed=1)]),
 INS(17, "office", ins_sales, t0=W("$3", 17, lead=0.2)),
 # 19 REVEAL: You see, a free gift is the cheapest survey
 dict(t0=T(18), t1=T(19), set="store",
      cam=[(T(18), .50, .70, .60), (W("survey", 18, lead=0.3), .48, .70, .56), (T(19), .48, .70, .56)],
      chars=[C("wrigley", .46, .96, .46, poses=[(0, "talk"), (W("survey", 18), "give")], prop=[(W("survey", 18), "gum")], talk=[(W("You", 18), W("survey", 18))], seed=1)]),
 # 20 whatever people grab first
 dict(t0=T(19), t1=T(20), set="store",
      cam=[(T(19), .50, .68, .64), (T(20), .50, .70, .58)],
      chars=[C("lady", .24, .96, .42, poses=[(0, "proud")], prop=[(0, "gum")], seed=2),
             C("worker", .50, .96, .42, poses=[(0, "laugh")], prop=[(0, "gum")], seed=5),
             C("grocer", .76, .96, .42, poses=[(0, "idle"), (W("pay", 19), "give")], prop=[(W("pay", 19), "bag")], dir=-1, seed=3)]),
 # 21 quote card
 INS(20, "office", ins_quote, t0=T(20)),
 # 22 payoff: the extra told him what to sell
 dict(t0=T(21), t1=END + 1, set="store",
      cam=[(T(21), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("wrigley", .40, .95, .46, poses=[(0, "proud"), (W("told", 21), "give")], prop=[(0, "gum")], seed=1),
             C("lady", .76, .96, .42, poses=[(0, "laugh")], prop=[(0, "gum")], dir=-1, seed=2)]),
]
