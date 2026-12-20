"""previz.py: a scene written as data becomes low-poly stills and clips, for $0.

    blender -b -P previz.py -- scene.json out_dir [--stills-only] [--save-blend]

Scene JSON (meters, z up, degrees):
  render:  {"width": 960, "height": 540, "fps": 12, "background": [r,g,b]}
  objects: [{"kind": "box",    "name", "pos": [x,y,z], "size": [x,y,z], "rot": [x,y,z],
             "color": [r,g,b,a], "array": {"count": n, "step": [x,y,z]}},
            {"kind": "beam",   "from": [x,y,z], "to": [x,y,z], "r0": 0.1, "r1": 2.5, "color": [r,g,b,a]},
            {"kind": "figure", "pos": [x,y,z], "facing": deg, "pose": "stand"|"sit", "height": 1.75,
             "color": [r,g,b,a], "glb": "/path/to/rigged.glb" (optional; falls back to a mannequin)}]
  cameras: [{"name", "lens": mm, "pos": [x,y,z], "look_at": [x,y,z],
             "move": {"seconds": 4, "pos": [x,y,z], "look_at": [x,y,z]}}]

Out: <name>.png per camera, <name>.mp4 per camera with a move, sheet.png, and scene.blend with --save-blend.
Every figure is a stand-in for position and movement only.
"""
import bpy, json, math, os, subprocess, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
scene_path, out_dir = argv[0], argv[1]
stills_only = "--stills-only" in argv
spec = json.load(open(scene_path))
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
R = spec.get("render", {})
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = R.get("width", 960)
scene.render.resolution_y = R.get("height", 540)
scene.render.fps = R.get("fps", 12)
sh = scene.display.shading
sh.light = "STUDIO"
sh.color_type = "OBJECT"
sh.show_shadows = True
sh.shadow_intensity = 0.35
sh.show_cavity = True
sh.show_object_outline = False
world = bpy.data.worlds.new("w")
world.color = R.get("background", [0.02, 0.02, 0.025])
scene.world = world
scene.render.film_transparent = False
# burn the camera name, lens and frame into each picture
scene.render.use_stamp = True
for k in ("date", "time", "render_time", "filename", "scene", "memory", "hostname", "marker", "sequencer_strip"):
    setattr(scene.render, "use_stamp_" + k, False)
scene.render.use_stamp_camera = True
scene.render.use_stamp_lens = True
scene.render.use_stamp_frame = True
scene.render.stamp_font_size = 14


def rgba(c, default=(0.5, 0.5, 0.52, 1.0)):
    c = list(c or default)
    return c + [1.0] if len(c) == 3 else c


def link(obj, color=None):
    if obj.name not in scene.collection.objects:
        scene.collection.objects.link(obj)
    obj.color = rgba(color)
    return obj


def box(name, pos, size, rot=(0, 0, 0), color=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object
    o.name = name
    o.scale = size
    return link(o, color)


def beam(name, a, b, r0, r1, color):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r0, radius2=r1, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.display.show_shadows = False
    return link(o, color)


def mannequin(name, pos, facing, pose, height, color):
    """A figure in five boxes: enough to read position, facing and sit or stand."""
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    k = height / 1.75
    parts = []
    if pose == "sit":
        parts = [("hips", (0, 0.05, 0.50), (0.36, 0.42, 0.16)), ("legs", (0, 0.30, 0.25), (0.34, 0.14, 0.50)),
                 ("torso", (0, -0.08, 0.86), (0.40, 0.22, 0.58)), ("head", (0, -0.06, 1.28), (0.20, 0.22, 0.24))]
    else:
        parts = [("legs", (0, 0, 0.44), (0.32, 0.20, 0.88)), ("torso", (0, 0, 1.18), (0.42, 0.24, 0.60)),
                 ("head", (0, 0, 1.62), (0.20, 0.22, 0.24)), ("nose", (0, 0.13, 1.62), (0.05, 0.06, 0.05))]
    for pn, p, s in parts:
        o = box(f"{name}.{pn}", [v * k for v in p], [v * k for v in s], color=color)
        o.parent = root
    root.location = pos
    root.rotation_euler[2] = math.radians(facing)
    return root


def glb_figure(name, path, pos, facing, height, color):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    if not pts:
        raise RuntimeError("no mesh in " + path)
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    # stand the model on its feet at the origin, then scale and place the root
    for o in new:
        if o.parent is None:
            o.location -= Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
            o.parent = root
        if o.type == "MESH":
            o.color = rgba(color)
    s = height / max(hi.z - lo.z, 1e-6)
    root.scale = (s, s, s)
    root.location = pos
    # glTF models face -Y in Blender; a facing of 0 here means looking toward +Y
    root.rotation_euler[2] = math.radians(facing + 180)
    return root


for i, o in enumerate(spec.get("objects", [])):
    kind, name = o["kind"], o.get("name", f"{o['kind']}{i}")
    if kind == "box":
        arr = o.get("array", {"count": 1, "step": [0, 0, 0]})
        for n in range(arr["count"]):
            p = [o["pos"][j] + arr["step"][j] * n for j in range(3)]
            box(f"{name}.{n}", p, o["size"], o.get("rot", (0, 0, 0)), o.get("color"))
    elif kind == "beam":
        beam(name, o["from"], o["to"], o.get("r0", 0.1), o.get("r1", 2.0), o.get("color", [1, 0.95, 0.85, 0.15]))
    elif kind == "figure":
        args = (o["pos"], o.get("facing", 0), o.get("height", 1.75), o.get("color", [0.8, 0.8, 0.8, 1]))
        made = False
        if o.get("glb") and os.path.exists(o["glb"]) and o.get("pose", "stand") == "stand":
            try:
                glb_figure(name, o["glb"], *args)
                made = True
            except Exception as e:  # a stand-in is never worth a failed run
                print("previz: glb failed, using mannequin:", e)
        if not made:
            mannequin(name, args[0], args[1], o.get("pose", "stand"), args[2], args[3])
    else:
        raise SystemExit(f"previz: unknown kind {kind!r}")


def aim(cam, pos, target, frame=None):
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if frame is not None:
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_euler", frame=frame)


stills = []
for c in spec["cameras"]:
    data = bpy.data.cameras.new(c["name"])
    data.lens = c.get("lens", 35)
    data.sensor_width = 36
    data.clip_end = 500
    cam = bpy.data.objects.new(c["name"], data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    move = c.get("move")
    frames = int(move["seconds"] * scene.render.fps) if move else 1
    aim(cam, c["pos"], c["look_at"], 1 if move else None)
    if move:
        aim(cam, move.get("pos", c["pos"]), move.get("look_at", c["look_at"]), frames)
    scene.frame_start, scene.frame_end = 1, frames
    scene.render.use_stamp_note = True
    scene.render.stamp_note_text = c.get("note", "")
    # still: the first frame
    scene.frame_set(1)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(out_dir, c["name"] + ".png")
    bpy.ops.render.render(write_still=True)
    stills.append(scene.render.filepath)
    if move and not stills_only:
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
        scene.render.filepath = os.path.join(out_dir, c["name"] + "_")
        bpy.ops.render.render(animation=True)
        made = os.path.join(out_dir, f"{c['name']}_{1:04d}-{frames:04d}.mp4")
        if os.path.exists(made):
            os.replace(made, os.path.join(out_dir, c["name"] + ".mp4"))

if "--save-blend" in argv:  # large when a rigged stand-in is imported
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"))

# contact sheet: every still in one row
if len(stills) > 1:
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for s in stills:
        cmd += ["-i", s]
    cmd += ["-filter_complex", f"hstack=inputs={len(stills)}", os.path.join(out_dir, "sheet.png")]
    try:
        subprocess.run(cmd, check=True)
    except Exception as e:
        print("previz: no contact sheet:", e)
print("previz: done", out_dir)
