#!/usr/bin/env python3
"""3D sets for Casa Lumi "What If" videos. Blender (pip package bpy) renders still background plates on the CPU.

  python3 tools/whatif/sets.py OUTDIR [name ...] [--scale 0.3] [--samples 24]

Each function below builds one set and is one plate, 1296x2304 (1.2x the frame, so the camera can push in).
Characters are NOT in here: engine.py draws them flat on top. A set may also leave room for a character behind
a desk; engine.py then redraws the front of the desk from the same plate (see Shot.front).
Add a new set: write a function, register it with @plate, look at it with --scale 0.3 first.
"""
import math, os, sys, tempfile
import bpy
from PIL import Image, ImageDraw

W, H = 1296, 2304
PLATES = {}
_mats = {}

def plate(f): PLATES[f.__name__] = f; return f
def rgb(h, k=1.0):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) * k for x in c) + (1,)

def mat(col, rough=.65, emit=0, metal=0, alpha=1, img=None, rep=(1, 1)):
    key = (col, rough, emit, metal, alpha, img, rep)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = rgb(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = rgb(col); b.inputs['Emission Strength'].default_value = emit
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img)
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    _mats[key] = m; return m

def _fin(m, bevel):
    o = bpy.context.object
    o.data.materials.append(m)
    if bevel:
        d = o.modifiers.new('b', 'BEVEL'); d.width = bevel; d.segments = 3
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o
def box(x, y, z, sx, sy, sz, m, bevel=.03, rot=(0, 0, 0)):
    """x,y = centre, z = bottom."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + sz / 2), rotation=rot)
    bpy.context.object.scale = (sx, sy, sz); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _fin(m, min(bevel, min(sx, sy, sz) * .45))
def cyl(x, y, z, r, h, m, bevel=.02, r2=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z + h / 2), rotation=rot)
    return _fin(m, min(bevel, h * .4, r * .4))
def ball(x, y, z, r, m, sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale = sc
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); return o
def quad(x, y, z, sx, sy, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (sx, sy, 1)
    o.data.materials.append(m); return o
def tri(x, y, z, w, h, m):
    me = bpy.data.meshes.new('t'); me.from_pydata([(x-w/2, y, z), (x+w/2, y, z), (x, y, z+h)], [], [(0, 1, 2)]); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); me.materials.append(m)
def wall(x, y, w, h, m): return quad(x, y, h / 2, w, h, m, (math.pi / 2, 0, 0))
def side(x, y, d, h, m): return quad(x, y, h / 2, d, h, m, (math.pi / 2, 0, math.pi / 2))

def light(kind, loc, energy, col='#ffffff', size=1.5, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot); l = bpy.context.object.data
    l.energy = energy; l.color = rgb(col)[:3]
    if kind == 'AREA': l.size = size
    elif kind == 'POINT': l.shadow_soft_size = size
    elif kind == 'SUN': l.angle = size
def world(col, k): 
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = rgb(col); b.inputs[1].default_value = k
def cam(loc, look, lens=35):
    import mathutils
    d = mathutils.Vector(look) - mathutils.Vector(loc)
    bpy.ops.object.camera_add(location=loc, rotation=d.to_track_quat('-Z', 'Y').to_euler()); c = bpy.context.object
    c.data.lens = lens; bpy.context.scene.camera = c

# ---------- painted textures ----------
TEX = tempfile.mkdtemp()
def tex(name, size, draw):
    p = f'{TEX}/{name}.png'
    if not os.path.exists(p):
        im = Image.new('RGB', size); draw(ImageDraw.Draw(im), *size); im.save(p)
    return p
def t_wallpaper(a, b):
    def d(g, w, h):
        g.rectangle((0, 0, w, h), fill=a)
        for cx, cy in ((w/4, h/4), (3*w/4, 3*h/4)):
            g.ellipse((cx-9, cy-26, cx+9, cy+26), fill=b); g.ellipse((cx-26, cy-9, cx+26, cy+9), fill=b)
    return tex(f'wp{a[1:]}', (200, 200), d)
def t_planks(a, b, c):
    def d(g, w, h):
        g.rectangle((0, 0, w, h), fill=a)
        for i in range(4):
            x = i * w / 4; g.rectangle((x, 0, x + w / 4 - 4, h), fill=(a, b, a, c)[i])
            y = (i * 137) % h; g.rectangle((x, y, x + w / 4, y + 5), fill='#3a2417')
            for j in range(5): g.line((x + 14 + j * 21, 0, x + 18 + j * 21, h), fill=b if i % 2 == 0 else a, width=2)
    return tex(f'pl{a[1:]}', (512, 512), d)
def t_tiles(a, b):
    def d(g, w, h):
        g.rectangle((0, 0, w, h), fill=b)
        for i in range(2):
            for j in range(2): g.rectangle((i*w/2+3, j*h/2+3, (i+1)*w/2-3, (j+1)*h/2-3), fill=a)
    return tex(f'ti{a[1:]}{b[1:]}', (256, 256), d)
def t_night(g, w, h):
    for y in range(h):
        k = y / h; g.line((0, y, w, y), fill=(int(16+30*k), int(22+34*k), int(58+50*k)))
    for i in range(60): x, y = (i*97) % w, (i*53) % int(h*.6); g.ellipse((x, y, x+3, y+3), fill='#dfe6ff')
    for i in range(12):
        x = i*w/12; t = h*(.55+.18*((i*7) % 5)/5); g.rectangle((x, t, x+w/12-6, h), fill='#0d1230')
        for a in range(3):
            for b in range(6):
                if (i*3+a*5+b*7) % 4 == 0: g.rectangle((x+9+a*22, t+14+b*34, x+19+a*22, t+28+b*34), fill='#ffd873')
def t_day(g, w, h):
    for y in range(h):
        k = y / h; g.line((0, y, w, y), fill=(int(98+110*k), int(178+50*k), 240))
    for cx, cy in ((w*.25, h*.25), (w*.7, h*.4)):
        for dx, r in ((-50, 34), (0, 52), (52, 38)): g.ellipse((cx+dx-r, cy-r, cx+dx+r, cy+r*.7), fill='#ffffff')
    g.ellipse((-w*.2, h*.72, w*.6, h*1.5), fill='#5fae4e'); g.ellipse((w*.35, h*.78, w*1.2, h*1.5), fill='#4b9a45')

# ---------- shared furniture ----------
def room(wp, floor, trim='#f2ead8', w=6, h=4.6, d=7):
    wall(0, 0, w, h, mat('#ffffff', .9, img=t_wallpaper(*wp), rep=(w*1.5, h*1.5)))
    for s in (-1, 1): side(s*w/2, -d/2, d, h, mat('#ffffff', .9, img=t_wallpaper(*wp), rep=(d*1.5, h*1.5)))
    quad(0, -d/2, 0, w, d, mat('#ffffff', .45, img=t_planks(*floor), rep=(w/1.6, d/1.6)))
    box(0, -.04, 0, w, .06, .2, mat(trim), .015); box(0, -.05, h-.16, w, .1, .16, mat(trim), .03); quad(0, -d/2, h, w, d, mat(trim, .95), (math.pi, 0, 0))
def window(x, z, w, h, img, emit, frame='#f4ecdc', y=-.03):
    quad(x, y, z, w, h, mat('#ffffff', 1, emit=emit, img=img), (math.pi/2, 0, 0)); f = mat(frame)
    for dx in (-w/2, 0, w/2): box(x+dx, y-.03, z-h/2, .07, .1, h, f, .015)
    for dz in (-h/2, 0, h/2): box(x, y-.03, z+dz-.035, w+.12, .1, .07, f, .015)
    box(x, y-.1, z-h/2-.1, w+.3, .25, .07, f, .02)
def curtains(x, z, w, h, col):
    m = mat(col, .9)
    for s in (-1, 1):
        for i in range(5): cyl(x+s*(w/2+.05+i*.1), -.16-.03*(i % 2), z-h/2-.25, .065, h+.55, m, .01)
    cyl(x-w/2-.6, -.18, z+h/2+.28, .03, w+1.2, mat('#6b4426'), .005, rot=(0, math.pi/2, 0)).location = (x, -.18, z+h/2+.3)
def lamp(x, y, col='#ffcf6b', on=1, h=1.5):
    m = mat('#4a3b52'); cyl(x, y, 0, .2, .05, m); cyl(x, y, .05, .025, h, m, .005)
    cyl(x, y, h, .28, .36, mat(col, .8, emit=2.2*on), .01, r2=.17)
    if on: light('POINT', (x, y-.05, h-.05), 38, '#ffc070', .25); light('POINT', (x, y-.1, h+.5), 25, '#ffc070', .2)
def sofa(x, y, col, w=2.3):
    m = mat(col, .85); box(x, y, .12, w, .95, .36, m, .1); box(x, y+.36, .3, w, .3, .85, m, .13)
    for s in (-1, 1): box(x+s*(w/2+.06), y, .12, .3, 1.0, .66, m, .12); box(x+s*w/4, y-.07, .44, w/2-.05, .78, .2, m, .08)
def plant(x, y, s=1, z=0):
    cyl(x, y, z, .16*s, .3*s, mat('#c9653a'), .02, r2=.2*s)
    for i in range(11):
        a = i*2.4; r = .2*s*(.5+.5*((i*5) % 3)/2)
        ball(x+math.cos(a)*r, y+math.sin(a)*r*.6, z+(.45+.05*i)*s, .13*s, mat('#3f8f4f' if i % 2 else '#57ab57'), (1, .7, 1.4))
def shelf(x, z, w, y=-.14):
    box(x, y, z, w, .26, .05, mat('#8a5630'), .012); cols = ('#d8452f', '#2f7fa8', '#f0b429', '#49945a', '#8a4fa0', '#e8dcc4'); cx = x-w/2+.1; i = 0
    while cx < x+w/2-.28: bw = .06+.03*((i*7) % 3); box(cx+bw/2, y, z+.05, bw, .19, .27+.05*((i*5) % 3), mat(cols[(i*5+1) % 6]), .008); cx += bw+.008; i += 1
    ball(x+w/2-.12, y, z+.15, .1, mat('#f3c14b', .3, metal=.6))
def poster(x, z, w, h, a, b, y=-.03):
    box(x, y, z, w, .04, h, mat('#3b2b3f'), .01); quad(x, y-.025, z+h/2, w-.08, h-.08, mat(a, .9), (math.pi/2, 0, 0))
    cyl(x, y-.03, z+h*.5, w*.24, .012, mat(b, .9), 0, rot=(math.pi/2, 0, 0)).location = (x, y-.032, z+h*.55)

# ---------- plates ----------
def _living(night):
    room(('#3f5f8f', '#5577a8') if night else ('#e9b04a', '#f2c469'), ('#9c6236', '#8a5430', '#a86c3d'))
    window(-1.35, 2.35, 1.3, 1.5, tex('night', (700, 800), t_night) if night else tex('day', (700, 800), t_day), .8 if night else 1.3)
    curtains(-1.35, 2.35, 1.3, 1.5, '#b8433a'); shelf(1.2, 2.35, 1.5); poster(1.2, 3.0, .7, .8, '#f3dfb5', '#d8452f')
    quad(0, -2.1, .012, 3.6, 2.3, mat('#c4503f', 1)); quad(0, -2.1, .016, 3.2, 1.9, mat('#e8c48a', 1))
    sofa(0, -.75, '#2f8f86'); lamp(1.85, -.6, on=1 if night else .0); plant(-2.2, -.6, 1.5)
    if night: world('#223060', .35); light('AREA', (0, -5, 4.2), 170, '#8fa8ff', 3, (math.radians(35), 0, 0))
    else: world('#ffe8c8', .42); light('AREA', (0, -4.5, 4.3), 215, '#fff0d8', 3, (math.radians(30), 0, 0))
@plate
def living_night(): _living(1); cam((0, -6.6, 1.75), (0, 0, 1.75), 30)
@plate
def living_day(): _living(0); cam((0, -6.6, 1.75), (0, 0, 1.75), 30)
@plate
def desk_night():
    room(('#3f5f8f', '#5577a8'), ('#9c6236', '#8a5430', '#a86c3d')); window(1.1, 2.5, 1.3, 1.5, tex('night', (700, 800), t_night), .8)
    curtains(1.1, 2.5, 1.3, 1.5, '#b8433a'); shelf(-1.1, 2.3, 1.4); shelf(-1.1, 2.9, 1.4); lamp(-2.1, -.5, on=1, h=1.7)
    world('#223060', .4); light('AREA', (0, -5, 4.2), 190, '#8fa8ff', 3, (math.radians(35), 0, 0))
    box(0, -2.3, .82, 3.4, 1.0, .09, mat('#a8683a', .5), .03); box(0, -1.95, 0, 3.1, .08, .82, mat('#8a5430', .6), .02)
    cyl(1.15, -2.4, .91, .11, .22, mat('#d8452f', .4)); cyl(-1.2, -2.3, .91, .3, .03, mat('#f2ead8', .4)); ball(-1.2, -2.3, .98, .15, mat('#e8c48a', .8), (1, 1, .55))
    cam((0, -6.4, 1.85), (0, 0, 1.75), 32)
@plate
def street_day():
    quad(0, 0, 9, 40, 24, mat('#ffffff', 1, emit=.62, img=tex('sky', (900, 900), t_day)), (math.pi/2, 0, 0)).location = (0, 14, 5)
    quad(0, 0, 0, 40, 40, mat('#6cb552', 1)); quad(0, -3.2, .01, 40, 3.2, mat('#565b66', .9)); quad(0, -1.35, .015, 40, .7, mat('#c9c4b8', .9))
    for i in range(-5, 6): quad(i*1.6, -3.4, .02, .8, .1, mat('#f0c94a', .9))
    box(0, 2, 0, 3.6, 2.6, 2.3, mat('#d98a5a', .8), .02); 
    for s in (-1, 1): box(s*.98, 2, 2.75, 2.5, 3.1, .12, mat('#7a3d33', .8), .02, (0, s*.62, 0))
    tri(0, .7, 2.25, 3.5, 1.2, mat('#d98a5a', .8)); box(.95, .68, 0, .75, .08, 1.7, mat('#2f6f86'), .02); ball(1.2, .6, .85, .04, mat('#f0c94a', .3, metal=1))
    box(-.75, .68, .85, 1.15, .06, .95, mat('#f4ecdc'), .02); box(-.75, .64, .92, 1.0, .05, .8, mat('#9fd0e8', .15), .01); box(-.75, .6, .9, .05, .06, .85, mat('#f4ecdc'), .01)
    for x, s in ((-3, 1.2), (3.1, 1), (-4.6, 1.4), (5, 1.3)): cyl(x, 1.4, 0, .13, 1.2*s, mat('#7a4d2e')); [ball(x+dx, 1.4+dy, (1.6+dz)*s, .62*s, mat(c, .9)) for dx, dy, dz, c in ((0, 0, .3, '#3f8f4f'), (-.4, .1, 0, '#4b9f55'), (.42, -.1, .02, '#57ab57'))]
    # old car, facing left
    m = mat('#b9a36b', .45); box(-.2, -2.6, .38, 2.7, 1.2, .5, m, .14); box(0, -2.6, .82, 1.5, 1.08, .5, m, .18); box(0, -3.13, .92, 1.25, .03, .32, mat('#a9d4e6', .1), .01); box(0, -3.15, .9, .06, .04, .36, m, .01)
    for x in (-1.05, .7): cyl(x, -3.0, .0, .3, .22, mat('#23232b', .8), .03, rot=(math.pi/2, 0, 0)).location = (x, -3.15, .3); cyl(x, 0, 0, .15, .03, mat('#c8ccd4', .3, metal=.7), 0, rot=(math.pi/2, 0, 0)).location = (x, -3.28, .3)
    box(-1.52, -3.0, .6, .06, .22, .14, mat('#fff3c4', .2, emit=.6), .02); box(.75, -3.22, .55, .5, .02, .16, mat('#8d5a34', 1), .005)
    world('#bfe0ff', .6); light('SUN', (0, 0, 10), 2.6, '#fff0d0', .05, (math.radians(48), 0, math.radians(-35)))
    cam((0, -9.5, 1.9), (0, 0, 1.75), 34)
def _palm(x, y, s=1):
    for i in range(9): cyl(x+.02*i*i*.18, y, i*.36*s, .13*s, .4*s, mat('#a87a4a', .9), .02, r2=.11*s)
    tx, tz = x+.23, 3.3*s
    for i in range(9):
        a = i*math.tau/9
        for j in range(6): r = .18+j*.2; box(tx+math.cos(a)*r*s, y+math.sin(a)*r*s, tz+(.22-.07*(j-1.2)**2*.6)*s, .26*s, .2*s*(1.15-j*.14), .03, mat('#3f9a4f' if i % 2 else '#56b05a', .8), .01, (0, .12*j, a))
def _mansion(y=3):
    w = mat('#f7f1e6', .7); g = mat('#8fd0ee', .08, emit=.25); t = mat('#e0b04a', .4)
    box(-.6, y, 0, 6.4, 3, 2.3, w, .03); box(.5, y+.2, 2.3, 4.4, 2.6, 1.9, w, .03); box(.5, y-.1, 4.2, 4.8, 3.2, .16, t, .03); box(-.6, y-.1, 2.28, 6.8, 3.4, .14, t, .03)
    for x in (-3.1, -2.1, 1.4, 2.2): box(x, y-1.5, .25, .8, .06, 1.7, g, .01); box(x, y-1.52, .2, .06, .06, 1.8, w, .01)
    for x in (-1, .2, 1.4, 2.2): box(x, y-1.1, 2.65, .8, .08, 1.2, g, .01)
    for x in (-1.5, .8): cyl(x, y-1.9, 0, .15, 2.3, w, .02)
    box(-.35, y-1.5, 0, 1.3, .1, 1.95, mat('#7a3d2a', .5), .02); box(-.35, y-1.56, 0, .04, .04, 1.95, t, .01)
@plate
def mansion_front():
    quad(0, 0, 0, 40, 24, mat('#ffffff', 1, emit=.62, img=tex('sky', (900, 900), t_day)), (math.pi/2, 0, 0)).location = (0, 16, 5)
    quad(0, 0, 0, 40, 40, mat('#6fc053', 1)); quad(-.3, -3, .01, 1.9, 9, mat('#e6d9bf', .9)); _mansion(3); _palm(-3.3, .2, 1.15); _palm(3.1, -.2, 1.0)
    for x in (-2.4, -1.75, 1.2, 1.85, 2.5): ball(x, .9, .3, .36, mat('#3f8f4f', .9)); ball(x+.05, .62, .42, .07, mat('#f05a7a', .8)); ball(x-.15, .6, .3, .06, mat('#ffd54a', .8))
    cyl(-.3, -.2, 0, .75, .25, mat('#d9cdb4', .7)); cyl(-.3, -.2, .24, .64, .03, mat('#58b9e6', .1)); cyl(-.3, -.2, .2, .1, .7, mat('#d9cdb4', .7)); cyl(-.3, -.2, .85, .3, .07, mat('#d9cdb4', .7), r2=.36)
    world('#bfe0ff', .6); light('SUN', (0, 0, 10), 2.7, '#fff0d0', .05, (math.radians(48), 0, math.radians(-35))); cam((0, -9.8, 2.1), (0, 0, 2.3), 32)
@plate
def pool():
    quad(0, 0, 0, 40, 24, mat('#ffffff', 1, emit=.62, img=tex('sky', (900, 900), t_day)), (math.pi/2, 0, 0)).location = (0, 18, 5)
    quad(0, 6, -.02, 40, 14, mat('#6fc053', 1)); quad(0, -.2, .0, 12, 3.2, mat('#ffffff', .6, img=t_tiles('#f2e6cf', '#d8c8a8'), rep=(12, 3.2))); _mansion(6); _palm(-2.9, 1.2, 1.1); _palm(3.0, 1.6, 1.2)
    w = quad(0, -6.4, -.12, 12, 9.2, mat('#25a9d8', .06)); n = w.data.materials[0].node_tree; b = n.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = rgb('#1c9fd0'); b.inputs['Emission Strength'].default_value = .35
    no = n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 42; bp = n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; n.links.new(no.outputs[0], bp.inputs['Height']); n.links.new(bp.outputs[0], b.inputs['Normal'])
    box(0, -1.8, -.12, 12, .3, .2, mat('#ffffff', .4), .05)
    for x in (-1.9, 2.0): box(x, -.4, .28, .7, 1.7, .1, mat('#ffffff'), .04, (math.radians(-4), 0, 0)); box(x, .5, .3, .7, .1, .75, mat('#f4a63a'), .04, (math.radians(-35), 0, 0)); box(x, -.4, .37, .62, 1.5, .08, mat('#f4a63a', .9), .03, (math.radians(-4), 0, 0))
    cyl(0.1, .4, 0, .03, 2.3, mat('#ffffff'), .005); cyl(0.1, .4, 2.0, 1.15, .5, mat('#e8503a', .8), 0, r2=.03)
    world('#bfe0ff', .6); light('SUN', (0, 0, 10), 2.7, '#fff0d0', .05, (math.radians(48), 0, math.radians(-35))); cam((0, -9.5, 2.6), (0, 0, 1.55), 32)
def _office(night=0):
    wall(0, 0, 8, 4.2, mat('#7f93a8' if not night else '#46566e', .9)); [side(s*3.4, -4, 8, 4.2, mat('#8ea0b2' if not night else '#46566e', .9)) for s in (-1, 1)]
    quad(0, -4, 0, 8, 8, mat('#ffffff', .9, img=t_tiles('#55647a', '#4a586c'), rep=(6, 6))); quad(0, -3, 4.2, 8, 8, mat('#e6e9ec', .9, img=t_tiles('#e6e9ec', '#bfc6cc'), rep=(5, 5)), (math.pi, 0, 0))
    window(-1.5, 2.45, 1.5, 1.7, tex('night', (700, 800), t_night) if night else tex('day', (700, 800), t_day), .9, '#d5dbe2'); 
    for i in range(3): box(1.0+i*.72, -.35, 0, .68, .6, 1.5+.0*i, mat('#a7b0ba', .4, metal=.3), .02); [box(1.0+i*.72, -.67, .12+j*.46, .58, .03, .4, mat('#bcc5ce', .4, metal=.3), .01) for j in range(3)]
    for i in range(4): box(.85+i*.42, -.35, 1.5, .3, .4, .12+.07*(i % 3), mat(('#e8dcc4', '#d8452f', '#f0b429', '#e8dcc4')[i], .9), .01)
    plant(-2.7, -.6, 1.3); cyl(1.75, -.02, 3.0, .3, .06, mat('#f7f7f2'), 0, rot=(math.pi/2, 0, 0)).location = (1.75, -.05, 3.05); box(1.75, -.1, 3.04, .025, .02, .2, mat('#22222a'), 0); box(1.82, -.1, 3.04, .16, .02, .025, mat('#22222a'), 0)
@plate
def office_day():
    _office(); box(0, -2.4, .86, 3.6, 1.0, .08, mat('#e8dfd0', .5), .02); box(0, -2.0, 0, 3.3, .08, .86, mat('#c9bfae', .6), .02)
    for i in range(5): box(-1.2, -2.35, .94+.05*i, .5, .62, .045, mat('#fbf7ea' if i % 2 else '#e8dcc4', .9), .008, (0, 0, .08*(i % 3-1)))
    cyl(1.25, -2.4, .94, .1, .2, mat('#f0b429', .4)); world('#dfeaf5', .5)
    for x in (-1.4, 1.4): box(x, -2.4, 4.12, .9, .5, .05, mat('#ffffff', emit=5), .01)
    light('AREA', (0, -4.5, 4.0), 260, '#eef4ff', 3, (math.radians(28), 0, 0)); cam((0, -6.4, 1.85), (0, 0, 1.75), 32)
@plate
def office_night():
    _office(1); box(0, -2.4, .86, 3.6, 1.0, .08, mat('#cdbfa8', .5), .02); box(0, -2.0, 0, 3.3, .08, .86, mat('#a89c88', .6), .02)
    for i in range(9): box(-1.25, -2.35, .94+.05*i, .5, .62, .045, mat('#fbf7ea' if i % 2 else '#e8dcc4', .9), .008, (0, 0, .1*(i % 3-1)))
    for i in range(4): cyl(.95+.23*(i % 3), -2.5+.2*(i//3), .94, .08, .19, mat('#f4f0e6', .5), r2=.1)
    world('#26335c', .45); light('POINT', (-.1, -3.3, 2.7), 60, '#ffce8a', .3); light('AREA', (0, -5, 4.0), 80, '#8fa8ff', 3, (math.radians(30), 0, 0)); cam((0, -6.4, 1.85), (0, 0, 1.75), 32)
@plate
def court():
    wd = ('#7a4526', '#6b3a1f', '#87502d'); m = mat('#ffffff', .5, img=t_planks(*wd), rep=(3, 1.2)); wall(0, 0, 7, 7, mat('#d9bf8e', .9)); [side(s*3, -4, 8, 7, mat('#dcc79e', .9)) for s in (-1, 1)]
    box(0, -.06, 0, 7, .1, 2.2, m, .01); box(0, -.12, 2.2, 7, .2, .12, mat('#5a2f18'), .02); quad(0, -4, 0, 7, 8, mat('#ffffff', .4, img=t_tiles('#b9a68a', '#9c8a70'), rep=(5, 6)))
    for x in (-2.2, 2.2): cyl(x, -.4, 0, .22, 7, mat('#e2d6bd', .6), .02); box(x, -.4, 0, .6, .6, .3, mat('#f2ead8'), .02)
    cyl(0, 0, 0, .62, .06, mat('#e0b04a', .3, metal=.7), .02, rot=(math.pi/2, 0, 0)).location = (0, -.12, 3.55); cyl(0, 0, 0, .48, .06, mat('#274b7a', .5), .02, rot=(math.pi/2, 0, 0)).location = (0, -.17, 3.55)
    box(0, -.2, 3.3, .04, .03, .5, mat('#e0b04a', .3, metal=.7), 0); box(0, -.2, 3.72, .5, .03, .04, mat('#e0b04a', .3, metal=.7), 0); [ball(s*.23, -.2, 3.52, .09, mat('#e0b04a', .3, metal=.7), (1, .3, .5)) for s in (-1, 1)]
    box(0, -2.0, 0, 3.2, .9, 1.35, m, .03); box(0, -2.0, 1.35, 3.4, 1.05, .1, mat('#5a2f18', .4), .03); [box(x, -2.47, .2, .85, .05, .95, mat('#8f5630', .5), .03) for x in (-1, 0, 1)]
    cyl(1.0, -2.1, 1.45, .16, .06, mat('#5a2f18', .4)); world('#ffeccb', .45); light('AREA', (0, -5, 5.6), 330, '#ffe9c4', 3, (math.radians(30), 0, 0)); light('POINT', (0, -1.0, 4.3), 60, '#ffd79a', .3); cam((0, -7.2, 2.1), (0, 0, 2.1), 31)
@plate
def table_top():
    quad(0, 0, 0, 6, 9, mat('#ffffff', .45, img=t_planks('#a8683a', '#955a30', '#b57544'), rep=(2.2, 3.4))); cyl(1.05, 2.0, 0, .42, .02, mat('#f2ead8', .5)); cyl(1.05, 2.0, .02, .3, .5, mat('#d8452f', .35), .03); cyl(1.05, 2.0, .42, .26, .1, mat('#3a2018', .2), 0)
    box(-1.15, -2.1, 0, .9, 1.3, .06, mat('#f0b429', .8), .01, (0, 0, .25)); world('#ffe8c8', .5); light('AREA', (-2.5, 2, 4), 230, '#fff0d8', 2, (math.radians(-20), math.radians(-30), 0)); cam((0, -1.4, 7), (0, 0, 0), 38)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear(); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
    return s

def main():
    a = sys.argv[1:]; opt = lambda n, d: type(d)(a.pop(a.index(n)+1)) if n in a and (a.index(n)+1) else d
    scale, samples = opt('--scale', .8), opt('--samples', 20); a = [x for x in a if not x.startswith('--')]; out = a[0]; os.makedirs(out, exist_ok=True)
    for n in a[1:] or PLATES:
        s = reset(); s.cycles.samples = samples; s.render.resolution_x, s.render.resolution_y = int(W*scale), int(H*scale)
        PLATES[n](); s.render.filepath = os.path.join(out, n+'.jpg'); bpy.ops.render.render(write_still=True); print('PLATE', n, flush=True)
if __name__ == '__main__': main()
