"""MM_20261214_A - "The Mailed Bricks That Built a Bank" (Bank of Vernal, Utah, 1916). Money Mechanics, cartoon_v2 (tools/cartoon).
Script: MM_20261214_A_mailed-bricks_script.py. Plates: photos/MM_20261214_A/ (Canva AI; postoffice new, brickyard/office/mesa reused).
Run from the repo root:  WORK=/home/claude/work14 python3 tools/cartoon/toonshort.py mm/episodes/MM_20261214_A_mailed-bricks.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/claude/work14")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_20261214_A")
BG = {k: f"{PL}/{k}.jpg" for k in ("postoffice", "brickyard", "mesa", "office")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "postoffice": dict(light=200, key=(255, 222, 170), amb=(0.86, 0.74, 0.60), dof=1.3),
    "brickyard":  dict(light=-20, key=(255, 214, 160), amb=(0.88, 0.74, 0.60), dof=1.2, shadow_col=(70, 40, 30)),
    "mesa":       dict(light=60, key=(255, 236, 200), amb=(0.92, 0.82, 0.70), dof=1.0, shadow_col=(90, 50, 30)),
    "office":     dict(light=200, key=(255, 220, 160), amb=(0.84, 0.72, 0.58), dof=1.3, shadow_col=(60, 34, 30)),
}
tc.STYLES["banker"] = dict(body=(46, 52, 70), accent=(236, 232, 222), hat="tophat", hatc=(28, 26, 34), size=1.0, wide=1.05, face=0)
tc.STYLES["clerk"] = dict(body=(70, 96, 70), accent=(240, 232, 210), hat="cap", hatc=(40, 60, 46), size=0.95, wide=1.15, face=2)
tc.STYLES["brickman"] = dict(body=(150, 70, 50), accent=(246, 236, 214), hat="cap", hatc=(90, 50, 36), size=0.95, wide=1.3, face=6, apron=True)
tc.STYLES["packer"] = dict(body=(120, 100, 70), accent=(240, 230, 200), hat="straw", hatc=(200, 170, 110), size=0.9, wide=1.1, face=4)
tc.STYLES["official"] = dict(body=(30, 34, 44), accent=(240, 240, 240), hat="none", hatc=(0, 0, 0), size=1.0, wide=1.2, face=3)
INK = tc.INK; BRICK = (186, 72, 52, 255); KRAFT = (196, 156, 104, 255)
_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "brick":
        d.polygon([(x - 70 * q, y - 70 * q), (x + 60 * q, y - 80 * q), (x + 72 * q, y - 10 * q), (x - 58 * q, y)], fill=BRICK, outline=INK, width=6)
        for k in (-1, 1): d.ellipse([x + k * 28 * q - 12 * q, y - 52 * q, x + k * 28 * q + 12 * q, y - 30 * q], fill=(140, 50, 36, 255))
    elif prop == "parcel":
        d.rectangle([x - 70 * q, y - 110 * q, x + 70 * q, y + 4 * q], fill=KRAFT, outline=INK, width=6)
        d.line([(x, y - 110 * q), (x, y + 4 * q)], fill=(120, 80, 50, 255), width=7)
        d.line([(x - 70 * q, y - 55 * q), (x + 70 * q, y - 55 * q)], fill=(120, 80, 50, 255), width=7)
        d.rectangle([x + 22 * q, y - 104 * q, x + 58 * q, y - 72 * q], fill=(220, 70, 60, 255), outline=INK, width=4)
    elif prop == "crate":
        d.rectangle([x - 90 * q, y - 120 * q, x + 90 * q, y + 4 * q], fill=(180, 130, 80, 255), outline=INK, width=7)
        for k in range(3): d.line([(x - 90 * q, y - 90 * q + k * 34 * q), (x + 90 * q, y - 90 * q + k * 34 * q)], fill=(120, 80, 50, 255), width=6)
        d.line([(x - 90 * q, y - 120 * q), (x + 90 * q, y + 4 * q)], fill=(120, 80, 50, 255), width=6)
    elif prop == "letter":
        d.polygon([(x - 80, y - 120), (x + 70, y - 130), (x + 80, y + 10), (x - 70, y + 20)], fill=(250, 244, 226, 255), outline=INK, width=6)
        for k in range(4): d.line([(x - 50, y - 90 + k * 26), (x + 50, y - 94 + k * 26)], fill=(90, 80, 70, 255), width=6)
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

def card(d, Wp, y0, y1, title, big, col=(255, 214, 64), sub=None):
    d.rounded_rectangle([Wp * .08, y0, Wp * .92, y1], 60, fill=(24, 18, 34, 235), outline=(255, 214, 64, 255), width=14)
    d.text((Wp / 2, y0 + (y1 - y0) * .22), title, font=font(int(Wp * .058)), fill=(245, 240, 230), anchor="mm")
    d.text((Wp / 2, y0 + (y1 - y0) * (.56 if sub else .62)), big, font=font(int(Wp * .14)), fill=col, anchor="mm", stroke_width=10, stroke_fill=(16, 12, 22))
    if sub: d.text((Wp / 2, y0 + (y1 - y0) * .84), sub, font=font(int(Wp * .040)), fill=(245, 240, 230), anchor="mm")
def make_insert(plate, trig, title, before, after, sub=None):
    cache = {}
    def f(t):
        on = t >= trig
        if on in cache: return cache[on]
        Wp, Hp = plate_size(plate); im = Image.new("RGBA", (Wp, Hp), (14, 10, 18, 150)); d = ImageDraw.Draw(im)
        card(d, Wp, Hp * .34, Hp * .64, title, after if on else before, sub=sub if on else None)
        cache[on] = im; return im
    return f
ins_wagon = make_insert("brickyard", W("four", 5, lead=0.15), "WAGON FREIGHT COST", "...", "4×", "THE PRICE OF THE BRICKS")
ins_price = make_insert("postoffice", W("54", 7, lead=0.15), "50-POUND PACKAGE", "...", "54¢", "UNDER HALF PRIVATE RATES")
ins_tons = make_insert("brickyard", W("37", 9, lead=0.15), "1,500 CRATES", "...", "37 TONS", "INTO THE MAIL")
ins_limit = make_insert("office", W("200", 12, lead=0.15), "NOV 1916 · ONE SENDER", "...", "200 LB", "A DAY, THEN FLAGGED")
ins_loss = make_insert("office", W("21", 16, lead=0.15), "POST OFFICE, PER PACKAGE", "...", "−21¢", "LOST ON THE LAST STRETCH")

KEYS = ["bricks", "package", "joke", "building", "400", "miles", "pressed", "bank", "Salt", "wagon", "four", "parcel", "post", "54", "cents",
        "half", "wrapped", "crate", "1,500", "37", "tons", "brakes", "fire", "Washington", "200", "pounds", "buildings", "mail", "late",
        "finished", "railway", "21", "stamp", "cheaper", "ride", "15,000", "box"]
ICONS = [  # (t0, emoji, dur, x, y) beside the caption, never on faces
    (W("bricks", 0), "\U0001F9F1", 1.3, .89, .70), (W("joke.", 1), "\U0001F602", 1.2, .11, .70),
    (W("miles", 2), "\U0001F3DC️", 1.3, .89, .70), (W("bank.", 3), "\U0001F3E6", 1.2, .11, .70),
    (W("wagon", 5), "\U0001F40E", 1.2, .89, .70), (W("parcel", 6), "\U0001F4E6", 1.3, .11, .70),
    (W("wrapped,", 8), "\U0001F381", 1.2, .89, .70), (W("mail.", 9), "\U0001F4EC", 1.2, .11, .70),
    (W("fire.", 10), "\U0001F525", 1.4, .89, .70), (W("Washington", 11), "\U0001F3DB️", 1.2, .11, .70),
    (W("letter", 13), "✉️", 1.3, .89, .70), (W("finished.", 14), "✅", 1.2, .11, .70),
    (W("railway", 15), "\U0001F682", 1.3, .89, .70), (W("ride.", 17), "\U0001F69A", 1.3, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d   # subject ~45 % of frame height
T = lambda i: L[i][0] - 0.05
SHOTS = [
 # 1 hook: banker hands a brick parcel over the post office counter; clerk takes it -> "joke": clerk laughs
 dict(t0=0, t1=T(2), set="postoffice",
      cam=[(0, .50, .70, .60), (2.4, .48, .70, .60), (T(1), .48, .70, .60), (T(1) + 1.2, .52, .70, .64), (T(2), .52, .70, .64)],
      chars=[C("banker", .34, .95, .44, poses=[(0, "give"), (W("package", 0), "carry"), (W("joke.", 1), "proud")], prop=[(0, "brick"), (W("package", 0), "parcel"), (W("joke.", 1), None)], seed=1),
             C("clerk", .72, .96, .42, poses=[(0, "shock"), (W("joke.", 1, lead=0.25), "laugh"), (W("building.", 1), "point")], dir=-1, seed=2)]),
 # 2 "You see," 1916: the long dusty road from Salt Lake City (banker walks in, shrugs at the distance)
 dict(t0=T(2), t1=T(3), set="mesa",
      cam=[(T(2), .50, .66, .66), (W("miles", 2, lead=0.5), .50, .70, .60), (T(3), .50, .70, .60)],
      chars=[C("banker", .50, .96, .44, walk=[(T(2), T(2) + 1.3, 1.2, .50)], poses=[(0, "idle"), (W("400", 2), "point"), (W("Salt", 2), "shrug")], seed=1)]),
 # 3 brickyard: he wants pressed bricks for the bank front; brickman shows one, made in Salt Lake City
 dict(t0=T(3), t1=T(5), set="brickyard",
      cam=[(T(3), .50, .68, .64), (W("bank.", 3, lead=0.5), .48, .70, .58), (T(4), .48, .70, .58), (T(4) + 1.0, .52, .70, .60), (T(5), .52, .70, .60)],
      chars=[C("banker", .32, .95, .44, poses=[(0, "point"), (W("front", 3), "proud"), (W("made", 4), "idle")], seed=1),
             C("brickman", .70, .96, .44, poses=[(0, "idle"), (W("pressed", 3), "give"), (W("made", 4), "proud")], prop=[(W("pressed", 3), "brick")], dir=-1, seed=3)]),
 # 4 INSERT: wagon freight = 4x the bricks
 dict(t0=T(5), t1=T(6), set="brickyard", insert=ins_wagon,
      cam=[(T(5), .5, .50, .86), (T(6), .5, .50, .80)]),
 # 5 post office: new government service, parcel post -> clerk proud with a parcel
 dict(t0=T(6), t1=T(7), set="postoffice",
      cam=[(T(6), .50, .68, .64), (T(7), .48, .70, .58)],
      chars=[C("clerk", .40, .96, .44, poses=[(0, "idle"), (W("parcel", 6), "proud")], prop=[(W("parcel", 6), "parcel")], talk=[(W("parcel", 6), L[6][1])], seed=2),
             C("banker", .74, .95, .44, poses=[(0, "write"), (W("government", 6), "shock")], prop=[(0, "paper"), (W("government", 6), None)], dir=-1, seed=1)]),
 # 6 INSERT: 50-pound package 54 cents
 dict(t0=T(7), t1=T(8), set="postoffice", insert=ins_price,
      cam=[(T(7), .5, .50, .86), (T(8), .5, .50, .80)]),
 # 7 brickyard: every brick wrapped, ten to a crate (packers)
 dict(t0=T(8), t1=T(9), set="brickyard",
      cam=[(T(8), .50, .68, .64), (W("crate.", 8, lead=0.4), .52, .70, .60), (T(9), .52, .70, .60)],
      chars=[C("packer", .30, .96, .42, poses=[(0, "carry"), (W("packed", 8), "give")], prop=[(0, "brick"), (W("packed", 8), "parcel")], seed=4),
             C("brickman", .68, .96, .44, poses=[(0, "idle"), (W("crate.", 8), "proud")], prop=[(W("crate.", 8), "crate")], dir=-1, seed=3)]),
 # 8 INSERT: 1,500 crates, 37 tons
 dict(t0=T(9), t1=T(10), set="brickyard", insert=ins_tons,
      cam=[(T(9), .5, .50, .86), (T(10), .5, .50, .80)]),
 # 9 mesa: a truck of bricks lost its brakes and burned -> packer shocked, banker sad
 dict(t0=T(10), t1=T(11), set="mesa",
      cam=[(T(10), .50, .70, .60), (W("fire.", 10, lead=0.4), .50, .70, .66), (T(11), .50, .70, .66)],
      chars=[C("packer", .34, .96, .42, poses=[(0, "carry"), (W("brakes,", 10), "shock")], prop=[(0, "crate"), (W("brakes,", 10), None)], seed=4),
             C("banker", .70, .95, .44, poses=[(0, "idle"), (W("fire.", 10), "sad")], dir=-1, seed=1)]),
 # 10 Washington office: an official notices
 dict(t0=T(11), t1=T(12), set="office",
      cam=[(T(11), .50, .70, .62), (T(12), .50, .70, .60)],
      chars=[C("official", .50, .96, .46, poses=[(0, "write"), (W("noticed.", 11), "shock")], prop=[(0, "paper"), (W("noticed.", 11), None)], seed=5)]),
 # 11 INSERT: 200 lb a day
 dict(t0=T(12), t1=T(13), set="office", insert=ins_limit,
      cam=[(T(12), .5, .50, .86), (T(13), .5, .50, .80)]),
 # 12 office: the letter, buildings are not meant to be mailed
 dict(t0=T(13), t1=T(14), set="office",
      cam=[(T(13), .50, .68, .64), (W("buildings", 13), .48, .70, .58), (T(14), .48, .70, .58)],
      chars=[C("official", .44, .96, .46, poses=[(0, "write"), (W("buildings", 13), "give")], prop=[(0, "quill"), (W("buildings", 13), "letter")], talk=[(W("said", 13), L[13][1])], seed=5)]),
 # 13 post office: too late, brickwork finished -> banker proud, clerk shrugs
 dict(t0=T(14), t1=T(15), set="postoffice",
      cam=[(T(14), .50, .70, .62), (T(15), .50, .70, .58)],
      chars=[C("banker", .34, .95, .44, poses=[(0, "proud"), (W("finished.", 14), "laugh")], seed=1),
             C("clerk", .72, .96, .42, poses=[(0, "shrug"), (W("finished.", 14), "sad")], prop=[(0, "letter")], dir=-1, seed=2)]),
 # 14 "You see," office: the post office paid the railway 1.5 cents a pound
 dict(t0=T(15), t1=T(16), set="office",
      cam=[(T(15), .50, .68, .64), (W("pound", 15), .48, .70, .58), (T(16), .48, .70, .58)],
      chars=[C("official", .40, .96, .46, poses=[(0, "talk"), (W("railway", 15), "give"), (W("stretch.", 15), "shrug")], prop=[(W("railway", 15), "paper"), (W("stretch.", 15), None)], talk=[(W("post", 15), L[15][1])], seed=5)]),
 # 15 INSERT: -21 cents per package
 dict(t0=T(16), t1=T(17), set="office", insert=ins_loss,
      cam=[(T(16), .5, .50, .86), (T(17), .5, .50, .80)]),
 # 16 post office: stamp cheaper than delivery -> banker hands over another parcel, clerk sad
 dict(t0=T(17), t1=T(18), set="postoffice",
      cam=[(T(17), .50, .68, .64), (W("ride.", 17, lead=0.5), .50, .70, .58), (T(18), .50, .70, .58)],
      chars=[C("banker", .34, .95, .44, poses=[(0, "give"), (W("simply", 17), "proud")], prop=[(0, "parcel"), (W("simply", 17), None)], seed=1),
             C("clerk", .72, .96, .42, poses=[(0, "idle"), (W("cheaper", 17), "carry"), (W("ride.", 17), "sad")], prop=[(W("cheaper", 17), "parcel")], dir=-1, seed=2)]),
 # 17 payoff: brickyard, banker laughs holding a brick, push in
 dict(t0=T(18), t1=END + 1, set="brickyard",
      cam=[(T(18), .50, .70, .62), (END, .50, .70, .60)],
      chars=[C("banker", .48, .95, .46, poses=[(0, "laugh")], prop=[(0, "brick")], seed=1)]),
]
