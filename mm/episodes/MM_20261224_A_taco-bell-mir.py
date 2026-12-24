"""MM_20261224_A - "Taco Bell Promised Free Tacos From a Falling Space Station" (2001 Mir target stunt). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261224_A_taco-bell-mir_script.py. Plates: photos/MM_20261224_A/ (Canva AI ocean new + code-drawn target overlay, code-drawn space, tacoshop = repainted kfcshop, the rest reused).
Run from the repo root:  WORK=/home/claude/work24 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261224_A_taco-bell-mir.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work24")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261224_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("tacoshop", "target", "ocean", "space", "tvstudio", "office", "adoffice")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "tacoshop": dict(light=160, key=(255, 228, 190), amb=(0.88, 0.80, 0.74), dof=1.3, shadow_col=(70, 30, 30)),
    "target":   dict(light=120, key=(255, 236, 200), amb=(0.90, 0.86, 0.80), dof=1.1, shadow_col=(40, 40, 50)),
    "ocean":    dict(light=120, key=(255, 236, 200), amb=(0.90, 0.86, 0.80), dof=1.1, shadow_col=(40, 40, 50)),
    "space":    dict(light=300, key=(200, 220, 255), amb=(0.70, 0.72, 0.86), dof=1.0, shadow_col=(10, 10, 30)),
    "tvstudio": dict(light=150, key=(255, 226, 180), amb=(0.80, 0.70, 0.74), dof=1.2, shadow_col=(40, 20, 40)),
    "office":   dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice": dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
}
tc.STYLES["exec"] = dict(body=(104, 44, 150), accent=(244, 236, 220), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.15, face=5)
tc.STYLES["worker"] = dict(body=(104, 44, 150), accent=(250, 214, 80), hat="cap", hatc=(104, 44, 150), size=1.0, wide=1.05, face=0)
tc.STYLES["host"] = dict(body=(40, 110, 170), accent=(250, 230, 200), hat="none", hatc=(0, 0, 0), size=0.95, wide=1.05, face=2)
tc.STYLES["expert"] = dict(body=(236, 236, 230), accent=(70, 90, 120), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.0, face=7)
tc.STYLES["insurer"] = dict(body=(70, 74, 84), accent=(236, 232, 222), hat="cowboy" if False else "none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=4)
tc.STYLES["fan"] = dict(body=(46, 92, 70), accent=(244, 236, 220), hat="cap", hatc=(240, 180, 40), size=0.95, wide=1.0, face=3)
INK = tc.INK; PAPER = (246, 238, 214, 255)
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
RED2 = (200, 34, 44, 255); WHITE = (250, 246, 238, 255); PURP = (104, 44, 150, 255); SHELL = (244, 196, 72, 255)
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "bullseye":
        q = q * 1.6
        for i, r in enumerate((44, 32, 20, 9)):
            d.ellipse([x - r * q, y - 50 * q - r * q, x + r * q, y - 50 * q + r * q], fill=(RED2 if i % 2 == 0 else WHITE), outline=INK, width=4)
    elif prop == "taco":
        q = q * 1.8
        d.chord([x - 40 * q, y - 70 * q, x + 40 * q, y + 10 * q], 180, 360, fill=SHELL, outline=INK, width=5)
        for j in (-24, -8, 8, 24): d.ellipse([x + (j - 7) * q, y - 38 * q, x + (j + 7) * q, y - 28 * q], fill=(90, 170, 70, 255))
    elif prop == "policy":
        q = q * 1.7
        d.rectangle([x - 36 * q, y - 76 * q, x + 36 * q, y], fill=PAPER, outline=INK, width=4)
        d.text((x, y - 60 * q), "POLICY", font=ImageFont.truetype(SANS_B, int(15 * q)), fill=INK, anchor="mm")
        for k in range(4): d.line([(x - 26 * q, y - (44 - 9 * k) * q), (x + 26 * q, y - (44 - 9 * k) * q)], fill=(120, 110, 100, 255), width=3)
        d.ellipse([x + 8 * q, y - 18 * q, x + 26 * q, y], fill=RED2)
    elif prop == "deal":
        q = q * 1.5
        d.rectangle([x - 38 * q, y - 70 * q, x + 38 * q, y], fill=PURP, outline=INK, width=5)
        d.text((x, y - 50 * q), "2 FOR", font=ImageFont.truetype(SANS_B, int(18 * q)), fill=WHITE, anchor="mm")
        d.text((x, y - 22 * q), "99\u00a2", font=ImageFont.truetype(SANS_B, int(22 * q)), fill=SHELL, anchor="mm")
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





ins_size = make_insert("target", W("forty", 2, lead=0.15), "THE TARGET", "...", "40 FEET", "ANCHORED OFF AUSTRALIA")
ins_here = make_insert("target", W("Free", 3, lead=0.15), "PAINTED ON IT", "...", "FREE TACO HERE", None)
ins_tons = make_insert("space", W("135", 5, lead=0.15), "RUSSIA'S MIR", "...", "135 TONS", "COMING DOWN")
ins_deal = make_insert("tacoshop", W("every", 7, lead=0.15), "IF MIR HITS THE TARGET", "...", "FREE TACO", "FOR EVERY AMERICAN")
ins_281 = make_insert("tacoshop", W("281", 8, lead=0.15), "THAT'S ABOUT", "...", "281 MILLION", "TACOS")
ins_bill = make_insert("adoffice", W("$10", 10, lead=0.15), "THE BILL", "...", "~$10 MILLION", "BY TACO BELL'S OWN MATH")
ins_odds = make_insert("office", W("slim", 12, lead=0.15), "THE ODDS, SAID EXPERTS", "...", "SLIM TO NONE", None)
ins_missed = make_insert("ocean", W("Mir-ly", 15, lead=0.15), "TACO BELL'S WEBSITE", "...", "MIR-LY MISSED", None)
ins_owed = make_insert("tacoshop", W("Not", 16, lead=0.15), "FREE TACOS OWED", "...", "0", None)
ins_ins = make_insert("office", W("prize", 18, lead=0.15), "WHO CARRIED THE RISK", "...", "PRIZE INSURER", "IN DALLAS")
ins_prem = make_insert("office", W("modest", 19, lead=0.15), "TACO BELL PAID", "...", "A PREMIUM", "THE INSURER COVERS THE PAYOUT")
ins_head = make_insert("tvstudio", W("headlines", 20, lead=0.15), "WORLD HEADLINES", "...", "FOR A POLICY", "INSTEAD OF $10 MILLION")
ins_99 = make_insert("tacoshop", W("99", 22, lead=0.15), "CONSOLATION DEAL", "...", "2 TACOS 99\u00a2", None)
ins_q = make_insert("target", W("Genius", 23, lead=0.1), "ONE WORD", "GENIUS OR RECKLESS?", "GENIUS OR RECKLESS?")

KEYS = ["giant", "target", "ocean.", "lost", "mind.", "forty", "feet", "Australia.", "Free", "Taco", "Here.", "space", "station", "falling.", "Mir,", "135", "tons,",
        "public", "promise.", "every", "America", "free", "taco.", "281", "million", "tacos.", "bell,", "everyone.", "$10", "million.", "world", "story.", "slim", "none.",
        "South", "Pacific.", "far", "Mir-ly", "missed.", "Not", "one", "owed.", "never", "pay", "itself.", "prize", "insurer", "risk.", "modest", "premium,", "payout.",
        "headlines", "policy.", "consolation", "deal.", "Two", "99", "cents.", "Genius", "reckless?", "One", "word."]
ICONS = [
    (W("ocean.", 0), "\U0001F3AF", 1.3, .89, .70), (W("mind.", 1), "\U0001F92A", 1.2, .11, .70),
    (W("falling.", 4), "\U0001F6F0\ufe0f", 1.3, .89, .70), (W("promise.", 6), "\U0001F91D", 1.2, .11, .70),
    (W("everyone.", 9), "\U0001F32E", 1.3, .89, .70), (W("story.", 11), "\U0001F4F0", 1.2, .11, .70),
    (W("Pacific.", 13), "\U0001F30A", 1.3, .89, .70), (W("risk.", 18), "\U0001F6E1\ufe0f", 1.2, .11, .70),
    (W("policy.", 20), "\U0001F4B0", 1.2, .89, .70), (W("deal.", 21), "\U0001F32E", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
def INS(i, plate, f, t0=None, j=None): a = t0 if t0 is not None else T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set=plate, insert=f, cam=[(a, .5, .50, .86), (b, .5, .50, .80)])
def S(i, st, chars, z0=.62, z1=.58, t1=None): a = T(i); b = t1 if t1 is not None else T(i + 1); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .70, z0), (b, .50, .70, z1)], chars=chars)
def PRE(i, st, word, chars): a = T(i); b = W(word, i, lead=0.2); return dict(t0=a, t1=b, set=st, cam=[(a, .50, .68, .64), (b, .50, .70, .60)], chars=chars)
def SKY(i, j=None): a = T(i); b = T(j if j else i + 1); return dict(t0=a, t1=b, set="space", chars=[], cam=[(a, .55, .40, .70), (b, .48, .46, .58)])
SHOTS = [
 # 1 hook: the exec on the pier points at the floating target, holding a mini bullseye
 dict(t0=0, t1=T(1), set="target", cam=[(0, .50, .68, .64), (T(1), .50, .68, .68)],
      chars=[C("exec", .26, .99, .46, poses=[(0, "point"), (W("ocean.", 0), "proud")], prop=[(0, "bullseye")], seed=5),
             C("worker", .76, .99, .44, poses=[(0, "shock"), (W("middle", 0), "laugh")], prop=[(0, "taco")], dir=-1, seed=1)]),
 S(1, "tvstudio", [C("host", .46, .96, .46, poses=[(0, "laugh"), (W("lost", 1), "shock")], talk=[(W("Everyone", 1), W("mind.", 1))], seed=2)]),
 PRE(2, "target", "forty", [C("exec", .40, .99, .46, poses=[(0, "point")], prop=[(0, "bullseye")], seed=5)]),
 INS(2, "target", ins_size, t0=W("forty", 2, lead=0.2)),
 INS(3, "target", ins_here),
 SKY(4),
 INS(5, "space", ins_tons),
 S(6, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("public", 6), "give")], prop=[(0, "taco")], talk=[(W("You", 6), W("promise.", 6))], seed=5)]),
 PRE(7, "tacoshop", "every", [C("fan", .36, .96, .44, poses=[(0, "laugh")], seed=3), C("worker", .72, .96, .46, poses=[(0, "give")], prop=[(0, "taco")], dir=-1, seed=1)]),
 INS(7, "tacoshop", ins_deal, t0=W("every", 7, lead=0.2)),
 INS(8, "tacoshop", ins_281),
 S(9, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("free", 9), "proud")], prop=[(0, "bullseye")], talk=[(W("If", 9), W("everyone.", 9))], seed=5)]),
 PRE(10, "adoffice", "$10", [C("exec", .46, .96, .46, poses=[(0, "write")], prop=[(0, "paper")], seed=5)]),
 INS(10, "adoffice", ins_bill, t0=W("$10", 10, lead=0.2)),
 S(11, "tvstudio", [C("host", .46, .96, .46, poses=[(0, "talk"), (W("world", 11), "point")], prop=[(0, "paper")], talk=[(W("News", 11), W("story.", 11))], seed=2)]),
 PRE(12, "office", "slim", [C("expert", .46, .96, .46, poses=[(0, "talk")], talk=[(W("Experts", 12), W("hit", 12))], seed=7)]),
 INS(12, "office", ins_odds, t0=W("slim", 12, lead=0.2)),
 SKY(13),
 S(14, "ocean", [C("fan", .30, .99, .44, poses=[(0, "point"), (W("far", 14), "laugh")], seed=3), C("exec", .72, .99, .46, poses=[(0, "shock"), (W("target.", 14), "laugh")], prop=[(0, "bullseye")], dir=-1, seed=5)]),
 INS(15, "ocean", ins_missed),
 PRE(16, "tacoshop", "Not", [C("worker", .46, .96, .46, poses=[(0, "laugh")], prop=[(0, "taco")], seed=1)]),
 INS(16, "tacoshop", ins_owed, t0=W("Not", 16, lead=0.2)),
 S(17, "adoffice", [C("exec", .46, .96, .46, poses=[(0, "talk"), (W("never", 17), "point")], talk=[(W("You", 17), W("itself.", 17))], seed=5)]),
 PRE(18, "office", "prize", [C("insurer", .46, .96, .46, poses=[(0, "proud")], prop=[(0, "policy")], seed=4)]),
 INS(18, "office", ins_ins, t0=W("prize", 18, lead=0.2)),
 INS(19, "office", ins_prem),
 PRE(20, "tvstudio", "headlines", [C("host", .46, .96, .46, poses=[(0, "point")], prop=[(0, "paper")], seed=2)]),
 INS(20, "tvstudio", ins_head, t0=W("headlines", 20, lead=0.2)),
 S(21, "tacoshop", [C("worker", .40, .96, .46, poses=[(0, "give"), (W("deal.", 21), "proud")], prop=[(0, "deal")], seed=1), C("fan", .76, .96, .44, poses=[(0, "laugh")], prop=[(W("consolation", 21), "taco")], dir=-1, seed=3)]),
 INS(22, "tacoshop", ins_99),
 dict(t0=T(23), t1=END + 1, set="target", insert=ins_q, cam=[(T(23), .5, .50, .86), (END, .5, .50, .80)]),
]
