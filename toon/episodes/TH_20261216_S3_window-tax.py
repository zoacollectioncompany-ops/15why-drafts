"""TH_20261216_S3 - "They Bricked Up Their Own Windows to Dodge a Tax" (England's window tax, 1696-1851). cartoon_v2 (tools/cartoon).
Real names are not voiced or shown. Script: TH_20261216_S3_window-tax_script.py.
Plates: photos/TT_20261216_3/street.jpg (Canva AI, media MAHd68X13MM) and room.jpg (Canva AI, media MAHduzgHUto, reused).
Bricks, darkness, window counter, tax bill, germs, pamphlet and the 1851 cards are code-drawn inserts.
Run from the repo root:  WORK=/tmp/wt python3 tools/cartoon/toonshort.py toon/episodes/TH_20261216_S3_window-tax.py OUT.mp4"""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/wt")
FPS = 24
BG = {"street": f"{ROOT}/photos/TT_20261216_3/street.jpg", "room": f"{ROOT}/photos/TT_20261216_3/room.jpg"}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {"street": dict(light=-120, key=(255, 214, 170), amb=(0.86, 0.80, 0.80), dof=1.2, shadow_col=(70, 50, 40)),
        "room": dict(light=-140, key=(255, 220, 170), amb=(0.86, 0.76, 0.66), dof=1.2, shadow_col=(60, 36, 24))}
LOOK = "3d"
# cast (code-drawn, no real likenesses)
tc.STYLES["owner"] = dict(body=(120, 84, 60), accent=(240, 230, 210), hat="tricorn", hatc=(40, 34, 30), size=1.0, wide=1.08, face=2)
tc.STYLES["landlord"] = dict(body=(110, 50, 110), accent=(246, 236, 220), hat="tophat", hatc=(30, 26, 34), size=1.0, wide=1.15, face=1)
tc.STYLES["tenant"] = dict(body=(90, 110, 130), accent=(230, 224, 210), hat="cap", hatc=(90, 80, 70), size=0.9, wide=1.0, face=4)
tc.STYLES["collector"] = dict(body=(40, 60, 110), accent=(240, 236, 220), hat="tricorn", hatc=(24, 30, 50), size=1.0, wide=1.05, face=3)
tc.STYLES["builder"] = dict(body=(190, 110, 50), accent=(240, 230, 210), hat="cap", hatc=(120, 70, 40), size=0.95, wide=1.1, face=5)
tc.STYLES["doctor"] = dict(body=(36, 34, 40), accent=(250, 250, 244), hat="tophat", hatc=(24, 22, 28), size=1.0, wide=1.0, face=6)

_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand
    if prop == "brick":
        d.rectangle([x - 46, y - 40, x + 46, y + 4], fill=(176, 82, 56, 255), outline=tc.INK, width=6)
        d.line([(x - 40, y - 30), (x + 30, y - 30)], fill=(214, 120, 90, 255), width=5)
    elif prop == "ledger":
        d.rectangle([x - 60, y - 90, x + 60, y + 10], fill=(70, 50, 40, 255), outline=tc.INK, width=6)
        d.rectangle([x - 50, y - 80, x + 50, y], fill=(240, 230, 204, 255), outline=tc.INK, width=3)
        for k in range(4): d.line([(x - 40, y - 66 + k * 18), (x + 40, y - 66 + k * 18)], fill=(90, 80, 70, 255), width=4)
    elif prop == "bag":
        d.rounded_rectangle([x - 50, y - 30, x + 50, y + 40], 12, fill=(60, 40, 30, 255), outline=tc.INK, width=6)
        d.arc([x - 30, y - 60, x + 30, y - 10], 180, 360, fill=tc.INK, width=8)
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
PW, PH = Image.open(BG["street"]).size
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
def font(s): return ImageFont.truetype(SERIF_B, s)
INKT = (20, 16, 26)
def txt(d, xy, s, size, fill=(255, 248, 230)): d.text(xy, s, font=font(size), fill=fill, anchor="mm", stroke_width=max(4, size // 9), stroke_fill=INKT)
def pop(t, t0, dur=0.25):
    p = max(0.0, min(1.0, (t - t0) / dur)); return 1 - (1 - p) ** 3
def blank(): return Image.new("RGBA", (PW, PH), (0, 0, 0, 0))

# window boxes (plate fractions x0, y0, x1, y1)
ST_WIN = {"g1": (.225, .555, .335, .690), "g2": (.620, .555, .720, .690),
          "m1": (.240, .330, .350, .440), "m2": (.440, .340, .540, .440), "m3": (.620, .350, .720, .450),
          "t1": (.250, .200, .350, .280), "t2": (.440, .210, .540, .285), "t3": (.620, .220, .710, .290)}
RM_WIN = {"L": (.000, .080, .190, .520), "R": (.320, .170, .440, .510)}

def bricks(d, box, p):
    """fill a window box with brick courses from the bottom up to fraction p"""
    if p <= 0: return
    x0, y0, x1, y1 = box[0] * PW, box[1] * PH, box[2] * PW, box[3] * PH
    bh = 26; rows = int((y1 - y0) / bh) + 1; n = int(rows * min(1.0, p) + 0.999)
    for r in range(n):
        yb = y1 - (r + 1) * bh; yt = max(y0, yb); off = 0 if r % 2 == 0 else 32
        if y1 - r * bh > yt: d.rectangle([x0, yt, x1, y1 - r * bh], fill=(150, 70, 50, 255))
        xx = x0 - off
        while xx < x1:
            bx0, bx1, by0, by1 = max(x0, xx + 3), min(x1, xx + 61), yt + 3, y1 - r * bh - 3
            if bx1 > bx0 + 4 and by1 > by0 + 4: d.rectangle([bx0, by0, bx1, by1], fill=(178, 86, 60, 255), outline=(110, 50, 36, 255), width=3)
            xx += 64
    d.rectangle([x0, y0, x1, y1], outline=INKT, width=5) if p >= 1 else None
def brick_at(t, t0, dur=0.9): return max(0.0, min(1.0, (t - t0) / dur))
def dark(im, a):
    if a <= 0: return
    im.alpha_composite(Image.new("RGBA", (PW, PH), (12, 10, 20, int(255 * a))))

def hook(t):          # ground-floor window bricked up while the owner works
    im = blank(); d = ImageDraw.Draw(im)
    bricks(d, ST_WIN["g1"], 0.45 + 0.55 * brick_at(t, 0.0, 2.6))
    return im

def landlord_room(t):  # right window bricked, the room goes dark
    im = blank(); d = ImageDraw.Draw(im)
    pR = brick_at(t, W("Landlords", 1), 1.4); pL = brick_at(t, W("leaving", 1), 1.0)
    bricks(d, RM_WIN["R"], pR); bricks(d, RM_WIN["L"], pL)
    dark(im, 0.62 * pL)
    return im

def counting(t):       # 1696: the collector counts the windows
    im = blank(); d = ImageDraw.Draw(im)
    bricks(d, ST_WIN["g1"], 1.0)
    t0 = W("1696", 2, lead=0.2)
    s = pop(t, t0)
    if t >= t0:
        d.rounded_rectangle([.38 * PW, .155 * PH, .62 * PW, .215 * PH], 22, fill=(30, 30, 50, int(230 * s)), outline=(250, 240, 200, 255), width=7)
        txt(d, (.50 * PW, .185 * PH), "1696", 84, (255, 236, 150))
    order = ["t1", "t2", "t3", "m1", "m2", "m3", "g2"]
    tc0 = W("taxed", 2, lead=0.2)
    for k, key in enumerate(order):
        tk = tc0 + k * 0.22
        if t >= tk:
            x0, y0, x1, y1 = ST_WIN[key]; cx, cy = (x0 + x1) / 2 * PW, (y0 + y1) / 2 * PH; r = 44 * pop(t, tk, .15)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 210, 60, 255), outline=INKT, width=6)
            if r > 30: d.text((cx, cy), str(k + 1), font=font(56), fill=INKT, anchor="mm")
    return im

def bill(t):           # more windows = bigger bill
    im = counting(t); d = ImageDraw.Draw(im)
    t0 = W("bigger", 3, lead=0.25)
    if t >= t0:
        s = pop(t, t0, .35); x0, x1 = .30 * PW, .70 * PW; y1 = .52 * PH; h = .11 * PH * s
        d.rounded_rectangle([x0, y1 - h, x1, y1], 18, fill=(244, 232, 200, 250), outline=INKT, width=7)
        if s > .9:
            d.text(((x0 + x1) / 2, y1 - h + 50), "WINDOW TAX BILL", font=font(46), fill=INKT, anchor="mm")
            n = 2 + int(5 * pop(t, W("rich", 3), .8))
            for k in range(n): d.ellipse([x0 + 40 + k * 62, y1 - 70, x0 + 92 + k * 62, y1 - 18], fill=(250, 200, 60, 255), outline=INKT, width=5)
    return im

def saving(t):         # windows bricked one by one; builder with fewer windows
    im = blank(); d = ImageDraw.Draw(im)
    bricks(d, ST_WIN["g1"], 1.0)
    seq = [("m1", W("every", 4)), ("t1", W("saved", 4)), ("m3", W("money", 4)), ("t3", W("Some", 4)), ("g2", W("fewer", 4))]
    for key, tk in seq: bricks(d, ST_WIN[key], brick_at(t, tk, 0.6))
    return im

def germs(t):          # dark airless room, disease spreads
    im = blank(); d = ImageDraw.Draw(im)
    bricks(d, RM_WIN["R"], 1); bricks(d, RM_WIN["L"], 1); dark(im, 0.66)
    d = ImageDraw.Draw(im); rnd = random.Random(7)
    t0 = W("diseases", 5, lead=0.2)
    for k in range(9):
        tk = t0 + k * 0.12
        if t < tk: continue
        s = pop(t, tk, .2); x = rnd.uniform(.12, .80) * PW + 20 * math.sin(t * 2 + k); y = rnd.uniform(.30, .55) * PH + 16 * math.cos(t * 2.4 + k)
        r = (34 + rnd.uniform(0, 18)) * s
        d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 200, 90, 220), outline=INKT, width=5)
        for a in range(0, 360, 60):
            ax, ay = x + math.cos(math.radians(a)) * r * 1.3, y + math.sin(math.radians(a)) * r * 1.3
            d.line([(x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r), (ax, ay)], fill=INKT, width=5)
    for word, xx in (("typhus", .34), ("cholera", .64)):
        tk = W(word, 5, lead=0.1)
        if t >= tk:
            s = pop(t, tk); d.rounded_rectangle([(xx - .13) * PW, .20 * PH, (xx + .13) * PW, .26 * PH], 18, fill=(40, 80, 40, int(230 * s)), outline=(180, 255, 160, 255), width=6)
            txt(d, (xx * PW, .23 * PH), word.upper(), 50, (200, 255, 180))
    return im

def doctors(t):        # doctors + a famous novelist against the tax
    im = blank(); d = ImageDraw.Draw(im)
    bricks(d, RM_WIN["R"], 1); bricks(d, RM_WIN["L"], 1); dark(im, 0.58)
    d = ImageDraw.Draw(im)
    t0 = W("lack", 6, lead=0.2)
    if t >= t0:
        s = pop(t, t0); d.rounded_rectangle([.26 * PW, .27 * PH, .74 * PW, .34 * PH], 22, fill=(30, 30, 50, int(230 * s)), outline=(250, 240, 200, 255), width=7)
        txt(d, (.50 * PW, .305 * PH), "NO LIGHT = SICK", 62, (255, 236, 150))
    t1 = W("novelist", 6, lead=0.3)
    if t >= t1:
        s = pop(t, t1, .35); cx, cy = .64 * PW, .40 * PH; w, h = .26 * PW * s, .11 * PH * s
        d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(244, 236, 214, 255), outline=INKT, width=6)
        if s > .9:
            d.text((cx, cy - h * .25), "AGAINST THE", font=font(40), fill=INKT, anchor="mm")
            d.text((cx, cy + h * .15), "WINDOW TAX", font=font(50), fill=(150, 20, 20), anchor="mm")
    return im

def scrapped(t):       # 1851: bricks out, light and air
    im = blank(); d = ImageDraw.Draw(im)
    t0 = W("scrapped", 7, lead=0.1)
    for k, key in enumerate(["g1", "m1", "t1", "m3", "t3", "g2"]):
        p = 1.0 - brick_at(t, t0 + k * 0.12, 0.5)
        bricks(d, ST_WIN[key], p)
    tb = W("1851", 7, lead=0.2)
    if t >= tb:
        s = pop(t, tb); d.rounded_rectangle([.38 * PW, .175 * PH, .62 * PW, .235 * PH], 22, fill=(30, 30, 50, int(230 * s)), outline=(250, 240, 200, 255), width=7)
        txt(d, (.50 * PW, .205 * PH), "1851", 84, (255, 236, 150))
    tq = W("tax", 7, n=0, lead=0.3) if False else W("light", 7, lead=0.6)
    if t >= tq:
        s = pop(t, tq, .35); d.rounded_rectangle([.24 * PW, .46 * PH, .76 * PW, .53 * PH], 22, fill=(244, 232, 200, int(245 * s)), outline=INKT, width=7)
        if s > .9: d.text((.50 * PW, .495 * PH), "“A TAX ON LIGHT AND AIR”", font=font(46), fill=INKT, anchor="mm")
    return im

KEYS = ["bricked", "windows", "tax", "Landlords", "dark", "1696", "taxed", "bigger", "rich", "money", "none", "airless", "typhus", "cholera",
        "Doctors", "light", "sick", "novelist", "1851", "scrapped", "air"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("dodge", 0), "\U0001F4B0", 1.0, .11, .70), (W("dark", 1), "\U0001F311", 1.1, .89, .70),
    (W("bigger", 3), "\U0001F4B8", 1.1, .11, .70), (W("saved", 4), "\U0001FA99", 1.0, .11, .70),
    (W("spread", 5), "\U0001F927", 1.1, .89, .70), (W("wrote", 6), "✍️", 1.1, .11, .70),
    (W("air", 7), "☀️", 1.3, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d
S = lambda i: L[i][0] - 0.05
SHOTS = [
 # 1. hook: the owner is mid-way bricking up his own ground-floor window
 dict(t0=0, t1=S(1), set="street", insert=hook,
      cam=[(0, .40, .62, .60), (S(1), .40, .62, .58)],
      chars=[C("owner", .44, .86, .40, poses=[(0, "give"), (W("windows", 0), "proud")], prop=[(0, "brick")], dir=-1, seed=2)]),
 # 2. landlords too: tenant left in the dark
 dict(t0=S(1), t1=S(2), set="room", insert=landlord_room,
      cam=[(S(1), .36, .58, .64), (S(2), .38, .58, .62)],
      chars=[C("landlord", .24, .88, .44, poses=[(0, "give"), (W("leaving", 1), "proud")], prop=[(0, "brick")], seed=1),
             C("tenant", .50, .88, .40, poses=[(0, "idle"), (W("dark", 1), "shock")], dir=-1, seed=4)]),
 # 3. "You see": 1696, taxed by the windows
 dict(t0=S(2), t1=S(3), set="street", insert=counting,
      cam=[(S(2), .48, .50, .80), (S(3), .48, .50, .78)],
      chars=[C("collector", .74, .88, .40, poses=[(0, "talk"), (W("taxed", 2), "point")], prop=[(0, "ledger")], dir=-1, talk=[(L[2][0], L[2][1])], seed=3)]),
 # 4. more windows, bigger bill
 dict(t0=S(3), t1=S(4), set="street", insert=bill,
      cam=[(S(3), .48, .52, .78), (S(4), .48, .52, .76)],
      chars=[C("landlord", .25, .88, .40, poses=[(0, "idle"), (W("bigger", 3), "shock")], seed=1),
             C("collector", .73, .88, .40, poses=[(0, "give"), (W("rich", 3), "point")], prop=[(0, "ledger")], dir=-1, seed=3)]),
 # 5. every bricked window saved money; builders build fewer windows
 dict(t0=S(4), t1=S(5), set="street", insert=saving,
      cam=[(S(4), .48, .52, .78), (S(5), .48, .52, .74)],
      chars=[C("owner", .35, .88, .40, poses=[(0, "proud"), (W("money", 4), "laugh")], prop=[(0, "brick")], seed=2),
             C("builder", .74, .88, .40, walk=[(W("Some", 4), W("Some", 4) + 1.0, 1.12, .74)], poses=[(0, "idle"), (W("fewer", 4), "proud")], prop=[(0, "brick")], dir=-1, seed=5)]),
 # 6. dark, airless rooms: disease
 dict(t0=S(5), t1=S(6), set="room", insert=germs,
      cam=[(S(5), .40, .58, .66), (S(6), .40, .58, .62)],
      chars=[C("tenant", .44, .88, .42, poses=[(0, "sad"), (W("diseases", 5), "shock")], seed=4)]),
 # 7. doctors + the novelist against the tax
 dict(t0=S(6), t1=S(7), set="room", insert=doctors,
      cam=[(S(6), .46, .58, .66), (S(7), .46, .58, .64)],
      chars=[C("doctor", .28, .88, .44, poses=[(0, "talk"), (W("sick", 6), "point")], prop=[(0, "bag")], talk=[(L[6][0], W("and", 6))], seed=6),
             C("tenant", .62, .88, .40, poses=[(0, "sad"), (W("novelist", 6), "shock")], dir=-1, seed=4)]),
 # 8. payoff: 1851, bricks out, light and air
 dict(t0=S(7), t1=END + 1, set="street", insert=scrapped,
      cam=[(S(7), .48, .52, .78), (END, .48, .53, .72)],
      chars=[C("owner", .28, .88, .40, poses=[(0, "idle"), (W("scrapped", 7), "laugh")], seed=2),
             C("tenant", .68, .88, .38, walk=[(S(7), S(7) + 1.0, 1.12, .68)], poses=[(0, "idle"), (W("air", 7), "laugh")], dir=-1, seed=4)]),
]
