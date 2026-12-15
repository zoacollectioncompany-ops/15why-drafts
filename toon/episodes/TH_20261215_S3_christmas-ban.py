"""TH_20261215_S3 - "The Law That Made Christmas Illegal" (Massachusetts Bay Colony ban, 1659-1681). cartoon_v2 (tools/cartoon).
Real names are not voiced or shown. Script: TH_20261215_S3_christmas-ban_script.py.
Plates: photos/TT_20261215_3/boston.jpg (Canva AI, media MAHd09R1qEU) and hall.jpg (Canva AI, media MAHduzgHUto, reused).
Law notice, Bible, revelry props, law quote, year counter, crown/charter and the 1870 banner are code-drawn inserts.
Run from the repo root:  WORK=/tmp/cb python3 tools/cartoon/toonshort.py toon/episodes/TH_20261215_S3_christmas-ban.py OUT.mp4"""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/cb")
FPS = 24
BG = {"town": f"{ROOT}/photos/TT_20261215_3/boston.jpg", "hall": f"{ROOT}/photos/TT_20261215_3/hall.jpg"}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {"town": dict(light=-120, key=(255, 214, 170), amb=(0.80, 0.84, 0.96), dof=1.2, shadow_col=(60, 60, 90)),
        "hall": dict(light=-140, key=(255, 220, 170), amb=(0.86, 0.76, 0.66), dof=1.2, shadow_col=(60, 36, 24))}
LOOK = "3d"
# cast (code-drawn, no real likenesses)
tc.STYLES["magistrate"] = dict(body=(34, 32, 40), accent=(246, 244, 236), hat="tophat", hatc=(24, 22, 28), size=1.0, wide=1.08, face=2)
tc.STYLES["minister"] = dict(body=(46, 42, 52), accent=(250, 250, 244), hat="tophat", hatc=(30, 28, 34), size=1.0, wide=1.0, face=1)
tc.STYLES["baker"] = dict(body=(150, 96, 60), accent=(240, 230, 210), hat="cap", hatc=(200, 60, 50), size=0.9, wide=1.12, face=4)
tc.STYLES["goodwife"] = dict(body=(110, 60, 70), accent=(246, 236, 220), hat="bonnet", hatc=(240, 232, 216), size=0.9, wide=1.05, face=6)
tc.STYLES["reveler"] = dict(body=(160, 40, 50), accent=(250, 220, 120), hat="tricorn", hatc=(40, 60, 40), size=1.0, wide=1.1, face=3)
tc.STYLES["reveler2"] = dict(body=(60, 110, 70), accent=(240, 226, 200), hat="cap", hatc=(170, 40, 40), size=0.95, wide=1.0, face=5)

_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand
    if prop == "pie":
        d.ellipse([x - 70, y - 30, x + 70, y + 20], fill=(200, 140, 70, 255), outline=tc.INK, width=6)
        d.chord([x - 60, y - 60, x + 60, y + 0], 180, 360, fill=(226, 170, 90, 255), outline=tc.INK, width=6)
        for k in (-30, 0, 30): d.line([(x + k - 8, y - 46), (x + k + 8, y - 36)], fill=tc.INK, width=4)
    elif prop == "bible":
        d.rectangle([x - 60, y - 80, x + 60, y + 20], fill=(40, 30, 30, 255), outline=tc.INK, width=6)
        d.line([(x, y - 66), (x, y - 10)], fill=(220, 190, 90, 255), width=8)
        d.line([(x - 22, y - 48), (x + 22, y - 48)], fill=(220, 190, 90, 255), width=8)
    elif prop == "tankard":
        d.rectangle([x - 34, y - 80, x + 34, y + 10], fill=(150, 150, 160, 255), outline=tc.INK, width=6)
        d.arc([x + 18, y - 64, x + 64, y - 10], 270, 90, fill=tc.INK, width=10)
        d.ellipse([x - 40, y - 98, x + 40, y - 70], fill=(250, 246, 236, 255), outline=tc.INK, width=5)
    elif prop == "hammer":
        d.line([(x, y + 10), (x + 40, y - 90)], fill=(120, 80, 40, 255), width=14)
        d.rectangle([x + 10, y - 120, x + 80, y - 86], fill=(90, 90, 100, 255), outline=tc.INK, width=5)
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
PW, PH = Image.open(BG["town"]).size
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
def font(s): return ImageFont.truetype(SERIF_B, s)
INKT = (20, 16, 26)
def txt(d, xy, s, size, fill=(255, 248, 230)): d.text(xy, s, font=font(size), fill=fill, anchor="mm", stroke_width=max(4, size // 9), stroke_fill=INKT)
def pop(t, t0, dur=0.25):
    p = max(0.0, min(1.0, (t - t0) / dur)); return 1 - (1 - p) ** 3

def notice(t, cx=.33, cy=.38, stamp_t=None, fine_t=None, show_t=-1):
    """law notice nailed on a post (left of frame)"""
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if t < show_t: return im
    x, y = cx * PW, cy * PH; w, h = .27 * PW, .15 * PH
    d.rectangle([x - 22, y - h * .4, x + 22, y + h * 1.6], fill=(110, 76, 44, 255), outline=INKT, width=6)
    d.polygon([(x - w / 2, y - h / 2 - 6), (x + w / 2, y - h / 2 + 6), (x + w / 2 - 6, y + h / 2), (x - w / 2 + 4, y + h / 2 - 4)],
              fill=(240, 228, 196, 255), outline=INKT, width=6)
    d.text((x, y - h * .26), "BY ORDER OF THE COURT", font=font(22), fill=INKT, anchor="mm")
    d.text((x, y - h * .02), "NO CHRISTMAS", font=font(44), fill=(150, 20, 20), anchor="mm")
    if fine_t is not None and t >= fine_t:
        s = pop(t, fine_t)
        d.text((x, y + h * .26), "FINE: 5 SHILLINGS", font=font(int(28 + 12 * s)), fill=INKT, anchor="mm")
    if stamp_t is not None and t >= stamp_t:
        s = pop(t, stamp_t); r = 1.6 - .6 * s
        sw, sh = w * .42 * r, h * .22 * r
        st = Image.new("RGBA", (int(sw * 2 + 40), int(sh * 2 + 40)), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([20, 20, sw * 2 + 20, sh * 2 + 20], 14, outline=(30, 120, 40, 255), width=10)
        sd.text((sw + 20, sh + 20), "REPEALED 1681", font=font(int(40 * r)), fill=(30, 120, 40, 255), anchor="mm")
        st = st.rotate(-12, expand=True)
        im.alpha_composite(st, (int(x - st.width / 2), int(y - st.height / 2)))
    return im

def bible_panel(t):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    t0 = W("Bible", 2, lead=0.5)
    if t < t0: return im
    s = pop(t, t0); cx, cy = .58 * PW, .36 * PH; w, h = .32 * PW * s, .13 * PH * s
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24, fill=(250, 244, 226, 240), outline=INKT, width=7)
    if s > .9:
        d.text((cx, cy - h * .2), "DEC 25 IN THE BIBLE?", font=font(34), fill=INKT, anchor="mm")
        txt(d, (cx, cy + h * .2), "NOT FOUND", 56, (240, 70, 60))
    return im

def england(t):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = pop(t, L[3][0] - 0.05)
    d.rounded_rectangle([.30 * PW, .23 * PH, .70 * PW, .30 * PH], 20, fill=(40, 40, 90, int(220 * s)), outline=(250, 240, 200, int(255 * s)), width=7)
    if s > .5: txt(d, (.50 * PW, .265 * PH), "MEANWHILE, ENGLAND", 46)
    # dice tumble in on "gambling"
    tg = W("gambling", 3)
    if t >= tg:
        for k, (fx, fy) in enumerate(((.42, .52), (.50, .54))):
            p = pop(t, tg + k * .08, .4); x = fx * PW; y = (fy - .08 * (1 - p)) * PH; a = 40 * (1 - p) + k * 15
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); r = 34
            pts = [(x + c * dx - s_ * dy, y + s_ * dx + c * dy) for dx, dy in ((-r, -r), (r, -r), (r, r), (-r, r))]
            d.polygon(pts, fill=(250, 248, 240, 255), outline=INKT, width=5)
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=INKT)
    return im

def quote(t):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    t0 = W("festival", 4, lead=0.3)
    if t < t0: return im
    s = pop(t, t0); cx, cy = .50 * PW, .36 * PH; w, h = .60 * PW * s, .13 * PH * s
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 24, fill=(244, 232, 200, 245), outline=INKT, width=7)
    if s > .9:
        d.text((cx, cy - h * .22), "“festivals... superstitiously", font=font(42), fill=INKT, anchor="mm")
        d.text((cx, cy + h * .18), "kept in other countries”", font=font(42), fill=INKT, anchor="mm")
    return im

def counter(t):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    t0, t1 = L[5][0], L[5][1] - 0.2
    p = max(0.0, min(1.0, (t - t0) / max(.1, t1 - t0))); yr = 1659 + round(22 * (1 - (1 - p) ** 2))
    d.rounded_rectangle([.26 * PW, .30 * PH, .74 * PW, .44 * PH], 30, fill=(30, 30, 50, 225), outline=(250, 240, 200, 255), width=8)
    txt(d, (.50 * PW, .35 * PH), str(yr), 120, (255, 236, 150))
    if p >= 1: txt(d, (.50 * PW, .405 * PH), "22 YEARS", 64)
    return im

def crown(t):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    t0 = W("King", 6, lead=0.3)
    if t < t0: return im
    s = pop(t, t0, .35); cx, cy = .64 * PW, (.31 - .03 * (1 - s)) * PH; r = 100 * s
    d.polygon([(cx - r, cy + r * .5), (cx - r, cy - r * .3), (cx - r * .5, cy + r * .1), (cx, cy - r * .55), (cx + r * .5, cy + r * .1),
               (cx + r, cy - r * .3), (cx + r, cy + r * .5)], fill=(250, 200, 60, 255), outline=INKT, width=7)
    for k in (-1, 0, 1): d.ellipse([cx + k * r * .5 - 14, cy + r * .2 - 14, cx + k * r * .5 + 14, cy + r * .2 + 14], fill=(200, 40, 50, 255), outline=INKT, width=4)
    tc_ = W("charter", 6, lead=0.2)
    if t >= tc_:
        q = pop(t, tc_); x, y = .64 * PW, .44 * PH; w = .24 * PW * q; h = .06 * PH * q
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 16, fill=(244, 232, 200, 255), outline=INKT, width=6)
        if q > .9:
            d.text((x, y), "CHARTER", font=font(46), fill=INKT, anchor="mm")
            # shake + red X threat
            d.line([(x - w * .45, y - h * .45), (x + w * .45, y + h * .45)], fill=(220, 40, 40, 200), width=10)
            d.line([(x - w * .45, y + h * .45), (x + w * .45, y - h * .45)], fill=(220, 40, 40, 200), width=10)
    return im

def holiday(t):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    t0 = W("national", 7, lead=0.3)
    if t >= t0:
        s = pop(t, t0, .35); y = (.34 - .1 * (1 - s)) * PH
        d.rounded_rectangle([.24 * PW, y - .055 * PH, .76 * PW, y + .055 * PH], 24, fill=(160, 30, 40, 235), outline=(255, 236, 160, 255), width=8)
        txt(d, (.50 * PW, y - .018 * PH), "NATIONAL HOLIDAY", 54, (255, 246, 220))
        if t >= W("1870", 7, lead=0.2): txt(d, (.50 * PW, y + .03 * PH), "1870", 66, (255, 226, 120))
    rnd = random.Random(int(t * 8))
    if t >= t0:   # light snowfall sparkle
        for _ in range(14):
            x, y = rnd.uniform(.05, .95) * PW, rnd.uniform(.08, .6) * PH; d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255, 200))
    return im

KEYS = ["1659", "illegal", "five", "shillings", "work", "Puritans", "Bible", "drinking", "gambling", "gangs", "food", "festival",
        "superstitiously", "twenty-two", "King", "charter", "1681", "dropped", "national", "holiday", "1870"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("illegal", 0), "\U0001F6AB", 1.2, .89, .70), (W("shillings", 1), "\U0001FA99", 1.2, .89, .70),
    (W("drinking", 3), "\U0001F37A", 1.0, .11, .70), (W("food", 3), "\U0001F357", 1.1, .89, .70),
    (W("twenty-two", 5), "⏳", 1.1, .11, .70), (W("dropped", 6), "✅", 1.1, .11, .70),
    (W("holiday", 7), "\U0001F384", 1.3, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d
S = lambda i: L[i][0] - 0.05
SHOTS = [
 # 1. hook: magistrate already hammering the notice; baker with a pie freezes
 dict(t0=0, t1=S(2), set="town", insert=lambda t: notice(t, fine_t=W("five", 1)),
      cam=[(0, .47, .52, .64), (S(1), .47, .52, .62), (S(2), .47, .52, .60)],
      chars=[C("magistrate", .50, .88, .44, poses=[(0, "point"), (W("illegal", 0), "proud"), (W("Feasting", 1), "point")], seed=2),
             C("baker", .70, .90, .40, poses=[(0, "shock"), (W("work", 1), "sad")], prop=[(0, "pie")], dir=-1, seed=4)]),
 # 2. "You see": the minister's Bible has no Dec 25
 dict(t0=S(2), t1=S(3), set="hall", insert=bible_panel,
      cam=[(S(2), .45, .56, .64), (S(3), .45, .56, .62)],
      chars=[C("minister", .34, .88, .46, poses=[(0, "talk"), (W("Bible", 2), "shrug")], prop=[(0, "bible")], talk=[(L[2][0], L[2][1])], seed=1)]),
 # 3. England: revelers go door to door demanding food and drink
 dict(t0=S(3), t1=S(4), set="town", insert=england,
      cam=[(S(3), .50, .50, .64), (S(4), .52, .50, .60)],
      chars=[C("reveler", .30, .88, .44, walk=[(S(3), S(3) + 1.0, -.10, .30)], poses=[(0, "laugh"), (W("gangs", 3), "point")], prop=[(0, "tankard")], seed=3),
             C("reveler2", .52, .89, .42, walk=[(S(3), S(3) + 1.1, -.18, .52)], poses=[(0, "laugh"), (W("demanding", 3), "give")], prop=[(0, "glass")], seed=5),
             C("goodwife", .80, .90, .40, poses=[(0, "idle"), (W("demanding", 3), "shock")], dir=-1, seed=6)]),
 # 4. the law's own words
 dict(t0=S(4), t1=S(5), set="hall", insert=quote,
      cam=[(S(4), .50, .56, .66), (S(5), .50, .56, .62)],
      chars=[C("magistrate", .50, .90, .46, poses=[(0, "talk"), (W("superstitiously", 4), "point")], prop=[(0, "paper")], talk=[(L[4][0], L[4][1])], seed=2)]),
 # 5. the ban lasts 22 years
 dict(t0=S(5), t1=S(6), set="town", insert=counter,
      cam=[(S(5), .50, .56, .62), (S(6), .50, .56, .60)],
      chars=[C("baker", .36, .85, .40, poses=[(0, "sad")], seed=4), C("goodwife", .66, .85, .40, poses=[(0, "sad")], dir=-1, seed=6)]),
 # 6. the King threatens the charter; the law is dropped
 dict(t0=S(6), t1=S(7), set="hall", insert=lambda t: Image.alpha_composite(notice(t, cx=.32, cy=.42, stamp_t=W("dropped", 6, lead=0.25), fine_t=0), crown(t)),
      cam=[(S(6), .48, .56, .68), (S(7), .48, .56, .66)],
      chars=[C("magistrate", .40, .90, .44, poses=[(0, "idle"), (W("threatened", 6), "shock"), (W("dropped", 6), "shrug")], seed=2)]),
 # 7. payoff: America's holiday only in 1870
 dict(t0=S(7), t1=END + 1, set="town", insert=holiday,
      cam=[(S(7), .50, .56, .64), (END, .50, .56, .60)],
      chars=[C("baker", .36, .85, .40, walk=[(S(7), S(7) + 1.0, -.12, .36)], poses=[(0, "idle"), (W("national", 7), "laugh")], prop=[(0, "pie")], seed=4),
             C("goodwife", .66, .85, .40, walk=[(S(7), S(7) + 1.1, 1.12, .66)], poses=[(0, "idle"), (W("holiday", 7), "laugh")], dir=-1, seed=6)]),
]
