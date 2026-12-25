"""What If You Got $10 Million by Mistake?
Real case: in May 2021 Crypto.com sent a customer in Australia A$10.5 million instead of a A$100 refund; reports say an
account number was entered in the payment amount field, and the company noticed in a December 2021 audit."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../tools/whatif'))
import engine as g
from engine import *

LINES = [
    "What if you got $10 million by mistake?",                                   # 0
    "You ask a company for a $100 refund.",                                      # 1
    ("Your phone buzzes. $10,474,143.", .3),                                     # 2
    ("No call. No email. It's just sitting there.", .25),                        # 3
    "But you're not stupid. Spending a bank mistake can be theft. So you don't touch it.",   # 4
    "Week one, you drive your old car, you eat your old noodles, and you tell nobody.",      # 5
    "Month two. Still nobody calls.",                                            # 6
    "So you move a little. Then a lot.",                                         # 7
    "Month four, you buy a house. Five bedrooms, one pool, and you put it in your sister's name.",  # 8
    "She asks where the money came from. You say, crypto.",                      # 9
    ("Month seven. You're in the pool, and you finally feel safe.", .35),        # 10
    "That same morning, an auditor opens a list of old refunds.",                # 11
    ("Eighty dollars. A hundred. Sixty. Ten million.", .3),                      # 12
    "So she checks the day it was sent.",                                        # 13
    "One tired worker clicked the wrong box. Where it said amount, he typed your account number.",  # 14
    ("Look at your card. 10 47 41 43.", .25),                                    # 15
    ("It was never your money. It was your own number.", .3),                    # 16
    "Now the judge takes the house, the pool, and every last dollar. Plus interest.",        # 17
    ("And you still never got your $100.", 0),                                   # 18
]
SAY = {0: "What if you got ten million dollars, by mistake?", 1: "You ask a company for a hundred dollar refund.",
       2: "Your phone buzzes. Ten million, four hundred seventy-four thousand, one hundred forty-three dollars.",
       15: "Look at your card. Ten, forty-seven, forty-one, forty-three.", 18: "And you still never got your hundred dollars."}
SPEED, BPM, CAP_FROM = 1.14, 72, 2.0
CHORDS = [(57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62)]
TURN = lambda: E['at'](11)
DINGS = lambda: [E['at']((2, 2))]
AMT, ACC = 10474143, '1047 4143'
NIGHT = ('#2a3f9a', .11)
M = lambda *a: {**{k: v for m in a if isinstance(m, str) for k, v in MOODS[m].items()}, **{k: v for m in a if isinstance(m, dict) for k, v in m.items()}}
talk = lambda t: 0

# ---- screens
def bank_ui(val, note=None, sub='BALANCE'):
    def f(c):
        c.drawRect(skia.Rect.MakeWH(520, 1030), fill('#eef4ff')); c.drawRect(skia.Rect.MakeWH(520, 190), fill('#2453b8')); text(c, 'MY BANK', 260, 128, 62)
        text(c, sub, 260, 310, 44, '#6a7390', 'body'); s = money(val); z = min(96, 96*470/font(96).measureText(s)); text(c, s, 260, 420, z, '#159447' if val > 1e4 else INK)
        for i, (a, b) in enumerate(note or [('Noodles', '-$3'), ('Bus', '-$2'), ('Noodles', '-$3')]): rr(c, 34, 520+i*150, 452, 128, 26, '#ffffff'); text(c, a, 64, 600+i*150, 42, INK, 'body', align=0); text(c, b, 460, 600+i*150, 46, '#159447' if b[0] == '+' else '#c23a34', align=1)
    return f
def refund_ui(press=0):
    def f(c):
        c.drawRect(skia.Rect.MakeWH(520, 1030), fill('#fff7ea')); c.drawRect(skia.Rect.MakeWH(520, 190), fill('#e2603a')); text(c, 'REFUND', 260, 130, 72)
        for i, (a, b) in enumerate((('AMOUNT', '$100'), ('ACCOUNT NUMBER', ACC))): text(c, a, 44, 290+i*230, 38, '#8a7a6a', 'body', align=0); rr(c, 36, 312+i*230, 448, 128, 24, '#ffffff', 6, '#d9c9b0'); text(c, b, 64, 402+i*230, 74, INK, align=0)
        rr(c, 60+8*press, 800+8*press, 400-16*press, 140-16*press, 40, '#1f9d55' if press < .5 else '#167a41', 8); text(c, 'SEND', 260, 896, 72)
    return f
def list_ui(shown, red=0):
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1040, 120), fill('#39466b')); text(c, 'OLD REFUNDS', 40, 86, 66, align=0)
        for i, (a, b) in enumerate((('Order 118', '$80'), ('Order 119', '$100'), ('Order 120', '$60'), ('Order 121', '$10,474,143'))):
            if i >= shown: break
            hot = i == 3 and red; rr(c, 30, 150+i*156, 980, 136, 24, '#ffdcd8' if hot else '#ffffff', 7 if hot else 4, RED if hot else '#cdd6e4'); text(c, a, 66, 238+i*156, 52, '#55607a', 'body', align=0); text(c, b, 975, 244+i*156, 84 if i == 3 else 74, '#d02a20' if hot else INK, align=1)
    return f
def form_ui(typed, blink=0, wrong=0):
    def f(c):
        c.drawRect(skia.Rect.MakeWH(1040, 120), fill('#39466b')); text(c, 'SEND REFUND', 40, 86, 66, align=0)
        text(c, 'ACCOUNT NUMBER', 50, 200, 44, '#55607a', 'body', align=0); rr(c, 44, 222, 950, 150, 24, '#ffffff', 6, '#cdd6e4')
        text(c, 'AMOUNT', 50, 460, 44, '#55607a', 'body', align=0); rr(c, 44, 482, 950, 170, 24, '#fff3d0' if not wrong else '#ffdcd8', 10, '#f0a92e' if not wrong else RED); s = '$'+typed; text(c, s, 80, 608, 122, '#d02a20' if wrong else INK, align=0)
        if blink: c.drawRect(skia.Rect.MakeXYWH(92+font(122).measureText(s), 512, 9, 112), fill(INK))
        rr(c, 700, 690, 294, 90, 24, '#1f9d55', 6); text(c, 'SEND', 847, 755, 58)
    return f

# ---- shots
def s_hook(c, t, T):
    rain(c, t, 26, 3); u = pose(t, [(0, 'shock', dict(lh=(-1.35, -7.0), rh=(1.75, -5.6), lk=1)), (1.3, 'happy', dict(lh=(-2.7, -7.4), rh=(2.7, -7.4), open=1))])
    character(c, 'lumi', 648, 1960, 118, t, u, prop=p_phone('r'), tint=NIGHT); rain(c, t, 7, 12, 820, 1.7)
def s_hook2(c, t, T): rain(c, T, 26, 3, 640, 1.5); character(c, 'lumi', 648, 2560, 190, t, pose(t, [(0, 'happy', dict(open=1, lh=(-2.5, -6.0), rh=(2.5, -6.0))), (.8, 'shock', dict(look=.5, lh=(-1.8, -6.3), rh=(1.8, -6.3)))]), tint=NIGHT); rain(c, T, 6, 12, 820, 2.2)
def s_form(c, t, T): bank_card(c, 390, 560, .72, -9, ACC); k = ease((t-.75)/.15)*(1-ease((t-1.0)/.15)); phone_big(c, 700, 1290, 1.02, 5, refund_ui(k))
def s_ask(c, t, T): character(c, 'lumi', 648, 1690, 108, t, M('flat', dict(sit=1, looky=.6, look=.3, rh=(.6, -4.0), lh=(-.7, -3.3))), prop=p_phone('r'), tint=NIGHT)
def s_buzz(c, t, T):
    a = g.E['at']((2, 3))-g.E['at'](2); k = ease((t-a+.15)/1.6); sh = 9*math.sin(t*70) if t < a else 0; v = 212 if t < a-.15 else 212+(AMT-212)*k
    phone_big(c, 640+sh, 1180, 1.28, 3, bank_ui(v, [('REFUND', '+$?')]+[('Noodles', '-$3'), ('Bus', '-$2')] if t > a-.2 else None))
def s_face(c, t, T): character(c, 'lumi', 648, 2360, 215, t, pose(t, [(0, 'flat', dict(looky=.7, lid=0)), (.35, 'shock', dict(looky=.5, lh=(-1.75, -6.3), rh=(1.75, -6.3)))]), tint=NIGHT)
def s_wait(c, t, T): character(c, 'lumi', 648, 1690, 108, t, pose(t, [(0, 'worry', dict(sit=1, look=-1, rh=(.6, -4.0), turn=-.7)), (.9, 'worry', dict(sit=1, look=1, turn=.7, rh=(.6, -4.0))), (1.8, 'worry', dict(sit=1, looky=.8, rh=(.6, -4.0)))]), prop=p_phone('r'), tint=NIGHT)
def s_smart(c, t, T): character(c, 'lumi', 620, 2010, 150, t, pose(t, [(0, 'calm', {}), (.2, 'sly', dict(rh=(1.55, -7.7), turn=.35, look=.4))]), legs=False, tint=NIGHT)
def s_theft(c, t, T): character(c, 'lumi', 648, 2040, 122, t, M('scared', dict(lh=(-1.5, -5.9), rh=(1.5, -5.9), look=.6*math.sin(t*3))), legs=False, tint=NIGHT)
def s_tape(c, t, T):
    stack(c, 648, 1500, 1.5, 6); k = ease(t/.3)
    for r, y in ((-14, 1180), (11, 1300)):
        c.save(); c.translate(648, y); c.rotate(r); c.clipRect(skia.Rect.MakeXYWH(-560, -50, 1120*k, 100)); c.drawRect(skia.Rect.MakeXYWH(-560, -46, 1120, 92), fill(YEL)); [text(c, "DON'T TOUCH", -260+i*520, 24, 66, INK, out=0) for i in range(2)]; c.drawRect(skia.Rect.MakeXYWH(-580, -46, 1160, 92), line(INK, 10)); c.restore()
def s_car(c, t, T): character(c, 'lumi', 905, 1880, 84, t, pose(t, [(0, 'calm', dict(rh=(2.3, -6.8), smile=.8)), (.7, 'flat', dict(rh=(.4, -3.6), look=-1, turn=-.6))]))
def bowl(c, P, t):
    x, y = P['l']; q = skia.Path(); q.moveTo(x-.75, y-1.0); q.lineTo(x+.75, y-1.0); q.lineTo(x+.5, y+.45); q.lineTo(x-.5, y+.45); q.close(); c.drawPath(q, fill('#f4ead0')); c.drawRect(skia.Rect.MakeXYWH(x-.63, y-.62, 1.26, .42), fill('#e2503a')); c.drawPath(q, line(INK, .12)); [c.drawArc(skia.Rect.MakeXYWH(x-.62+i*.3, y-1.3, .38, .6), 180, 180, False, line('#f2c65a', .13)) for i in range(4)]
    X, Y = P['r']; [c.drawLine(X, Y, X-.9-.1*d, Y+.55+.14*d, line('#8a4a24', .11)) for d in (0, 1)]
def s_noodle(c, t, T): u = .5+.5*math.sin(t*7); character(c, 'lumi', 648, 2010, 150, t, M('flat', dict(open=.6*u, lh=(-.55, -5.0), rh=(1.15, -5.3-.9*u), looky=.4)), prop=bowl, legs=False, tint=NIGHT)
def s_shh(c, t, T): character(c, 'lumi', 648, 2360, 215, t, M('sly', dict(rh=(.28, -6.35), rk=1, look=.8*math.sin(t*3.2), turn=.15, smile=.2)), tint=NIGHT)
def s_two(c, t, T): character(c, 'lumi', 648, 1690, 108, t, pose(t, [(0, 'flat', dict(sit=1, looky=.7, rh=(.6, -4.0))), (.9, 'sly', dict(sit=1, look=.3, rh=(.6, -4.0)))]), prop=p_phone('r'))
def s_move(c, t, T):
    rows = [('To new account', '-$500'), ('To new account', '-$50,000'), ('To new account', '-$2,000,000')]; b = g.E['at']((7, 5))-g.E['at'](7); n = 1 if t < b else 2 if t < b+.45 else 3; v = AMT-[500, 50500, 2050500][n-1]
    phone_big(c, 640, 1180, 1.28, 3, bank_ui(v, [(a.replace('To new account', 'Moved'), z) for a, z in rows[:n]]))
def s_house(c, t, T):
    character(c, 'lumi', 650, 2020, 112, t, pose(t, [(0, 'happy', dict(lh=(-2.6, -7.2), rh=(2.6, -7.2), open=.8)), (1.5, 'grin', dict(lh=(-1.2, -3.4), rh=(1.2, -3.4), look=.5))]))
    c.save(); c.translate(1050, 1990); rr(c, -14, -330, 28, 360, 6, '#8a5630', 9); rr(c, -150, -480, 300, 190, 20, '#ffffff', 11); text(c, 'SOLD', 0, -352, 112, RED); c.restore()
def key(c, P, t): x, y = P['r']; c.drawCircle(x, y-.85, .34, line(INK, .3)); c.drawCircle(x, y-.85, .34, line('#f0c24a', .15)); c.drawLine(x, y-.5, x, y+.1, line(INK, .3)); c.drawLine(x, y-.5, x, y+.1, line('#f0c24a', .15))
def s_sis(c, t, T): character(c, 'sister', 880, 2085, 104, t, pose(t, [(0, 'calm', dict(look=-1, turn=-.5)), (.5, 'shock', dict(look=-.6, turn=-.4, smile=.6, lh=(-1.8, -5.9)))])); character(c, 'lumi', 420, 2110, 104, t, M('grin', dict(rh=(2.1, -5.2), look=1, turn=.6)), prop=key)
def s_where(c, t, T): character(c, 'sister', 648, 2340, 208, t, M('stern', dict(look=-.7, turn=-.4, lh=(-1.4, -3.3), browa=-.4, brow=.2, tilt=-5)))
def s_crypto(c, t, T): character(c, 'lumi', 648, 2480, 200, t, pose(t, [(0, 'worry', dict(look=1, turn=.4)), (.25, 'grin', dict(look=.7, turn=.4, lh=(-2.3, -5.2), rh=(2.3, -5.2), sweat=1, tilt=5))]))
def ring(c, x, y, s, front):
    c.save(); c.translate(x, y); r = skia.Rect.MakeXYWH(-3.1*s, -.95*s, 6.2*s, 1.9*s); c.clipRect(skia.Rect.MakeXYWH(-4*s, 0 if front else -3*s, 8*s, 3*s), True); c.drawOval(r, line(INK, 1.22*s)); c.drawOval(r, line('#ff7a59', .95*s))
    for i in range(8): c.drawArc(r, i*45+6, 18, False, skia.Paint(AntiAlias=True, Color=col('#fff4e0'), Style=skia.Paint.kStroke_Style, StrokeWidth=.95*s))
    c.restore()
def shades(c, x, y, s):
    c.save(); c.translate(x, y); [rr(c, d*.68*s-.62*s, -.42*s, 1.24*s, .86*s, .3*s, '#1c1c28', .1*s) for d in (-1, 1)]; [c.drawLine((d*.68-.35)*s, -.2*s, (d*.68-.05)*s, -.2*s, line('#7fa0d8', .1*s)) for d in (-1, 1)]; c.drawLine(-.1*s, -.1*s, .1*s, -.1*s, line(INK, .16*s)); c.restore()
def floaty(c, t, x, y, s, p, sh=1):
    yy = y+9*math.sin(t*1.9); c.drawOval(skia.Rect.MakeXYWH(x-3.9*s, yy-.6*s, 7.8*s, 2.3*s), fill('#0b5f8f', .35)); ring(c, x, yy, s, 0); character(c, 'lumi', x, yy+2.55*s, s, 0 if sh else t, p, legs=False)
    if sh: shades(c, x, yy+2.55*s-7.55*s, s)
    ring(c, x, yy, s, 1)
def s_pool(c, t, T): floaty(c, t, 648, 1950, 92, M('grin', dict(lh=(-2.7, -3.1), rh=(2.7, -3.1), smile=1, open=0)))
def s_safe(c, t, T): floaty(c, t, 648, 1880, 185, M('grin', dict(lh=(-2.6, -3.2), rh=(2.6, -3.2), smile=1, tilt=4*math.sin(t*1.5))))
def back_mon(c, x, y, s): c.save(); c.translate(x, y); c.scale(s, s); rr(c, -35, -60, 70, 80, 6, '#8b93a0', 9); rr(c, -110, 0, 220, 24, 10, '#a5adb8', 9); rr(c, -230, -330, 460, 285, 22, '#cfd5dc', 11); c.drawCircle(0, -190, 26, fill('#9aa3af')); c.restore()
def s_audit(c, t, T): character(c, 'auditor', 600, 2010, 140, t, pose(t, [(0, 'flat', dict(looky=.6, look=.5, lh=(-.9, -3.7), rh=(.9, -3.7), lid=.15)), (1.6, 'calm', dict(looky=.6, look=.6, tilt=5, rh=(1.35, -5.9), lh=(-.9, -3.7), browa=-.3))]), legs=False)
def s_audit_o(c, t, T): back_mon(c, 1000, 1585, .92)
def s_list(c, t, T):
    A = g.E['at']; z = A(12); n = 1+(T >= A((12, 2)))+(T >= A((12, 4)))+(T >= A((12, 5))); monitor(c, 648, 1080, 1.0, list_ui(n, n == 4))
def s_what(c, t, T): character(c, 'auditor', 648, 2360, 212, t, pose(t, [(0, 'flat', dict(looky=.4)), (.12, 'shock', dict(looky=.3, rh=(1.75, -7.4)))]))
def s_check(c, t, T): character(c, 'auditor', 600, 2010, 140, t, M('stern', dict(looky=.6, look=.6, lh=(-.9+.12*math.sin(t*22), -3.7), rh=(.9, -3.7+.12*math.sin(t*25)))), legs=False)
def s_tired(c, t, T): character(c, 'clerk', 600, 2010, 140, t, M('sleepy', dict(looky=.7, look=.4, tilt=6+4*math.sin(t*1.7), bob=.12*math.sin(t*1.7), lh=(-.9, -3.7+.1*math.sin(t*9)), rh=(1.0, -3.7+.1*math.sin(t*8+1)), open=.75*max(0, math.sin(t*1.3-.4)))), legs=False, tint=NIGHT)
def s_tired_o(c, t, T): back_mon(c, 985, 1585, .92)
def s_type(c, t, T):
    a = g.E['at']((14, 11))-g.E['at']((14, 7)); d = '10474143'; n = int(min(8, max(0, (t-a)*8+1))) if t > a-.1 else 0; s = d[:n]; s = f'{int(s):,}' if s else ''; monitor(c, 648, 1080, 1.0, form_ui(s, int(t*4) % 2 == 0, n == 8))
def s_card(c, t, T): a = g.E['at']((15, 4))-g.E['at'](15); bank_card(c, 648, 1080, 1.22, -4, ACC, ease((t-a)/.8))
def s_num(c, t, T): floaty(c, t, 648, 2000, 150, pose(t, [(0, 'shock', dict(lh=(-2.4, -3.2), rh=(1.6, -4.9), look=.7, looky=.5)), (1.6, 'scared', dict(lh=(-1.75, -6.4), rh=(1.75, -6.4)))]), 0)
def h_num(c, t, T):
    u = ease((t-1.45)/.35); 
    if u < 1: label([('$10,474,143', GRN)], y=330, size=150, rot=-2)(c, t+.4, T) if u < .5 else None
    if u >= .5: label([('ACCOUNT NO.', '#ffffff'), ('1047 4143', YEL)], y=235, size=130, rot=-2)(c, t-1.55, T)
def s_judge(c, t, T): character(c, 'judge', 648, 1760, 128, t, pose(t, [(0, 'stern', dict(rh=(1.9, -6.6))), (.45, 'stern', dict(rh=(1.75, -4.3), open=.8)), (.8, 'stern', dict(rh=(1.8, -5.4), open=.5))]), prop=gavel, legs=False)
def gavel(c, P, t): x, y = P['r']; c.save(); c.translate(x, y); c.rotate(-25); rr(c, -.09, -1.5, .18, 1.6, .06, '#8a5630', .11); rr(c, -.62, -1.95, 1.24, .62, .14, '#6b3a1f', .12); c.restore()
def s_seize(c, t, T): character(c, 'lumi', 648, 2060, 104, t, M('scared', dict(lh=(-1.75, -6.3), rh=(1.75, -6.3), looky=-.3)))
def h_seize(c, t, T): stamp(c, 'SEIZED', W/2, 430, 210, t-.1)
def pockets(c, P, t):
    for z, d in (('l', -1), ('r', 1)): x, y = P[z]; q = skia.Path(); q.moveTo(x-.35*d, y-.2); q.lineTo(x+.3*d, y-.1); q.lineTo(x+.25*d, y+.95); q.quadTo(x-.1*d, y+1.2, x-.42*d, y+.85); q.close(); c.drawPath(q, fill('#f4ead0')); c.drawPath(q, line(INK, .11))
def s_broke(c, t, T): character(c, 'lumi', 648, 2200, 112, t, M('worry', dict(lh=(-1.95, -2.7), rh=(1.95, -2.7), looky=.3)), prop=pockets)
def s_end(c, t, T): character(c, 'lumi', 648, 1690, 108, t, pose(t, [(0, 'flat', dict(sit=1, looky=.7, rh=(.6, -4.0))), (1.1, 'flat', dict(sit=1, rh=(.6, -4.0), lid=.35))]), prop=p_phone('r'), tint=NIGHT)
def h_end(c, t, T): 
    k = pop((t-.35)/.25) if t > .35 else 0
    if k > 0: c.save(); c.translate(W/2, 330); c.scale(k, k); rr(c, -400, -120, 800, 240, 44, '#ffffff', 11); text(c, 'Refund: $100', 0, -14, 88, INK); text(c, 'Pending'+'.'*(1+int(t*3) % 3), 0, 78, 72, '#e2603a'); c.restore()

D1, NO = counter('DAY 1'), None
def both(*f): return lambda c, t, T: [x(c, t, T) for x in f]
RM, DK, OF = (648, 1280, 1.22), (648, 1190, 1.1), (648, 1180, 1.08)
TITLE = label([('WHAT IF YOU GOT', '#ffffff', -1), ('$10 MILLION', YEL, -1), ('BY MISTAKE?', '#ffffff', -1)], y=250, size=122)
SHOTS = [
    dict(at=0, set='living_night', cam=[(648, 1190, 1.02), (648, 1200, 1.05)], draw=s_hook, hud=TITLE),
    dict(at=(0, 4), set='living_night', blur=6, cam=[(648, 1160, 1.0), (648, 1140, 1.1)], draw=s_hook2, hud=label([('WHAT IF YOU GOT', '#ffffff', -1), ('$10 MILLION', YEL, -1), ('BY MISTAKE?', '#ffffff', -1)], y=250, size=122)),
    dict(at=1, off=-.3, set='table_top', cam=[(648, 1120, 1.0), (648, 1150, 1.06)], draw=s_form),
    dict(at=(1, 5), set='living_night', cam=[(648, 1290, 1.3), (648, 1290, 1.42)], draw=s_ask, hud=label('$100 REFUND', '#ffffff', y=230)),
    dict(at=2, set='living_night', blur=16, cam=[(648, 1130, 1.18), (648, 1130, 1.0)], move=.3, draw=s_buzz),
    dict(at=(2, 3), off=1.9, set='living_night', blur=9, cam=[(648, 1150, 1.0), (648, 1130, 1.12)], move=.5, draw=s_face, hud=label('$10,474,143', GRN, size=150)),
    dict(at=3, set='living_night', cam=[(648, 1210, 1.02), (648, 1300, 1.2)], draw=s_wait, hud=D1),
    dict(at=4, set='desk_night', cam=[DK, (648, 1150, 1.2)], draw=s_smart, front=1534, hud=D1),
    dict(at=(4, 4), set='desk_night', cam=[(648, 1150, 1.25), (648, 1150, 1.36)], draw=s_theft, front=1534, hud=both(D1, label([('SPEND IT', '#ffffff'), ('= THEFT', RED, .5)], y=290, size=130))),
    dict(at=(4, 11), set='table_top', blur=5, cam=[(648, 1200, 1.05), (648, 1200, 1.15)], draw=s_tape, hud=D1),
    dict(at=5, set='street_day', cam=[(700, 1330, 1.12), (640, 1400, 1.25)], draw=s_car, hud=label('WEEK 1')),
    dict(at=(5, 7), set='desk_night', cam=[DK, (648, 1170, 1.18)], draw=s_noodle, front=1534, hud=counter('WEEK 1')),
    dict(at=(5, 12), set='desk_night', blur=9, cam=[(648, 1150, 1.0), (648, 1130, 1.1)], draw=s_shh, hud=counter('WEEK 1')),
    dict(at=6, set='living_day', cam=[RM, (648, 1280, 1.34)], draw=s_two, hud=label('MONTH 2')),
    dict(at=7, set='living_day', blur=16, cam=[(648, 1180, 1.0), (648, 1130, 1.08)], draw=s_move, hud=counter('MONTH 2')),
    dict(at=8, set='mansion_front', cam=[(648, 1160, 1.0), (648, 1290, 1.14)], draw=s_house, hud=label('MONTH 4')),
    dict(at=(8, 10), set='mansion_front', cam=[(648, 1420, 1.2), (648, 1420, 1.28)], draw=s_sis, hud=both(counter('MONTH 4'), label([('OWNER: SISTER', YEL, .5)], y=300, size=130))),
    dict(at=9, set='mansion_front', blur=8, cam=[(648, 1140, 1.0), (648, 1120, 1.08)], draw=s_where, hud=counter('MONTH 4')),
    dict(at=(9, 7), set='mansion_front', blur=8, cam=[(648, 1140, 1.0), (648, 1120, 1.1)], draw=s_crypto, hud=both(counter('MONTH 4'), label('"CRYPTO"', YEL, at=.55, size=150, y=310))),
    dict(at=10, set='pool', cam=[(648, 1150, 1.0), (648, 1330, 1.18)], draw=s_pool, hud=label('MONTH 7')),
    dict(at=(10, 6), set='pool', cam=[(648, 1360, 1.2), (648, 1340, 1.3)], blur=4, draw=s_safe, hud=counter('MONTH 7')),
    dict(at=11, set='office_day', cam=[OF, (648, 1170, 1.2)], draw=s_audit, front=1545, over=s_audit_o, hud=label([('MEANWHILE...', '#ffffff')], until=1.7)),
    dict(at=12, set='office_day', blur=14, cam=[(648, 1100, 1.0), (648, 1100, 1.09)], draw=s_list),
    dict(at=(12, 6), off=.25, set='office_day', blur=8, cam=[(648, 1150, 1.0), (648, 1120, 1.14)], move=.5, draw=s_what),
    dict(at=13, set='office_day', cam=[(648, 1190, 1.2), (648, 1180, 1.3)], draw=s_check, front=1545, over=s_audit_o),
    dict(at=14, set='office_night', cam=[OF, (648, 1180, 1.2)], draw=s_tired, front=1545, over=s_tired_o, hud=label([('7 MONTHS', YEL), ('EARLIER', '#ffffff')], y=290)),
    dict(at=(14, 7), set='office_night', blur=14, cam=[(648, 1100, 1.0), (648, 1130, 1.12)], draw=s_type),
    dict(at=15, set='table_top', cam=[(648, 1100, 1.0), (648, 1130, 1.14)], draw=s_card),
    dict(at=16, set='pool', blur=4, cam=[(648, 1300, 1.12), (648, 1290, 1.25)], draw=s_num, hud=h_num),
    dict(at=17, set='court', cam=[(648, 1160, 1.05), (648, 1180, 1.2)], draw=s_judge, front=1385),
    dict(at=(17, 4), set='mansion_front', cam=[(648, 1300, 1.12), (648, 1300, 1.2)], draw=s_seize, hud=h_seize),
    dict(at=(17, 8), set='court', cam=[(648, 1420, 1.25), (648, 1420, 1.36)], draw=s_broke, hud=lambda c, t, T: label('$10,474,143', GRN, at=-1, y=330, size=150)(c, t, T) if t < .5 else label('$0', RED, at=.5, y=350, size=210)(c, t, T)),
    dict(at=(17, 12), set='court', cam=[(648, 1500, 1.5), (648, 1500, 1.62)], draw=s_broke, hud=label('+ INTEREST', RED, size=160, y=310)),
    dict(at=18, set='living_night', cam=[(648, 1260, 1.18), (648, 1260, 1.3)], draw=s_end, hud=h_end),
]
if __name__ == '__main__': main(globals())
