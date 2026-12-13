"""MM_TEST - "The House Doesn't Gamble. It Does Math." (casino economics test short, 13 Dec 2026, NOT for publishing).
Money Mechanics, cartoon_v2 (tools/cartoon). No brands, no links, no call to gamble. Script: MM_TEST_casino-math_script.py.
Plates: photos/MM_TEST_casino/ (Canva AI). Run from the repo root:
  WORK=/home/user/work_casino python3 tools/cartoon/toonshort.py mm/episodes/MM_TEST_casino-math.py OUT.mp4"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont
import toonchar as tc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../.."))
WORK = os.environ.get("WORK", "/home/user/work_casino")
FPS = 30
PL = os.environ.get("PLATES", f"{ROOT}/photos/MM_TEST_casino")
BG = {k: f"{PL}/{k}.jpg" for k in ("bedroom", "city", "rooftop", "vault")}
WORDS = f"{WORK}/timing.json"; VO = f"{WORK}/vo.wav"; MUSIC = f"{WORK}/bed.wav"
SETS = {
    "bedroom": dict(light=20, key=(170, 210, 255), amb=(0.62, 0.66, 0.86), dof=1.3, shadow_col=(20, 20, 50)),
    "city":    dict(light=-20, key=(255, 214, 150), amb=(0.92, 0.76, 0.62), dof=1.3, shadow_col=(90, 50, 40)),
    "rooftop": dict(light=200, key=(255, 200, 240), amb=(0.76, 0.62, 0.88), dof=1.3, shadow_col=(40, 20, 60)),
    "vault":   dict(light=0, key=(255, 220, 160), amb=(0.56, 0.72, 0.74), dof=1.3, shadow_col=(10, 30, 34)),
}
tc.STYLES["kid"] = dict(body=(64, 86, 140), accent=(240, 240, 240), hat="cap", hatc=(220, 70, 60), size=0.95, wide=1.05, face=4)
tc.STYLES["boss"] = dict(body=(28, 26, 34), accent=(214, 170, 60), hat="tophat", hatc=(20, 18, 24), size=1.05, wide=1.2, face=0)
tc.STYLES["pal1"] = dict(body=(190, 70, 130), accent=(250, 220, 120), hat="none", hatc=(0, 0, 0), size=0.92, wide=1.05, face=7)
tc.STYLES["pal2"] = dict(body=(40, 150, 150), accent=(250, 240, 200), hat="cap", hatc=(30, 30, 40), size=0.97, wide=1.15, face=5)
tc.STYLES["pal3"] = dict(body=(230, 150, 50), accent=(255, 245, 220), hat="none", hatc=(0, 0, 0), size=0.9, wide=1.1, face=2)
INK = (16, 12, 22, 255)
SANS_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
def font(s): return ImageFont.truetype(SANS_B, int(s))

_draw_prop = tc.draw_prop
def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "laptop":
        q *= 0.72; y += 30
        d.polygon([(x - 90 * q, y - 10 * q), (x + 90 * q, y - 10 * q), (x + 110 * q, y + 20 * q), (x - 110 * q, y + 20 * q)], fill=(120, 124, 140, 255), outline=tc.INK, width=6)
        d.polygon([(x - 85 * q, y - 120 * q), (x + 85 * q, y - 120 * q), (x + 90 * q, y - 10 * q), (x - 90 * q, y - 10 * q)], fill=(60, 64, 80, 255), outline=tc.INK, width=6)
        g = int(160 + 60 * (0.5 + 0.5 * math.sin(t * 8)))
        d.rectangle([x - 70 * q, y - 105 * q, x + 70 * q, y - 25 * q], fill=(80, g, 255, 255))
    elif prop == "cash":
        for k in range(3):
            d.polygon([(x - 80, y - 50 + k * 18), (x + 70, y - 60 + k * 18), (x + 80, y - 10 + k * 18), (x - 70, y + k * 18)], fill=(150, 196, 130, 255), outline=tc.INK, width=5)
        d.ellipse([x - 22, y - 30, x + 22, y + 6], outline=(60, 100, 60, 255), width=5)
    elif prop == "coin":
        d.ellipse([x - 44, y - 88, x + 44, y], fill=(236, 196, 80, 255), outline=tc.INK, width=6)
        d.text((x, y - 44), "$", fill=tc.INK, anchor="mm", font=font(48))
    elif prop == "keys":
        d.ellipse([x - 26, y - 60, x + 26, y - 8], outline=(230, 190, 70, 255), width=9)
        d.rounded_rectangle([x + 10, y - 40, x + 80, y - 10], 8, fill=(240, 120, 40, 255), outline=tc.INK, width=5)
    else: _draw_prop(d, prop, hand, sc, t)
tc.draw_prop = draw_prop

TL = json.load(open(WORDS)); L = {l["i"]: (l["s"], l["e"]) for l in TL["lines"]}; END = TL["dur"]
LOOK = "3d"
WL = TL["words"]
def W(word, line, n=0, lead=0.1):
    hits = [w for w in WL if w["line"] == line and w["w"].strip(".,:;?!\"'").lower() == word.strip(".,:;?!\"'").lower()]
    return hits[n]["s"] - lead
def plate_size(k): return Image.open(BG[k]).size

def card(d, Wp, y0, y1, title, big, col=(255, 214, 64), sub=None):
    d.rounded_rectangle([Wp * .07, y0, Wp * .93, y1], 60, fill=(18, 14, 28, 238), outline=(255, 214, 64, 255), width=14)
    d.text((Wp / 2, y0 + (y1 - y0) * .22), title, font=font(Wp * .056), fill=(245, 240, 230), anchor="mm")
    d.text((Wp / 2, y0 + (y1 - y0) * (.56 if sub else .62)), big, font=font(Wp * .15), fill=col, anchor="mm", stroke_width=10, stroke_fill=(16, 12, 22))
    if sub: d.text((Wp / 2, y0 + (y1 - y0) * .84), sub, font=font(Wp * .045), fill=(220, 214, 230), anchor="mm")

def cherry(d, x, y, r):
    d.line([(x - r * .4, y - r * .6), (x + r * .3, y - r * 1.9), (x + r * .9, y - r * .5)], fill=(60, 130, 40, 255), width=int(r * .18))
    for dx in (-r * .55, r * .75):
        d.ellipse([x + dx - r * .7, y - r * .6, x + dx + r * .7, y + r * .8], fill=(220, 40, 50, 255), outline=INK, width=int(r * .14))
        d.ellipse([x + dx - r * .35, y - r * .35, x + dx - r * .05, y - r * .05], fill=(255, 190, 190, 255))
def seven(d, x, y, r): d.text((x, y), "7", font=font(r * 2.4), fill=(255, 70, 60), anchor="mm", stroke_width=int(r * .2), stroke_fill=(16, 12, 22))
def bell(d, x, y, r):
    d.pieslice([x - r, y - r * 1.1, x + r, y + r * .9], 180, 360, fill=(250, 200, 60, 255), outline=INK, width=int(r * .14))
    d.rectangle([x - r, y - r * .1, x + r, y + r * .5], fill=(250, 200, 60, 255), outline=INK, width=int(r * .14))
    d.ellipse([x - r * .25, y + r * .4, x + r * .25, y + r * .9], fill=(200, 140, 30, 255), outline=INK, width=int(r * .12))

def reels(d, Wp, Hp, syms, offs=(0, 0, 0), win=False):
    """Three-reel slot window, centre row at Hp*.50. syms: per reel list of 3 symbols (top, mid, bottom); offs: reel scroll in rows."""
    x0, x1, yc = Wp * .15, Wp * .85, Hp * .43; rw = (x1 - x0) / 3; rh = rw * .92
    d.rounded_rectangle([x0 - 40, yc - rh * 1.6, x1 + 40, yc + rh * 1.6], 70, fill=(120, 30, 60, 255), outline=INK, width=16)
    for i in range(3):
        rx0 = x0 + i * rw + 12; rx1 = x0 + (i + 1) * rw - 12
        tile = Image.new("RGBA", (int(rx1 - rx0), int(rh * 3)), (250, 246, 236, 255)); td = ImageDraw.Draw(tile)
        for k in range(-2, 6):
            s = syms[i][k % 3]; cy = (k + 0.5 - offs[i]) * rh; cx = tile.width / 2
            if -rh < cy < tile.height + rh:
                {"c": cherry, "7": seven, "b": bell}[s](td, cx, cy, rw * .22)
        d._image.paste(tile, (int(rx0), int(yc - rh * 1.5)), tile)
        d.rectangle([rx0, yc - rh * 1.5, rx1, yc + rh * 1.5], outline=INK, width=10)
    col = (255, 214, 64, 255) if win else (255, 255, 255, 220)
    d.line([(x0 - 30, yc), (x1 + 30, yc)], fill=col, width=12)

_J = {}
def ins_jackpot(t):
    """INSERT: laptop slot screen, 7-7-7 lands on 'won', then $50,000."""
    on = t >= W("won", 0, lead=0.15); k = on if on else round(t * 15)
    if k in _J: return _J[k]
    Wp, Hp = plate_size("bedroom"); im = Image.new("RGBA", (Wp, Hp), (10, 14, 30, 170)); d = ImageDraw.Draw(im)
    spin = 0 if on else (t * 9) % 3
    reels(d, Wp, Hp, [["b", "7", "c"], ["c", "7", "b"], ["b", "7", "c"]], offs=(0, 0, 0) if on else (spin, (spin + 1) % 3, (spin + 2) % 3), win=on)
    if on:
        d.text((Wp / 2, Hp * .15), "$50,000", font=font(Wp * .17), fill=(255, 214, 64), anchor="mm", stroke_width=14, stroke_fill=(16, 12, 22))
    if len(_J) < 200: _J[k] = im
    return im
_R = {}
def ins_rtp(t):
    """INSERT: RETURN TO PLAYER card; '94-98%' lands on '94'."""
    on = t >= W("94", 6, lead=0.15)
    if on in _R: return _R[on]
    Wp, Hp = plate_size("vault"); im = Image.new("RGBA", (Wp, Hp), (8, 16, 20, 150)); d = ImageDraw.Draw(im)
    card(d, Wp, Hp * .30, Hp * .58, "RETURN TO PLAYER", "94-98%" if on else "?", sub="most online slots" if on else None)
    _R[on] = im; return im
_H = {}
def ins_edge(t):
    """INSERT: $100 BET -> $96 BACK (on '$96') -> -$4 HOUSE EDGE (on 'four')."""
    st = 2 if t >= W("four", 8, lead=0.15) else 1 if t >= W("$96,", 7, lead=0.15) else 0
    if st in _H: return _H[st]
    Wp, Hp = plate_size("vault"); im = Image.new("RGBA", (Wp, Hp), (8, 16, 20, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([Wp * .07, Hp * .17, Wp * .93, Hp * .61], 60, fill=(18, 14, 28, 238), outline=(255, 214, 64, 255), width=14)
    d.text((Wp / 2, Hp * .215), "A 96% GAME", font=font(Wp * .056), fill=(245, 240, 230), anchor="mm")
    d.text((Wp * .30, Hp * .28), "BET", font=font(Wp * .05), fill=(200, 200, 210), anchor="mm")
    d.text((Wp * .30, Hp * .335), "$100", font=font(Wp * .12), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(16, 12, 22))
    if st >= 1:
        d.text((Wp * .70, Hp * .28), "BACK", font=font(Wp * .05), fill=(200, 200, 210), anchor="mm")
        d.text((Wp * .70, Hp * .335), "$96", font=font(Wp * .12), fill=(150, 230, 140), anchor="mm", stroke_width=8, stroke_fill=(16, 12, 22))
        d.text((Wp / 2, Hp * .39), "on average, over millions of spins", font=font(Wp * .036), fill=(200, 196, 214), anchor="mm")
    if st >= 2:
        d.text((Wp / 2, Hp * .465), "-$4", font=font(Wp * .15), fill=(255, 80, 70), anchor="mm", stroke_width=10, stroke_fill=(16, 12, 22))
        d.text((Wp / 2, Hp * .55), "HOUSE EDGE", font=font(Wp * .07), fill=(255, 214, 64), anchor="mm")
    _H[st] = im; return im
_N = {}
def ins_nearmiss(t):
    """INSERT: cherry, cherry ... third reel creeps and stops one row past the line (lands on 'past')."""
    t_stop = W("past", 10, lead=0.2); t_go = W("cherries,", 10, lead=0.3)
    if t < t_go: o3 = (t * 9) % 3; k = ("a", round(t * 15))
    elif t < t_stop:
        u = (t - t_go) / (t_stop - t_go); o3 = 0.35 + 2.0 * (1 - u) ** 2; k = ("b", round(t * 30))
    else: o3 = 0.35; k = "end"
    if k in _N: return _N[k]
    Wp, Hp = plate_size("vault"); im = Image.new("RGBA", (Wp, Hp), (8, 16, 20, 160)); d = ImageDraw.Draw(im)
    # reel 3: no cherry while spinning; then the cherry slides down from above and stops ~1/3 row short of the line
    reels(d, Wp, Hp, [["b", "c", "7"], ["7", "c", "b"], ["b", "7", "b"] if t < t_go else ["b", "c", "7"]], offs=(0, 0, o3 % 3))
    if k == "end":
        d.text((Wp / 2, Hp * .15), "NEAR MISS", font=font(Wp * .13), fill=(255, 214, 64), anchor="mm", stroke_width=12, stroke_fill=(16, 12, 22))
    if len(_N) < 300: _N[k] = im
    return im
_B = {}
def ins_brain(t):
    """INSERT: brain scan card - NEAR MISS lights up like a WIN (lands on 'reward')."""
    on = t >= W("reward", 11, lead=0.15); k = (on, int(t * 6) % 2 if on else 0)
    if k in _B: return _B[k]
    Wp, Hp = plate_size("bedroom"); im = Image.new("RGBA", (Wp, Hp), (10, 14, 30, 160)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([Wp * .07, Hp * .20, Wp * .93, Hp * .61], 60, fill=(18, 14, 28, 238), outline=(255, 214, 64, 255), width=14)
    d.text((Wp / 2, Hp * .245), "BRAIN REWARD SIGNAL", font=font(Wp * .05), fill=(245, 240, 230), anchor="mm")
    for j, (lab, x) in enumerate((("REAL WIN", .30), ("NEAR MISS", .70))):
        cx, cy, r = Wp * x, Hp * .39, Wp * .14
        glow = (255, 200, 60, 255) if (j == 0 or on) else (90, 90, 110, 255)
        if (j == 0 or on) and k[1]: glow = (255, 236, 140, 255)
        d.ellipse([cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25], fill=glow[:3] + (60,))
        d.ellipse([cx - r, cy - r * .8, cx + r, cy + r * .8], fill=(240, 160, 180, 255), outline=INK, width=10)
        for a in range(-2, 3): d.arc([cx - r * .8, cy - r * .6 + a * r * .22, cx + r * .8, cy + r * .2 + a * r * .22], 200, 340, fill=(200, 110, 140, 255), width=8)
        d.ellipse([cx - r * .25, cy - r * .2, cx + r * .25, cy + r * .2], fill=glow, outline=INK, width=6)
        d.text((cx, Hp * .50), lab, font=font(Wp * .05), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(16, 12, 22))
    d.text((Wp / 2, Hp * .565), "= SAME" if on else "", font=font(Wp * .06), fill=(255, 214, 64), anchor="mm")
    _B[k] = im; return im
_K = {}
def ins_bankrupt(t):
    """INSERT: Florida lottery study, +50% bankruptcy risk 3-5 years later (lands on '50%')."""
    on = t >= W("50%", 14, lead=0.15)
    if on in _K: return _K[on]
    Wp, Hp = plate_size("city"); im = Image.new("RGBA", (Wp, Hp), (14, 10, 18, 160)); d = ImageDraw.Draw(im)
    card(d, Wp, Hp * .30, Hp * .61, "MID-SIZE WINNERS", "+50%" if on else "...", col=(255, 90, 80), sub="more likely bankrupt 3-5 years later" if on else None)
    _K[on] = im; return im

KEYS = ["spin,", "broke", "won", "$50,000", "supercar", "park", "rooftop", "friends", "dream", "ads", "casino", "counting", "return", "player",
        "94", "98%", "96%", "$100", "$96", "four", "house", "edge", "jackpots", "math", "advertisement", "near", "miss", "cherries", "past",
        "brain", "reward", "wins", "bad", "again", "cut", "50%", "bankrupt", "home", "playing", "gamble", "math."]
ICONS = [  # (t0, emoji, dur, x, y) one every 3-5 s, beside the caption, never over faces
    (W("spin,", 0), "\U0001F3B0", 1.2, .89, .70), (W("supercar", 1), "\U0001F3CE️", 1.3, .11, .70),
    (W("bottle", 2), "\U0001F37E", 1.2, .89, .70), (W("ads", 3), "\U0001F4FA", 1.1, .11, .70),
    (W("counting", 4), "\U0001F9EE", 1.3, .89, .70), (W("sleeps.", 8), "\U0001F441️", 1.2, .11, .70),
    (W("advertisement.", 9), "\U0001F4E3", 1.3, .89, .70), (W("Brain", 11), "\U0001F9E0", 1.3, .11, .70),
    (W("again.", 12), "\U0001F501", 1.2, .89, .70), (W("cut", 13), "✂️", 1.2, .11, .70),
    (W("supercar", 15), "\U0001F697", 1.1, .89, .70), (W("math.", 17), "\U0001F9EE", 1.4, .11, .70)]

def C(style, x, y, h, **k): d = dict(style=style, x=x, y=y, h=h * 0.8); d.update(k); return d
T = lambda i: L[i][0] - 0.05
SHOTS = [
 # 1 hook: kid at home with laptop, spins ... shock on 'won' -> insert jackpot
 dict(t0=0, t1=W("just", 0, lead=0.3), set="bedroom",
      cam=[(0, .52, .72, .62), (W("bedroom", 0, lead=0.4), .50, .72, .56)],
      chars=[C("kid", .52, .96, .46, poses=[(0, "carry"), (W("broke", 0), "carry")], prop=[(0, "laptop")], seed=1)]),
 dict(t0=W("just", 0, lead=0.3), t1=T(1), set="bedroom", insert=ins_jackpot,
      cam=[(W("just", 0, lead=0.3), .5, .48, .86), (T(1), .5, .48, .80)]),
 # 2 desert mega city: kid walks in with keys, proud; shrug on "can't even park"
 dict(t0=T(1), t1=T(2), set="city",
      cam=[(T(1), .44, .70, .64), (W("supercar", 1, lead=0.4), .50, .71, .60), (T(2), .50, .71, .60)],
      chars=[C("kid", .38, .97, .46, walk=[(T(1), T(1) + 1.3, -0.2, .38)], poses=[(0, "idle"), (W("renting", 1), "proud"), (W("can't", 1), "shrug")], prop=[(W("renting", 1), "keys")], seed=1)]),
 # 3 rooftop party: friends walk in, everyone laughs; "That's the dream the ads sell you"
 dict(t0=T(2), t1=T(4), set="rooftop",
      cam=[(T(2), .50, .70, .66), (W("friends.", 2, lead=0.5), .50, .70, .62), (T(3), .50, .70, .62), (W("right?", 3, lead=0.3), .46, .71, .56), (T(4), .46, .71, .56)],
      chars=[C("kid", .42, .96, .46, poses=[(0, "proud"), (W("bottle", 2), "drink"), (W("suddenly,", 2), "laugh"), (T(3), "point")], prop=[(W("bottle", 2), "glass"), (T(3), None)], talk=[], seed=1),
             C("pal1", .74, .97, .42, walk=[(W("suddenly,", 2), W("suddenly,", 2) + 1.0, 1.25, .74)], poses=[(0, "laugh")], dir=-1, seed=2),
             C("pal2", .16, .98, .44, walk=[(W("lot", 2), W("lot", 2) + 1.0, -0.25, .16)], poses=[(0, "laugh"), (T(3), "drink")], prop=[(T(3), "glass")], seed=3)]),
 # 4 "You see," behind the scenes: the house - boss in the machine vault, laughs on 'counting'
 dict(t0=T(4), t1=T(6), set="vault",
      cam=[(T(4), .50, .70, .66), (W("counting", 4, lead=0.5), .50, .71, .58), (T(5), .50, .71, .58), (T(5) + 1.4, .54, .70, .62), (T(6), .54, .70, .62)],
      chars=[C("boss", .48, .96, .50, poses=[(0, "idle"), (W("upset", 4), "shrug"), (W("counting", 4), "laugh"), (T(5), "point")], prop=[(W("counting", 4), "coin"), (T(5), None)], talk=[(T(5), L[5][1])], seed=4)]),
 # 5 INSERT RTP 94-98%
 dict(t0=T(6), t1=T(7), set="vault", insert=ins_rtp, cam=[(T(6), .5, .48, .86), (T(7), .5, .48, .80)]),
 # 6 INSERT $100 -> $96 -> -$4 house edge
 dict(t0=T(7), t1=T(9), set="vault", insert=ins_edge, cam=[(T(7), .5, .48, .86), (T(9), .5, .48, .78)]),
 # 7 vault: boss with coin, jackpots are the advertisement
 dict(t0=T(9), t1=T(10), set="vault",
      cam=[(T(9), .50, .70, .62), (T(10), .48, .71, .56)],
      chars=[C("boss", .46, .96, .50, poses=[(0, "give"), (W("advertisement.", 9), "proud")], prop=[(0, "cash")], talk=[(L[9][0], L[9][1])], seed=4)]),
 # 8 INSERT near miss reels
 dict(t0=T(10), t1=T(11), set="vault", insert=ins_nearmiss, cam=[(T(10), .5, .48, .84), (T(11), .5, .48, .80)]),
 # 9 INSERT brain scan
 dict(t0=T(11), t1=T(12), set="bedroom", insert=ins_brain, cam=[(T(11), .5, .48, .86), (T(12), .5, .48, .80)]),
 # 10 bedroom: kid felt bad (sad) -> still wants to spin again (laptop)
 dict(t0=T(12), t1=T(13), set="bedroom",
      cam=[(T(12), .50, .72, .60), (T(13), .50, .72, .56)],
      chars=[C("kid", .50, .96, .46, poses=[(0, "sad"), (W("still", 12), "carry")], prop=[(W("still", 12), "laptop")], seed=1)]),
 # 11 bedroom: winnings back in, spin after spin; boss appears from the right taking his cut
 dict(t0=T(13), t1=T(14), set="bedroom",
      cam=[(T(13), .52, .71, .64), (W("house", 13, lead=0.5), .54, .71, .62), (T(14), .54, .71, .62)],
      chars=[C("kid", .38, .96, .46, poses=[(0, "carry"), (W("cut", 13), "shock")], prop=[(0, "laptop")], seed=1),
             C("boss", .74, .97, .48, walk=[(W("house", 13, lead=0.4), W("house", 13) + 0.8, 1.25, .74)], poses=[(0, "idle"), (W("cut", 13), "give")], prop=[(W("cut", 13), "cash")], dir=-1, seed=4)]),
 # 12 INSERT lottery study
 dict(t0=T(14), t1=T(15), set="city", insert=ins_bankrupt, cam=[(T(14), .5, .48, .86), (T(15), .5, .48, .80)]),
 # 13 city: kid alone, friends walk away
 dict(t0=T(15), t1=T(16), set="city",
      cam=[(T(15), .50, .71, .62), (T(16), .50, .71, .58)],
      chars=[C("kid", .40, .97, .46, poses=[(0, "sad")], seed=1),
             C("pal1", .70, .97, .42, walk=[(W("friends", 15), W("friends", 15) + 1.2, .70, 1.3)], poses=[(0, "idle")], seed=2)]),
 # 14 vault payoff: the house doesn't gamble, it does math (boss laughs with coins, slow push)
 dict(t0=T(16), t1=END + 1, set="vault",
      cam=[(T(16), .50, .70, .64), (W("Because", 17), .50, .71, .58), (END, .50, .71, .54)],
      chars=[C("boss", .48, .96, .50, poses=[(0, "point"), (W("Because", 17), "proud"), (W("math.", 17), "laugh")], prop=[(W("math.", 17), "coin")], talk=[(T(16), L[16][1])], seed=4)]),
]

for _s in SHOTS:   # readable medium size (cam h >= 0.6) so heads and feet stay in frame
    if _s.get("chars"): _s["cam"] = [(t, cx, max(cy, 0.69), max(h, 0.60)) for (t, cx, cy, h) in _s["cam"]]
