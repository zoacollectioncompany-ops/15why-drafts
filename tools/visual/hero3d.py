#!/usr/bin/env python3
"""HERO 3D — real 3D animated shots (Blender/Cycles, CPU) for any channel. 1080x1920, 30 fps, MP4.

Setup once per container (≈10 s when cached, Blender 5.x as a Python module):
    bash tools/visual/setup.sh            # creates /tmp/bpyenv (Python 3.11 + bpy)
Run:
    /tmp/bpyenv/bin/python tools/visual/hero3d.py spec.json out.mp4 [--preview]

spec.json (one shot; keep shots 1.8–3.0 s):
{
  "template": "price_slam" | "versus_bars" | "coin_rain" | "stat_orbit",
  "seconds": 2.4,
  "palette": {"bg": "#0d3b44", "floor": "#0f4c57", "accent": "#ffc83d", "text": "#ff4d5a", "text2": "#ffffff"},
  "text": "$9",                 # price_slam / coin_rain / stat_orbit: the big 3D word or number (≤6 chars best)
  "label": "POPCORN",           # optional small 3D word under / above
  "bars": [{"label": "OLD", "value": 10, "text": "$10"}, {"label": "LED", "value": 0.27, "text": "27¢"}],  # versus_bars
  "coins": true                 # price_slam: coins rain around the number
}
--preview renders only 3 stills (start/middle/end) as PNG next to out.mp4 — look at them before the full render.

Speed: Cycles CPU at 540x960, 8 samples + denoise, rendered at 15 fps then frame-doubled and upscaled
(≈3–5 s per rendered frame on 4 cores → a 2.5 s shot ≈ 2–4 min; use at most 2 Blender shots per video). EEVEE does not work here (no GPU/EGL).
Text must already be fact-checked (same rules as the rest of the video); the shot carries no source pill,
so the channel renderer / splice caption must show the source when a number appears.
"""
import json, math, os, subprocess, sys, tempfile, shutil

FONT_CANDIDATES = ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
                   "/usr/share/fonts/opentype/inter/Inter-Black.otf"]

def hex2rgb(h, lin=True):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if (lin and x > 0.04045) else (x / 12.92 if lin else x) for x in c)

def ease_out_back(t, s=1.70158):
    t -= 1; return t * t * ((s + 1) * t + s) + 1

def ease_in_out(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, t)))

def build(spec, fps):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8; sc.cycles.adaptive_threshold = 0.05; sc.render.use_persistent_data = True
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.fps = fps; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    pal = {"bg": "#0d3b44", "floor": "#0f4c57", "accent": "#ffc83d", "text": "#ff4d5a", "text2": "#ffffff"}
    pal.update(spec.get("palette") or {})
    n = int(round(spec.get("seconds", 2.4) * fps)); sc.frame_start, sc.frame_end = 1, n

    def mat(name, col, rough=0.35, metal=0.0, emit=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*hex2rgb(col), 1); b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit:
            b.inputs["Emission Color"].default_value = (*hex2rgb(col), 1); b.inputs["Emission Strength"].default_value = emit
        return m

    font = None
    for f in FONT_CANDIDATES:
        if os.path.exists(f): font = bpy.data.fonts.load(f); break

    def text3d(body, size, loc, m, extrude=0.12):
        bpy.ops.object.text_add(location=loc, rotation=(math.radians(90), 0, 0)); t = bpy.context.object
        t.data.body = body; t.data.size = size; t.data.extrude = extrude; t.data.bevel_depth = 0.025
        t.data.bevel_resolution = 3; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
        if font: t.data.font = font
        t.data.materials.append(m); return t

    def key(obj, frame, **kw):
        for k, v in kw.items():
            setattr(obj, k, v); obj.keyframe_insert(data_path=k, frame=frame)

    # world + floor (cyclorama: floor curving into wall = no visible horizon)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*hex2rgb(pal["bg"]), 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    bpy.ops.mesh.primitive_plane_add(size=40); floor = bpy.context.object
    floor.data.materials.append(mat("floor", pal["floor"], 0.18))
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 8, 10), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(mat("wall", pal["bg"], 0.8))
    # lights: key, rim (accent), fill
    for loc, e, col, size in [((3, -4, 6), 1100, "#ffffff", 4), ((-4, 3, 3), 500, pal["accent"], 3), ((-3, -5, 2), 200, "#9fd8ff", 5)]:
        bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object
        L.data.energy = e; L.data.size = size; L.data.color = hex2rgb(col, lin=False)
        L.rotation_euler = (0, 0, 0); c = L.constraints.new("TRACK_TO")
        bpy.ops.object.empty_add(location=(0, 0, 1)); c.target = bpy.context.object
    # camera with DOF
    bpy.ops.object.empty_add(location=(0, 0, 1.2)); focus = bpy.context.object
    bpy.ops.object.camera_add(location=(0, -7, 1.6)); cam = bpy.context.object; sc.camera = cam
    cam.data.lens = 40; cam.data.dof.use_dof = True; cam.data.dof.focus_object = focus; cam.data.dof.aperture_fstop = 3.2
    tc = cam.constraints.new("TRACK_TO"); tc.target = focus
    gold = mat("gold", pal["accent"], 0.22, 1.0)
    tpl = spec.get("template", "price_slam")

    def coin(loc, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.42, depth=0.07, location=loc, rotation=rot)
        o = bpy.context.object; o.data.materials.append(gold); bpy.ops.object.shade_smooth()
        bev = o.modifiers.new("b", "BEVEL"); bev.width = 0.015; bev.segments = 2; return o

    if tpl in ("price_slam", "coin_rain", "stat_orbit"):
        size = 2.1 if len(spec.get("text", "")) <= 3 else (1.6 if len(spec["text"]) <= 5 else 1.2)
        T = text3d(spec.get("text", "$9"), size, (0, 0, 1.4), mat("txt", pal["text"], 0.25), 0.22)
        land = max(4, int(n * 0.2))
        if tpl == "price_slam":       # drops from above, squash on landing, settles
            key(T, 1, location=(0, 0, 3.6)); key(T, land, location=(0, 0, 1.25))
            key(T, 1, scale=(1, 1, 1)); key(T, land, scale=(1.12, 1, 0.82)); key(T, land + 4, scale=(0.96, 1, 1.06)); key(T, land + 8, scale=(1, 1, 1))
        else:                         # pops up from floor
            key(T, 1, scale=(0.01, 0.01, 0.01)); key(T, land, scale=(1.08, 1.08, 1.08)); key(T, land + 5, scale=(1, 1, 1))
        if spec.get("label"):
            text3d(spec["label"], 0.46, (0, -0.7, 0.32), mat("lbl", pal["text2"], 0.4), 0.06)
        if spec.get("coins", tpl != "stat_orbit"):
            import random; random.seed(7)
            for i in range(14):
                x, y = random.uniform(-2.4, 2.4), random.uniform(-1.0, 1.4)
                if abs(x) < 1.2 and y < 0.6: x += 1.6 * (1 if x >= 0 else -1)
                o = coin((x, y, 9), (random.uniform(0, 3), random.uniform(0, 3), 0))
                start = int(random.uniform(0.05, 0.6) * n); end = start + int(0.3 * n)
                key(o, start, location=(x, y, 9)); key(o, min(end, n), location=(x, y, 0.06))
                key(o, start, rotation_euler=o.rotation_euler.copy())
                key(o, min(end, n), rotation_euler=(math.radians(90) * 0 + random.choice([0, math.pi]), random.uniform(-0.15, 0.15), random.uniform(0, 6)))
    elif tpl == "versus_bars":
        bars = spec["bars"][:3]; vmax = max(b["value"] for b in bars) or 1
        cols = [pal["text"], pal["accent"], pal["text2"]]
        xs = [-1.25, 1.25] if len(bars) == 2 else [-1.9, 0, 1.9]
        for i, (b, x) in enumerate(zip(bars, xs)):
            h = max(0.08, 3.2 * b["value"] / vmax)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 0)); bar = bpy.context.object
            bar.dimensions = (1, 0.8, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            bar.data.materials.append(mat(f"bar{i}", cols[i % 3], 0.18, 0.0, emit=0.35))
            bev = bar.modifiers.new("b", "BEVEL"); bev.width = 0.06; bev.segments = 3
            s0, s1 = int(n * (0.1 + 0.12 * i)), int(n * (0.55 + 0.12 * i))
            key(bar, 1, scale=(1.0, 1.0, 0.02), location=(x, 0, 0.01)); key(bar, s0, scale=(1.0, 1.0, 0.02), location=(x, 0, 0.01))
            key(bar, min(s1, n), scale=(1.0, 1.0, h), location=(x, 0, h / 2))
            v = text3d(b.get("text", str(b["value"])), 0.8, (x, -0.1, 0), mat(f"v{i}", cols[i % 3], 0.3), 0.1)
            key(v, 1, location=(x, -0.1, 0.4), scale=(0.01, 0.01, 0.01)); key(v, s0, location=(x, -0.1, 0.4), scale=(0.01, 0.01, 0.01))
            key(v, min(s1, n), location=(x, -0.1, h + 0.55), scale=(1, 1, 1))
            text3d(b.get("label", ""), min(0.46, 2.6 / max(1, len(b.get("label", "")))), (x, -0.95, 0.3), mat(f"l{i}", pal["text2"], 0.4), 0.05)
        focus.location = (0, 0, 1.9)
    # camera move: slow dolly-in + slight orbit, always on (no static frame)
    bars_mode = tpl == "versus_bars"
    d0, d1, orb, z0 = (6.6, 5.6, 8, 1.0) if bars_mode else (5.6, 4.4, 10, 1.9)
    focus.location.z = 1.75 if bars_mode else 1.25
    for f in (1, n):
        t = (f - 1) / max(1, n - 1); e = ease_in_out(t); ang = math.radians(-orb + 2 * orb * e); dist = d0 - (d0 - d1) * e
        cam.location = (dist * math.sin(ang), -dist * math.cos(ang), z0 - 0.4 * e); cam.keyframe_insert("location", frame=f)
    cam.data.lens = 22 if bars_mode else 35
    if bars_mode: cam.data.dof.aperture_fstop = 8.0
    return sc, n

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    spec = json.load(open(sys.argv[1])); out = os.path.abspath(sys.argv[2]); preview = "--preview" in sys.argv
    fps = 15
    import bpy
    sc, n = build(spec, fps)
    if preview:
        for f in (1, n // 2, n):
            sc.frame_set(f); sc.render.filepath = out.replace(".mp4", f"_f{f:03d}.png"); bpy.ops.render.render(write_still=True)
        print("preview stills written next to", out); return
    tmp = tempfile.mkdtemp(); sc.render.filepath = os.path.join(tmp, "f_"); sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(tmp, "f_%04d.png"),
                    "-vf", "scale=1080:1920:flags=lanczos,fps=30,unsharp=5:5:0.6", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "17", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp); print("wrote", out, n / fps, "s")

if __name__ == "__main__":
    main()
