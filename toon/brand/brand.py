import sys, cairosvg
def load(path, out):
    sys.argv = [path, out]; src = open(path).read(); g = {"__name__": "x"}; exec(src[:src.index("# ---------- scenes")], g); return g
E2 = load("episodes/TH_002_eiffel.py", "/home/claude/toon_e"); E1 = load("episodes/TH_001_emu_war.py", "/home/claude/toon_v2")
NAVY = "#1b1f3b"; person, tower, bill, case = E2["person"], E2["tower"], E2["bill"], E2["case"]; emu = E1["emu"]
def T(s, x, y, size, fill, sw): return E2["txt"](s, x, y, size, fill, sw)
# profile 800x800
p = f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800"><rect width="800" height="800" fill="#ffd23f"/>'
p += ''.join(f'<path d="M400 400 L{400 + 900 * __import__("math").cos(i * 0.5236):.0f} {400 + 900 * __import__("math").sin(i * 0.5236):.0f} L{400 + 900 * __import__("math").cos(i * 0.5236 + .2618):.0f} {400 + 900 * __import__("math").sin(i * 0.5236 + .2618):.0f}Z" fill="#ffbe1a"/>' for i in range(12))
p += f'<g transform="translate(400,1010) scale(1.55)">{person(0, 0, 1, 0, mood="grin")}</g>'
p += f'<g transform="translate(400,660) rotate(-8)"><rect x="-250" y="-70" width="500" height="130" rx="22" fill="#fff" stroke="#e23b3b" stroke-width="16"/><text y="38" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="104" fill="#e23b3b">TRUE</text></g></svg>'
cairosvg.svg2png(bytestring=p.encode(), write_to="brand/truetoon-profil.png", output_width=800, output_height=800)
# banner 2560x1440, safe 1546x423 centred (x 507..2053, y 508..931)
W, H = 2560, 1440
b = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd3ff"/><stop offset="1" stop-color="#ffe3c2"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#s)"/>'
import random; random.seed(4); x = -40
while x < W:
    w = random.uniform(110, 200); h = random.uniform(120, 300); b += f'<rect x="{x:.0f}" y="{960 - h:.0f}" width="{w:.0f}" height="{h + 10:.0f}" fill="#b9a8c9"/><path d="M{x:.0f} {960 - h:.0f} l{w / 2:.0f} -44 l{w / 2:.0f} 44Z" fill="#b9a8c9"/>'; x += w + 6
b += f'<rect y="950" width="{W}" height="500" fill="#9ccf7a"/>'
b += tower(330, 1000, .62) + tower(2250, 1000, .5)
b += f'<g transform="translate(620,930) scale(.74)">{person(0, 0, 1, 0, mood="grin", arm="hold")}{case(170, -220, .8, -8)}</g>'
b += f'<g transform="translate(1960,925) scale(.7)">{emu(0, 0, 1, 0, run=0, flip=True, mood="smug", hat="crown")}</g>'
b += T("TRUETOON", 1280, 770, 190, "#ffd23f", 40) + T("True stories from history. Animated.", 1280, 880, 60, "#fff", 20)
b += f'<g transform="translate(1280,566) rotate(-3)"><rect x="-150" y="-44" width="300" height="84" rx="16" fill="#fff" stroke="#e23b3b" stroke-width="10"/><text y="24" text-anchor="middle" font-family="Poppins" font-weight="700" font-size="60" fill="#e23b3b">100% REAL</text></g></svg>'
cairosvg.svg2png(bytestring=b.encode(), write_to="brand/truetoon-banner.png", output_width=W, output_height=H)
