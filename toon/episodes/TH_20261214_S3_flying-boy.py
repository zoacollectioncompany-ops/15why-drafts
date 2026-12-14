"""TH_20261214_S3 - "The Silk Cords That Trapped Electricity in a Boy" (Stephen Gray's "Flying Boy", 1730s). cartoon_v2 (tools/cartoon).
Real names are not voiced or shown. Script: TH_20261214_S3_flying-boy_script.py.
Plate: photos/TT_20261214_3/room.jpg (Canva AI, media MAHduzgHUto). Cords, thread, sparks, paper and the diagram are code-drawn inserts.
Run from the repo root:  WORK=/tmp/fb python3 tools/cartoon/toonshort.py toon/episodes/TH_20261214_S3_flying-boy.py OUT.mp4"""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/fb")
FPS = 24
BG = {"room": f"{ROOT}/photos/TT_20261214_3/room.jpg"}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {"room": dict(light=-140, key=(255, 220, 170), amb=(0.86, 0.76, 0.66), dof=1.2, shadow_col=(60, 36, 24))}
LOOK = "3d"
# cast (code-drawn, no real likenesses)
tc.STYLES["sage"] = dict(body=(96, 92, 104), accent=(236, 230, 214), hat="tricorn", hatc=(40, 38, 46), size=1.0, wide=1.05, face=2)
tc.STYLES["boy"] = dict(body=(52, 96, 150), accent=(240, 232, 210), hat="cap", hatc=(70, 56, 44), size=0.8, wide=1.0, face=4)
tc.STYLES["lady"] = dict(body=(150, 70, 110), accent=(246, 232, 210), hat="bonnet", hatc=(236, 222, 196), size=0.9, wide=1.05, face=6)
tc.STYLES["gent"] = dict(body=(70, 110, 70), accent=(236, 226, 200), hat="tophat", hatc=(30, 30, 36), size=1.0, wide=1.1, face=1)

_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand
    if prop == "rod":    # rubbed glass tube
        d.line([(x - 10, y + 10), (x + 150, y - 120)], fill=(30, 22, 26, 255), width=26)
        d.line([(x - 10, y + 10), (x + 150, y - 120)], fill=(210, 236, 250, 255), width=16)
        d.line([(x + 30, y - 22), (x + 120, y - 98)], fill=(255, 255, 255, 255), width=4)
    elif prop == "scraps":
        d.ellipse([x - 70, y - 20, x + 70, y + 14], fill=(170, 130, 70, 255), outline=tc.INK, width=6)
        for k in range(5): d.rectangle([x - 50 + k * 22, y - 22 - (k % 2) * 8, x - 36 + k * 22, y - 10 - (k % 2) * 8], fill=(250, 246, 232, 255), outline=tc.INK, width=2)
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
PW, PH = Image.open(BG["room"]).size
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
def font(s): return ImageFont.truetype(SERIF_B, s)
INKT = (20, 16, 26)
def txt(d, xy, s, size, fill=(255, 248, 230)): d.text(xy, s, font=font(size), fill=fill, anchor="mm", stroke_width=max(4, size // 9), stroke_fill=INKT)

# hanging boy geometry (plate fractions): feet at BY, card height BH
BX, BY, BH = .62, .68, .40
def cords(d):
    top = (BY - BH * 0.56) * PH
    for hx, bx in ((.50, BX - .04), (.66, BX + .04)):
        d.line([(hx * PW, .10 * PH), (bx * PW, top)], fill=(250, 244, 226, 255), width=9)
        d.line([(hx * PW, .10 * PH), (bx * PW, top)], fill=(200, 190, 170, 255), width=3)
def sparks(d, t, n=9, r=0.12):
    rnd = random.Random(int(t * 12))
    cx, cy = BX * PW, (BY - BH * .45) * PH
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(.6, 1.0) * r * PW
        x0, y0 = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.5
        pts = [(x0, y0)]
        for k in range(3): pts.append((pts[-1][0] + rnd.uniform(-22, 22), pts[-1][1] + rnd.uniform(-22, 22)))
        d.line(pts, fill=(255, 236, 110, 255), width=7)
def paper(d, t, t_jump):
    """scraps on the floor tray below the boy; from t_jump they fly up to his face and hands"""
    targets = [(BX - .04, BY - BH * .74), (BX + .03, BY - BH * .70), (BX - .10, BY - BH * .42), (BX + .10, BY - BH * .42), (BX, BY - BH * .62), (BX - .07, BY - BH * .40)]
    for k, (tx, ty) in enumerate(targets):
        sx, sy = BX + (k - 2.5) * .035, BY + .07
        p = 0.0 if t < t_jump else min(1, (t - t_jump - k * 0.05) / 0.35)
        p = max(0.0, p); e = 1 - (1 - p) ** 3
        x = (sx + (tx - sx) * e) * PW; y = (sy + (ty - sy) * e) * PH - math.sin(p * math.pi) * 40
        ang = (k * 37 + p * 200) % 360; w, h = 34, 24
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        pts = [(x + c * dx - s_ * dy, y + s_ * dx + c * dy) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
        d.polygon(pts, fill=(252, 248, 236, 255), outline=INKT, width=4)

def hang(t, spark_from=None, paper_from=None, glow=False):
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cords(d)
    if spark_from is not None and t >= spark_from: sparks(d, t)
    if glow:
        g = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([(BX - .14) * PW, (BY - BH * 1.0) * PH, (BX + .14) * PW, (BY + .02) * PH], fill=(255, 230, 120, 70))
        im.alpha_composite(g)
    if paper_from is not None: paper(d, t, paper_from)
    return im

def thread(t):
    """INSERT: a long thread across the room; a spark runs along it; silk loops light up on 'silk'"""
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = .36 * PH; xs = [.04 * PW, .96 * PW]
    sag = lambda x: y + 60 * math.sin(math.pi * (x - xs[0]) / (xs[1] - xs[0]))
    pts = [(xs[0] + k * (xs[1] - xs[0]) / 40, sag(xs[0] + k * (xs[1] - xs[0]) / 40)) for k in range(41)]
    d.line(pts, fill=(222, 196, 140, 255), width=8)
    silk_on = t >= W("silk.", 4, lead=0.05)
    for fx in (.22, .50, .78):
        x = fx * PW; yy = sag(x)
        d.line([(x, .10 * PH), (x, yy)], fill=(250, 246, 236, 255) if not silk_on else (255, 230, 110, 255), width=7 if not silk_on else 12)
    if silk_on:
        for fx in (.22, .50, .78): txt(d, (fx * PW, .24 * PH), "SILK", 64, (255, 230, 110))
    t0 = W("Electricity", 3)
    if t >= t0:
        p = ((t - t0) / 1.6) % 1.0; x = xs[0] + p * (xs[1] - xs[0]); yy = sag(x)
        d.ellipse([x - 26, yy - 26, x + 26, yy + 26], fill=(255, 240, 140, 255)); sparks_at(d, x, yy, t)
    return im
def sparks_at(d, x, y, t):
    rnd = random.Random(int(t * 12))
    for _ in range(5):
        a = rnd.uniform(0, 2 * math.pi); pts = [(x, y)]
        for k in range(3): pts.append((pts[-1][0] + math.cos(a) * 22 + rnd.uniform(-10, 10), pts[-1][1] + math.sin(a) * 22 + rnd.uniform(-10, 10)))
        d.line(pts, fill=(255, 236, 110, 255), width=6)

def diagram(t):
    """INSERT: body carries / silk stops - on 'body' and 'Silk'; boy glows (charge trapped)"""
    im = hang(t, spark_from=0, paper_from=-10, glow=t >= W("trapped", 8, lead=0.2)); d = ImageDraw.Draw(im)
    if t >= W("body", 8):
        d.rounded_rectangle([.17 * PW, .15 * PH, .49 * PW, .24 * PH], 30, fill=(40, 60, 40, 220), outline=(170, 240, 150, 255), width=8)
        txt(d, (.33 * PW, .195 * PH), "BODY: YES", 56, (190, 255, 170))
    if t >= W("Silk", 8):
        d.rounded_rectangle([.51 * PW, .15 * PH, .83 * PW, .24 * PH], 30, fill=(70, 30, 30, 220), outline=(255, 150, 140, 255), width=8)
        txt(d, (.67 * PW, .195 * PH), "SILK: NO", 56, (255, 190, 180))
    return im

KEYS = ["schoolboy", "ceiling", "silk", "dangled", "punishment", "charity", "poor", "strange", "Electricity", "hundreds", "silk",
        "charged", "feet", "paper", "jumped", "face", "hands", "body", "Silk", "trapped", "crowds", "Flying", "Boy"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("ceiling", 0), "\U0001FA62", 1.2, .11, .70), (W("punishment.", 1), "\U0001F628", 1.2, .89, .70),
    (W("charity,", 2), "\U0001FA99", 1.2, .89, .70), (W("Electricity", 3), "⚡", 1.3, .89, .70),
    (W("charged", 5), "⚡", 1.1, .89, .70), (W("jumped", 7), "\U0001F4C4", 1.2, .89, .70),
    (W("trapped", 8), "\U0001F512", 1.2, .11, .70), (W("crowds.", 9), "\U0001F44F", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d
S = lambda i: L[i][0] - 0.05
BOY = lambda **k: C("boy", BX, BY, BH, **k)
SHOTS = [
 # 1. hook: the boy already hangs from silk cords; the old man ties off a cord
 dict(t0=0, t1=S(2), set="room", insert=lambda t: hang(t),
      cam=[(0, .52, .50, .64), (2.6, .53, .50, .62), (S(1), .55, .50, .60), (S(2), .55, .50, .58)],
      chars=[BOY(poses=[(0, "shock"), (W("dangled", 1), "sad")], seed=4),
             C("sage", .36, .88, .46, poses=[(0, "point"), (W("silk", 0), "proud"), (W("punishment.", 1), "shrug")], seed=2)]),
 # 2. "You see": the old man is a charity pensioner (window side of the room)
 dict(t0=S(2), t1=S(3), set="room",
      cam=[(S(2), .30, .52, .62), (S(3), .28, .54, .58)],
      chars=[C("sage", .30, .84, .46, poses=[(0, "sad"), (W("London", 2), "shrug")], talk=[(L[2][0], L[2][1])], seed=2)]),
 # 3. the thread trick, and only on silk
 dict(t0=S(3), t1=S(5), set="room", insert=thread,
      cam=[(S(3), .50, .48, .80), (S(4), .50, .48, .78), (S(5), .50, .48, .76)],
      chars=[C("sage", .30, .86, .42, poses=[(0, "idle"), (W("Electricity", 3), "point"), (W("silk.", 4), "proud")], seed=2)]),
 # 4. he charges the boy at his feet, then offers the paper scraps
 dict(t0=S(5), t1=S(7), set="room", insert=lambda t: hang(t, spark_from=W("charged", 5), paper_from=1e9),
      cam=[(S(5), .54, .52, .64), (W("charged", 5), .55, .52, .62), (S(7), .56, .50, .60)],
      chars=[BOY(poses=[(0, "idle"), (W("charged", 5), "shock")], seed=4),
             C("sage", .40, .90, .46, poses=[(0, "give"), (W("Then", 6), "give")], prop=[(0, "rod"), (W("Then", 6), "scraps")], seed=2)]),
 # 5. the paper jumps up to his face and hands
 dict(t0=S(7), t1=S(8), set="room", insert=lambda t: hang(t, spark_from=0, paper_from=W("jumped", 7)),
      cam=[(S(7), .57, .50, .60), (S(8), .58, .48, .54)],
      chars=[BOY(poses=[(0, "shock"), (W("stuck", 7), "laugh")], seed=4),
             C("sage", .38, .90, .46, poses=[(0, "shock"), (W("hands.", 7), "laugh")], seed=2)]),
 # 6. reveal: body carries, silk doesn't, the charge is trapped
 dict(t0=S(8), t1=S(9), set="room", insert=diagram,
      cam=[(S(8), .50, .46, .74), (S(9), .50, .46, .72)],
      chars=[BOY(poses=[(0, "laugh")], seed=4), C("sage", .30, .86, .44, poses=[(0, "talk"), (W("trapped", 8), "point")], seed=2)]),
 # 7. payoff: crowds come to see the Flying Boy
 dict(t0=S(9), t1=END + 1, set="room", insert=lambda t: hang(t, spark_from=0, paper_from=-10),
      cam=[(S(9), .55, .52, .68), (END, .56, .51, .64)],
      chars=[BOY(poses=[(0, "laugh"), (W("Flying", 9), "proud")], seed=4),
             C("lady", .34, .90, .40, walk=[(S(9), S(9) + 1.0, -.12, .34)], poses=[(0, "idle"), (W("crowds.", 9), "shock")], seed=6),
             C("gent", .82, .90, .42, walk=[(S(9), S(9) + 1.1, 1.12, .82)], poses=[(0, "idle"), (W("Flying", 9), "laugh")], dir=-1, seed=7)]),
]
