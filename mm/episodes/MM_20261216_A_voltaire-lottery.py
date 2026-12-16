"""MM_20261216_A - "The Lottery Tickets That Made Voltaire Rich" (La Condamine and Voltaire vs the French bond lottery, 1729-1730). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261216_A_voltaire-lottery_script.py. Plates: photos/MM_20261216_A/ (Canva AI; hall new MAHd1_lHUXw, the rest reused).
Run from the repo root:  WORK=/home/claude/work16 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261216_A_voltaire-lottery.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work16")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261216_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("hall", "study", "ministry", "street", "notary", "court")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "hall":     dict(light=200, key=(255, 222, 170), amb=(0.86, 0.76, 0.62), dof=1.3, shadow_col=(60, 34, 30)),
    "study":    dict(light=60, key=(255, 220, 160), amb=(0.86, 0.74, 0.60), dof=1.3, shadow_col=(60, 34, 30)),
    "ministry": dict(light=200, key=(255, 226, 180), amb=(0.88, 0.78, 0.64), dof=1.3, shadow_col=(60, 34, 30)),
    "street":   dict(light=40, key=(255, 230, 190), amb=(0.88, 0.80, 0.70), dof=1.1, shadow_col=(70, 50, 40)),
    "notary":   dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "court":    dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
}
tc.STYLES["voltaire"] = dict(body=(128, 34, 46), accent=(244, 236, 220), hat="tricorn", hatc=(40, 32, 30), size=1.0, wide=1.0, face=0)
tc.STYLES["condamine"] = dict(body=(40, 70, 120), accent=(240, 232, 214), hat="tricorn", hatc=(30, 30, 40), size=1.0, wide=1.1, face=6)
tc.STYLES["minister"] = dict(body=(62, 50, 86), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.25, face=5)
tc.STYLES["notaryman"] = dict(body=(52, 52, 56), accent=(236, 232, 222), hat="cap", hatc=(30, 30, 34), size=0.95, wide=1.1, face=3)
tc.STYLES["judge"] = dict(body=(24, 22, 26), accent=(236, 232, 222), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=8)
tc.STYLES["townsman"] = dict(body=(86, 112, 64), accent=(240, 230, 210), hat="tricorn", hatc=(54, 44, 40), size=0.92, wide=1.1, face=1)
INK = tc.INK; GOLD = (232, 186, 70, 255); PAPER = (246, 238, 214, 255); RED = (176, 40, 44, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "ticket":
        d.rectangle([x - 46 * q, y - 70 * q, x + 46 * q, y - 6 * q], fill=PAPER, outline=INK, width=6)
        d.text((x, y - 38 * q), "№", font=ImageFont.truetype(SANS_B, int(34 * q)), fill=RED, anchor="mm")
    elif prop == "stack":
        for k in range(4):
            o = k * 12 * q
            d.rectangle([x - 50 * q + o * .3, y - 80 * q - o, x + 50 * q + o * .3, y - 14 * q - o], fill=PAPER, outline=INK, width=5)
        d.text((x + 10 * q, y - 82 * q), "№", font=ImageFont.truetype(SANS_B, int(30 * q)), fill=RED, anchor="mm")
    elif prop == "bond":
        d.rectangle([x - 52 * q, y - 120 * q, x + 52 * q, y - 6 * q], fill=PAPER, outline=INK, width=6)
        for k in range(3): d.line([x - 34 * q, y - (96 - k * 22) * q, x + 34 * q, y - (96 - k * 22) * q], fill=(120, 110, 96, 255), width=5)
        d.ellipse([x + 8 * q, y - 46 * q, x + 40 * q, y - 14 * q], fill=RED, outline=INK, width=4)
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
ins_prize = make_insert("hall", W("500,000", 4, lead=0.15), "THE MONTHLY JACKPOT", "...", "500,000", "LIVRES + THE BOND'S VALUE BACK")
ins_split = make_insert("study", W("1,000", 6, lead=0.15), "CHEAP BONDS, SPLIT INTO", "...", "1,000", "LIVRE PIECES")
ins_price = make_insert("hall", W("thousandth", 14, lead=0.15), "ONE TICKET COST", "...", "1/1000", "OF ITS BOND'S VALUE")
ins_odds = make_insert("hall", W("100", 15, lead=0.15), "SAME JACKPOT ODDS", "1 LIVRE", "1 = 100", "A 1-LIVRE TICKET VS A 100-LIVRE TICKET")
ins_share = make_insert("study", W("half", 19, lead=0.15), "VOLTAIRE'S SHARE (REPORTED)", "...", "½ MILLION", "LIVRES")

KEYS = ["writer", "exile", "stacks", "lottery", "tickets", "fake", "names", "Madness", "house", "wins", "bond", "interest", "trusting",
        "minister", "Desforts", "bondholders", "prize", "500,000", "jackpot", "mathematician", "Condamine", "rules", "cheapest", "split",
        "1,000", "investors", "month", "notaries", "side", "won", "Voltaire", "joke", "Long", "live", "strange", "court", "draws",
        "thousandth", "same", "odds", "one", "100", "enough", "cheap", "more", "broken", "read", "keep", "money", "shut", "half",
        "million", "never", "writing", "livre", "time"]
ICONS = [  # (t0, emoji, dur, x, y) beside the caption, never on faces
    (W("tickets,", 0), "\U0001F39F️", 1.3, .89, .70), (W("fake", 0), "\U0001F978", 1.2, .11, .70),
    (W("Madness.", 1), "\U0001F92A", 1.2, .89, .70), (W("trusting", 2), "\U0001F4C9", 1.2, .11, .70),
    (W("lottery", 3), "\U0001F3B0", 1.2, .89, .70), (W("mathematician,", 5), "\U0001F9EE", 1.2, .11, .70),
    (W("investors.", 7), "\U0001F91D", 1.2, .89, .70), (W("won.", 9), "\U0001F3C6", 1.3, .11, .70),
    (W("joke.", 10), "\U0001F602", 1.2, .89, .70), (W("court.", 12), "⚖️", 1.2, .11, .70),
    (W("odds.", 14), "\U0001F3B2", 1.2, .89, .70), (W("cost.", 16), "\U0001F4B0", 1.3, .11, .70),
    (W("shut", 18), "\U0001F6AB", 1.2, .89, .70), (W("writing", 20), "✍️", 1.2, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d   # subject ~45 % of frame height
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
SHOTS = [
 # 1 hook: Voltaire mid-scribble on a stack of lottery tickets in the drawing hall
 dict(t0=0, t1=T(1), set="hall",
      cam=[(0, .50, .70, .60), (T(1), .48, .70, .62)],
      chars=[C("voltaire", .40, .95, .46, poses=[(0, "write"), (W("fake", 0), "proud")], prop=[(0, "quill"), (W("fake", 0), "stack")], seed=1),
             C("notaryman", .76, .96, .42, poses=[(0, "carry"), (W("signed", 0), "shock")], prop=[(0, "stack"), (W("signed", 0), None)], dir=-1, seed=2)]),
 # 2 doubt: a townsman laughs, the house wins
 dict(t0=T(1), t1=T(2), set="hall",
      cam=[(T(1), .52, .70, .62), (T(2), .52, .70, .58)],
      chars=[C("townsman", .34, .96, .44, poses=[(0, "laugh"), (W("house", 1), "point")], seed=3),
             C("voltaire", .72, .95, .44, poses=[(0, "shrug")], prop=[(0, "ticket")], dir=-1, seed=1)]),
 # 3 stakes: France cut its bond interest, the minister sad with a bond
 dict(t0=T(2), t1=T(3), set="ministry",
      cam=[(T(2), .50, .68, .64), (T(3), .50, .70, .58)],
      chars=[C("minister", .36, .96, .46, poses=[(0, "talk"), (W("trusting", 2), "sad")], prop=[(0, "bond")], talk=[(W("You", 2), W("interest,", 2) + .3)], seed=4),
             C("townsman", .74, .96, .42, poses=[(0, "idle"), (W("stopped", 2), "shrug")], dir=-1, seed=3)]),
 # 4 the minister invents a bondholders' lottery
 dict(t0=T(3), t1=T(4), set="ministry",
      cam=[(T(3), .50, .70, .60), (T(4), .50, .70, .64)],
      chars=[C("minister", .46, .96, .46, poses=[(0, "write"), (W("lottery", 3), "proud"), (W("bondholders", 3), "point")], prop=[(0, "quill"), (W("lottery", 3), "ticket")], seed=4)]),
 # 5 the prize: hall, then INSERT 500,000
 dict(t0=T(4), t1=W("500,000", 4, lead=0.2), set="hall",
      cam=[(T(4), .50, .66, .66), (W("500,000", 4, lead=0.2), .50, .64, .70)],
      chars=[C("minister", .50, .96, .44, poses=[(0, "give")], prop=[(0, "bag")], seed=4)]),
 INS(4, "hall", ins_prize, t0=W("500,000", 4, lead=0.2)),
 # 6 La Condamine reads the rules, buys the cheapest bonds
 dict(t0=T(5), t1=T(6), set="study",
      cam=[(T(5), .50, .68, .64), (W("cheapest", 5, lead=0.3), .48, .70, .58), (T(6), .48, .70, .58)],
      chars=[C("condamine", .44, .96, .46, poses=[(0, "talk"), (W("rules", 5), "shock"), (W("cheapest", 5), "proud")], prop=[(0, "paper"), (W("cheapest", 5), "bond")], seed=5)]),
 # 7 he splits them: INSERT 1,000 livres
 dict(t0=T(6), t1=W("1,000", 6, lead=0.2), set="study",
      cam=[(T(6), .48, .70, .60), (W("1,000", 6, lead=0.2), .48, .70, .58)],
      chars=[C("condamine", .44, .96, .46, poses=[(0, "write")], prop=[(0, "quill")], seed=5)]),
 INS(6, "study", ins_split, t0=W("1,000", 6, lead=0.2)),
 # 8 brings in the writer and investors
 dict(t0=T(7), t1=T(8), set="street",
      cam=[(T(7), .50, .68, .64), (T(8), .50, .70, .58)],
      chars=[C("condamine", .30, .95, .42, poses=[(0, "talk"), (W("investors.", 7), "give")], prop=[(W("investors.", 7), "bond")], talk=[(W("He", 7), W("investors.", 7))], seed=5),
             C("voltaire", .58, .95, .42, poses=[(0, "idle"), (W("bought", 7), "proud")], prop=[(W("bought", 7), "ticket")], dir=-1, seed=1),
             C("townsman", .84, .96, .40, poses=[(0, "idle"), (W("month,", 7), "give")], prop=[(W("month,", 7), "bag")], dir=-1, seed=3)]),
 # 9 only a few notaries sold tickets
 dict(t0=T(8), t1=T(9), set="notary",
      cam=[(T(8), .50, .68, .64), (T(9), .50, .70, .58)],
      chars=[C("notaryman", .34, .96, .44, poses=[(0, "write"), (W("side.", 8), "give")], prop=[(0, "quill"), (W("side.", 8), "stack")], seed=2),
             C("condamine", .72, .95, .44, poses=[(0, "talk"), (W("side.", 8), "proud")], dir=-1, seed=5)]),
 # 10 month after month they won
 dict(t0=T(9), t1=T(10), set="hall",
      cam=[(T(9), .50, .70, .62), (T(10), .50, .70, .58)],
      chars=[C("condamine", .34, .95, .44, poses=[(0, "laugh")], prop=[(0, "bag")], seed=5),
             C("voltaire", .70, .95, .44, poses=[(0, "proud")], prop=[(0, "bag")], dir=-1, seed=1)]),
 # 11 the writer was Voltaire; he loved a joke
 dict(t0=T(10), t1=T(11), set="study",
      cam=[(T(10), .50, .68, .64), (T(11), .48, .70, .58)],
      chars=[C("voltaire", .46, .96, .46, poses=[(0, "proud"), (W("joke.", 10), "laugh")], seed=1)]),
 # 12 he writes "Long live Monsieur Desforts!"
 dict(t0=T(11), t1=T(12), set="study",
      cam=[(T(11), .48, .70, .58), (T(12), .48, .70, .62)],
      chars=[C("voltaire", .46, .96, .46, poses=[(0, "write"), (W("Long", 11), "laugh")], prop=[(0, "quill"), (W("Long", 11), "ticket")], seed=1)]),
 # 13 the minister spots the names and goes to court
 dict(t0=T(12), t1=T(13), set="ministry",
      cam=[(T(12), .50, .68, .64), (W("court.", 12, lead=0.4), .50, .70, .58), (T(13), .50, .70, .58)],
      chars=[C("minister", .46, .96, .46, poses=[(0, "talk"), (W("strange", 12), "shock"), (W("court.", 12), "point")], prop=[(0, "ticket"), (W("court.", 12), None)], seed=4)]),
 # 14 the draws kept going during the case
 dict(t0=T(13), t1=T(14), set="hall",
      cam=[(T(13), .50, .70, .62), (T(14), .50, .70, .58)],
      chars=[C("voltaire", .36, .95, .44, poses=[(0, "proud")], prop=[(0, "bag")], seed=1),
             C("minister", .72, .96, .44, poses=[(0, "sad")], dir=-1, seed=4)]),
 # 15 REVEAL: "You see," La Condamine explains, then INSERT 1/1000
 dict(t0=T(14), t1=W("thousandth", 14, lead=0.2), set="study",
      cam=[(T(14), .50, .70, .60), (W("thousandth", 14, lead=0.2), .50, .70, .58)],
      chars=[C("condamine", .46, .96, .46, poses=[(0, "talk"), (W("cost", 14), "give")], prop=[(W("cost", 14), "ticket")], talk=[(W("You", 14), W("thousandth", 14))], seed=5)]),
 dict(t0=W("thousandth", 14, lead=0.2), t1=T(15), set="hall", insert=ins_price,
      cam=[(W("thousandth", 14, lead=0.2), .5, .50, .86), (T(15), .5, .50, .80)]),
 # 16 INSERT: one livre vs 100 livres, same odds
 INS(15, "hall", ins_odds),
 # 17 enough cheap tickets: prizes paid more than tickets cost
 dict(t0=T(16), t1=T(17), set="study",
      cam=[(T(16), .50, .68, .64), (T(17), .50, .70, .58)],
      chars=[C("condamine", .36, .96, .44, poses=[(0, "carry"), (W("prizes", 16), "proud")], prop=[(0, "stack"), (W("prizes", 16), "bag")], seed=5),
             C("voltaire", .72, .95, .44, poses=[(0, "idle"), (W("more", 16), "laugh")], dir=-1, seed=1)]),
 # 18 they had read a rule
 dict(t0=T(17), t1=T(18), set="court",
      cam=[(T(17), .50, .68, .64), (T(18), .50, .70, .58)],
      chars=[C("voltaire", .32, .95, .44, poses=[(0, "shrug"), (W("read", 17), "point")], prop=[(W("read", 17), "paper")], seed=1),
             C("judge", .72, .96, .44, poses=[(0, "idle"), (W("read", 17), "proud")], dir=-1, seed=6)]),
 # 19 court lets them keep the money; lottery shut down
 dict(t0=T(18), t1=T(19), set="court",
      cam=[(T(18), .50, .70, .60), (T(19), .50, .70, .62)],
      chars=[C("judge", .34, .96, .44, poses=[(0, "give"), (W("shut", 18), "point")], prop=[(0, "bag"), (W("shut", 18), None)], seed=6),
             C("minister", .72, .96, .44, poses=[(0, "shock"), (W("shut", 18), "sad")], dir=-1, seed=4)]),
 # 20 Voltaire's share: study, then INSERT half a million
 dict(t0=T(19), t1=W("half", 19, lead=0.2), set="study",
      cam=[(T(19), .50, .68, .64), (W("half", 19, lead=0.2), .50, .70, .60)],
      chars=[C("voltaire", .46, .96, .46, poses=[(0, "carry")], prop=[(0, "bag")], seed=1)]),
 INS(19, "study", ins_share, t0=W("half", 19, lead=0.2)),
 # 21 never again depended on writing for money
 dict(t0=T(20), t1=T(21), set="study",
      cam=[(T(20), .50, .70, .62), (T(21), .50, .70, .58)],
      chars=[C("voltaire", .46, .96, .46, poses=[(0, "write"), (W("money.", 20), "proud")], prop=[(0, "quill"), (W("money.", 20), "bag")], seed=1)]),
 # 22 payoff: one livre at a time, Voltaire holds up one ticket
 dict(t0=T(21), t1=END + 1, set="hall",
      cam=[(T(21), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("voltaire", .40, .95, .46, poses=[(0, "proud")], prop=[(0, "ticket")], seed=1),
             C("condamine", .76, .95, .42, poses=[(0, "laugh")], prop=[(0, "bag")], dir=-1, seed=5)]),
]
