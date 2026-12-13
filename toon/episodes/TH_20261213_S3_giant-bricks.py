"""TH_20261213_S3 - "The Giant Bricks That Dodged a Tax" (British brick tax, 1784). cartoon_v2 (tools/cartoon).
The brickmaker (Joseph Wilkes of Measham, "Wilkes' gobs") is not named on screen or in the voice. Script: TH_20261213_S3_giant-bricks_script.py.
Plates: photos/TT_20261213_3/brickyard.jpg (Canva AI) + photos/TT_20261212_2/inspect.jpg (Canva AI, reused). Inserts are code-drawn.
Run from the repo root:  WORK=/tmp/bt python3 tools/cartoon/toonshort.py toon/episodes/TH_20261213_S3_giant-bricks.py OUT.mp4"""
import json, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/bt")
FPS = 24
BG = {"yard": f"{ROOT}/photos/TT_20261213_3/brickyard.jpg", "chamber": f"{ROOT}/photos/TT_20261212_2/inspect.jpg"}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "yard":    dict(light=-130, key=(255, 214, 160), amb=(0.92, 0.80, 0.70), dof=1.2),
    "chamber": dict(light=150, key=(255, 222, 170), amb=(0.70, 0.66, 0.66), dof=1.3, shadow_col=(30, 22, 20)),
}
LOOK = "3d"
# cast (code-drawn, no real likenesses)
tc.STYLES["maker"] = dict(body=(150, 70, 44), accent=(236, 214, 170), hat="cap", hatc=(84, 62, 46), size=0.96, wide=1.2, face=3, apron=True)
tc.STYLES["neighbour"] = dict(body=(86, 112, 64), accent=(240, 230, 210), hat="tricorn", hatc=(50, 44, 40), size=0.92, wide=1.1, face=1)
tc.STYLES["official"] = dict(body=(40, 52, 96), accent=(236, 228, 210), hat="tricorn", hatc=(30, 28, 36), size=1.0, wide=1.05, face=2)
tc.STYLES["excise"] = dict(body=(70, 70, 82), accent=(196, 170, 96), hat="tricorn", hatc=(36, 36, 44), size=1.0, wide=1.15, face=8)

BRICK = (178, 74, 46, 255); BRICK2 = (150, 60, 38, 255); GIANT = (214, 120, 60, 255)
def brick(d, x0, y0, w, h, col=BRICK, ow=5, oc=None):
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 6, fill=col, outline=oc or tc.INK, width=ow)
    d.line([(x0 + 8, y0 + 8), (x0 + w * .45, y0 + 8)], fill=(255, 210, 170, 200), width=4)

_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "bigbrick":
        brick(d, x - 95, y - 62, 190, 66, GIANT, 7)
    elif prop == "brick":
        brick(d, x - 48, y - 40, 96, 36, BRICK, 6)
    elif prop == "tally":
        d.rounded_rectangle([x - 60, y - 110, x + 60, y + 20], 8, fill=(236, 228, 206, 255), outline=tc.INK, width=6)
        for k in range(4): d.line([(x - 40 + k * 18, y - 85), (x - 40 + k * 18, y - 20)], fill=tc.INK, width=6)
        d.line([(x - 50, y - 30), (x + 30, y - 80)], fill=tc.INK, width=6)
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
def plate_size(k): return Image.open(BG[k]).size
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
def font(s): return ImageFont.truetype(SERIF_B, s)
CREAM = (255, 248, 230); INKT = (20, 16, 26)
def txt(d, xy, s, size, fill=CREAM, anchor="mm"): d.text(xy, s, font=font(size), fill=fill, anchor=anchor, stroke_width=max(4, size // 9), stroke_fill=INKT)

def panel(Wp, y0, y1, a=150):
    im = Image.new("RGBA", (Wp, plate_size("yard")[1]), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([170, y0, Wp - 170, y1], 46, fill=(60, 40, 30, 215), outline=(240, 210, 150, 255), width=10)
    return im, d

_C = {}
def memo(key, fn):
    if key not in _C: _C[key] = fn()
    return _C[key]

def tax_notice(t):
    """INSERT (chamber): the 1784 duty - 2s 6d per thousand bricks; lines land on their spoken words."""
    n = sum(t >= W(w, 3) for w in ("taxed", "Two"))
    def mk():
        Wp, Hp = plate_size("chamber"); im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if n == 0: return im
        d.rounded_rectangle([230, 700, Wp - 230, 1360], 30, fill=(238, 226, 196, 250), outline=INKT, width=10)
        d.text((Wp / 2, 820), "BRICK TAX", font=font(110), fill=(120, 30, 24), anchor="mm")
        d.text((Wp / 2, 940), "1784", font=font(84), fill=INKT, anchor="mm")
        if n >= 2:
            d.text((Wp / 2, 1100), "2s 6d", font=font(120), fill=(120, 30, 24), anchor="mm")
            d.text((Wp / 2, 1240), "per 1,000 bricks", font=font(64), fill=INKT, anchor="mm")
        return im
    return memo(("tax", n), mk)

def mould(t):
    """INSERT (yard): a wooden brick mould branded EXCISE, shown from 'stamped'."""
    on = t >= W("stamped", 4, lead=0.05)
    def mk():
        Wp, Hp = plate_size("yard"); im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
        if not on: return im
        im, d = panel(Wp, 740, 1360)
        d.rectangle([330, 880, Wp - 330, 1220], fill=(150, 104, 60, 255), outline=INKT, width=10)
        d.rectangle([380, 930, Wp - 380, 1170], fill=(110, 70, 40, 255), outline=INKT, width=8)
        txt(d, (Wp / 2, 1050), "EXCISE", 120, (240, 200, 120))
        return im
    return memo(("mould", on), mk)

def compare(t):
    """INSERT (yard): normal brick = 1 tax, giant brick = 1 tax, then 'work of two'."""
    n = sum(t >= W(w, l) for w, l in (("counted", 5), ("One", 6), ("work", 6)))
    def mk():
        Wp, Hp = plate_size("yard"); im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
        if n == 0: return im
        im, d = panel(Wp, 700, 1400)
        brick(d, 290, 830, 230, 86); txt(d, (405, 1000), "1 BRICK", 72); txt(d, (405, 1090), "= 1 tax", 72, (255, 214, 90))
        if n >= 2:
            brick(d, 630, 800, 440, 140, GIANT, 8); txt(d, (850, 1000), "1 GIANT", 72); txt(d, (850, 1090), "= 1 tax", 72, (255, 214, 90))
        if n >= 3:
            d.line([(850, 805), (850, 935)], fill=(80, 30, 20, 255), width=6)
            txt(d, (Wp / 2, 1260), "work of TWO", 96, (255, 214, 90))
        return im
    return memo(("cmp", n), mk)

def rule(t):
    """INSERT (chamber): 10 x 5 x 3 in limit, then DOUBLE."""
    n = sum(t >= W(w, 7) for w, in (("ten",), ("double.",)))
    def mk():
        Wp, Hp = plate_size("chamber"); im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if n == 0: return im
        d.rounded_rectangle([230, 700, Wp - 230, 1360], 30, fill=(238, 226, 196, 250), outline=INKT, width=10)
        d.text((Wp / 2, 820), "OVER", font=font(80), fill=INKT, anchor="mm")
        d.text((Wp / 2, 960), '10 × 5 × 3 in', font=font(100), fill=(120, 30, 24), anchor="mm")
        if n >= 2:
            d.rounded_rectangle([330, 1080, Wp - 330, 1270], 20, outline=(170, 24, 24, 255), width=14)
            d.text((Wp / 2, 1175), "DOUBLE TAX", font=font(96), fill=(170, 24, 24), anchor="mm")
        return im
    return memo(("rule", n), mk)

def wall(t):
    """INSERT (yard, payoff): an old brick wall - normal courses with double-size bricks laid among them, glinting."""
    def mk():
        Wp, Hp = plate_size("yard"); im = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        y0, y1 = 300, 1700
        d.rectangle([0, y0 - 20, Wp, y1], fill=(110, 96, 84, 255))
        bw, bh, g = 150, 54, 10; row = 0; y = y0
        while y < y1:
            off = (bw // 2) if row % 2 else 0; x = -off
            giant_row = row in (9, 10, 11)
            while x < Wp:
                if giant_row:
                    brick(d, x, y, 2 * bw, int(bh * 1.6), GIANT, 9, (255, 214, 90, 255)); x += 2 * bw + g
                else:
                    brick(d, x, y, bw, bh, BRICK if (x // bw + row) % 4 else BRICK2, 4); x += bw + g
            y += (int(bh * 1.6) if giant_row else bh) + g; row += 1
        d.rectangle([0, y1, Wp, Hp], fill=(120, 100, 70, 255))
        return im
    return memo("wall", mk)

KEYS = ["twice", "normal", "size", "waste", "war", "America", "1784", "taxed", "thousand", "counted", "Excise", "size",
        "giant", "two", "Parliament", "double", "stopped", "walls", "today"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("twice", 0), "\U0001F9F1", 1.3, .89, .70), (W("waste.", 1), "\U0001F644", 1.2, .11, .70),
    (W("war", 2), "⚔️", 1.2, .89, .70), (W("thousand.", 3), "\U0001F4B7", 1.2, .11, .70),
    (W("counted", 4), "\U0001F440", 1.2, .89, .70), (W("size.", 5), "\U0001F914", 1.2, .11, .70),
    (W("two.", 6), "\U0001F60E", 1.2, .11, .70), (W("double.", 7), "\U0001F621", 1.2, .11, .70),
    (W("today.", 8), "\U0001F3E0", 1.4, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d
S = lambda i: L[i][0] - 0.05
SHOTS = [
 # 1. hook: the brickmaker hoists a double-size brick; a neighbour scoffs
 dict(t0=0, t1=S(2), set="yard",
      cam=[(0, .52, .70, .62), (2.4, .50, .71, .60), (S(1), .54, .70, .62), (S(2), .55, .70, .60)],
      chars=[C("maker", .40, .97, .46, poses=[(0, "carry"), (W("normal", 0), "proud")], prop=[(0, "bigbrick")], seed=3),
             C("neighbour", .70, .97, .42, poses=[(0, "shock"), (W("Twice", 1), "talk"), (W("waste.", 1), "laugh")], talk=[(L[1][0], L[1][1])], dir=-1, seed=1)]),
 # 2. "You see": the treasury needs money for the war
 dict(t0=S(2), t1=S(3), set="chamber",
      cam=[(S(2), .50, .70, .64), (S(3), .48, .72, .60)],
      chars=[C("official", .45, .97, .46, poses=[(0, "talk"), (W("money", 2), "shrug"), (W("war", 2), "sad")], talk=[(L[2][0], L[2][1])], seed=4)]),
 # 3. the tax: notice appears, the official writes it into law
 dict(t0=S(3), t1=S(4), set="chamber", insert=tax_notice,
      cam=[(S(3), .50, .62, .80), (S(4), .50, .62, .78)],
      chars=[C("official", .30, .99, .44, poses=[(0, "write"), (W("Two", 3), "point")], prop=[(0, "quill")], seed=4)]),
 # 4. the excise man walks the yard and counts; the mould stamped EXCISE
 dict(t0=S(4), t1=S(5), set="yard", insert=mould,
      cam=[(S(4), .55, .70, .62), (W("row.", 4), .52, .66, .70), (W("stamped", 4, lead=.4), .50, .62, .80), (S(5), .50, .62, .80)],
      chars=[C("excise", .62, .97, .44, walk=[(S(4), S(4) + 1.4, 1.15, .62)], poses=[(0, "idle"), (W("counted", 4), "point"), (W("Each", 4), "write")], prop=[(W("Each", 4), "tally")], dir=-1, seed=8),
             C("maker", .28, .98, .42, poses=[(0, "sad")], seed=3)]),
 # 5. the loophole: per brick, not per size; giant brick does the work of two
 dict(t0=S(5), t1=S(7), set="yard", insert=compare,
      cam=[(S(5), .50, .62, .80), (S(7), .50, .62, .78)],
      chars=[C("maker", .38, .99, .42, poses=[(0, "idle"), (W("size.", 5), "point"), (W("One", 6), "proud"), (W("two.", 6), "laugh")], prop=[(W("One", 6), "bigbrick")], seed=3),
             C("excise", .76, .99, .40, poses=[(0, "shrug"), (W("two.", 6), "shock")], dir=-1, seed=8)]),
 # 6. Parliament strikes back: size limit, double tax
 dict(t0=S(7), t1=S(8), set="chamber", insert=rule,
      cam=[(S(7), .50, .62, .80), (S(8), .50, .62, .78)],
      chars=[C("official", .70, .99, .44, poses=[(0, "shock"), (W("struck", 7), "point"), (W("double.", 7), "proud")], talk=[(W("Any", 7), L[7][1])], dir=-1, seed=4)]),
 # 7. payoff: the giant bricks are still in the walls
 dict(t0=S(8), t1=END + 1, set="yard", insert=wall,
      cam=[(S(8), .50, .62, .70), (W("ones", 8), .50, .62, .66), (END, .50, .62, .60)],
      chars=[C("maker", .30, .99, .42, poses=[(0, "sad"), (W("But", 8), "proud"), (W("walls", 8), "point")], seed=3),
             C("neighbour", .62, .99, .40, poses=[(0, "idle"), (W("sitting", 8), "shock")], dir=-1, seed=1)]),
]
