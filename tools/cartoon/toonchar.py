"""Flat 2D cartoon characters for cartoon shorts (rick-style-short, cloud version).

Loose, hand-drawn look: white wonky head overlapping a bean body (the clothes ARE the body inside one outline),
black stick limbs, dot eyes, chattering mouth. Characters are always flat to camera; the scene light is applied
as a soft gradient from the key-light side (never painted in), and a violet shadow is cast on the ground.

draw(style, pose, t, light_deg, talk=0..1, seed) -> RGBA PIL image (feet at bottom centre), height = H_PX.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

H_PX = 900            # drawing height in px (feet to hat top area)
W_PX = 720
INK = (30, 25, 36, 255)

def _rng(seed): return random.Random(seed)

def blob(cx, cy, rx, ry, seed, n=48, wob=0.035, squash_top=1.0):
    r = _rng(seed); ph = [r.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + wob * (math.sin(2 * a + ph[0]) + 0.6 * math.sin(3 * a + ph[1]) + 0.4 * math.sin(5 * a + ph[2]))
        y = math.sin(a); yy = y * (squash_top if y < 0 else 1)
        pts.append((cx + rx * math.cos(a) * k, cy + ry * yy * k))
    return pts

def bean(cx, top, bot, w, seed, lean=0.0):
    """chef-barrel body: wider at the bottom, no straight lines."""
    r = _rng(seed); pts = []; n = 56
    h = bot - top
    for i in range(n):
        a = 2 * math.pi * i / n
        y = math.sin(a)                       # -1 top, +1 bottom
        width = w * (0.78 + 0.22 * (y + 1) / 2) * (1 + 0.04 * math.sin(3 * a + seed))
        yy = top + h * (0.5 + 0.5 * y)
        x = cx + width / 2 * math.cos(a) + lean * (0.5 - (yy - top) / h) * h * 0.25
        pts.append((x, yy))
    return pts

def limb(d, p0, p1, p2, wid):
    d.line([p0, p1, p2], fill=INK, width=wid, joint="curve")
    for p in (p0, p1, p2):
        d.ellipse([p[0] - wid / 2, p[1] - wid / 2, p[0] + wid / 2, p[1] + wid / 2], fill=INK)

def ik(sh, hand, L1, L2, bend=1):
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]; dist = math.hypot(dx, dy)
    dist = min(dist, (L1 + L2) * 0.999); a0 = math.atan2(dy, dx)
    c = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist); c = max(-1, min(1, c))
    a = a0 + bend * math.acos(c)
    return (sh[0] + L1 * math.cos(a), sh[1] + L1 * math.sin(a))

STYLES = {
    # body colour, accent, hat, head tint, height scale, width scale
    "hero":      dict(body=(38, 58, 112), accent=(222, 214, 196), hat="tophat", hatc=(30, 28, 36), size=1.0, wide=1.0, face=0),
    "townA":     dict(body=(140, 62, 48), accent=(232, 210, 160), hat="tricorn", hatc=(54, 44, 40), size=0.95, wide=1.15, face=1),
    "townB":     dict(body=(86, 112, 64), accent=(240, 230, 210), hat="bonnet", hatc=(236, 222, 190), size=0.88, wide=1.05, face=2),
    "townC":     dict(body=(168, 128, 52), accent=(90, 60, 40), hat="cap", hatc=(70, 60, 90), size=0.92, wide=1.25, face=3),
    "islandA":   dict(body=(232, 120, 60), accent=(255, 240, 200), hat="straw", hatc=(226, 190, 110), size=0.95, wide=1.1, face=4),
    "islandB":   dict(body=(60, 150, 160), accent=(250, 230, 120), hat="wrap", hatc=(220, 60, 70), size=0.9, wide=1.15, face=5),
    "bartender": dict(body=(110, 40, 46), accent=(246, 240, 226), hat="none", hatc=(0, 0, 0), size=0.95, wide=1.3, face=6, apron=True),
    "drinker":   dict(body=(190, 70, 110), accent=(250, 220, 120), hat="straw", hatc=(210, 180, 100), size=0.9, wide=1.1, face=7),
    "guard":     dict(body=(70, 70, 80), accent=(180, 160, 90), hat="cap", hatc=(40, 40, 50), size=1.0, wide=1.2, face=8),
}

def mouth_shape(talk, t, pose, seed):
    if pose == "laugh": return "laugh"
    if pose in ("shock",): return "o"
    if pose in ("sad",): return "frown"
    if talk > 0.08:                     # talk = VO loudness 0..1 at this frame; shape changes on 2s
        k = int(t * 12) % 2
        if talk > 0.55: return ["open", "wide"][k]
        if talk > 0.25: return ["mid", "open"][k]
        return ["closed", "mid"][k]
    return "smile" if pose in ("give", "drink", "proud", "point") else "flat"

def draw(style, pose="idle", t=0.0, light_deg=-35, talk=0.0, seed=0, prop=None, walk=0.0, face_dir=1, prev_pose=None, k=1.0):
    """prev_pose/k: blend from the previous pose (k 0->1, eased by the caller) so limbs never jump."""
    S = STYLES[style]; img = Image.new("RGBA", (W_PX, H_PX), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    sc = S["size"]; cx = W_PX / 2; ground = H_PX - 30
    # moving-hold layer: breath + sway (two incommensurate sines)
    br = 1 + 0.015 * math.sin(t * 2 * math.pi / 2.7 + seed)
    sway = 6 * math.sin(t * 2 * math.pi / 4.1 + seed * 1.7)
    def body_of(p):
        b, l = 0, 0
        if p == "laugh": b = 14 * abs(math.sin(t * 9 + seed)); l = -0.5 + 0.15 * math.sin(t * 9 + seed)
        if p == "sad": l = 0.35
        if p == "shock": b = -10
        if p == "proud": l = -0.15
        return b, l
    b1, l1 = body_of(pose)
    if prev_pose is not None and k < 1:
        b0, l0 = body_of(prev_pose); bob = b0 + (b1 - b0) * k; lean = l0 + (l1 - l0) * k
    else:
        bob, lean = b1, l1
    if walk: bob = 10 * abs(math.sin(walk * math.pi))
    body_h = 330 * sc * br; body_w = 250 * sc * S["wide"]
    hip_y = ground - 210 * sc; top = hip_y - body_h + 40 - bob; bot = hip_y + 40 - bob
    bx = cx + sway
    # legs (behind body)
    lw = int(24 * sc + 3)
    for side in (-1, 1):
        hipx = bx + side * body_w * 0.18
        ph = walk * math.pi + (0 if side < 0 else math.pi)
        fx = hipx + side * 18 + (38 * math.sin(ph) if walk else 0)
        fy = ground - (22 * max(0, math.cos(ph)) if walk else 0)
        knee = ik((hipx, bot - 30), (fx, fy), 120 * sc, 120 * sc, bend=-side * 0.3 if not walk else -1)
        limb(d, (hipx, bot - 30), knee, (fx, fy), lw)
        d.ellipse([fx - 30 * sc + side * 10, fy - 14, fx + 30 * sc + side * 10, fy + 10], fill=INK)
    # body
    bp = bean(bx, top, bot, body_w, seed + 3, lean=lean)
    d.polygon(bp, fill=S["body"] + (255,), outline=INK, width=int(5 * sc + 2))
    if S.get("apron"):
        ap = bean(bx, top + body_h * 0.42, bot - 8, body_w * 0.62, seed + 9)
        d.polygon(ap, fill=S["accent"] + (255,), outline=INK, width=5)
    else:  # collar / buttons accent
        d.polygon(blob(bx + lean * 30, top + 46, body_w * 0.17, 26, seed + 5, wob=0.08), fill=S["accent"] + (255,), outline=INK, width=4)
        for k in range(3):
            yy = top + 100 + k * 55
            d.ellipse([bx - 6 + lean * 20, yy - 6, bx + 6 + lean * 20, yy + 6], fill=INK)
    # arms (from shoulders)
    aw = int(21 * sc + 3)
    shL = (bx - body_w * 0.36 + lean * 40, top + 70); shR = (bx + body_w * 0.36 + lean * 40, top + 70)
    L = 115 * sc
    hands = arm_targets(pose, t, shL, shR, L, seed, bx, top, bot, body_w, face_dir)
    if prev_pose is not None and k < 1:
        h0 = arm_targets(prev_pose, t, shL, shR, L, seed, bx, top, bot, body_w, face_dir)
        # arc, not a straight line: lift the mid-way point a little (principle 1.6)
        arc = math.sin(math.pi * k) * 0.12 * L
        hands = [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - arc) for a, b in zip(h0, hands)]
    for sh, hd, b in ((shL, hands[0], 1), (shR, hands[1], -1)):
        el = ik(sh, hd, L, L, bend=b)
        limb(d, sh, el, hd, aw)
        d.ellipse([hd[0] - 15 * sc, hd[1] - 15 * sc, hd[0] + 15 * sc, hd[1] + 15 * sc], fill=(255, 255, 255, 255), outline=INK, width=5)
    # prop in right hand (carry = held in both hands in front of the body; drink = drawn after the head)
    if prop and pose == "carry": draw_prop(d, prop, ((hands[0][0] + hands[1][0]) / 2, hands[0][1] + 10), sc * 1.9, t)
    elif prop and pose != "drink": draw_prop(d, prop, hands[1], sc, t)
    # head (white, wonky, overlapping body top)
    hr = 108 * sc; hx = bx + lean * 70 + 4 * math.sin(t * 1.3 + seed); hy = top - hr * 0.55
    if pose == "laugh": hy += 6 * math.sin(t * 9 + seed)
    hp = blob(hx, hy, hr * 0.92, hr * 1.04, seed + 11, wob=0.05)
    d.polygon(hp, fill=(250, 248, 244, 255), outline=INK, width=int(5 * sc + 2))
    # shade crescent (cool) on the side away from the light
    lx = math.cos(math.radians(light_deg))
    cres = blob(hx - lx * hr * 0.55, hy + hr * 0.12, hr * 0.32, hr * 0.8, seed + 12, wob=0.03)
    shade = Image.new("L", img.size, 0); ImageDraw.Draw(shade).polygon(cres, fill=70)
    hm = Image.new("L", img.size, 0); ImageDraw.Draw(hm).polygon(blob(hx, hy, hr * 0.86, hr * 0.98, seed + 11, wob=0.05), fill=255)
    from PIL import ImageChops
    shade = ImageChops.multiply(shade, hm).filter(ImageFilter.GaussianBlur(6))
    img.paste((200, 196, 222, 255), (0, 0), shade)
    d = ImageDraw.Draw(img)
    face(d, hx + face_dir * 10, hy, hr, S["face"], mouth_shape(talk, t, pose, seed), t, seed, pose)
    hat(d, S["hat"], S["hatc"], hx, hy, hr, sc, seed)
    if prop and pose == "drink": draw_prop(d, prop, (hx + hr * 0.75, hy + hr * 0.75), sc, t)
    return img

def body_w_hint(bw): return bw

def arm_targets(pose, t, shL, shR, L, seed, bx, top, bot, bw, fd):
    w = 0.08 * math.sin(t * 3.1 + seed)
    rest = [(shL[0] - 30, shL[1] + 1.75 * L), (shR[0] + 30, shR[1] + 1.75 * L)]
    if pose == "laugh":
        k = 8 * math.sin(t * 9 + seed)
        return [(bx - bw * 0.15, bot - 90 + k), (bx + bw * 0.2, bot - 100 - k)]
    if pose == "point":
        return [rest[0], (shR[0] + 1.85 * L * fd, shR[1] - 0.55 * L + 8 * math.sin(t * 2))]
    if pose == "carry":
        return [(bx - 70, top + 150), (bx + 70, top + 150)]
    if pose == "shrug":
        return [(shL[0] - 1.2 * L, shL[1] - 0.6 * L), (shR[0] + 1.2 * L, shR[1] - 0.6 * L)]
    if pose == "give" or pose == "proud":
        return [rest[0], (shR[0] + 1.7 * L * fd, shR[1] + 0.25 * L)]
    if pose == "drink":
        return [rest[0], (bx + body_w_hint(bw) * 0.55, top - 10)]
    if pose == "sad":
        return [(shL[0] + 10, shL[1] + 1.8 * L), (shR[0] - 10, shR[1] + 1.8 * L)]
    if pose == "shock":
        return [(shL[0] - 1.3 * L, shL[1] - 1.1 * L), (shR[0] + 1.3 * L, shR[1] - 1.1 * L)]
    if pose == "write":
        return [(bx - 40, bot - 120), (bx + 60, bot - 110 + 10 * math.sin(t * 14))]
    if pose == "talk":
        return [rest[0], (shR[0] + 1.3 * L, shR[1] + 0.7 * L + 25 * math.sin(t * 4 + seed))]
    return [(rest[0][0], rest[0][1] + 6 * w), (rest[1][0], rest[1][1] - 6 * w)]

def face(d, hx, hy, hr, kind, mouth, t, seed, pose):
    r = _rng(seed + kind)
    ex = hr * (0.30 + 0.05 * (kind % 3)); ey = hy - hr * (0.12 + 0.03 * (kind % 2))
    blink = (int(t * 24) + seed * 37) % int(24 * (2.4 + (seed % 3))) < 4
    big = 1.6 if pose == "shock" else 1.0
    for s in (-1, 1):
        x = hx + s * ex
        if blink or pose == "laugh":
            d.arc([x - 16, ey - 12, x + 16, ey + 12], 200 if pose == "laugh" else 20, 340 if pose == "laugh" else 160, fill=INK, width=7)
        else:
            rr = (10 + (kind % 3) * 2) * big
            d.ellipse([x - rr, ey - rr * 1.25, x + rr, ey + rr * 1.25], fill=INK)
        # brows: every character different
        tilt = [6, -8, 0, 10, -4, 4, -10, 8, 12][kind % 9] * (-1 if pose == "sad" else 1)
        by = ey - 38 - (10 if pose in ("shock", "laugh") else 0)
        d.line([(x - 18, by + s * tilt * 0.5), (x + 18, by - s * tilt * 0.5)], fill=INK, width=7)
    if kind in (1, 3, 8):    # nose for some
        d.arc([hx - 12, hy - 4, hx + 18, hy + 26], 270, 90, fill=INK, width=5)
    if kind in (3, 8):       # moustache
        d.line([(hx - 34, hy + 34), (hx, hy + 28), (hx + 34, hy + 34)], fill=INK, width=8, joint="curve")
    my = hy + hr * 0.48; mw = hr * 0.34
    if mouth == "laugh":
        d.chord([hx - mw * 1.3, my - 30, hx + mw * 1.3, my + 48], 0, 180, fill=(120, 30, 40, 255), outline=INK, width=6)
    elif mouth == "o":
        d.ellipse([hx - 18, my - 14, hx + 18, my + 30], fill=(120, 30, 40, 255), outline=INK, width=6)
    elif mouth == "open":
        d.chord([hx - mw, my - 18, hx + mw, my + 30], 0, 180, fill=(120, 30, 40, 255), outline=INK, width=6)
    elif mouth == "wide":
        d.ellipse([hx - mw * 0.9, my - 6, hx + mw * 0.9, my + 22], fill=(120, 30, 40, 255), outline=INK, width=6)
    elif mouth == "mid":
        d.ellipse([hx - mw * 0.5, my - 4, hx + mw * 0.5, my + 16], fill=(120, 30, 40, 255), outline=INK, width=6)
    elif mouth == "smile":
        d.arc([hx - mw, my - 30, hx + mw, my + 14], 20, 160, fill=INK, width=7)
    elif mouth == "frown":
        d.arc([hx - mw * 0.8, my, hx + mw * 0.8, my + 34], 200, 340, fill=INK, width=7)
    else:
        d.line([(hx - mw * 0.6, my + 4), (hx + mw * 0.5, my)], fill=INK, width=7)

def hat(d, kind, col, hx, hy, hr, sc, seed):
    c = col + (255,); top = hy - hr * 0.86
    if kind == "tophat":
        d.polygon(blob(hx, top + 4, hr * 1.15, 22, seed + 21, wob=0.06), fill=c, outline=INK, width=6)
        d.polygon([(hx - hr * 0.62, top), (hx - hr * 0.55, top - hr * 1.05), (hx + hr * 0.6, top - hr * 1.0), (hx + hr * 0.66, top)], fill=c, outline=INK, width=7)
        d.rectangle([hx - hr * 0.6, top - 40, hx + hr * 0.64, top - 18], fill=(120, 40, 50, 255))
        d.line([(hx - hr * 0.35, top - hr * 0.9), (hx - hr * 0.3, top - 50)], fill=(90, 90, 110, 255), width=6)  # sheen panel
    elif kind == "tricorn":
        d.polygon([(hx - hr * 1.2, top + 10), (hx, top - hr * 0.7), (hx + hr * 1.2, top + 10), (hx, top + 30)], fill=c, outline=INK, width=7)
        d.ellipse([hx - 10, top - hr * 0.3, hx + 10, top - hr * 0.3 + 20], fill=(210, 180, 80, 255))
    elif kind == "bonnet":
        d.polygon(blob(hx, top + 20, hr * 1.02, hr * 0.55, seed + 22, wob=0.05), fill=c, outline=INK, width=6)
    elif kind == "cap":
        d.chord([hx - hr * 0.85, top - hr * 0.45, hx + hr * 0.85, top + hr * 0.5], 180, 360, fill=c, outline=INK, width=6)
        d.polygon(blob(hx + hr * 0.6, top + 6, hr * 0.5, 13, seed + 23), fill=c, outline=INK, width=5)
    elif kind == "straw":
        d.polygon(blob(hx, top + 8, hr * 1.4, 26, seed + 24, wob=0.08), fill=c, outline=INK, width=6)
        d.chord([hx - hr * 0.6, top - hr * 0.55, hx + hr * 0.6, top + 30], 180, 360, fill=c, outline=INK, width=6)
        d.line([(hx - hr * 0.6, top + 2), (hx + hr * 0.6, top + 2)], fill=(170, 60, 50, 255), width=10)
    elif kind == "wrap":
        d.polygon(blob(hx, top + 10, hr * 0.95, hr * 0.5, seed + 25, wob=0.12), fill=c, outline=INK, width=6)
        d.ellipse([hx + hr * 0.4, top - hr * 0.35, hx + hr * 0.8, top + 5], fill=c, outline=INK, width=5)

def draw_prop(d, prop, hand, sc, t):
    x, y = hand; q = max(1.0, sc)
    if prop == "ice":
        d.polygon([(x - 70 * q, y - 60 * q), (x + 60 * q, y - 70 * q), (x + 70 * q, y + 30 * q), (x - 60 * q, y + 40 * q)], fill=(190, 230, 250, 255), outline=INK, width=6)
        d.polygon([(x - 70 * q, y - 60 * q), (x + 60 * q, y - 70 * q), (x + 40 * q, y - 95 * q), (x - 85 * q, y - 82 * q)], fill=(225, 245, 255, 255), outline=INK, width=6)
        d.line([(x - 40 * q, y - 40 * q), (x + 20 * q, y - 46 * q)], fill=(255, 255, 255, 255), width=8)
    elif prop == "glass":
        d.polygon([(x - 26, y - 70), (x + 26, y - 70), (x + 20, y + 10), (x - 20, y + 10)], fill=(240, 180, 90, 230), outline=INK, width=6)
        d.rectangle([x - 16, y - 60, x + 2, y - 44], fill=(220, 245, 255, 255), outline=INK, width=3)
        d.rectangle([x + 2, y - 46, x + 18, y - 30], fill=(220, 245, 255, 255), outline=INK, width=3)
    elif prop == "paper":
        d.polygon([(x - 80, y - 110), (x + 70, y - 120), (x + 80, y + 20), (x - 70, y + 30)], fill=(236, 228, 206, 255), outline=INK, width=6)
        for k in range(5):
            d.line([(x - 55, y - 85 + k * 22), (x + 55, y - 92 + k * 22)], fill=(90, 80, 70, 255), width=6)
    elif prop == "quill":
        d.line([(x, y), (x + 30, y - 90)], fill=(240, 240, 240, 255), width=14)

def lit(img, light_deg, color=(255, 240, 220), strength=0.32, ambient=(0.80, 0.82, 0.92)):
    """half-Lambert style gradient across the card from the key side; tint by key and ambient colour."""
    a = np.asarray(img).astype(np.float32); h, w = a.shape[:2]
    lx, ly = math.cos(math.radians(light_deg)), math.sin(math.radians(light_deg))
    yy, xx = np.mgrid[0:h, 0:w]; g = ((xx / w - 0.5) * lx + (yy / h - 0.5) * ly) * 1.6 + 0.5
    g = np.clip(g, 0, 1)[..., None]
    key = np.array(color, np.float32) / 255; amb = np.array(ambient, np.float32)
    m = amb * (1 - g) + key * (1 - strength + strength * 1.5 * g) * g + amb * 0 
    m = amb * (1 - g) + key * g
    a[..., :3] = np.clip(a[..., :3] * (0.82 + 0.3 * g) * m, 0, 255)
    return Image.fromarray(a.astype(np.uint8))

def shadow(img, light_deg, color=(70, 50, 120), opacity=0.45, flat=0.22):
    """cast shadow: silhouette squashed onto the ground and sheared away from the key light."""
    al = img.split()[3]; w, h = img.size
    sh = Image.new("RGBA", img.size, color + (0,)); sh.putalpha(al.point(lambda v: int(v * opacity)))
    lx = math.cos(math.radians(light_deg))
    shear = -lx * 1.4
    nh = max(4, int(h * flat))
    sh = sh.resize((w, nh), Image.BILINEAR)
    pad = int(abs(shear) * nh) + 10
    canvas = Image.new("RGBA", (w + 2 * pad, nh), (0, 0, 0, 0)); canvas.paste(sh, (pad, 0))
    canvas = canvas.transform(canvas.size, Image.AFFINE, (1, shear, -shear * nh, 0, 1, 0), Image.BILINEAR)
    return canvas.filter(ImageFilter.GaussianBlur(3)), pad

# ---------------------------------------------------------------- 3D look (v2, user feedback 10 Dec 2026)
import cv2
def shade3d(img, light_deg, key=(255, 240, 220), amb=(0.8, 0.82, 0.92), spec=0.35, rim=0.35):
    """Inflate the flat drawing into rounded, vinyl-toy volumes and light them with the scene key light.
    Every region bounded by ink (body, head, hat, apron, props) and every ink stroke (limbs) becomes a dome:
    height from the distance to its edge -> normals -> Lambert + soft spec + rim + edge occlusion."""
    a = np.asarray(img).astype(np.float32) / 255.0
    rgb, al = a[..., :3], a[..., 3]
    lum = rgb.mean(axis=2)
    inside = (al > 0.5).astype(np.uint8)
    ink = ((lum < 0.2) & (al > 0.5)).astype(np.uint8)
    reg = inside & (1 - ink)
    # small ink marks (buttons, eyes, brows) must not crease the surface: drop them from the boundary mask
    nlab, lab, stats, _ = cv2.connectedComponentsWithStats(ink, 8)
    small = np.isin(lab, np.where(stats[:, cv2.CC_STAT_AREA] < 900)[0]) & (lab > 0)
    reg_d = (reg | small.astype(np.uint8)).astype(np.uint8)
    d_reg = cv2.distanceTransform(reg_d, cv2.DIST_L2, 5)
    d_ink = cv2.distanceTransform(ink, cv2.DIST_L2, 3)
    R = 60.0
    hr = np.sqrt(np.clip(1 - (1 - np.clip(d_reg / R, 0, 1)) ** 2, 0, 1)) * R
    hi = np.sqrt(np.clip(1 - (1 - np.clip(d_ink / 9.0, 0, 1)) ** 2, 0, 1)) * 9.0
    h = np.where(reg_d > 0, hr, hi * 0.9)
    h = cv2.GaussianBlur(h, (0, 0), 3.5)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    lx, ly = math.cos(math.radians(light_deg)), math.sin(math.radians(light_deg))
    L = np.array([lx * 0.75, ly * 0.75 - 0.25, 0.62]); L /= np.linalg.norm(L)
    ndl = np.clip((n * L).sum(axis=2), 0, 1)
    Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
    sp = np.clip((n * Hv).sum(axis=2), 0, 1) ** 36
    kc = np.array(key, np.float32) / 255; ac = np.array(amb, np.float32)
    shade = ac * 0.55 + kc * (0.25 + 0.75 * ndl[..., None])
    out = rgb * shade
    out += (sp[..., None] * spec) * (0.5 * kc + 0.5 * rgb)            # soft sheen (tinted, never a white blob)
    rimv = (1 - n[..., 2]) ** 2 * np.clip(-(n[..., 0] * -lx + n[..., 1] * -ly), 0, 1)
    out += rimv[..., None] * rim * kc * 0.6
    out *= (0.82 + 0.18 * np.clip(d_reg / 10, 0, 1))[..., None] * (reg[..., None] > 0) + (reg[..., None] == 0)   # edge occlusion
    a[..., :3] = np.clip(out, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))
