"""MM_20261219_A - "The Lifetime Ticket That Haunted American Airlines" (AAirpass, 1981: $250,000 unlimited first class for life; Steven Rothstein 10,000+ flights). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261219_A_lifetime-ticket_script.py. Plates: photos/MM_20261219_A/ (Canva AI; gate new, the rest reused).
Run from the repo root:  WORK=/home/claude/work19 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261219_A_lifetime-ticket.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work19")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261219_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("gate", "store", "office", "adoffice", "london", "plane", "court")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "gate":     dict(light=60, key=(255, 228, 180), amb=(0.86, 0.80, 0.72), dof=1.2, shadow_col=(50, 40, 36)),
    "store":    dict(light=200, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "office":   dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice": dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
    "london":   dict(light=40, key=(255, 230, 190), amb=(0.88, 0.80, 0.70), dof=1.1, shadow_col=(70, 50, 40)),
    "plane":    dict(light=40, key=(255, 210, 160), amb=(0.88, 0.78, 0.70), dof=1.1, shadow_col=(60, 40, 40)),
    "court":    dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
}
tc.STYLES["banker"] = dict(body=(34, 44, 86), accent=(244, 236, 220), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.05, face=0)
tc.STYLES["exec"] = dict(body=(90, 92, 100), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=5)
tc.STYLES["agent"] = dict(body=(176, 40, 50), accent=(246, 240, 226), hat="cap", hatc=(30, 40, 90), size=0.95, wide=1.0, face=2)
tc.STYLES["lady"] = dict(body=(150, 60, 96), accent=(250, 230, 200), hat="bonnet", hatc=(236, 222, 190), size=0.9, wide=1.05, face=2)
tc.STYLES["dad"] = dict(body=(70, 66, 72), accent=(236, 232, 222), hat="tophat", hatc=(50, 48, 52), size=1.0, wide=1.2, face=5)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "ticket":   # gold lifetime pass card
        d.rounded_rectangle([x - 62 * q, y - 80 * q, x + 62 * q, y - 4 * q], 10, fill=GOLD, outline=INK, width=6)
        d.rectangle([x - 62 * q, y - 64 * q, x + 62 * q, y - 52 * q], fill=(40, 40, 60, 255))
        d.text((x, y - 28 * q), "AA", font=ImageFont.truetype(SANS_B, int(26 * q)), fill=(120, 20, 30, 255), anchor="mm")
    elif prop == "bag":
        d.ellipse([x - 60 * q, y - 110 * q, x + 60 * q, y + 10 * q], fill=(196, 160, 96, 255), outline=INK, width=7)
        d.polygon([(x - 26 * q, y - 104 * q), (x + 26 * q, y - 104 * q), (x, y - 128 * q)], fill=(170, 136, 80, 255), outline=INK)
        d.text((x, y - 50 * q), "$", font=ImageFont.truetype(SANS_B, int(54 * q)), fill=(70, 50, 20, 255), anchor="mm")
    elif prop == "sandwich":
        d.polygon([(x - 56 * q, y - 10 * q), (x + 56 * q, y - 10 * q), (x, y - 90 * q)], fill=(236, 200, 140, 255), outline=INK)
        d.line([(x - 44 * q, y - 24 * q), (x + 44 * q, y - 24 * q)], fill=(90, 170, 70, 255), width=int(8 * q))
        d.line([(x - 34 * q, y - 38 * q), (x + 34 * q, y - 38 * q)], fill=(210, 80, 70, 255), width=int(7 * q))
    elif prop == "suitcase":
        d.rounded_rectangle([x - 54 * q, y - 84 * q, x + 54 * q, y + 4 * q], 10, fill=(120, 64, 40, 255), outline=INK, width=6)
        d.rounded_rectangle([x - 18 * q, y - 100 * q, x + 18 * q, y - 84 * q], 5, outline=INK, width=6)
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



ins_price = make_insert("adoffice", W("$250,000.", 3, lead=0.15), "THE AAIRPASS (1981)", "...", "$250,000", "UNLIMITED FIRST CLASS, FOR LIFE")
ins_comp = make_insert("office", W("$150,000.", 4, lead=0.15), "COMPANION PASS", "+", "+$150,000", "A SECOND SEAT, ALSO FOR LIFE")
ins_july = make_insert("plane", W("eighteen", 10, lead=0.15), "ONE MONTH (JULY)", "...", "18 FLIGHTS", "NO EXTRA PAYMENT")
ins_flights = make_insert("plane", W("ten", 12, lead=0.15), "OVER 25 YEARS", "...", "10,000+", "FLIGHTS BOOKED, PRICE PAID ONCE")
ins_cost = make_insert("adoffice", W("million", 15, lead=0.15), "AIRLINE'S OWN STUDY", "...", "$1M+ A YEAR", "WHAT ONE PASS HOLDER COST IT")
ins_flaw = make_insert("office", W("most.", 19, lead=0.15), "FIXED PRICE + UNLIMITED USE", "WHO BUYS?", "HEAVY USERS", "THE PRICE NEVER GOES UP. THE USE DOES.")

KEYS = ["quarter", "million", "ticket.", "never", "expired.", "crazy", "struggling,", "cash", "fast.", "AAirpass:", "unlimited", "life,", "$250,000.",
        "companion", "$150,000.", "firms", "top", "Rothstein,", "both", "flying.", "London,", "dozen", "Canada,", "sandwich.", "eighteen", "strangers.",
        "ten", "thousand", "flights.", "never", "cent", "raised", "stopped", "million", "letter.", "cancelled.", "fraud,", "court.",
        "fixed", "unlimited", "flaw.", "most.", "once.", "never", "stopped.", "One", "payment.", "Ten", "thousand", "flights."]
ICONS = [
    (W("ticket.", 0), "\U0001F3AB", 1.3, .89, .70), (W("crazy", 1), "\U0001F92A", 1.2, .11, .70),
    (W("cash", 2), "\U0001F4B8", 1.2, .89, .70), (W("firms", 5), "\U0001F3E2", 1.2, .11, .70),
    (W("flying.", 7), "\u2708\ufe0f", 1.2, .89, .70), (W("London,", 8), "\U0001F1EC\U0001F1E7", 1.2, .11, .70),
    (W("sandwich.", 9), "\U0001F96A", 1.3, .89, .70), (W("strangers.", 11), "\U0001F937", 1.2, .11, .70),
    (W("cent", 13), "\U0001F60E", 1.2, .89, .70), (W("letter.", 16), "\u2709\ufe0f", 1.2, .11, .70),
    (W("court.", 17), "\u2696\ufe0f", 1.3, .89, .70), (W("flaw.", 18), "\U0001F4A1", 1.2, .11, .70),
    (W("stopped.", 20), "\U0001F6EB", 1.3, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
def S(i, st, chars, z0=.62, z1=.58, t1=None): a = T(i); b = t1 if t1 is not None else T(i + 1); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .70, z0), (b, .50, .70, z1)], chars=chars)
SHOTS = [
 # 1 hook: man hands a money bag to the gate agent and gets the gold ticket
 dict(t0=0, t1=T(1), set="gate", cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("banker", .34, .96, .46, poses=[(0, "give"), (W("ticket.", 0), "proud")], prop=[(0, "bag"), (W("ticket.", 0), "ticket")], seed=1),
             C("agent", .70, .96, .44, poses=[(0, "shock"), (W("ticket.", 0), "give")], prop=[(W("ticket.", 0), "bag")], dir=-1, seed=2)]),
 S(1, "london", [C("dad", .34, .96, .46, poses=[(0, "laugh")], seed=3), C("lady", .70, .96, .42, poses=[(0, "shock")], dir=-1, seed=4)]),
 S(2, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "sad"), (W("cash", 2), "point")], prop=[(W("cash", 2), "bag")], talk=[(W("You", 2), W("struggling,", 2))], seed=5)]),
 dict(t0=T(3), t1=W("$250,000.", 3, lead=0.2), set="adoffice", cam=[(T(3), .50, .68, .64), (W("$250,000.", 3, lead=0.2), .50, .70, .58)],
      chars=[C("exec", .46, .96, .46, poses=[(0, "give"), (W("life,", 3), "proud")], prop=[(0, "ticket")], seed=5)]),
 INS(3, "adoffice", ins_price, t0=W("$250,000.", 3, lead=0.2)),
 dict(t0=T(4), t1=W("$150,000.", 4, lead=0.2), set="office", cam=[(T(4), .50, .68, .64), (W("$150,000.", 4, lead=0.2), .50, .70, .60)],
      chars=[C("exec", .46, .96, .46, poses=[(0, "give")], prop=[(0, "ticket")], seed=5)]),
 INS(4, "office", ins_comp, t0=W("$150,000.", 4, lead=0.2)),
 S(5, "office", [C("exec", .32, .96, .44, poses=[(0, "talk"), (W("top", 5), "give")], prop=[(W("top", 5), "ticket")], talk=[(W("The", 5), W("firms", 5))], seed=5),
                 C("dad", .70, .96, .44, poses=[(0, "idle"), (W("top", 5), "proud")], dir=-1, seed=3)]),
 S(6, "office", [C("banker", .46, .96, .46, poses=[(0, "idle"), (W("both", 6), "proud")], prop=[(0, "bag"), (W("both", 6), "ticket")], seed=1)]),
 S(7, "gate", [C("banker", .40, .96, .46, poses=[(0, "proud")], prop=[(0, "suitcase")], seed=1), C("agent", .76, .96, .42, poses=[(0, "idle")], dir=-1, seed=2)], .64, .58),
 S(8, "london", [C("banker", .44, .96, .46, poses=[(0, "proud"), (W("dozen", 8), "laugh")], prop=[(0, "suitcase")], seed=1)]),
 S(9, "store", [C("banker", .44, .96, .46, poses=[(0, "idle"), (W("sandwich.", 9), "proud")], prop=[(W("sandwich.", 9), "sandwich")], seed=1)]),
 INS(10, "plane", ins_july),
 S(11, "gate", [C("banker", .32, .96, .44, poses=[(0, "talk"), (W("strangers.", 11), "give")], prop=[(W("strangers.", 11), "ticket")], seed=1),
                C("lady", .70, .96, .42, poses=[(0, "idle"), (W("strangers.", 11), "shock")], dir=-1, seed=4)]),
 dict(t0=T(12), t1=W("ten", 12, lead=0.2), set="gate", cam=[(T(12), .50, .68, .64), (W("ten", 12, lead=0.2), .50, .70, .60)],
      chars=[C("banker", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "suitcase")], seed=1)]),
 INS(12, "plane", ins_flights, t0=W("ten", 12, lead=0.2)),
 S(13, "gate", [C("banker", .32, .96, .44, poses=[(0, "laugh")], prop=[(0, "ticket")], seed=1), C("agent", .70, .96, .42, poses=[(0, "shrug")], dir=-1, seed=2)]),
 S(14, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "point"), (W("stopped", 14), "shrug")], prop=[(0, "ticket"), (W("stopped", 14), None)], seed=5)]),
 dict(t0=T(15), t1=W("million", 15, lead=0.2), set="adoffice", cam=[(T(15), .50, .68, .64), (W("million", 15, lead=0.2), .50, .70, .60)],
      chars=[C("exec", .46, .96, .46, poses=[(0, "write")], prop=[(0, "paper")], seed=5)]),
 INS(15, "adoffice", ins_cost, t0=W("million", 15, lead=0.2)),
 S(16, "gate", [C("agent", .32, .96, .42, poses=[(0, "idle"), (W("letter.", 16), "give")], prop=[(W("letter.", 16), "paper")], seed=2),
                C("banker", .70, .96, .46, poses=[(0, "proud"), (W("cancelled.", 16), "shock")], prop=[(0, "ticket"), (W("cancelled.", 16), None)], dir=-1, seed=1)]),
 S(17, "court", [C("exec", .32, .96, .44, poses=[(0, "point")], seed=5), C("banker", .70, .96, .44, poses=[(0, "shock"), (W("court.", 17), "sad")], dir=-1, seed=1)]),
 S(18, "office", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("flaw.", 18), "shrug")], prop=[(0, "ticket")], talk=[(W("You", 18), W("flaw.", 18))], seed=5)], .60, .56),
 dict(t0=T(19), t1=W("most.", 19, lead=0.2), set="gate", cam=[(T(19), .50, .70, .62), (W("most.", 19, lead=0.2), .50, .70, .61)],
      chars=[C("banker", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "ticket")], seed=1)]),
 INS(19, "office", ins_flaw, t0=W("most.", 19, lead=0.2)),
 S(20, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "proud"), (W("never", 20), "sad")], prop=[(0, "bag"), (W("never", 20), None)], seed=5)]),
 dict(t0=T(21), t1=END + 1, set="gate", cam=[(T(21), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("banker", .34, .96, .46, poses=[(0, "proud")], prop=[(0, "ticket")], seed=1), C("agent", .70, .96, .42, poses=[(0, "shrug")], dir=-1, seed=2)]),
]
