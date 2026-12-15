"""MM_20261215_A - "The Nickel That Trapped Coca-Cola" (5-cent Coke 1886-1959, the 7.5-cent coin request of 1953). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261215_A_nickel-coke_script.py. Plates: photos/MM_20261215_A/ (Canva AI; fountain new MAHdv7Z2xh4, the rest reused).
Run from the repo root:  WORK=/home/claude/work15 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261215_A_nickel-coke.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work15")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261215_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("fountain", "lawoffice", "hq", "street", "treasury", "vault")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "fountain":  dict(light=200, key=(255, 222, 170), amb=(0.86, 0.74, 0.60), dof=1.3, shadow_col=(60, 34, 30)),
    "lawoffice": dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "hq":        dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "street":    dict(light=40, key=(255, 230, 190), amb=(0.88, 0.80, 0.70), dof=1.1, shadow_col=(70, 50, 40)),
    "treasury":  dict(light=200, key=(255, 226, 180), amb=(0.88, 0.78, 0.64), dof=1.3, shadow_col=(60, 34, 30)),
    "vault":     dict(light=120, key=(255, 220, 160), amb=(0.80, 0.76, 0.70), dof=1.2, shadow_col=(40, 34, 30)),
}
tc.STYLES["boss"] = dict(body=(52, 44, 40), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.1, face=0)
tc.STYLES["president"] = dict(body=(34, 44, 72), accent=(244, 244, 244), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.15, face=3)
tc.STYLES["jerk"] = dict(body=(236, 236, 230), accent=(214, 214, 210), hat="cap", hatc=(240, 240, 236), size=0.95, wide=1.1, face=2, apron=True)
tc.STYLES["customer"] = dict(body=(70, 110, 150), accent=(240, 230, 200), hat="straw", hatc=(200, 170, 110), size=0.92, wide=1.05, face=4)
tc.STYLES["lawyer"] = dict(body=(46, 52, 70), accent=(236, 232, 222), hat="tophat", hatc=(28, 26, 34), size=1.0, wide=1.05, face=6)
tc.STYLES["treasurer"] = dict(body=(90, 90, 96), accent=(240, 240, 240), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.25, face=5)
INK = tc.INK; COKE = (178, 34, 34, 255); NICKEL = (196, 200, 206, 255); BRASS = (232, 186, 70, 255)
_draw_prop = tc.draw_prop
def _coin(d, x, y, r, fill, label):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=INK, width=7)
    d.ellipse([x - r * .78, y - r * .78, x + r * .78, y + r * .78], outline=(120, 120, 126, 255), width=5)
    d.text((x, y), label, font=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", int(r * .9)), fill=(40, 36, 40, 255), anchor="mm")
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "bottle":
        d.rounded_rectangle([x - 26 * q, y - 120 * q, x + 26 * q, y + 10 * q], 18, fill=(70, 30, 24, 235), outline=INK, width=6)
        d.rectangle([x - 12 * q, y - 175 * q, x + 12 * q, y - 112 * q], fill=(70, 30, 24, 235), outline=INK, width=5)
        d.rectangle([x - 26 * q, y - 80 * q, x + 26 * q, y - 50 * q], fill=COKE, outline=INK, width=4)
    elif prop == "nickel": _coin(d, x, y - 40 * q, 44 * q, NICKEL, "5¢")
    elif prop == "coin75": _coin(d, x, y - 70 * q, 78 * q, BRASS, "7½¢")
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
ins_start = make_insert("fountain", W("nickel", 2, lead=0.15), "ONE BOTTLE OF COKE", "...", "5¢", "SINCE 1886")
ins_syrup = make_insert("hq", W("90", 4, lead=0.15), "1899 BOTTLING CONTRACT", "...", "90¢", "A GALLON OF SYRUP · NO END DATE")
ins_mach = make_insert("street", W("400,000", 8, lead=0.15), "BY 1950, COCA-COLA OWNED", "...", "400,000", "VENDING MACHINES")
ins_double = make_insert("street", W("dime", 10, lead=0.15), "ONE COIN PER MACHINE", "5¢ → 6¢?", "5¢ → 10¢", "THE NEXT COIN DOUBLES THE PRICE")
ins_empty = make_insert("hq", W("5.6", 12, lead=0.15), "EVERY 9TH BOTTLE EMPTY", "...", "5.6¢", "THE PLAN THAT NEVER HAPPENED")
ins_last = make_insert("vault", W("1959.", 18, lead=0.15), "THE LAST NICKEL COKE", "...", "1959", "AFTER INFLATION")

KEYS = ["President", "coin", "seven", "half", "crazy", "money", "drink", "bottle", "Coke", "nickel", "1886", "1899", "lawyers", "syrup", "90",
        "gallon", "end", "sugar", "losing", "1921", "rewrote", "painted", "five", "1950", "400,000", "vending", "machines", "exactly", "change",
        "two", "dime", "doubling", "trick", "ninth", "empty", "5.6", "never", "1953", "Woodruff", "Eisenhower", "Treasury", "trap", "slot",
        "jump", "Inflation", "1959", "Seventy", "One"]
ICONS = [  # (t0, emoji, dur, x, y) beside the caption, never on faces
    (W("coin", 0), "\U0001FA99", 1.3, .89, .70), (W("crazy.", 1), "\U0001F92A", 1.2, .11, .70),
    (W("bottle", 2), "\U0001F964", 1.3, .89, .70), (W("lawyers", 3), "⚖️", 1.2, .11, .70),
    (W("sugar", 5), "\U0001F36C", 1.2, .89, .70), (W("losing", 5), "\U0001F4C9", 1.2, .11, .70),
    (W("rewrote", 6), "✍️", 1.2, .89, .70), (W("painted", 7), "\U0001F3A8", 1.3, .11, .70),
    (W("change.", 9), "\U0001F6AB", 1.2, .89, .70), (W("trick:", 11), "\U0001F92B", 1.2, .11, .70),
    (W("hunting", 14), "\U0001F986", 1.2, .89, .70), (W("Treasury.", 15), "\U0001F3DB️", 1.2, .11, .70),
    (W("slot.", 16), "\U0001FA99", 1.3, .89, .70), (W("Inflation", 18), "\U0001F4C8", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d   # subject ~45 % of frame height
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, j=None): return dict(t0=T(i), t1=T(j if j else i + 1), set=plate, insert=f, cam=[(T(i), .5, .50, .86), (T(j if j else i + 1), .5, .50, .80)])
SHOTS = [
 # 1 hook: the soda boss holds out a big 7.5-cent coin to the President, who is shocked -> "crazy": President laughs
 dict(t0=0, t1=T(2), set="lawoffice",
      cam=[(0, .50, .70, .60), (2.4, .48, .70, .60), (T(1), .48, .70, .60), (T(1) + 1.2, .52, .70, .64), (T(2), .52, .70, .64)],
      chars=[C("boss", .32, .95, .44, poses=[(0, "give"), (W("crazy.", 1), "shrug")], prop=[(0, "coin75")], seed=1),
             C("president", .72, .96, .44, poses=[(0, "shock"), (W("crazy.", 1, lead=0.25), "laugh"), (W("drink.", 1), "point")], dir=-1, seed=2)]),
 # 2 soda fountain: a bottle of Coke for one nickel
 dict(t0=T(2), t1=W("nickel", 2, lead=0.2), set="fountain",
      cam=[(T(2), .50, .66, .66), (W("nickel", 2, lead=0.2), .50, .70, .60)],
      chars=[C("jerk", .34, .96, .44, poses=[(0, "give")], prop=[(0, "bottle")], seed=3),
             C("customer", .70, .96, .42, poses=[(0, "give")], prop=[(0, "nickel")], dir=-1, seed=4)]),
 dict(t0=W("nickel", 2, lead=0.2), t1=T(3), set="fountain", insert=ins_start,
      cam=[(W("nickel", 2, lead=0.2), .5, .50, .86), (T(3), .5, .50, .80)]),
 # 3 1899: two lawyers get the bottling rights
 dict(t0=T(3), t1=T(4), set="hq",
      cam=[(T(3), .50, .68, .64), (T(4), .50, .70, .58)],
      chars=[C("lawyer", .32, .95, .44, poses=[(0, "proud"), (W("rights", 3), "point")], seed=5),
             C("lawyer", .68, .95, .44, poses=[(0, "write"), (W("bottle", 3), "proud")], prop=[(0, "quill"), (W("bottle", 3), "paper")], dir=-1, seed=6)]),
 # 4 INSERT: syrup at 90 cents a gallon, no end date
 INS(4, "hq", ins_syrup),
 # 5 sugar prices jump: the boss is shocked, then sad
 dict(t0=T(5), t1=T(6), set="hq",
      cam=[(T(5), .50, .70, .60), (T(6), .50, .70, .64)],
      chars=[C("boss", .50, .96, .46, poses=[(0, "shock"), (W("losing", 5), "sad")], prop=[(0, "paper"), (W("losing", 5), None)], seed=1)]),
 # 6 1921: he rewrites the contract
 dict(t0=T(6), t1=T(7), set="hq",
      cam=[(T(6), .50, .68, .64), (T(7), .48, .70, .58)],
      chars=[C("boss", .44, .96, .46, poses=[(0, "write"), (W("rewrote", 6), "proud")], prop=[(0, "quill"), (W("rewrote", 6), "paper")], seed=1)]),
 # 7 street: the nickel price painted on buildings
 dict(t0=T(7), t1=T(8), set="street",
      cam=[(T(7), .50, .66, .66), (W("buildings:", 7, lead=0.4), .50, .70, .60), (T(8), .50, .70, .60)],
      chars=[C("boss", .36, .95, .44, poses=[(0, "idle"), (W("painted", 7), "point"), (W("Drink", 7), "shrug")], seed=1),
             C("customer", .72, .96, .42, poses=[(0, "idle"), (W("Drink", 7), "proud")], prop=[(W("Drink", 7), "nickel")], dir=-1, seed=4)]),
 # 8 INSERT: 400,000 vending machines
 INS(8, "street", ins_mach),
 # 9 one coin, a nickel, no change
 dict(t0=T(9), t1=T(10), set="street",
      cam=[(T(9), .50, .68, .62), (T(10), .50, .70, .58)],
      chars=[C("customer", .40, .96, .44, poses=[(0, "give"), (W("change.", 9), "shrug")], prop=[(0, "nickel"), (W("change.", 9), None)], seed=4),
             C("jerk", .74, .96, .42, poses=[(0, "idle"), (W("change.", 9), "carry")], prop=[(W("change.", 9), "bottle")], dir=-1, seed=3)]),
 # 10 INSERT: next coin doubles the price
 INS(10, "street", ins_double),
 # 11 hq: the trick, every ninth bottle empty
 dict(t0=T(11), t1=T(12), set="hq",
      cam=[(T(11), .50, .68, .64), (W("empty.", 11, lead=0.4), .48, .70, .58), (T(12), .48, .70, .58)],
      chars=[C("boss", .40, .96, .46, poses=[(0, "write"), (W("trick:", 11), "proud"), (W("empty.", 11), "give")], prop=[(0, "quill"), (W("trick:", 11), "paper"), (W("empty.", 11), "bottle")], seed=1)]),
 # 12 INSERT: 5.6 cents
 INS(12, "hq", ins_empty),
 # 13 fountain: it never happened
 dict(t0=T(13), t1=T(14), set="fountain",
      cam=[(T(13), .50, .70, .62), (T(14), .50, .70, .60)],
      chars=[C("customer", .36, .96, .44, poses=[(0, "drink")], prop=[(0, "bottle")], seed=4),
             C("jerk", .72, .96, .42, poses=[(0, "shrug")], dir=-1, seed=3)]),
 # 14 1953: Woodruff asks Eisenhower for the coin
 dict(t0=T(14), t1=T(15), set="lawoffice",
      cam=[(T(14), .50, .68, .64), (W("Eisenhower,", 14, lead=0.4), .50, .70, .58), (T(15), .50, .70, .58)],
      chars=[C("boss", .32, .95, .44, poses=[(0, "talk"), (W("coin.", 14), "give")], prop=[(W("coin.", 14), "coin75")], talk=[(W("asked", 14), L[14][1])], seed=1),
             C("president", .72, .96, .44, poses=[(0, "idle"), (W("Eisenhower,", 14), "proud")], dir=-1, seed=2)]),
 # 15 Treasury did not like it
 dict(t0=T(15), t1=T(16), set="treasury",
      cam=[(T(15), .50, .68, .64), (W("not", 15, lead=0.3), .50, .70, .58), (T(16), .50, .70, .58)],
      chars=[C("president", .32, .96, .44, poses=[(0, "give"), (W("Treasury.", 15), "idle")], prop=[(0, "paper"), (W("Treasury.", 15), None)], seed=2),
             C("treasurer", .72, .96, .44, poses=[(0, "carry"), (W("not", 15), "shrug")], prop=[(W("Treasury.", 15), "paper"), (W("not", 15), None)], dir=-1, seed=7)]),
 # 16 "You see," the trap was the coin slot
 dict(t0=T(16), t1=T(17), set="street",
      cam=[(T(16), .50, .68, .64), (W("slot.", 16, lead=0.4), .48, .70, .58), (T(17), .48, .70, .58)],
      chars=[C("boss", .44, .96, .46, poses=[(0, "talk"), (W("soda.", 16), "shrug"), (W("slot.", 16), "point")], prop=[(W("slot.", 16), "nickel")], talk=[(W("You", 16), L[16][1])], seed=1)]),
 # 17 one coin can only jump to the next coin
 dict(t0=T(17), t1=T(18), set="fountain",
      cam=[(T(17), .50, .70, .62), (T(18), .50, .70, .58)],
      chars=[C("boss", .36, .95, .44, poses=[(0, "give"), (W("next", 17), "shrug")], prop=[(0, "nickel")], seed=1),
             C("jerk", .72, .96, .42, poses=[(0, "idle"), (W("jump", 17), "shock")], dir=-1, seed=3)]),
 # 18 inflation: vault of coins, then INSERT 1959
 dict(t0=T(18), t1=W("last", 18, lead=0.2), set="vault",
      cam=[(T(18), .50, .70, .62), (W("last", 18, lead=0.2), .50, .70, .66)],
      chars=[C("boss", .50, .96, .46, poses=[(0, "sad")], seed=1)]),
 dict(t0=W("last", 18, lead=0.2), t1=T(19), set="vault", insert=ins_last,
      cam=[(W("last", 18, lead=0.2), .5, .50, .86), (T(19), .5, .50, .80)]),
 # 19 payoff: customer drinks, boss holds up the nickel
 dict(t0=T(19), t1=END + 1, set="fountain",
      cam=[(T(19), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("customer", .34, .96, .44, poses=[(0, "drink")], prop=[(0, "bottle")], seed=4),
             C("boss", .70, .95, .44, poses=[(0, "proud")], prop=[(0, "nickel")], dir=-1, seed=1)]),
]
