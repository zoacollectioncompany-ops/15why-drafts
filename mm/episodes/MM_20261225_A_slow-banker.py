"""MM_20261225_A - "The Banker Who Paid Everyone Too Slowly" (Marriner Eccles, Ogden 1931 bank run). Money Mechanics, cartoon_v2, money_story_v1 #1, clean_open_v1.
Script: MM_20261225_A_slow-banker_script.py. Plates: photos/MM_20261225_A/ (lobby = new Canva AI; street = reused Canva AI TT_20261216_3; armored = street + code-drawn truck; office/adoffice reused).
No insert cards, no labels (money_story_v1). Run from the repo root:  WORK=/home/claude/work25 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261225_A_slow-banker.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work25")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261225_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("lobby", "street", "armored", "office", "adoffice")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "lobby":    dict(light=140, key=(255, 228, 180), amb=(0.88, 0.80, 0.70), dof=1.3, shadow_col=(60, 40, 30)),
    "street":   dict(light=120, key=(255, 220, 170), amb=(0.86, 0.76, 0.68), dof=1.2, shadow_col=(50, 30, 30)),
    "armored":  dict(light=120, key=(255, 220, 170), amb=(0.86, 0.76, 0.68), dof=1.2, shadow_col=(50, 30, 30)),
    "office":   dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
    "adoffice": dict(light=150, key=(255, 214, 150), amb=(0.74, 0.66, 0.60), dof=1.3, shadow_col=(40, 28, 26)),
}
# new cast: banker (grey three-piece suit), teller (white shirt, green visor cap), farmer depositor (denim, straw hat),
# lady depositor (plum coat, bonnet), clerk (brown jacket, cap), guard (dark green uniform)
tc.STYLES["banker"] = dict(body=(58, 62, 74), accent=(236, 230, 214), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.1, face=1)
tc.STYLES["teller"] = dict(body=(236, 230, 214), accent=(40, 110, 70), hat="cap", hatc=(40, 130, 80), size=0.95, wide=1.0, face=6)
tc.STYLES["farmer"] = dict(body=(70, 96, 140), accent=(200, 150, 90), hat="straw", hatc=(214, 178, 100), size=0.95, wide=1.2, face=3)
tc.STYLES["lady"] = dict(body=(150, 60, 90), accent=(240, 220, 200), hat="bonnet", hatc=(90, 40, 60), size=0.88, wide=1.05, face=2)
tc.STYLES["clerk"] = dict(body=(120, 90, 60), accent=(236, 226, 200), hat="cap", hatc=(60, 50, 40), size=0.93, wide=1.1, face=4)
tc.STYLES["guard"] = dict(body=(40, 70, 60), accent=(220, 200, 120), hat="cap", hatc=(30, 50, 40), size=1.0, wide=1.2, face=7)
INK = tc.INK
_draw_prop = tc.draw_prop
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
GREEN = (120, 168, 110, 255); DGREEN = (60, 110, 64, 255)
def _bill(d, x, y, w, h, q):
    d.rounded_rectangle([x - w, y - h, x + w, y + h], int(4 * q), fill=GREEN, outline=INK, width=4)
    d.ellipse([x - h * .7, y - h * .7, x + h * .7, y + h * .7], outline=DGREEN, width=max(2, int(2 * q)))
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "bill":            # one small bill held up
        q = q * 2.4; _bill(d, x, y - 30 * q, 34 * q, 18 * q, q)
    elif prop == "bigbill":       # hook: one small bill, held up large toward the depositor
        q = q * 3.4; _bill(d, x - 6 * q, y - 24 * q, 34 * q, 18 * q, q)
    elif prop == "bills":         # thin stack of small bills
        q = q * 2.0
        for k in range(4): _bill(d, x + (k - 1.5) * 6 * q, y - 26 * q - k * 5 * q, 34 * q, 17 * q, q)
    elif prop == "clock":
        q = q * 1.6; cy = y - 46 * q
        d.ellipse([x - 36 * q, cy - 36 * q, x + 36 * q, cy + 36 * q], fill=(246, 238, 214, 255), outline=INK, width=6)
        d.line([(x, cy), (x, cy - 26 * q)], fill=INK, width=6); d.line([(x, cy), (x + 20 * q, cy)], fill=INK, width=6)
    elif prop == "sack":
        q = q * 1.8
        d.ellipse([x - 34 * q, y - 70 * q, x + 34 * q, y], fill=(196, 170, 120, 255), outline=INK, width=5)
        d.rectangle([x - 10 * q, y - 82 * q, x + 10 * q, y - 64 * q], fill=(170, 140, 90, 255), outline=INK, width=4)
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


KEYS = ["slowly", "possible.", "panicked", "insane.", "Great", "Depression,", "failed", "rushed", "savings", "secret.", "enough", "cash", "orders.", "small", "bills.",
        "Count", "Slowly.", "signature,", "years.", "slow", "down.", "barely", "moved.", "three", "Closing", "spread.", "run", "out.", "armored", "crowd.", "open",
        "plenty", "home.", "survived.", "race,", "full", "speed.", "not", "paying", "buying", "time."]
ICONS = [(W("insane.", 1), "\U0001F631", 1.2, .89, .70), (W("secret.", 5), "\U0001F92B", 1.2, .11, .70),
         (W("three", 13), "\u23F0", 1.3, .89, .70), (W("survived.", 21), "\U0001F3E6", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
def S(i, st, chars, z0=.62, z1=.58, t0=None, t1=None, cx=.50, cy=.70):
    a = t0 if t0 is not None else T(i); b = t1 if t1 is not None else T(i + 1)
    return dict(t0=a, t1=b, set=st, cam=[(a, cx, cy, z0), (b, cx, cy, z1)], chars=chars)
def M(i, w):  # mid-line cut time
    return W(w, i, lead=0.15)
banker = lambda x, poses, **k: C("banker", x, .96, .48, poses=poses, seed=11, **k)
teller = lambda x, poses, **k: C("teller", x, .96, .45, poses=poses, seed=12, **k)
farmer = lambda x, poses, **k: C("farmer", x, .97, .45, poses=poses, seed=13, **k)
lady = lambda x, poses, **k: C("lady", x, .97, .42, poses=poses, seed=14, **k)
clerk = lambda x, poses, **k: C("clerk", x, .97, .44, poses=poses, seed=15, **k)
guard = lambda x, poses, **k: C("guard", x, .99, .46, poses=poses, seed=16, **k)
SHOTS = [
 # 0 hook, frame 0: the teller holds up ONE small bill to a stunned farmer at the counter
 S(0, "lobby", [teller(.34, [(0, "give")], prop=[(0, "bigbill")]),
                farmer(.70, [(0, "shock"), (M(0, "slowly"), "shrug")], dir=-1)], z0=.56, z1=.52, t0=0, t1=M(0, "slowly")),
 S(0, "lobby", [banker(.50, [(0, "point")], talk=[(M(0, "slowly"), L[0][1])])], z0=.60, z1=.56, t0=M(0, "slowly")),
 S(1, "lobby", [farmer(.22, [(0, "shock")], dir=1), lady(.50, [(0, "shock")]), clerk(.80, [(0, "point")], dir=-1)], z0=.70, z1=.64),
 S(2, "street", [clerk(.40, [(0, "sad")], prop=[(0, "paper")])], z0=.66, z1=.60),
 S(3, "street", [lady(.36, [(0, "shock")]), farmer(.70, [(0, "point")], dir=-1)], z0=.64, z1=.58, cx=.46),
 S(4, "lobby", [lady(.20, [(0, "shock")]), clerk(.46, [(0, "point")]), farmer(.76, [(0, "shock")], dir=-1)], z0=.72, z1=.66, t1=M(4, "pull")),
 S(4, "lobby", [farmer(.50, [(0, "give")], prop=[(0, "paper")])], z0=.58, z1=.54, t0=M(4, "pull")),
 S(5, "office", [banker(.48, [(0, "shrug")], talk=[(T(5) + .3, L[5][1])])], z0=.62, z1=.56),
 S(6, "adoffice", [banker(.46, [(0, "sad")], prop=[(0, "bills")], talk=[(L[6][0], L[6][1])])], z0=.60, z1=.56),
 S(7, "lobby", [banker(.36, [(0, "point")], talk=[(L[7][0], L[7][1])]), teller(.74, [(0, "shock")], dir=-1)], z0=.62, z1=.58),
 S(8, "lobby", [teller(.46, [(0, "give")], prop=[(0, "bills")])], z0=.56, z1=.52),
 S(9, "lobby", [teller(.34, [(0, "give")], prop=[(0, "bill")]), farmer(.74, [(0, "shock")], dir=-1)], z0=.60, z1=.56),
 S(10, "lobby", [teller(.34, [(0, "write")], prop=[(0, "paper")]), lady(.72, [(0, "shock"), (M(10, "known"), "shrug")], dir=-1)], z0=.62, z1=.58, t1=M(10, "known")),
 S(10, "lobby", [lady(.50, [(0, "shrug")])], z0=.56, z1=.52, t0=M(10, "known")),
 S(11, "office", [banker(.48, [(0, "talk"), (M(11, "slow"), "point")], talk=[(L[11][0], L[11][1])])], z0=.58, z1=.54),
 S(12, "lobby", [farmer(.20, [(0, "sad")], dir=1), clerk(.48, [(0, "shrug")]), lady(.78, [(0, "sad")], dir=-1)], z0=.72, z1=.68),
 S(13, "lobby", [teller(.46, [(0, "point")], prop=[(0, "clock")])], z0=.58, z1=.54),
 S(14, "street", [farmer(.24, [(0, "shock")], dir=1), lady(.52, [(0, "shock")]), clerk(.80, [(0, "point")], dir=-1)], z0=.70, z1=.64),
 S(15, "adoffice", [banker(.46, [(0, "sad")], prop=[(0, "bills")])], z0=.60, z1=.56),
 S(16, "armored", [guard(.44, [(0, "give")], prop=[(0, "sack")])], z0=.62, z1=.58, cx=.60),
 S(17, "lobby", [banker(.36, [(0, "talk")], talk=[(L[17][0], L[17][1])]), farmer(.74, [(0, "shock")], dir=-1)], z0=.64, z1=.58),
 S(18, "lobby", [banker(.50, [(0, "proud"), (M(18, "anyone"), "point")], talk=[(L[18][0], L[18][1])])], z0=.58, z1=.54, t1=M(18, "anyone")),
 S(18, "lobby", [farmer(.26, [(0, "shock")], dir=1), lady(.52, [(0, "shock")]), clerk(.80, [(0, "shrug")], dir=-1)], z0=.70, z1=.66, t0=M(18, "anyone")),
 S(19, "lobby", [teller(.46, [(0, "proud")], prop=[(0, "bills")])], z0=.56, z1=.52),
 S(20, "street", [farmer(.30, [(0, "laugh")], dir=-1), lady(.66, [(0, "laugh")], dir=-1)], z0=.66, z1=.60, t1=M(20, "people")),
 S(20, "street", [clerk(.50, [(0, "shrug"), (M(20, "home."), "laugh")], dir=-1)], z0=.60, z1=.56, t0=M(20, "people")),
 S(21, "office", [banker(.48, [(0, "laugh"), (M(21, "survived."), "proud")])], z0=.60, z1=.56),
 S(22, "lobby", [teller(.34, [(0, "give")], prop=[(0, "bill")]), farmer(.74, [(0, "shrug")], dir=-1)], z0=.62, z1=.58, t1=M(22, "no")),
 S(22, "adoffice", [banker(.46, [(0, "talk")], prop=[(0, "clock")], talk=[(M(22, "no"), L[22][1])])], z0=.58, z1=.54, t0=M(22, "no")),
 S(23, "office", [banker(.48, [(0, "shrug")], talk=[(L[23][0], L[23][1])])], z0=.60, z1=.56),
 dict(t0=T(24), t1=END + 1, set="lobby", cam=[(T(24), .50, .70, .56), (END, .50, .70, .50)],
      chars=[banker(.36, [(0, "proud")], prop=[(0, "clock")], talk=[(L[24][0], L[24][1])]), teller(.74, [(0, "give")], prop=[(0, "bill")], dir=-1)]),
]
