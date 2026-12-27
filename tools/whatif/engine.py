#!/usr/bin/env python3
"""Casa Lumi "What If" engine: flat, thick-outline characters acting in front of 3D plates (see sets.py).

An episode file (toon/whatif/episodes/*.py) defines LINES, SHOTS and the meta fields, then calls engine.main(globals()).
  python3 EP.py WORK tts                  voice + word clock  (Kokoro, free)
  python3 EP.py WORK --frame 0 1.5 12     preview stills into WORK/f_*.jpg
  python3 EP.py WORK sheet                one still per shot -> WORK/sheet.jpg
  python3 EP.py WORK render               WORK/out.mp4 (voice + music, loudness fixed)

World coordinates are plate pixels (1296x2304). A camera is (cx, cy, zoom); zoom 1 shows the full plate width.
"""
import json, math, os, re, subprocess, sys
from multiprocessing import Pool
import numpy as np, skia

W, H, FPS, PW, PH = 1080, 1920, 30, 1296, 2304
INK = '#231a2b'; YEL = '#ffd21f'; GRN = '#4be36a'; RED = '#ff4b3e'
FONTS = os.path.expanduser('~/.fonts')
def col(h, a=1.0):
    h = h.lstrip('#'); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255*a))
def fill(h, a=1.0): return skia.Paint(AntiAlias=True, Color=col(h, a))
def line(h, w, a=1.0): return skia.Paint(AntiAlias=True, Color=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
def lerp(a, b, u): return a+(b-a)*u
def ease(u): u = min(1, max(0, u)); return u*u*(3-2*u)
def pop(u): u = min(1, max(0, u)); return 1+2.2*(u-1)**3+1.2*(u-1)**2   # small overshoot
_tf = {}
def font(size, kind='title'):
    if kind not in _tf:
        if kind == 'title': _tf[kind] = skia.Typeface.MakeFromFile(f'{FONTS}/LilitaOne-Regular.ttf')
        else:   # static weight cut once from the variable Montserrat (OFL)
            wg = 850 if kind == 'cap' else 700; fp = f'{FONTS}/Montserrat-{wg}.ttf'
            if not os.path.exists(fp):
                from fontTools import ttLib; from fontTools.varLib.instancer import instantiateVariableFont
                instantiateVariableFont(ttLib.TTFont(f'{FONTS}/Montserrat.ttf'), {'wght': wg}).save(fp)
            _tf[kind] = skia.Typeface.MakeFromFile(fp)
    f = skia.Font(_tf[kind], size); f.setSubpixel(True); return f
def text(c, s, x, y, size, color='#ffffff', kind='title', out=0, outc=INK, align=.5, a=1.0, shadow=0):
    f = font(size, kind); w = f.measureText(s); x -= w*align
    if shadow: c.drawString(s, x+shadow*.5, y+shadow, f, line(outc, max(out, 1)*2, a)); c.drawString(s, x+shadow*.5, y+shadow, f, fill(outc, a))
    if out: c.drawString(s, x, y, f, line(outc, out*2, a))
    c.drawString(s, x, y, f, fill(color, a)); return w

# ------------------------------------------------------------------ character
CAST = {  # hair: beanie | bob | bun | short | judge | bald
    'lumi':    dict(skin='#e2a878', top='#1f8a86', top2='#f3c334', legs='#3a3f63', shoes='#f4efe4', hair='beanie', hc='#4a2a1c', cap='#f8c62c', cap2='#e2a511'),
    'sister':  dict(skin='#e2a878', top='#d9587a', top2='#ffffff', legs='#3a3f63', shoes='#ffffff', hair='bun', hc='#4a2a1c'),
    'auditor': dict(skin='#8d5a3c', top='#6b4a9c', top2='#f2ead8', legs='#2c2c3c', shoes='#1c1c26', hair='bob', hc='#20151c', glasses=1),
    'clerk':   dict(skin='#f0c3a0', top='#8fb4d8', top2='#c8452f', legs='#3c3c4c', shoes='#1c1c26', hair='short', hc='#b8642c', tie=1, bags=1),
    'judge':   dict(skin='#d99b76', top='#26222f', top2='#ffffff', legs='#26222f', shoes='#1c1c26', hair='short', hc='#e9e6ee', glasses=1),
}
BASE = dict(look=0., looky=0., turn=0., tilt=0., lid=0., wide=0., brow=0., browa=0., smile=.3, open=0., lean=0., bob=0., sit=0., sweat=0.,
            lh=(-1.72, -2.85), rh=(1.72, -2.85), lk=1, rk=1)   # hands relative to feet centre, height is about 9.6 units; negative = up
MOODS = {
    'calm': dict(), 'happy': dict(smile=1., open=.35, brow=.25), 'grin': dict(smile=1., lid=.25, brow=.1),
    'shock': dict(wide=1., open=1., smile=-.1, brow=.8), 'worry': dict(smile=-.55, brow=.3, browa=.7, wide=.25), 'scared': dict(smile=-.9, open=.3, brow=.6, browa=.9, wide=.8, sweat=1),
    'sly': dict(smile=.7, lid=.42, brow=-.1, browa=-.35), 'sleepy': dict(lid=.62, smile=-.15, brow=-.1), 'stern': dict(smile=-.6, browa=-.8, brow=-.25, lid=.15), 'flat': dict(smile=-.05, lid=.3),
    'relax': dict(lid=1., smile=.9),
}
def limb(pts, w, color, c, o=.13):
    p = skia.Path(); p.moveTo(*pts[0]); p.quadTo(*pts[1], *pts[2])
    c.drawPath(p, line(INK, w+2*o)); return lambda: c.drawPath(p, line(color, w))
def elbow(s, h, l1, l2, d):
    dx, dy = h[0]-s[0], h[1]-s[1]; L = max(.01, math.hypot(dx, dy)); R = l1+l2
    if L > R*.995: h = (s[0]+dx/L*R*.995, s[1]+dy/L*R*.995); dx, dy = h[0]-s[0], h[1]-s[1]; L = R*.995
    a = (l1*l1-l2*l2+L*L)/(2*L); k = math.sqrt(max(0, l1*l1-a*a)); mx, my = s[0]+dx*a/L, s[1]+dy*a/L
    return (mx-dy/L*k*d, my+dx/L*k*d), h
def hand(c, x, y, skin, d):
    c.drawCircle(x, y, .43, fill(INK)); c.drawCircle(x-.3*d, y-.2, .21, fill(INK)); c.drawCircle(x, y, .32, fill(skin)); c.drawCircle(x-.28*d, y-.19, .12, fill(skin))

def character(c, who, x, y, s, t=0., p=None, prop=None, flip=False, legs=True, tint=None, seed=0, talk=0.):
    """x,y = feet centre in world px, s = px per unit (about 9.6 units tall). p = pose dict (see BASE)."""
    k = CAST[who]; q = {**BASE, **(p or {})}; sk = k['skin']; seed = seed or sum(map(ord, who))
    br = math.sin(t*2.1+seed)*.045; bl = 1. if ((t+seed*.37) % 3.4) < .12 else 0.; hy = -6.05+q['sit']*1.7+br+q['bob']; tl = q['tilt']+1.6*math.sin(t*1.3+seed)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    c.drawOval(skia.Rect.MakeXYWH(-2.1, -.28, 4.2, .62), skia.Paint(AntiAlias=True, Color=col('#120a1c', .33), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .16))) if legs else None
    if tint:
        m = skia.ColorFilters.Blend(col(tint[0], tint[1]), skia.BlendMode.kSrcATop); c.saveLayer(None, skia.Paint(ColorFilter=m))
    sit = q['sit']; top = -5.55+sit*1.7+br+q['bob']; hip = -2.55+sit*1.7+q['bob']*.5
    if legs:
        for d in (-1, 1):
            if sit > .5: f = limb([(d*.55, hip), (d*1.5, hip-.55), (d*1.25, -.3)], .95, k['legs'], c)
            else: f = limb([(d*.52, hip), (d*.6, (hip-.3)/2), (d*.62, -.35)], .95, k['legs'], c)
            f(); fx = d*(1.3 if sit > .5 else .72); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx-.62+.12*d, -.55, 1.24, .6), .3, .3); c.drawRRect(r, fill(k['shoes'])); c.drawRRect(r, line(INK, .13))
    c.save(); c.translate(0, hip); c.rotate(q['lean']); c.translate(0, -hip)
    lsh, rsh = (-1.12, top+.62), (1.12, top+.62)
    def arm(sh, h, d, kk, front):
        L = max(1.12, math.hypot(h[0]-sh[0], h[1]-sh[1])*.515); e, h2 = elbow(sh, h, L, L, -d*kk); f = limb([sh, (e[0]*1.5-(sh[0]+h2[0])*.25, e[1]*1.5-(sh[1]+h2[1])*.25), h2], .84, k['top'], c); f()
        return h2
    # torso
    b = skia.Path(); b.moveTo(-.62, top); b.cubicTo(-1.5, top+.05, -1.55, top+.6, -1.5, top+1.4); b.lineTo(-1.42, hip+.15); b.quadTo(0, hip+.5, 1.42, hip+.15); b.lineTo(1.5, top+1.4); b.cubicTo(1.55, top+.6, 1.5, top+.05, .62, top); b.close()
    c.drawPath(b, fill(k['top'])); c.save(); c.clipPath(b, True)
    if who == 'lumi': c.drawRect(skia.Rect.MakeXYWH(-2, top+1.42, 4, .5), fill(k['top2'])); c.drawLine(0, top, 0, hip+.5, line(INK, .07, .6)); c.drawRect(skia.Rect.MakeXYWH(-2, hip-.12, 4, .6), fill('#176e6b'))
    elif who == 'judge': c.drawRect(skia.Rect.MakeXYWH(-.35, top, .7, 1.1), fill('#ffffff')); c.drawLine(0, top+.2, 0, hip, line('#3d374a', .08))
    else:
        v = skia.Path(); v.moveTo(-.55, top-.1); v.lineTo(0, top+1.05); v.lineTo(.55, top-.1); v.close(); c.drawPath(v, fill('#ffffff' if k.get('tie') else k['top2']))
        if k.get('tie'): v = skia.Path(); v.moveTo(-.14, top+.15); v.lineTo(.14, top+.15); v.lineTo(.27, top+1.9); v.lineTo(0, top+2.2); v.lineTo(-.27, top+1.9); v.close(); c.drawPath(v, fill(k['top2'])); c.drawPath(v, line(INK, .06))
    c.drawRect(skia.Rect.MakeXYWH(.75, top-1, 2, 6), fill('#1a1030', .14)); c.restore(); c.drawPath(b, line(INK, .14))
    if who == 'lumi': u = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-.78, top-.22, 1.56, .52), .24, .24); c.drawRRect(u, fill('#176e6b')); c.drawRRect(u, line(INK, .12))
    # head
    c.save(); c.translate(0, top+.1); c.rotate(tl); tu = q['turn']; hx = tu*.12
    c.drawRect(skia.Rect.MakeXYWH(-.42, -.5, .84, .75), fill(sk)); c.drawRect(skia.Rect.MakeXYWH(-.42, -.35, .84, .28), fill('#3a1420', .22))
    cy = -2.1; rx, ry = 1.72, 1.82
    if k['hair'] == 'bob': r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-2.05, cy-2.0, 4.1, 3.75), 1.5, 1.6); c.drawRRect(r, fill(k['hc'])); c.drawRRect(r, line(INK, .14))
    if k['hair'] == 'bun': c.drawCircle(.2, cy-2.25, .78, fill(k['hc'])); c.drawCircle(.2, cy-2.25, .78, line(INK, .14)); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-1.95, cy-1.9, 3.9, 3.0), 1.5, 1.5); c.drawRRect(r, fill(k['hc'])); c.drawRRect(r, line(INK, .14))
    if k['hair'] == 'judge':
        for i in range(5):
            for d in (-1, 1): c.drawCircle(d*(1.72+.08*(i % 2)), cy-1.0+i*.62, .5, fill(k['hc'])); c.drawCircle(d*(1.72+.08*(i % 2)), cy-1.0+i*.62, .5, line(INK, .11))
    if k['hair'] in ('beanie', 'short', 'judge'):
        for d in (-1, 1):
            ex = d*1.68-tu*.35; c.drawOval(skia.Rect.MakeXYWH(ex-.38, cy-.15, .76, .95), fill(sk)); c.drawOval(skia.Rect.MakeXYWH(ex-.38, cy-.15, .76, .95), line(INK, .13)); c.drawArc(skia.Rect.MakeXYWH(ex-.16, cy+.08, .34, .48), 200 if d < 0 else -20, -140 if d > 0 else 140, False, line(INK, .07, .7))
    hd = skia.Path(); hd.moveTo(-rx, cy-.2); hd.cubicTo(-rx, cy-ry*1.12, rx, cy-ry*1.12, rx, cy-.2); hd.cubicTo(rx, cy+1.0, .95, cy+ry, 0, cy+ry); hd.cubicTo(-.95, cy+ry, -rx, cy+1.0, -rx, cy-.2); hd.close()
    c.drawPath(hd, fill(sk)); c.save(); c.clipPath(hd, True)
    sh = skia.Path(); sh.addOval(skia.Rect.MakeXYWH(-2.75, cy-3.0, 4.1, 5.3)); sh.setFillType(skia.PathFillType.kInverseWinding); c.drawPath(sh, fill('#8a2f3a', .16))
    for d in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(d*1.08+hx*2-.36, cy+.52, .72, .4), fill('#ff5a4a', .24))
    c.restore(); c.drawPath(hd, line(INK, .14))
    # eyes
    wd, lid = q['wide'], max(q['lid'], bl)
    for d in (-1, 1):
        ex, ey = d*.68+tu*.42, cy-.02; a, bb = .40+.07*wd, .47+.13*wd; r = skia.Rect.MakeXYWH(ex-a, ey-bb, 2*a, 2*bb)
        if lid > .93: c.drawArc(skia.Rect.MakeXYWH(ex-a, ey-.28, 2*a, .55), 10, 160, False, line(INK, .13)); continue
        c.save(); pth = skia.Path(); pth.addOval(r); c.clipPath(pth, True); c.drawOval(r, fill('#ffffff'))
        px, py = ex+q['look']*.19, ey+q['looky']*.2+.02; pr = .25-.05*wd; c.drawCircle(px, py, pr, fill('#2b1712')); c.drawCircle(px-.08, py-.1, .075, fill('#ffffff'))
        if lid > .02: c.drawRect(skia.Rect.MakeXYWH(ex-a, ey-bb, 2*a, 2*bb*lid), fill(sk)); c.drawRect(skia.Rect.MakeXYWH(ex-a, ey-bb+2*bb*lid-.05, 2*a, .1), fill(INK))
        c.restore(); c.drawOval(r, line(INK, .11))
        if k.get('bags'): c.drawArc(skia.Rect.MakeXYWH(ex-.36, ey+.25, .72, .5), 20, 140, False, line('#8a4a5a', .08, .8))
        if k.get('glasses'): r2 = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex-.6, ey-.58, 1.2, 1.2), .42, .42); c.drawRRect(r2, fill('#cfeaff', .16)); c.drawRRect(r2, line('#e0b04a' if who == 'judge' else '#f0584a', .11))
    if k.get('glasses'): c.drawLine(tu*.42-.1, cy-.02, tu*.42+.1, cy-.02, line('#e0b04a' if who == 'judge' else '#f0584a', .11))
    for d in (-1, 1):
        ex, ey = d*.68+tu*.42, cy-.72-.34*q['brow']-.1*wd; an = q['browa']*.24*d; c.drawLine(ex-.36, ey-an, ex+.36, ey+an, line(k['hc'] if who != 'judge' else '#bdb8c6', .17))
    nx = tu*.62; c.drawOval(skia.Rect.MakeXYWH(nx-.27, cy+.38, .54, .44), fill('#c04a3a', .30)); c.drawArc(skia.Rect.MakeXYWH(nx-.27, cy+.36, .54, .46), 0, 180, False, line(INK, .09))
    # mouth
    op = max(q['open'], talk); sm = q['smile']; mx, my, mw = tu*.5, cy+1.12, .52-.12*max(0, op-.5)
    if op < .12:
        m = skia.Path(); m.moveTo(mx-mw, my-.17*sm); m.quadTo(mx, my+.34*sm, mx+mw, my-.17*sm); c.drawPath(m, line(INK, .12))
    else:
        m = skia.Path(); u = my-.16*sm-.12*op; m.moveTo(mx-mw, u); m.quadTo(mx, u+.16*sm, mx+mw, u); m.cubicTo(mx+mw*.95, u+.75*op+.12, mx-mw*.95, u+.75*op+.12, mx-mw, u); m.close()
        c.drawPath(m, fill('#5a1620')); c.save(); c.clipPath(m, True); c.drawRect(skia.Rect.MakeXYWH(mx-mw, u-.1, 2*mw, .23), fill('#ffffff')); c.drawOval(skia.Rect.MakeXYWH(mx-.3, u+.38*op+.1, .6, .5), fill('#f07a80')); c.restore(); c.drawPath(m, line(INK, .11))
    if q['sweat'] > .1:
        for i, (dx, ph) in enumerate(((-1.3, 0.), (1.35, .5))): u = (t*.7+ph) % 1; yy = cy-.55+u*1.1; z = skia.Path(); z.moveTo(dx, yy-.26); z.quadTo(dx+.22, yy+.12, dx, yy+.16); z.quadTo(dx-.22, yy+.12, dx, yy-.26); c.drawPath(z, fill('#9fdcff', q['sweat']*(1-u))); c.drawPath(z, line(INK, .05, q['sweat']*(1-u)))
    # hair front
    hc = k['hc']
    if k['hair'] == 'beanie':
        c.save(); c.translate(0, -.2)
        for i in range(4): z = skia.Path(); xx = -1.25+i*.72+hx; z.moveTo(xx-.32, cy-1.12); z.quadTo(xx-.2, cy-.62-.1*(i % 2), xx+.18, cy-.72); z.lineTo(xx+.42, cy-1.12); z.close(); c.drawPath(z, fill(hc)); c.drawPath(z, line(INK, .09))
        z = skia.Path(); z.moveTo(-1.74, cy-1.0); z.cubicTo(-1.75, cy-3.05, 1.75, cy-3.05, 1.74, cy-1.0); z.close(); c.drawPath(z, fill(k['cap'])); c.save(); c.clipPath(z, True)
        for i in range(-3, 4): e = skia.Path(); e.moveTo(i*.5, cy-1.0); e.quadTo(i*.42, cy-2.1, i*.12, cy-2.7); c.drawPath(e, line(k['cap2'], .1))
        c.drawRect(skia.Rect.MakeXYWH(.95, cy-3, 1.2, 2.2), fill('#8a4a00', .18)); c.restore(); c.drawPath(z, line(INK, .14))
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-1.88, cy-1.38, 3.76, .62), .3, .3); c.drawRRect(r, fill(k['cap'])); [c.drawLine(-1.5+i*.375, cy-1.25, -1.5+i*.375, cy-.9, line(k['cap2'], .09)) for i in range(9)]; c.drawRRect(r, line(INK, .14))
        c.drawCircle(0, cy-2.72, .42, fill('#fff6dc')); c.drawCircle(0, cy-2.72, .42, line(INK, .13)); c.restore()
    elif k['hair'] == 'short':
        z = skia.Path(); z.moveTo(-1.78, cy-.1); z.cubicTo(-2.1, cy-2.6, 2.1, cy-2.6, 1.78, cy-.1); z.quadTo(1.5, cy-.9, 1.1, cy-1.02); z.lineTo(.6, cy-.82); z.lineTo(.2, cy-1.1); z.lineTo(-.4, cy-.8); z.lineTo(-.9, cy-1.1); z.quadTo(-1.5, cy-.9, -1.78, cy-.1); z.close(); c.drawPath(z, fill(hc)); c.drawPath(z, line(INK, .13))
    else:
        z = skia.Path(); z.moveTo(-1.8, cy-.05); z.cubicTo(-2.0, cy-2.55, 2.0, cy-2.55, 1.8, cy-.05); z.cubicTo(1.5, cy-1.0, .6, cy-1.25, -.35, cy-1.35); z.quadTo(-1.4, cy-1.0, -1.8, cy-.05); z.close(); c.drawPath(z, fill(hc)); c.drawPath(z, line(INK, .13))
    c.restore()
    # arms on top
    P = {}
    for z, sh, d in (('l', lsh, -1), ('r', rsh, 1)): P[z] = arm(sh, (q[z+'h'][0], q[z+'h'][1]+sit*1.7+br*1.2), d, q[z+'k'], 1)
    if prop: prop(c, P, t)
    for z, d in (('l', -1), ('r', 1)): hand(c, *P[z], sk, d)
    c.restore()
    if tint: c.restore()
    c.restore()

def pose(t, keys):
    """keys = [(time, mood or dict, ...extra dicts)], eased between keys over .28 s."""
    def full(k):
        o = dict(BASE)
        for x in k[1:]: o.update(MOODS[x] if isinstance(x, str) else x)
        return o
    cur = full(keys[0])
    for k in keys[1:]:
        if t < k[0]: break
        n = full(k); u = ease((t-k[0])/.28)
        cur = {a: (tuple(lerp(p, r, u) for p, r in zip(cur[a], n[a])) if isinstance(n[a], tuple) else lerp(cur[a], n[a], u)) for a in n}
    return cur

# ------------------------------------------------------------------ props (drawn in character units) and inserts (world px)
def p_phone(which='r', glow=1):
    def f(c, P, t):
        x, y = P[which]; r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x-.42, y-1.25, .84, 1.5), .15, .15); c.drawRRect(r, fill('#1c1c28')); c.drawRRect(r, line(INK, .12)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x-.32, y-1.12, .64, 1.2), .08, .08), fill('#3a3f63'))
    return f
def rr(c, x, y, w, h, r, f, o=0, oc=INK):
    q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r); c.drawRRect(q, fill(f))
    if o: c.drawRRect(q, line(oc, o))
def money(v): return f'${v:,.0f}'
def phone_big(c, cx, cy, s, rot, screen, skin='#e2a878', sleeve='#1f8a86'):
    """Large phone in a hand. screen(c) draws inside 0..520 x 0..1000."""
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(s, s)
    c.drawPath(_wrist(), fill(sleeve)); c.drawPath(_wrist(), line(INK, 16)); rr(c, -190, 330, 420, 330, 150, skin, 16)
    rr(c, -290, -540, 580, 1090, 80, '#1b1b26', 16); c.save(); c.translate(-260, -510); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(520, 1030), 56, 56), True); screen(c); c.restore()
    for i in range(4): rr(c, 236, 40+i*118, 150, 104, 52, skin, 14)
    c.save(); c.translate(-300, 190); c.rotate(24); rr(c, -62, -210, 124, 420, 62, skin, 14); rr(c, -38, -186, 76, 84, 36, '#f6cfae'); c.restore(); c.restore()
def _wrist():
    p = skia.Path(); p.moveTo(-150, 600); p.lineTo(190, 600); p.lineTo(330, 1500); p.lineTo(-60, 1500); p.close(); return p
def coins(c, t, x, y, n, col1='#59c46a', spread=560, seed=1, g=760):
    """bills falling / bursting upward from x,y."""
    r = np.random.RandomState(seed)
    for i in range(n):
        vx, vy, a, w = r.uniform(-spread, spread), r.uniform(-1250, -520), r.uniform(0, 360), r.uniform(-260, 260); px, py = x+vx*t, y+vy*t+g*t*t
        c.save(); c.translate(px, py); c.rotate(a+w*t); c.scale(1, .55+.45*abs(math.cos(t*5+i))); rr(c, -58, -30, 116, 60, 8, col1, 5, '#1d5a2c'); c.drawCircle(0, 0, 17, line('#1d5a2c', 5)); c.restore()

def bank_card(c, x, y, s, rot, num, hi=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-392, -232, 810, 500), 44, 44), skia.Paint(AntiAlias=True, Color=col('#120a1c', .4), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
    rr(c, -405, -250, 810, 500, 44, '#2453b8', 12); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-405, -250, 810, 500), 44, 44), True); c.drawCircle(330, -210, 330, fill('#3f74e0')); c.drawCircle(420, -260, 230, fill('#6b9bf5')); c.restore()
    text(c, 'MY BANK', -350, -160, 58, align=0); rr(c, -350, -105, 118, 88, 14, '#f0c24a', 7); c.drawLine(-350, -61, -232, -61, line(INK, 5)); c.drawLine(-291, -105, -291, -17, line(INK, 5))
    text(c, 'ACCOUNT NUMBER', -350, 60, 34, '#cfe0ff', 'body', align=0)
    if hi: rr(c, -372, 78, 744*hi, 118, 22, '#ffd21f')
    text(c, num, -350, 172, 104, INK if hi > .5 else '#ffffff', align=0); c.restore()
def monitor(c, x, y, s, ui, w=1040, h=800):
    """Big computer screen; ui(c) draws inside 0..w x 0..h."""
    c.save(); c.translate(x, y); c.scale(s, s); rr(c, -90, h/2, 180, 150, 12, '#8b93a0', 12); rr(c, -230, h/2+130, 460, 46, 20, '#a5adb8', 12); rr(c, -w/2-34, -h/2-34, w+68, h+76, 38, '#2a2d38', 14)
    c.translate(-w/2, -h/2); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(w, h), 16, 16), True); c.drawRect(skia.Rect.MakeWH(w, h), fill('#f4f7fb')); ui(c); c.restore()
def stack(c, x, y, s, n, seed=0):
    """Pile of banded bills, n rows high, seen from the front."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for i in range(n):
        for j in range(3-(i % 2)): a = -270+j*180+(i % 2)*90; rr(c, a, -62*(i+1), 176, 60, 8, '#58c06a', 7, '#1d5a2c'); rr(c, a+62, -62*(i+1), 52, 60, 2, '#f4ead0', 4, '#1d5a2c')
    c.restore()
def stamp(c, s, x, y, size, t, color=RED, rot=-9):
    if t < 0: return
    k = 1+.7*(1-ease(t/.16)); w = font(size).measureText(s); c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k); rr(c, -w/2-44, -size*.86, w+88, size*1.26, 22, '#fff4e6', 14, color); text(c, s, 0, size*.13, size, color); c.restore()

def rain(c, t, n, seed=1, speed=640, size=1.15):
    """steady rain of bills over the whole plate."""
    r = np.random.RandomState(seed)
    for i in range(n):
        x, y0, v, a, w = r.uniform(40, PW-40), r.uniform(0, PH+200), r.uniform(.75, 1.25)*speed, r.uniform(0, 360), r.uniform(-150, 150); y = (y0+v*t) % (PH+200)-100
        c.save(); c.translate(x+34*math.sin(t*2.4+i), y); c.rotate(a+w*t); c.scale(size, size*(.45+.55*abs(math.cos(t*3.1+i)))); rr(c, -58, -30, 116, 60, 8, '#59c46a', 5, '#1d5a2c'); c.drawCircle(0, 0, 17, line('#1d5a2c', 5)); c.restore()

# ------------------------------------------------------------------ frame
_img = {}
def plate(name, blur=0):
    k = (name, blur)
    if k not in _img:
        im = skia.Image.open(f'{E["PLATES"]}/{name}.jpg')
        if im.width() != PW: im = im.resize(PW, PH, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        if blur:
            sf = skia.Surface(PW, PH); sf.getCanvas().drawImage(im, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur, skia.TileMode.kClamp))); im = sf.makeImageSnapshot()
        _img[k] = im
    return _img[k]
E = {}
def cam_at(sh, t):
    k = sh['cam']; a, b = k if isinstance(k[0], (tuple, list)) else (k, k); u = t/max(.01, sh['dur']); m = sh.get('move', 'slow'); u = ease(u*1.0) if m == 'slow' else ease(min(1, t/float(m)))
    return [lerp(a[i], b[i], u) for i in range(3)]
def draw(T):
    sf = skia.Surface(W, H); c = sf.getCanvas(); sh = next((s for s in reversed(E['SH']) if T >= s['t0']-1e-6), E['SH'][0]); t = T-sh['t0']
    cx, cy, z = cam_at(sh, t); cx += 2.5*math.sin(T*.9); cy += 2.5*math.sin(T*1.23)
    vw, vh = PW/z*(W/H)/(PW/PH), PH/z; cx = min(max(cx, vw/2), PW-vw/2); cy = min(max(cy, vh/2), PH-vh/2)
    def view(par=1.0):
        k = H/vh*(1+(z-1)*(par-1)*.35); c.translate(W/2, H/2); c.scale(k, k); c.translate(-cx-(cx-PW/2)*(par-1), -cy)
    sm = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    c.save(); view(); c.drawImage(plate(sh['set'], sh.get('blur', 0)), 0, 0, sm); c.restore()
    if sh.get('draw'): c.save(); view(sh.get('par', 1.08)); sh['draw'](c, t, T); c.restore()
    if sh.get('front'):  # redraw the front of a desk (everything below plate y) over the character
        y = sh['front']; c.save(); view(); c.clipRect(skia.Rect.MakeLTRB(-50, y, PW+50, PH+50), True); c.drawImage(plate(sh['set'], sh.get('blur', 0)), 0, 0, sm); c.restore()
        if sh.get('over'): c.save(); view(sh.get('par', 1.08)); sh['over'](c, t, T); c.restore()
    g = skia.GradientShader.MakeRadial((W/2, H*.46), H*.66, [col('#0a0418', 0), col('#0a0418', 0), col('#0a0418', sh.get('vig', .42))], [0, .55, 1]); c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    if sh.get('grade'): c.drawRect(skia.Rect.MakeWH(W, H), fill(*sh['grade']))
    if sh.get('hud'): sh['hud'](c, t, T)
    for o in E['OVER']: o(c, T)
    caption(c, T)
    return sf
def label(s, color=YEL, y=300, size=104, at=0., rot=-2.5, until=None):
    """Big pop-in word(s) at the top; s may be a list of (text, color) rows."""
    rows = s if isinstance(s, list) else [(s, color)]
    def f(c, t, T):
        for i, r in enumerate(rows):
            a = at+i*.16 if len(r) < 3 else r[2]
            if t < a or (until and t > until): continue
            k = pop((t-a)/.26); c.save(); c.translate(W/2, y+i*size*1.08); c.rotate(rot); w = font(size).measureText(r[0]); q = min(1, 960/w); c.scale(k*q, k*q); text(c, r[0], 0, 0, size, r[1], out=11, shadow=9); c.restore()
    return f
def counter(s, color='#ffffff'): return lambda c, t, T: text(c, s, W/2, 150, 58, color, out=6, shadow=4)
def caption(c, T):
    for a, b, s in E['CAP']:
        if a <= T < b: text(c, s, W/2, 1452, 62, '#ffffff', 'cap', out=6, shadow=3); return

# ------------------------------------------------------------------ audio
def tts(work, lines, say, voice='am_michael', speed=1.12, gap=.16):
    import soundfile as sfl; from kokoro_onnx import Kokoro
    D = os.path.expanduser('~/tts_models'); k = Kokoro(D+'/kokoro-v1.0.onnx', D+'/voices-v1.0.bin'); SR = 24000; t = 0.; seg = []; words = []; L = []
    for i, l in enumerate(lines):
        g = gap
        if isinstance(l, tuple): l, g = l
        a, SR = k.create(say.get(i, l), voice=voice, speed=speed, lang='en-us'); a = a.astype(np.float32); nz = np.where(np.abs(a) > .012)[0]; a = a[max(0, nz[0]-120):nz[-1]+700]; d = len(a)/SR
        ws = l.split(); wt = [max(2, len(re.sub(r'[^A-Za-z0-9]', '', w)))+(3 if w[-1] in ',.:?!' else 0) for w in ws]
        for j, w in enumerate(ws): wt[j] = 3.2*len(re.sub(r'\D', '', w))+6 if re.search(r'\d', w) else wt[j]
        cu = 0.
        for w, x in zip(ws, wt): s = t+.02+(d-.05)*cu/sum(wt); cu += x; words.append(dict(w=w, s=round(s, 3), e=round(t+.02+(d-.05)*cu/sum(wt), 3), line=i))
        L.append(dict(i=i, s=round(t, 3), e=round(t+d, 3))); seg.append((t, a)); t += d+g
    dur = t+.55; out = np.zeros(int(dur*SR)+10, np.float32)
    for s, a in seg: o = int(s*SR); out[o:o+len(a)] += a
    sfl.write(f'{work}/vo.wav', out, SR); json.dump(dict(words=words, lines=L, dur=round(dur, 3)), open(f'{work}/timing.json', 'w'))
    print(f'{len(words)} words, {dur:.1f} s, {len(words)/dur:.2f} w/s'); [print(x['i'], x['s'], x['e'], lines[x['i']][0] if isinstance(lines[x['i']], tuple) else lines[x['i']]) for x in L]
def music(dur, chords, bpm=76, turn=None, SR=48000):
    """Soft pad + slow bells. No drums, no ticks, no whooshes (user feedback 24 Dec). turn = second when the mood goes dark."""
    n = int(dur*SR); out = np.zeros(n); bar = 60/bpm*4; r = np.random.RandomState(4); i = 0; t = 0.
    f = lambda m: 440*2**((m-69)/12)
    while t < dur:
        dark = turn is not None and t >= turn-bar/2; ch = [x-(1 if dark and j == 1 else 0)-(5 if dark else 0) for j, x in enumerate(chords[i % len(chords)])]; m = int((bar+1.4)*SR); x = np.arange(m)/SR; env = np.minimum(1, x/.7)*np.minimum(1, np.maximum(0, (bar+1.4-x)/1.4)); a = np.zeros(m)
        for nn in ch: a += sum(np.sin(2*np.pi*f(nn)*(1+dt)*x+ph)*g for dt, ph, g in ((-.0017, 0, .5), (.0017, 1, .5), (0, 2, .18)))+.1*np.sin(4*np.pi*f(nn)*x)
        a += .9*np.sin(2*np.pi*f(ch[0]-12)*x); a *= env*.05; s = int(t*SR); e = min(n, s+m); out[s:e] += a[:e-s]
        for b in range(4 if not dark else 2):
            tb = t+b*bar/(4 if not dark else 2); nn = ch[(b*2+i) % 3]+12; m2 = int(1.8*SR); x = np.arange(m2)/SR; b1 = np.sin(2*np.pi*f(nn)*x)*np.exp(-x*2.6)*np.minimum(1, x/.012)*.045; s = int(tb*SR); e = min(n, s+m2)
            if s < n: out[s:e] += b1[:e-s]
        t += bar; i += 1
    return out*np.minimum(1, np.arange(n)/SR/.6)*np.minimum(1, (n-np.arange(n))/SR/.9)
def ding(SR=48000):
    x = np.arange(int(.9*SR))/SR; return (np.sin(2*np.pi*1318*x)*np.exp(-x*6)+np.where(x > .11, np.sin(2*np.pi*1760*(x-.11))*np.exp(-(x-.11)*6), 0))*np.minimum(1, x/.006)*.09
def mix(work, ep):
    import soundfile as sfl; from scipy.signal import resample_poly
    v, sr = sfl.read(f'{work}/vo.wav'); v = resample_poly(v, 2, 1); n = int(E['DUR']*48000); v = np.pad(v, (0, max(0, n-len(v))))[:n]; v = v/np.sqrt((v[np.abs(v) > .01]**2).mean())*.13
    m = music(E['DUR'], ep['CHORDS'], ep.get('BPM', 76), ep['TURN']() if ep.get('TURN') else None); m = m/np.sqrt((m**2).mean())*.13*10**(-17/20); a = v+m
    for t in ep.get('DINGS', lambda: [])(): d = ding(); s = int(t*48000); a[s:s+len(d)] += d[:max(0, n-s)]
    sfl.write(f'{work}/mix.wav', np.stack([a, a], 1)/max(1, np.abs(a).max()/.95), 48000)

def _chunk(a):
    k, f0, f1, work = a; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '1', f'{work}/c{k}.mp4'], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(draw(i/FPS).makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close(); p.wait(); return k
def build(work, ep):
    tm = json.load(open(f'{work}/timing.json')); ws = tm['words']; E.update(DUR=tm['dur'], PLATES=ep.get('PLATES', f'{work}/plates'), OVER=ep.get('OVERLAYS', []), TM=tm)
    def at(a):   # (line, word index) or line -> seconds
        i, j = a if isinstance(a, tuple) else (a, 0); w = [x for x in ws if x['line'] == i]; return w[j]['s']
    E['at'] = at; S = [dict(s) for s in ep['SHOTS']]
    for s in S: s['t0'] = at(s['at'])+s.get('off', 0)
    S[0]['t0'] = 0.
    for s, n in zip(S, S[1:]+[dict(t0=tm['dur'])]): s['dur'] = n['t0']-s['t0']
    E['SH'] = S; cap = []; cur = []
    def flush():
        if cur: cap.append([cur[0]['s'], cur[-1]['e'], ' '.join(x['w'] for x in cur)]); cur.clear()
    for w in ws:
        if cur and (w['line'] != cur[-1]['line'] or len(cur) >= 3 or len(' '.join(x['w'] for x in cur))+len(w['w']) > 17): flush()
        cur.append(w)
        if w['w'][-1] in '.,?!': flush()
    flush()
    for a, b in zip(cap, cap[1:]): a[1] = b[0] if b[0]-a[1] < .5 else a[1]+.15
    E['CAP'] = [x for x in cap if x[0] >= ep.get('CAP_FROM', 0)]
def main(ep):
    work = sys.argv[1]; os.makedirs(work, exist_ok=True); cmd = sys.argv[2]
    if cmd == 'tts': return tts(work, ep['LINES'], ep.get('SAY', {}), speed=ep.get('SPEED', 1.12))
    build(work, ep)
    if cmd == '--frame':
        for t in sys.argv[3:]: draw(float(t)).makeImageSnapshot().save(f'{work}/f_{t}.jpg', skia.kJPEG)
    elif cmd == 'sheet':
        S = E['SH']; n = len(S); C = 8; sf = skia.Surface(C*270, -(-n//C)*480); c = sf.getCanvas()
        for i, s in enumerate(S): im = draw(s['t0']+s['dur']*float(sys.argv[3] if len(sys.argv) > 3 else .6)).makeImageSnapshot(); c.drawImageRect(im, skia.Rect.MakeXYWH(i % C*270, i//C*480, 268, 478), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); text(c, f"{i} {s['t0']:.1f}s", i % C*270+6, i//C*480+22, 20, YEL, out=2, align=0)
        sf.makeImageSnapshot().save(f'{work}/sheet.jpg', skia.kJPEG); print([round(s['dur'], 1) for s in S])
    elif cmd == 'render':
        N = int(E['DUR']*FPS); P = 4; ed = [round(i*N/P) for i in range(P+1)]
        with Pool(P) as p: p.map(_chunk, [(k, ed[k], ed[k+1], work) for k in range(P)])
        open(f'{work}/l.txt', 'w').write(''.join(f"file 'c{k}.mp4'\n" for k in range(P))); mix(work, ep)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', f'{work}/l.txt', '-i', f'{work}/mix.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000,volume=0.6dB,alimiter=limit=0.84:level=false', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{work}/out.mp4'], check=True); print(f'{work}/out.mp4', round(E['DUR'], 1), 's')
