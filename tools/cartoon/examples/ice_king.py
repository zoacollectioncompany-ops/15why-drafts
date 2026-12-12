"""Test short v2 (10 Dec 2026: bigger 3D-look characters, word-synced poses, walk-ins, icons, richer captions)
v1 =: "The Man Who Shipped Ice to the Tropics" - Frederic Tudor, 1806 (never named on screen).
Run from the repo root:  python3 tools/cartoon/toonshort.py tools/cartoon/examples/ice_king.py OUT.mp4
Needs: photos/CS_TEST_ice-king/*.jpg (Canva plates), WORK/vo.wav + WORK/timing.json (Kokoro am_michael 1.27, see make_vo.py)."""
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
WORK = os.environ.get("WORK", "/tmp/ice")
FPS = 24
P = lambda n: f"{ROOT}/photos/CS_TEST_ice-king/{n}.jpg"
BG = {k: P(k) for k in ("boston", "tropic", "prison", "mill", "tavern", "sea", "study")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "boston": dict(light=200, key=(255, 238, 214), amb=(0.74, 0.80, 0.98), dof=1.3),
    "tropic": dict(light=-30, key=(255, 244, 214), amb=(0.80, 0.86, 0.98), dof=1.3),
    "prison": dict(light=-40, key=(176, 200, 255), amb=(0.42, 0.46, 0.62), dof=1.0, shadow_col=(20, 20, 50), shadow_op=0.55),
    "mill":   dict(light=200, key=(255, 226, 180), amb=(0.80, 0.74, 0.70), dof=1.2),
    "tavern": dict(light=-60, key=(255, 214, 150), amb=(0.70, 0.58, 0.48), dof=1.6, shadow_col=(60, 30, 40)),
    "sea":    dict(light=0, dof=0),
    "study":  dict(light=190, key=(255, 210, 150), amb=(0.42, 0.40, 0.52), dof=1.4, shadow_col=(30, 20, 40)),
}
TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]

def font(p, s): return ImageFont.truetype(p, s)
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
HAND = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"

_NEWS = None
def newspaper(t):
    """readable INSERT: the Boston Gazette's one-line joke, painted on aged paper over the darkened dock."""
    global _NEWS
    if _NEWS is None:
        Wp, Hp = 1350, 2400; im = Image.new("RGBA", (Wp, Hp), (12, 10, 18, 170)); d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = 170, 330, 1180, 1560
        d.polygon([(x0, y0 + 20), (x1, y0), (x1 + 15, y1), (x0 - 10, y1 + 20)], fill=(232, 220, 190, 255), outline=(40, 30, 30, 255))
        d.text((Wp / 2, y0 + 110), "BOSTON GAZETTE", font=font(SERIF_B, 100), fill=(30, 24, 22), anchor="mm")
        d.line([(x0 + 40, y0 + 190), (x1 - 40, y0 + 185)], fill=(30, 24, 22), width=6)
        d.text((Wp / 2, y0 + 235), "BOSTON  ·  1806", font=font(SERIF, 44), fill=(60, 50, 44), anchor="mm")
        d.line([(x0 + 40, y0 + 275), (x1 - 40, y0 + 270)], fill=(30, 24, 22), width=3)
        d.text((Wp / 2, y0 + 440), "NO JOKE.", font=font(SERIF_B, 170), fill=(150, 26, 30), anchor="mm")
        body = ["A vessel has cleared at", "the Custom House for", "Martinique with a", "cargo of ICE."]
        for k, line in enumerate(body):
            d.text((Wp / 2, y0 + 620 + k * 82), line, font=font(SERIF_B, 66), fill=(30, 24, 22), anchor="mm")
        for k in range(5):
            yy = y0 + 990 + k * 42; d.line([(x0 + 70, yy), (x1 - 70 - (k % 3) * 90, yy)], fill=(150, 138, 118), width=12)
        _NEWS = im
    return _NEWS

QUOTE = ("A man who has drunk his drinks cold, at the same expense, for one week, "
         "can never be presented with them warm again.").split()
_DIARY = {}
def diary(t):
    """INSERT: the diary page; the plan is inked word by word as the narrator reads it."""
    words = [w for w in TL["words"] if w["line"] == 15]
    n = sum(1 for w in words if w["s"] <= t + 0.05)
    if n in _DIARY: return _DIARY[n]
    Wp, Hp = 1350, 2400; im = Image.new("RGBA", (Wp, Hp), (8, 6, 12, 200)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 110, 300, 1240, 1800
    d.polygon([(x0, y0), (x1, y0 + 30), (x1 - 20, y1), (x0 + 15, y1 - 25)], fill=(238, 222, 184, 255), outline=(70, 46, 30, 255))
    for k in range(13): d.line([(x0 + 60, y0 + 230 + k * 120), (x1 - 70, y0 + 255 + k * 120)], fill=(196, 176, 140), width=3)
    d.text((x0 + 80, y0 + 90), "Diary  ·  1806", font=font(HAND, 60), fill=(110, 80, 60))
    f = font(HAND, 96); x, y = x0 + 90, y0 + 215; lh = 128
    for i, w in enumerate(QUOTE[:n]):
        tw = d.textlength(w + " ", font=f)
        if x + tw > x1 - 70: x = x0 + 90; y += lh
        col = (150, 26, 30) if w.strip(".,") in ("warm", "again", "cold") else (36, 26, 40)
        d.text((x, y + i * 2.5 % 7), w, font=f, fill=col); x += tw
    _DIARY[n] = im; return im


LOOK = "3d"
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    """start time of the n-th `word` in VO line `line`, minus a small lead (poses land 2-4 f before the word)."""
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
KEYS = ["ice", "laughed", "joke", "cold", "dripping", "blankets", "melted", "prison", "stranger", "sawdust", "free",
        "chilled", "warm", "India", "solid", "diary", "again", "Caribbean", "Boston", "thousands"]
ICONS = [  # (t0, emoji, dur, x, y)
    (W("ice", 0), "\U0001F9CA", 1.3, .89, .70), (W("laughed.", 1, lead=0.05), "\U0001F602", 1.3, .11, .70),
    (W("cold", 3), "\U0001F975", 1.4, .89, .70), (W("dripping.", 4), "\U0001F4A7", 1.2, .11, .70),
    (W("melted", 6), "\U0001FAE0", 1.1, .89, .70), (W("thousands,", 7), "\U0001F4B8", 1.3, .11, .70),
    (W("prison.", 7), "⛓️", 1.2, .89, .70), (W("sawdust,", 9), "\U0001FAB5", 1.3, .11, .70),
    (W("free,", 10), "\U0001F381", 1.3, .89, .70), (W("chilled", 11), "\U0001F379", 1.4, .11, .70),
    (W("India,", 12), "\U0001F5FA\uFE0F", 1.4, .89, .70), (W("diary.", 14), "\U0001F4D3", 1.3, .11, .70),
    (W("warm", 15), "\U0001F525", 1.2, .89, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h); d.update(k); return d

SHOTS = [
 # 1. hook: he carries ice to the ship (MS) -> ice stack + ship -> WS as Boston laughs
 dict(t0=0, t1=L[2][0] + 2.0, set="boston",
      cam=[(0, .46, .64, .58), (1.6, .50, .61, .54), (2.0, .50, .61, .54), (3.8, .62, .57, .58), (W("all", 1), .62, .57, .58),
           (6.0, .52, .63, .72), (L[2][0] + 2.0, .48, .64, .68)],
      chars=[C("hero", .47, .86, .36, poses=[(0, "carry")], prop=[(0, "ice")], seed=1, talk=[]),
             C("townA", .16, .97, .36, walk=[(0, 2.6, -.25, .17)], poses=[(0, "idle"), (W("laughed.", 1, lead=0.15), "laugh"), (W("printed:", 2), "give")], prop=[(W("printed:", 2), "paper")], seed=2),
             C("townB", .82, .99, .35, walk=[(1.2, 3.6, 1.25, .82)], poses=[(0, "idle"), (W("laughed.", 1, lead=0.1), "laugh")], seed=3, dir=-1),
             C("townC", .95, .84, .28, poses=[(0, "idle"), (W("laughed.", 1), "laugh")], seed=4, dir=-1)]),
 # 2. INSERT newspaper (readable), slow push
 dict(t0=L[2][0] + 2.0, t1=L[3][0] - 0.05, set="boston", insert=newspaper,
      cam=[(L[2][0] + 2.0, .5, .42, .92), (L[3][0], .5, .40, .80)]),
 # 3. "You see," 1806, tropical island, nobody had a cold drink: town -> two hot islanders (big)
 dict(t0=L[3][0] - 0.05, t1=L[4][0] - 0.05, set="tropic",
      cam=[(L[3][0], .62, .34, .62), (L[3][0] + 0.7, .62, .35, .62), (L[3][0] + 3.0, .52, .62, .60), (L[4][0], .52, .63, .56)],
      chars=[C("islandA", .32, .86, .34, poses=[(0, "talk"), (W("nobody", 3), "shrug")], seed=5),
             C("islandB", .72, .88, .35, poses=[(0, "idle"), (W("cold", 3), "sad")], seed=6, dir=-1)]),
 # 4. ship arrives dripping -> he hands ice, says wrap it in blankets -> it melted anyway
 dict(t0=L[4][0] - 0.05, t1=L[7][0] - 0.05, set="tropic",
      cam=[(L[4][0] - 0.05, .36, .46, .52), (L[4][0] + 2.2, .47, .69, .56), (L[5][0], .47, .70, .56),
           (L[5][0] + 1.6, .50, .72, .62), (W("blankets.", 5, lead=0.9), .50, .72, .62), (W("blankets.", 5, lead=-0.2), .53, .72, .58), (L[6][0] - 0.3, .53, .72, .58),
           (L[6][0] + 0.7, .48, .76, .54), (L[7][0], .48, .76, .53)],
      chars=[C("hero", .70, .93, .40, walk=[(L[4][0] + 0.8, L[5][0] + 0.3, 1.2, .70)], poses=[(0, "carry"), (W("buyers", 5), "give"), (W("take", 5), "talk"), (W("wrap", 5), "point"), (W("melted", 6), "sad")],
               prop=[(0, "ice"), (W("take", 5), None)], talk=[(W("told", 5), L[5][1])], dir=-1, seed=1),
             C("islandA", .22, .95, .36, poses=[(0, "idle"), (W("ice", 5), "shock"), (W("blankets.", 5), "shrug"), (W("melted", 6), "shock")], prop=[(W("take", 5), "ice")], seed=5),
             C("islandB", .44, .99, .37, poses=[(0, "idle"), (W("house,", 5), "shrug"), (W("melted", 6), "sad")], seed=6)]),
 # 5. night: debtors' prison (push in) -> "He did something stranger." (MCU)
 dict(t0=L[7][0] - 0.05, t1=L[9][0] - 0.05, set="prison",
      cam=[(L[7][0], .50, .58, .80), (L[7][0] + 2.75, .52, .66, .58), (L[8][0] - 0.1, .52, .66, .58),
           (W("stranger.", 8, lead=0.2), .52, .63, .47), (L[9][0], .52, .63, .46)],
      chars=[C("hero", .52, .86, .40, poses=[(0, "sad"), (W("quit.", 8), "idle"), (W("something", 8), "shock"), (W("stranger.", 8), "point")], seed=1)]),
 # 6. sawdust from the lumber mill -> crate of ice in sawdust
 dict(t0=L[9][0] - 0.05, t1=L[10][0] - 0.05, set="mill",
      cam=[(L[9][0], .55, .60, .56), (L[10][0] - 0.4, .50, .62, .46), (L[10][0], .50, .62, .455)],
      chars=[C("hero", .68, .86, .36, poses=[(0, "carry"), (W("sawdust,", 9), "proud")], prop=[(0, "ice")], dir=-1, seed=1)]),
 # 7. bars: he walks in, gives the bartender free ice -> chilled drinks, same price as warm ones
 dict(t0=L[10][0] - 0.05, t1=L[12][0] - 0.05, set="tavern",
      cam=[(L[10][0], .50, .64, .74), (L[10][0] + 1.75, .50, .69, .64), (W("free,", 10), .50, .69, .62),
           (W("chilled", 11, lead=0.6), .44, .71, .52), (W("same", 11), .44, .71, .51), (L[12][0], .50, .71, .58)],
      chars=[C("hero", .25, 1.08, .47, walk=[(L[10][0], L[10][0] + 1.6, -.18, .25)], poses=[(0, "carry"), (W("gave", 10), "give"), (W("taught", 11), "proud")],
               prop=[(0, "ice"), (W("free,", 10), None)], talk=[], seed=1),
             C("bartender", .76, 1.08, .48, poses=[(0, "idle"), (W("free,", 10), "carry"), (W("mix", 11), "give")], prop=[(W("free,", 10), "ice"), (W("mix", 11), "glass")], dir=-1, seed=7),
             C("drinker", .52, 1.10, .44, walk=[(W("chilled", 11, lead=0.4), W("same", 11), 1.25, .52)], poses=[(0, "idle"), (W("price", 11), "drink")], prop=[(W("price", 11), "glass")], seed=8, dir=-1)]),
 # 8. years later: 16,000 miles to India (on the ship -> out-reveal of the ocean)
 dict(t0=L[12][0] - 0.05, t1=L[13][0] - 0.05, set="sea",
      cam=[(L[12][0], .58, .74, .50), (L[12][0] + 0.4, .58, .74, .50), (L[12][0] + 3.9, .52, .55, .95), (L[13][0], .51, .54, .97)]),
 # 9. "So why give it away?" - drinkers happy, he shrugs at the camera
 dict(t0=L[13][0] - 0.05, t1=L[14][0] - 0.05, set="tavern",
      cam=[(L[13][0], .52, .72, .62), (L[14][0], .52, .72, .58)],
      chars=[C("drinker", .30, 1.08, .46, poses=[(0, "drink")], prop=[(0, "glass")], seed=8),
             C("hero", .72, 1.08, .48, poses=[(0, "shrug")], seed=1, dir=-1)]),
 # 10. "You see, he wrote the plan in his diary."
 dict(t0=L[14][0] - 0.05, t1=L[15][0] - 0.05, set="study",
      cam=[(L[14][0], .42, .64, .66), (L[15][0], .55, .65, .56)],
      chars=[C("hero", .25, 1.02, .50, poses=[(0, "idle"), (W("wrote", 14), "write")], prop=[(W("wrote", 14), "quill")], seed=1)]),
 # 11. INSERT diary: the plan, inked word by word; last word "again." then a moving hold
 dict(t0=L[15][0] - 0.05, t1=END + 1, set="study", insert=diary,
      cam=[(L[15][0], .5, .46, .98), (L[15][1], .5, .42, .84), (END, .5, .42, .835)]),
]
