"""TH_20261212_S2 - "The Printer That Made Real Money for a Con Man" (1925 Portuguese bank note crisis). cartoon_v2 (tools/cartoon).
Real names never voiced or shown. Script: TH_20261212_S2_twin-banknotes_script.py. Plates: photos/TT_20261212_2/ (Canva AI).
Run from the repo root:  WORK=/tmp/tt2 python3 tools/cartoon/toonshort.py toon/episodes/TH_20261212_S2_twin-banknotes.py OUT.mp4"""
import json, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/tmp/tt2")
FPS = 24
P = lambda n: f"{ROOT}/photos/TT_20261212_2/{n}.jpg"
BG = {k: P(k) for k in ("press", "lisbon", "office", "inspect")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "press":   dict(light=200, key=(255, 226, 170), amb=(0.80, 0.72, 0.64), dof=1.3),
    "lisbon":  dict(light=-30, key=(255, 240, 210), amb=(0.80, 0.84, 0.98), dof=1.2),
    "office":  dict(light=-90, key=(255, 214, 160), amb=(0.62, 0.52, 0.46), dof=1.4, shadow_col=(50, 26, 20)),
    "inspect": dict(light=-60, key=(255, 210, 140), amb=(0.42, 0.42, 0.56), dof=1.4, shadow_col=(20, 20, 50), shadow_op=0.55),
}
TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
HAND = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"
def font(p, s): return ImageFont.truetype(p, s)
LOOK = "3d"
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
def plate_size(k): return Image.open(BG[k]).size

_DOC = {}
def contract(t):
    """INSERT: the forged order, then a red FORGED stamp on 'forged.'"""
    stamped = t >= W("forged.", 3, lead=0.05)
    if stamped in _DOC: return _DOC[stamped]
    Wp, Hp = plate_size("lisbon"); im = Image.new("RGBA", (Wp, Hp), (14, 10, 18, 175)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 150, 260, 1200, 1500
    d.polygon([(x0, y0 + 25), (x1, y0), (x1 + 12, y1), (x0 - 8, y1 + 18)], fill=(238, 228, 200, 255), outline=(50, 40, 34, 255))
    d.text((Wp / 2, y0 + 120), "PRINTING ORDER", font=font(SERIF_B, 96), fill=(30, 26, 24), anchor="mm")
    d.line([(x0 + 60, y0 + 200), (x1 - 60, y0 + 195)], fill=(30, 26, 24), width=5)
    rows = [("For:", "Portugal's central bank"), ("Notes:", "200,000"), ("Use:", "colony of Angola"), ("Note:", "STRICTLY SECRET")]
    for k, (a, b) in enumerate(rows):
        y = y0 + 300 + k * 150
        d.text((x0 + 90, y), a, font=font(SERIF, 64), fill=(90, 74, 60), anchor="lm")
        d.text((x0 + 330, y), b, font=font(SERIF_B, 70), fill=(150, 26, 30) if k == 3 else (30, 26, 24), anchor="lm")
    d.text((x0 + 160, y1 - 200), "Signed:", font=font(SERIF, 56), fill=(90, 74, 60), anchor="lm")
    d.text((x0 + 420, y1 - 210), "~ Director ~", font=font(HAND, 92), fill=(40, 40, 110), anchor="lm")
    if stamped:
        st = Image.new("RGBA", (900, 300), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([10, 10, 890, 290], 36, outline=(210, 30, 40, 235), width=26)
        sd.text((450, 150), "FORGED", font=font(SERIF_B, 190), fill=(210, 30, 40, 235), anchor="mm")
        st = st.rotate(14, expand=True, resample=Image.BICUBIC); im.alpha_composite(st, (Wp // 2 - st.width // 2, y0 + 520))
    _DOC[stamped] = im; return im

_NOTES = {}
def note_img(w, h, serial, ring=False):
    n = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(n)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 26, fill=(176, 120, 150, 255), outline=(60, 30, 50, 255), width=8)
    d.rounded_rectangle([28, 28, w - 29, h - 29], 18, outline=(240, 220, 230, 255), width=5)
    d.ellipse([w * .56, h * .18, w * .9, h * .82], fill=(214, 176, 196, 255), outline=(90, 50, 70, 255), width=6)
    d.text((w * .28, h * .30), "500", font=font(SERIF_B, int(h * .30)), fill=(250, 240, 245), anchor="mm")
    d.text((w * .28, h * .52), "ESCUDOS", font=font(SERIF_B, int(h * .10)), fill=(250, 240, 245), anchor="mm")
    d.text((w * .30, h * .78), serial, font=font(SERIF_B, int(h * .12)), fill=(30, 20, 30), anchor="mm")
    if ring: d.ellipse([w * .02, h * .64, w * .58, h * .92], outline=(255, 214, 40, 255), width=14)
    return n
def twins(t):
    """INSERT: two genuine-looking bills; the 2nd slides in on 'Two', the serials ring on 'One'."""
    second = t >= W("Two", 7); ring = t >= W("One", 7)
    key = (second, ring)
    if key in _NOTES: return _NOTES[key]
    Wp, Hp = plate_size("inspect"); im = Image.new("RGBA", (Wp, Hp), (10, 8, 16, 165))
    nw, nh = 1000, 520; ser = "Nº 1A 0482"   # illustrative serial
    a = note_img(nw, nh, ser, ring).rotate(-4, expand=True, resample=Image.BICUBIC); im.alpha_composite(a, (Wp // 2 - a.width // 2, 200))
    if second:
        b = note_img(nw, nh, ser, ring).rotate(3, expand=True, resample=Image.BICUBIC); im.alpha_composite(b, (Wp // 2 - b.width // 2, 760))
    _NOTES[key] = im; return im

KEYS = ["banknotes", "real", "proof", "papers", "1925", "secret", "Angola", "forged", "fake", "plates", "million", "bank",
        "inspectors", "closer", "serial", "Two", "One", "number", "twenty", "prison", "single"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("banknotes,", 0), "\U0001F4B5", 1.3, .89, .70), (W("proof.", 1), "\U0001F9D0", 1.2, .11, .70),
    (W("secret,", 2), "\U0001F92B", 1.2, .89, .70), (W("fake.", 4), "✅", 1.1, .11, .70),
    (W("million", 5), "\U0001F4B8", 1.3, .89, .70), (W("bank.", 5), "\U0001F3E6", 1.2, .11, .70),
    (W("closer", 6), "\U0001F50D", 1.3, .89, .70), (W("prison,", 8), "⛓️", 1.2, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d

SHOTS = [
 # 1. hook: printing works - he hands over his order; printer listens -> asks for proof -> he hands over papers
 dict(t0=0, t1=L[2][0] - 0.05, set="press",
      cam=[(0, .52, .72, .58), (1.7, .55, .70, .56), (2.4, .55, .70, .56), (4.0, .50, .72, .62), (W("handed", 1), .50, .72, .62), (L[2][0], .52, .73, .58)],
      chars=[C("hero", .40, .95, .44, poses=[(0, "give"), (W("company", 0), "talk"), (W("real", 0), "point"), (W("handed", 1), "give")],
               prop=[(0, "paper")], talk=[(0, L[0][1])], seed=1),
             C("townC", .68, .96, .42, poses=[(0, "idle"), (W("banknotes,", 0), "shock"), (W("asked", 1), "talk"), (W("stack", 1), "carry")],
               prop=[(W("stack", 1), "paper")], talk=[(W("asked", 1), W("proof.", 1, lead=-0.3))], dir=-1, seed=3)]),
 # 2. "You see, it was 1925." Lisbon street -> the papers (insert)
 dict(t0=L[2][0] - 0.05, t1=W("papers", 2, lead=0.15), set="lisbon",
      cam=[(L[2][0], .48, .60, .66), (L[2][0] + 1.6, .46, .65, .61), (W("papers", 2), .46, .65, .61)],
      chars=[C("hero", .40, .93, .40, walk=[(L[2][0], L[2][0] + 1.0, .12, .40)], poses=[(0, "proud")], seed=1)]),
 # 3. INSERT: the forged printing order (+ FORGED stamp on line 3)
 dict(t0=W("papers", 2, lead=0.15), t1=L[4][0] - 0.05, set="lisbon", insert=contract,
      cam=[(W("papers", 2, lead=0.15), .5, .44, .90), (L[3][0], .5, .42, .80), (L[4][0], .5, .42, .78)]),
 # 4. money wasn't fake: printer proud by the press (same printer, same plates)
 dict(t0=L[4][0] - 0.05, t1=L[5][0] - 0.05, set="press",
      cam=[(L[4][0], .40, .70, .56), (W("Same", 4), .42, .69, .54), (W("plates.", 4), .40, .67, .52), (L[5][0], .40, .67, .515)],
      chars=[C("townC", .44, .96, .44, poses=[(0, "carry"), (W("Same", 4), "proud"), (W("plates.", 4), "point")], prop=[(0, "paper"), (W("Same", 4), None)], seed=3)]),
 # 5. a hundred million escudos -> he opened his own bank (Lisbon, proud)
 dict(t0=L[5][0] - 0.05, t1=L[6][0] - 0.05, set="lisbon",
      cam=[(L[5][0], .48, .62, .66), (W("opened", 5, lead=0.4), .44, .68, .56), (L[6][0], .44, .69, .54)],
      chars=[C("hero", .44, .93, .42, poses=[(0, "laugh"), (W("opened", 5), "proud")], seed=1),
             C("townA", .66, .95, .38, poses=[(0, "idle"), (W("million", 5), "shock")], dir=-1, seed=2)]),
 # 6. December: bank inspectors in Porto take a closer look
 dict(t0=L[6][0] - 0.05, t1=W("Two", 7, lead=0.35), set="inspect",
      cam=[(L[6][0], .47, .66, .70), (W("inspectors", 6), .46, .70, .63), (W("closer", 6), .42, .70, .52), (W("serial", 7), .42, .70, .50), (W("Two", 7, lead=0.35), .42, .70, .50)],
      chars=[C("guard", .40, .95, .44, poses=[(0, "idle"), (W("closer", 6), "point"), (W("reused", 7), "shock")], prop=[(0, "paper")], seed=8)]),
 # 7. INSERT: two bills, one number
 dict(t0=W("Two", 7, lead=0.35), t1=L[8][0] - 0.05, set="inspect", insert=twins,
      cam=[(W("Two", 7, lead=0.35), .5, .48, .98), (L[8][0], .5, .48, .90)]),
 # 8. payoff: twenty years in prison - he slumps in the office under the guard's eye
 dict(t0=L[8][0] - 0.05, t1=END + 1, set="office",
      cam=[(L[8][0], .50, .70, .62), (W("undone", 8), .48, .72, .56), (END, .48, .72, .55)],
      chars=[C("hero", .38, .97, .44, poses=[(0, "sad")], seed=1),
             C("guard", .64, .97, .44, poses=[(0, "idle"), (W("single", 8), "point")], dir=-1, seed=8)]),
]
