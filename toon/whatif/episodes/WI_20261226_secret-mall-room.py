"""What If You Secretly Lived Inside a Mall?
Real case: a group of artists kept a hidden, furnished room inside Providence Place mall (Rhode Island) for about four years
until they were caught in 2007; one was convicted of misdemeanor trespassing and banned from the mall.
New plates (built here, not in tools/whatif/sets.py):  python3 THIS.py PLATEDIR sets [--scale .25 --samples 12] [names]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, '../../../tools/whatif'); sys.path.insert(0, TOOLS)

if len(sys.argv) > 2 and sys.argv[2] == 'sets':
    import sets as S
    from sets import *
    def t_blocks(a, b):
        def d(g, w, h):
            g.rectangle((0, 0, w, h), fill=b)
            for j in range(4):
                for i in range(3): x = i*w/2-(w/4 if j % 2 else 0); g.rectangle((x+4, j*h/4+4, x+w/2-4, (j+1)*h/4-4), fill=a)
        return S.tex(f'bl{a[1:]}{b[1:]}', (256, 256), d)
    def t_shop(bg, sign):
        def d(g, w, h):
            g.rectangle((0, 0, w, h), fill='#bfe6f5')
            for i in range(4): g.rectangle((20+i*120, 260, 110+i*120, 470), fill=bg)
            for i in range(4): g.ellipse((40+i*120, 200, 90+i*120, 250), fill=sign)
            g.rectangle((0, 470, w, h), fill='#e8e2d4')
        return S.tex(f'sh{bg[1:]}{sign[1:]}', (512, 512), d)
    @plate
    def mall_hall():
        quad(0, -5, 0, 10, 12, mat('#ffffff', .25, img=t_tiles('#efe6d6', '#d9cdb8'), rep=(8, 9)))
        wall(0, 0, 10, 6, mat('#f4efe6', .8)); [side(s*4.2, -5, 12, 6, mat('#efe8dc', .8)) for s in (-1, 1)]
        for x, bg, sg, aw in ((-1.95, '#f2a65a', '#e2603a', '#e2603a'), (1.95, '#9fd3e8', '#2f7fa8', '#2f7fa8')):
            quad(x, -.03, 1.2, 1.5, 2.2, mat('#ffffff', .2, emit=.35, img=t_shop(bg, sg)), (math.pi/2, 0, 0))
            box(x, -.1, 2.35, 1.8, .3, .25, mat(aw, .6), .04); box(x, -.04, 2.75, 1.4, .08, .45, mat('#ffffff', .5, emit=.6), .03)
            for dx in (-.8, .8): box(x+dx, -.08, 0, .1, .12, 2.35, mat('#d8d0c0'), .01)
        box(0, -.02, 0, 1.2, .04, 3.0, mat('#b9bec6', .9), .01); box(.2, -.05, 0, .62, .05, 1.55, mat('#a5abb4', .7), .01); ball(.4, -.1, .8, .035, mat('#e0b04a', .3, metal=1))
        box(0, -.01, 3.6, 10, .05, .12, mat('#d8d0c0'), .01)
        for x in (-3.4, 3.4): plant(x, -1.2, 1.4)
        for x in (-2.6, 2.6): box(x, -2.2, 0, 1.4, .45, .42, mat('#c9a26b', .6), .03); box(x, -2.2, .42, 1.5, .5, .06, mat('#8a5630', .5), .02)
        for i in range(3): box(0, -1-1.4*i, 5.95, 2.4, .9, .05, mat('#ffffff', emit=1.5), .01)
        world('#fff3e0', .35); light('AREA', (0, -4.5, 5.5), 170, '#fff4e4', 4, (math.radians(25), 0, 0)); cam((0, -7.6, 1.85), (0, 0, 1.85), 30)
    @plate
    def secret_room():
        wall(0, 0, 6, 4.2, mat('#ffffff', .95, img=t_blocks('#9aa0a8', '#7d838c'), rep=(6, 4)))
        for s in (-1, 1): side(s*3, -3.5, 7, 4.2, mat('#8c929b', .95))
        quad(0, -3.5, 0, 6, 7, mat('#7b7f86', .85)); quad(0, -3.5, 4.2, 6, 7, mat('#5e636b', .95), (math.pi, 0, 0))
        for i in range(3): cyl(-2+i*2, -.4, 3.9, .07, 6, mat('#a7adb5', .4, metal=.5), .005, rot=(0, math.pi/2, 0)).location = (0, -.3-.25*i, 3.9-.15*i)
        box(2.4, -.05, 0, .9, .06, 2.0, mat('#6a5a4a', .6), .02); ball(2.1, -.1, 1.0, .04, mat('#c9ccd2', .3, metal=1))
        quad(0, -1.9, .012, 3.4, 2.0, mat('#b8433a', 1)); quad(0, -1.9, .016, 3.0, 1.6, mat('#d9b48a', 1))
        world('#9fb0c8', .45); light('AREA', (0, -4.2, 3.9), 210, '#ffe2b8', 3, (math.radians(30), 0, 0)); light('POINT', (-1.6, -.6, 3.2), 40, '#ffd08a', .3); cam((0, -6.4, 1.75), (0, 0, 1.7), 31)
    a = [x for x in sys.argv[1:] if x != 'sets']; sys.argv = [sys.argv[0]] + a; S.main(); sys.exit()

import engine as g
from engine import *

LINES = [
    "What if you secretly lived inside a shopping mall?",                          # 0
    "You find a forgotten room hidden inside a giant mall.",                       # 1
    ("It's not on any map. Nobody has been in there for years.", .25),             # 2
    "But you can't just walk in with a couch. So you get careful.",                # 3
    "Step one, you carry big things in during the day, like any other shopper.",   # 4
    "Step two, you build a little wall, so nobody sees your door.",                # 5
    "Step three, a couch. Then a TV. Then a fancy china cabinet.",                 # 6
    ("At night, the only sound is a guard's radio, far away.", .3),                # 7
    "Month two, your lamps run on the mall's own power.",                          # 8
    "Year two. Friends come over. A table, a sofa, a game console.",               # 9
    ("Year four. You finally feel safe. This is home.", .35),                      # 10
    "Then one afternoon, you come back with a friend.",                            # 11
    ("And you hear it. A radio.", .3),                                             # 12
    ("Not far away this time. Right outside your door.", .25),                     # 13
    "Security has found your little room. Then the police.",                       # 14
    "You get a trespassing conviction, and a ban from the mall.",                  # 15
    ("Four years living in the mall. And now you can't even go shopping there.", 0),  # 16
]
SAY = {}
SPEED, BPM, CAP_FROM = 1.12, 80, 2.0
CHORDS = [(53, 57, 60), (50, 53, 57), (46, 50, 53), (48, 52, 55)]   # F - Dm - Bb - C (new key/tempo vs E001)
TURN = lambda: E['at'](12)
DINGS = lambda: []
DARK = ('#1a2350', .32)
CAST['guard'] = dict(skin='#c98a64', top='#2b3a5c', top2='#f0c24a', legs='#26304a', shoes='#1c1c26', hair='short', hc='#2a1c14')
CAST['friend'] = dict(skin='#f0c3a0', top='#7cb342', top2='#ffffff', legs='#3a3f63', shoes='#ffffff', hair='bob', hc='#8a3b1c')
M = lambda *a: {**{k: v for m in a if isinstance(m, str) for k, v in MOODS[m].items()}, **{k: v for m in a if isinstance(m, dict) for k, v in m.items()}}

# ---- flat props in world px
def couch(c, x, y, s=1., k=1.):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s*pop(k), s*pop(k)); rr(c, -260, -230, 520, 150, 40, '#2f8f86', 10); rr(c, -300, -120, 600, 120, 36, '#2f8f86', 10)
    for d in (-1, 1): rr(c, d*280-40, -170, 80, 170, 30, '#257a72', 10)
    rr(c, -250, -10, 40, 30, 8, '#5a3a2a', 6); rr(c, 210, -10, 40, 30, 8, '#5a3a2a', 6); c.restore()
def tv(c, x, y, s=1., k=1., on=0, t=0):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s*pop(k), s*pop(k)); rr(c, -150, -120, 300, 120, 14, '#8a5630', 9); rr(c, -170, -330, 340, 220, 22, '#26262f', 10)
    rr(c, -150, -312, 300, 184, 12, '#4fc3f7' if on else '#3a3f63'); 
    if on: [c.drawCircle(-60+i*60, -220+20*math.sin(t*4+i), 18, fill('#ffd21f')) for i in range(3)]
    c.restore()
def hutch(c, x, y, s=1., k=1.):
    if k <= 0: return
    c.save(); c.translate(x, y); c.scale(s*pop(k), s*pop(k)); rr(c, -150, -520, 300, 520, 18, '#9c5a2c', 10); rr(c, -170, -540, 340, 50, 16, '#7a4220', 9)
    for j in range(2):
        rr(c, -120, -470+j*150, 240, 120, 10, '#cfe6ef', 7)
        for i in range(3): c.drawCircle(-70+i*70, -405+j*150, 30, fill('#ffffff')); c.drawCircle(-70+i*70, -405+j*150, 30, line('#2f7fa8', 6))
    rr(c, -120, -150, 240, 120, 10, '#8a4a24', 7); c.restore()
def lampclamp(c, x, y, on=1, s=1.):
    c.save(); c.translate(x, y); c.scale(s, s)
    if on: c.drawCircle(0, 40, 150, skia.Paint(AntiAlias=True, Color=col('#ffd98a', .35), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
    q = skia.Path(); q.moveTo(-60, 0); q.lineTo(60, 0); q.lineTo(30, -70); q.lineTo(-30, -70); q.close(); c.drawPath(q, fill('#c9ccd2')); c.drawPath(q, line(INK, 8)); c.drawCircle(0, 10, 26, fill('#fff3c4' if on else '#9aa0a8')); c.restore()
def cable(c, pts):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; c.drawPath(p, line(INK, 16)); c.drawPath(p, line('#f0c24a', 8))
def blocks(c, x, y, n):
    for i in range(n):
        r, k = divmod(i, 3); rr(c, x+k*150-(75 if r % 2 else 0), y-(r+1)*90, 146, 86, 6, '#a7adb5', 7)
def boxk(c, P, t):
    x, y = P['l']; X, Y = P['r']; cx, cy = (x+X)/2, (y+Y)/2; rr(c, cx-1.6, cy-2.4, 3.2, 2.4, .2, '#c99a5a', .14); c.drawLine(cx-1.6, cy-1.2, cx+1.6, cy-1.2, line('#a87a3a', .14))
def couchk(c, P, t):
    x, y = P['l']; X, Y = P['r']; cx, cy = (x+X)/2, (y+Y)/2; rr(c, cx-3.6, cy-2.0, 7.2, 1.6, .5, '#2f8f86', .14); rr(c, cx-4.0, cy-.6, 8.0, 1.3, .45, '#2f8f86', .14)
def radio(c, P, t):
    x, y = P['r']; rr(c, x-.38, y-1.4, .76, 1.6, .14, '#2a2d38', .12); c.drawLine(x+.22, y-1.4, x+.22, y-2.3, line(INK, .16)); rr(c, x-.26, y-1.2, .52, .5, .06, '#7fd39a')
def flash(c, P, t):
    x, y = P['r']; rr(c, x-.22, y-1.1, .44, 1.2, .1, '#3a3f63', .1); c.drawCircle(x, y-1.2, .28, fill('#fff3c4'))
def mallmap(c, t, T):
    c.save(); c.translate(648, 1150); c.rotate(-4); rr(c, -470, -620, 940, 1240, 30, '#fffaf0', 12)
    text(c, 'MALL MAP', 0, -520, 84, INK)
    for i, (x, y, w, h, cl, nm) in enumerate(((-400, -440, 380, 300, '#f2a65a', 'SHOES'), (20, -440, 380, 300, '#9fd3e8', 'TOYS'), (-400, -100, 380, 300, '#c5e1a5', 'FOOD'), (20, -100, 380, 300, '#f8bbd0', 'BOOKS'), (-400, 240, 800, 300, '#e1d5f0', 'CINEMA'))):
        rr(c, x, y, w, h, 16, cl, 7); text(c, nm, x+w/2, y+h/2+20, 54, INK)
    k = ease((t-.6)/.4)
    if k > 0: rr(c, 120, 140, 180, 90, 12, '#ffd21f', 8); text(c, '???', 210, 205, 60, RED, a=k)
    c.restore()
def walkie_big(c, t, T):
    c.save(); c.translate(640, 1180); c.rotate(6); c.scale(1.25, 1.25)
    c.drawLine(120, -420, 120, -720, line(INK, 40)); c.drawLine(120, -420, 120, -720, line('#3a3d48', 22)); rr(c, -200, -460, 400, 900, 60, '#2a2d38', 16)
    rr(c, -150, -400, 300, 220, 20, '#7fd39a', 8); text(c, 'CH 4', 0, -270, 70, INK)
    for j in range(4):
        for i in range(5): c.drawCircle(-100+i*50, -80+j*50, 13, fill('#15161c'))
    rr(c, -120, 180, 240, 90, 30, '#e2603a', 8); c.restore()
    for i in range(3):
        k = ((t*1.6+i/3) % 1); c.drawArc(skia.Rect.MakeXYWH(820-60*k-60, 470-60*k-60, 120+120*k, 120+120*k), -60, 120, False, line('#ffffff', 10, 1-k))

# ---- shots (world px; floor of both new plates starts near y 1620)
def s_hook(c, t, T):
    character(c, 'lumi', 660, 2060, 118, t, pose(t, [(0, 'sly', dict(rh=(.3, -6.3), rk=1, look=-.8, turn=-.3)), (1.1, 'grin', dict(lh=(-2.5, -6.6), rh=(1.6, -4.4), look=.6))]))
def s_hook2(c, t, T): character(c, 'lumi', 648, 2660, 190, t, pose(t, [(0, 'grin', dict(look=-.7, turn=-.3, rh=(.28, -6.35), rk=1)), (.8, 'sly', dict(look=.7, turn=.3, rh=(.28, -6.35), rk=1))]))
def s_find(c, t, T): character(c, 'lumi', 860, 2080, 100, t, pose(t, [(0, 'calm', dict(look=-1, turn=-.6, lh=(-2.2, -6.8))), (1.2, 'happy', dict(look=-1, turn=-.6, lh=(-2.4, -7.0), rh=(2.4, -7.0)))]))
def s_dark(c, t, T): character(c, 'lumi', 648, 2120, 120, t, pose(t, [(0, 'shock', dict(look=.5, rh=(1.6, -5.0))), (1.0, 'happy', dict(look=-.5, rh=(1.6, -5.0)))]), prop=flash, tint=DARK)
def s_map(c, t, T): mallmap(c, t, T)
def s_dust(c, t, T): character(c, 'lumi', 648, 2480, 210, t, M('worry', dict(look=.6*math.sin(t*2), looky=-.2, lh=(-1.4, -6.6))), tint=DARK)
def s_carry(c, t, T): character(c, 'lumi', 648+40*math.sin(t*3), 2080, 100, t, M('scared', dict(lh=(-2.2, -6.0), rh=(2.2, -6.0), sweat=1, tilt=6*math.sin(t*3))), prop=couchk)
def s_think(c, t, T): character(c, 'lumi', 648, 2480, 210, t, pose(t, [(0, 'worry', dict(look=.6)), (.7, 'sly', dict(rh=(1.55, -7.7), turn=.3, look=.4))]))
def s_shop(c, t, T):
    for i, (who, x) in enumerate((('sister', 240), ('auditor', 1060), ('clerk', 430))): character(c, who, x+((t*90*(1 if i % 2 else -1)) % 300)-150, 2000+i*20, 78, t, M('calm', dict(look=1 if i % 2 else -1, turn=.5 if i % 2 else -.5)), seed=i+3)
    character(c, 'lumi', 760, 2090, 96, t, M('grin', dict(lh=(-1.9, -4.6), rh=(1.9, -4.6), look=-.4)), prop=boxk)
def s_wall(c, t, T):
    a = E['at']((5, 4))-E['at'](5); n = int(min(12, max(0, (t-.2)*4.2))); blocks(c, 980, 1760, n)
    character(c, 'lumi', 470, 2060, 104, t, M('grin', dict(rh=(2.3, -5.5+.6*math.sin(t*6)), look=1, turn=.5)))
def s_furn(c, t, T):
    A = E['at']; b0 = A(6)-A(6); t1, t2, t3 = A((6, 2))-A(6), A((6, 5))-A(6), A((6, 8))-A(6)
    couch(c, 540, 1960, 1.0, (t-t1)/.3); tv(c, 1060, 1900, .9, (t-t2)/.3); hutch(c, 200, 1900, .85, (t-t3)/.3)
    character(c, 'lumi', 760, 2160, 98, t, M('happy', dict(lh=(-2.4, -7.0), rh=(2.4, -7.0))))
def s_proud(c, t, T): character(c, 'lumi', 648, 2480, 210, t, M('grin', dict(lh=(-1.6, -3.2), rh=(1.6, -3.2), tilt=4*math.sin(t*1.5))))
def s_night(c, t, T):
    couch(c, 640, 1980, 1.1); character(c, 'lumi', 640, 1920, 104, t, M('sleepy', dict(sit=1, lid=.55+.2*math.sin(t*1.2), look=.8)), legs=False, tint=DARK)
def h_kssh(c, t, T):
    k = .5+.5*math.sin(t*5)
    if t > .5: text(c, 'kssshh...', 830, 420, 64, '#cfd8ff', out=6, a=.5+.4*k)
def s_power(c, t, T):
    on = t > .9; cable(c, [(250, 1500), (250, 1700), (900, 1700), (900, 1350)]); lampclamp(c, 250, 1480, on, 1.2); lampclamp(c, 900, 1330, on, 1.2)
    character(c, 'lumi', 600, 2080, 102, t, pose(t, [(0, 'calm', dict(rh=(2.6, -4.0), look=1, turn=.4)), (.9, 'happy', dict(rh=(2.6, -4.0), lh=(-2.2, -6.8), look=.2))]))
def s_friends(c, t, T):
    couch(c, 640, 1990, 1.15); tv(c, 1080, 1960, .8, 1, 1, t)
    character(c, 'friend', 420, 1930, 92, t, M('happy', dict(sit=1, look=1, turn=.5, rh=(1.2, -4.2))), legs=False, seed=5); character(c, 'lumi', 640, 1930, 92, t, M('grin', dict(sit=1, look=1, turn=.4, lh=(-.8, -4.0), rh=(.8, -4.0))), legs=False)
    character(c, 'clerk', 860, 1930, 92, t, M('happy', dict(sit=1, look=1, turn=.5, open=.4)), legs=False, seed=9)
def s_home(c, t, T):
    lampclamp(c, 250, 1480, 1, 1.2); hutch(c, 1080, 1900, .8); couch(c, 600, 1990, 1.15); character(c, 'lumi', 600, 1930, 100, t, M('grin', dict(sit=1, lh=(-2.4, -6.6), rh=(2.4, -6.6), lid=.4)), legs=False)
def s_safe(c, t, T): character(c, 'lumi', 648, 2480, 210, t, M('grin', dict(lid=.6, smile=1, tilt=5*math.sin(t*1.2))))
def s_back(c, t, T):
    character(c, 'friend', 420+70*t, 2060, 98, t, M('happy', dict(look=1, turn=.5)), seed=5); character(c, 'lumi', 640+70*t, 2080, 100, t, M('grin', dict(look=-1, turn=-.5, open=.3*abs(math.sin(t*6)))))
def s_freeze(c, t, T): character(c, 'lumi', 648, 2480, 210, t, pose(t, [(0, 'grin', {}), (.25, 'shock', dict(look=.9, turn=.3))]))
def s_walkie(c, t, T): walkie_big(c, t, T)
def s_door(c, t, T): character(c, 'guard', 520, 2040, 104, t, M('stern', dict(look=.6, turn=.3, rh=(1.6, -5.4))), prop=radio)
def s_found(c, t, T):
    couch(c, 640, 1990, 1.1); tv(c, 1080, 1960, .8)
    character(c, 'lumi', 450, 2100, 100, t, M('scared', dict(lh=(-1.75, -6.3), rh=(1.75, -6.3), look=1))); character(c, 'guard', 900, 2100, 104, t, M('stern', dict(look=-1, turn=-.5, rh=(1.8, -5.0))), prop=flash, flip=True)
def s_judge(c, t, T): character(c, 'judge', 648, 1760, 128, t, pose(t, [(0, 'stern', dict(rh=(1.9, -6.6))), (.45, 'stern', dict(rh=(1.75, -4.3), open=.8))]), prop=gavel, legs=False)
def gavel(c, P, t): x, y = P['r']; c.save(); c.translate(x, y); c.rotate(-25); rr(c, -.09, -1.5, .18, 1.6, .06, '#8a5630', .11); rr(c, -.62, -1.95, 1.24, .62, .14, '#6b3a1f', .12); c.restore()
def s_out(c, t, T): character(c, 'lumi', 648, 2080, 104, t, M('worry', dict(look=-.6, turn=-.3, lh=(-1.95, -2.7), rh=(1.95, -2.7))))
def s_end(c, t, T): character(c, 'lumi', 648, 2480, 210, t, pose(t, [(0, 'worry', dict(look=-.7)), (1.2, 'flat', dict(look=.7, lid=.4))]))
def h_ban(c, t, T): stamp(c, 'BANNED', W/2, 430, 200, t-.3)

def both(*f): return lambda c, t, T: [x(c, t, T) for x in f]
TITLE = label([('WHAT IF YOU', '#ffffff', -1), ('SECRETLY LIVED', YEL, -1), ('INSIDE A MALL?', '#ffffff', -1)], y=250, size=118)
MH, SR = 'mall_hall', 'secret_room'
SHOTS = [
    dict(at=0, set=MH, cam=[(648, 1250, 1.05), (648, 1260, 1.1)], draw=s_hook, hud=TITLE),
    dict(at=(0, 4), set=MH, blur=6, cam=[(648, 1160, 1.0), (648, 1140, 1.08)], draw=s_hook2, hud=TITLE),
    dict(at=1, set=MH, cam=[(648, 1300, 1.0), (560, 1350, 1.2)], draw=s_find, hud=label('GIANT MALL', '#ffffff', y=230)),
    dict(at=(1, 6), set=SR, cam=[(648, 1300, 1.1), (648, 1300, 1.2)], grade=('#0a0f2a', .45), draw=s_dark, hud=label('HIDDEN ROOM', YEL, y=230)),
    dict(at=2, set='table_top', cam=[(648, 1150, 1.0), (648, 1150, 1.08)], draw=s_map, hud=label('NOT ON ANY MAP', '#ffffff', y=210, size=96)),
    dict(at=(2, 6), set=SR, blur=8, cam=[(648, 1150, 1.0), (648, 1130, 1.1)], grade=('#0a0f2a', .35), draw=s_dust, hud=label('YEARS EMPTY', YEL, y=230)),
    dict(at=3, set=MH, cam=[(648, 1300, 1.05), (648, 1320, 1.15)], draw=s_carry),
    dict(at=(3, 9), set=MH, blur=8, cam=[(648, 1150, 1.0), (648, 1130, 1.1)], draw=s_think, hud=label('GET CAREFUL', YEL, y=230)),
    dict(at=4, set=MH, cam=[(648, 1300, 1.0), (680, 1320, 1.12)], draw=s_shop, hud=label('STEP 1: DAYTIME', '#ffffff', y=230, size=96)),
    dict(at=5, set=SR, cam=[(648, 1300, 1.0), (700, 1320, 1.14)], draw=s_wall, hud=label('STEP 2: A WALL', '#ffffff', y=230, size=96)),
    dict(at=6, set=SR, cam=[(648, 1320, 1.0), (648, 1340, 1.08)], draw=s_furn, hud=label('STEP 3: FURNITURE', '#ffffff', y=230, size=90)),
    dict(at=(6, 9), set=SR, blur=8, cam=[(648, 1150, 1.0), (648, 1130, 1.1)], draw=s_proud, hud=label('"FANCY"', YEL, y=260, size=140)),
    dict(at=7, set=SR, cam=[(648, 1350, 1.12), (648, 1350, 1.22)], grade=('#0a0f2a', .5), draw=s_night, hud=both(counter('NIGHT'), h_kssh)),
    dict(at=8, set=SR, cam=[(648, 1300, 1.0), (648, 1320, 1.1)], draw=s_power, hud=label('MONTH 2')),
    dict(at=9, set=SR, cam=[(648, 1330, 1.05), (648, 1330, 1.14)], draw=s_friends, hud=label('YEAR 2')),
    dict(at=10, set=SR, cam=[(648, 1330, 1.05), (648, 1340, 1.15)], draw=s_home, hud=label('YEAR 4')),
    dict(at=(10, 4), set=SR, blur=8, cam=[(648, 1150, 1.0), (648, 1130, 1.1)], draw=s_safe, hud=both(counter('YEAR 4'), label('HOME', YEL, at=1.0, y=260, size=150))),
    dict(at=11, set=MH, cam=[(648, 1300, 1.0), (700, 1320, 1.1)], draw=s_back, hud=label('ONE AFTERNOON', '#ffffff', y=230, size=96)),
    dict(at=12, set=SR, blur=8, cam=[(648, 1150, 1.0), (648, 1120, 1.12)], move=.6, draw=s_freeze),
    dict(at=(12, 4), set=MH, blur=12, cam=[(648, 1100, 1.0), (648, 1120, 1.1)], draw=s_walkie, hud=label('kssshh!', '#ffffff', y=260, size=130)),
    dict(at=13, set=MH, cam=[(648, 1300, 1.05), (600, 1320, 1.18)], draw=s_door, hud=label('RIGHT OUTSIDE', RED, y=230)),
    dict(at=14, set=SR, cam=[(648, 1320, 1.02), (648, 1330, 1.12)], draw=s_found, hud=lambda c, t, T: stamp(c, 'FOUND', W/2, 380, 190, t-.4)),
    dict(at=(14, 6), set=MH, cam=[(648, 1330, 1.1), (648, 1340, 1.2)], draw=s_out, hud=label('POLICE', '#ffffff', y=230)),
    dict(at=15, set='court', cam=[(648, 1160, 1.05), (648, 1180, 1.2)], draw=s_judge, front=1385, hud=label('TRESPASSING', RED, y=260)),
    dict(at=(15, 7), set=MH, cam=[(648, 1330, 1.1), (648, 1340, 1.18)], draw=s_out, hud=h_ban),
    dict(at=16, set=MH, cam=[(648, 1300, 1.0), (648, 1320, 1.1)], draw=s_out, hud=label([('4 YEARS', YEL), ('LIVING HERE', '#ffffff')], y=260, size=110)),
    dict(at=(16, 7), set=MH, blur=8, cam=[(648, 1150, 1.0), (648, 1130, 1.1)], draw=s_end, hud=label([('SHOPPING?', '#ffffff'), ('BANNED', RED)], y=260, size=120)),
]
if __name__ == '__main__': main(globals())
