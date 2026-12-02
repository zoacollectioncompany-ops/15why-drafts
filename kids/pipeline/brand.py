#!/usr/bin/env python3
"""Casa Lumi channel art: profile picture (800x800) and banner (2560x1440, text inside the 1546x423 safe area)."""
import sys, math, cairosvg
sys.argv = [sys.argv[0], "ep01.json", "out"]
import importlib.util
spec = importlib.util.spec_from_file_location("r", "pipeline/render.py"); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
NAVY = r.NAVY

def lumi_head(bx, top, mood="normal", amp=0.0, look=(0, 0), body=True):
    """Head drawn in render.py proportions; top = y of shade top (930 in the renderer)."""
    dy = top - 930; g = f'<g transform="translate(0,{dy})">'
    g += f'<circle cx="{bx}" cy="1085" r="270" fill="#fff6b8" opacity=".45"/>'
    if body:
        g += f'<rect x="{bx - 26}" y="1230" width="52" height="220" rx="20" fill="#ffa55e" stroke="{NAVY}" stroke-width="8"/><rect x="{bx - 120}" y="1440" width="240" height="62" rx="31" fill="#ff8a3d" stroke="{NAVY}" stroke-width="8"/>'
    g += f'<path d="M{bx - 120} 930 Q{bx} 890 {bx + 120} 930 L{bx + 200} 1225 Q{bx} 1275 {bx - 200} 1225 Z" fill="#ffd23f" stroke="{NAVY}" stroke-width="9" stroke-linejoin="round"/>'
    g += f'<path d="M{bx - 96} 955 Q{bx - 40} 935 {bx + 10} 938" fill="none" stroke="#fff3b0" stroke-width="16" stroke-linecap="round"/>'
    g += r.eyes(bx, 1075, 62, 44, mood, False, look)
    g += f'<circle cx="{bx - 120}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/><circle cx="{bx + 120}" cy="1150" r="24" fill="#ff9a8a" opacity=".7"/>'
    g += r.mouth(bx, 1160, 64, amp, mood)
    return g + '</g>'

def pompa(px, py, mood="happy"):
    g = f'<circle cx="{px}" cy="{py}" r="132" fill="#8fd9ff" opacity=".9" stroke="#3aa6e0" stroke-width="9"/><circle cx="{px}" cy="{py}" r="112" fill="#c9efff" opacity=".7"/>'
    g += f'<path d="M{px - 86} {py - 44} Q{px - 70} {py - 96} {px - 18} {py - 104}" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/>'
    g += r.eyes(px, py - 12, 44, 30, mood, False, (-.6, .2)) + r.mouth(px, py + 46, 46, 0, mood)
    return g

def bubbles(pts):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="#dff6fb" stroke="#8fd3ea" stroke-width="{max(4, rr // 9)}" opacity=".85"/><circle cx="{x - rr * .35:.0f}" cy="{y - rr * .35:.0f}" r="{rr * .18:.0f}" fill="#fff"/>' for x, y, rr in pts)

def tiles(w, h, step):
    s = ""
    for x in range(0, w + step, step): s += f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#a9dcd7" stroke-width="{step // 28}"/>'
    for y in range(step // 3, h + step, step): s += f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#a9dcd7" stroke-width="{step // 28}"/>'
    return s

# ---- profile 800x800 (kept inside the round crop) ----
rays = "".join(f'<path d="M400 400 L{400 + 620 * math.cos(a - .09):.0f} {400 + 620 * math.sin(a - .09):.0f} L{400 + 620 * math.cos(a + .09):.0f} {400 + 620 * math.sin(a + .09):.0f} Z" fill="#9fddd6"/>' for a in [i * math.pi / 8 for i in range(16)])
prof = f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800"><rect width="800" height="800" fill="#bfe8e4"/>{rays}'
prof += f'<g transform="translate(400,430) scale(1.28) translate(-400,-1085)">{lumi_head(400, 930, "normal", 0, (0, -.1), body=False)}</g>'
prof += r.star(165, 215, 34, .3) + r.star(640, 180, 26, .1) + r.star(150, 590, 22, .5) + '</svg>'
cairosvg.svg2png(bytestring=prof.encode(), write_to="out/casa-lumi-profil.png", output_width=800, output_height=800)

# ---- banner 2560x1440; safe area x 507..2053, y 508..931 ----
W, H = 2560, 1440
b = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#bfe8e4"/>{tiles(W, H, 256)}'
b += f'<rect x="0" y="1130" width="{W}" height="310" fill="#f3c98b"/><rect x="0" y="1130" width="{W}" height="30" fill="#e2b06b"/>'
b += bubbles([(210, 260, 90), (430, 520, 46), (140, 760, 60), (2330, 300, 100), (2150, 180, 44), (2420, 700, 56), (1280, 170, 60), (980, 300, 30), (1620, 330, 38), (300, 1010, 34), (2260, 990, 40)])
b += r.star(760, 250, 44, .2) + r.star(1900, 240, 36, .5) + r.star(520, 1020, 30, .1) + r.star(2040, 1030, 34, .4)
# characters inside the safe band (scaled so the whole figure sits between y 508 and 931)
b += f'<g transform="translate(650,720) scale(.68) translate(-400,-1200)">{lumi_head(400, 930, "happy", 0, body=True)}</g>'
b += f'<g transform="translate(1925,715) scale(.92) translate(-800,-800)">{pompa(800, 800)}</g>'
def txt(s, y, size, fill, sw):
    return f'<text x="1300" y="{y}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="none" stroke="{NAVY}" stroke-width="{sw}" stroke-linejoin="round">{s}</text><text x="1300" y="{y}" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="{size}" fill="{fill}">{s}</text>'
b += txt("Casa Lumi", 740, 168, "#ffd23f", 40)
b += txt("Dibujos y buenos hábitos para peques", 860, 50, "#ffffff", 18)
b += '</svg>'
cairosvg.svg2png(bytestring=b.encode(), write_to="out/casa-lumi-banner.png", output_width=W, output_height=H)
# check sheet: banner with safe-area outline + profile with round crop
chk = b.replace('</svg>', '<rect x="507" y="508" width="1546" height="423" fill="none" stroke="#ff2d55" stroke-width="6" stroke-dasharray="24 16"/></svg>')
cairosvg.svg2png(bytestring=chk.encode(), write_to="out/_banner_chk.png", output_width=1280, output_height=720)
print("ok")
