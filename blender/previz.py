"""previz.py: a scene written as data becomes low-poly stills, clips and a cut, for $0.

    blender -b -P blender/previz.py -- scene.json out_dir [--stills-only] [--keep-frames] [--save-blend]

The scene format is in docs/scene-format.md. This renderer plays what the live viewer plays:
figures that walk a path, lean, reach and sit; objects that appear on cue and fade in; boxes
that move and hinge on keys; and the cut list. It works a frame at a time: for every frame of
every shot it places everything where the scene says it is at that second, then renders.

Out, per shot of the cut: NN_<camera>.png (the shot's middle frame) and NN_<camera>.mp4;
then cut.mp4 (every shot joined) and sheet.png (every still in a row).
"""
import bpy, json, math, os, shutil, subprocess, sys
from mathutils import Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gait  # the walk and the run, the same as the viewer's

argv = sys.argv[sys.argv.index("--") + 1:]
scene_path, out_dir = argv[0], argv[1]
stills_only = "--stills-only" in argv
spec = json.load(open(scene_path))
os.makedirs(out_dir, exist_ok=True)
rad = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
R = spec.get("render", {})
FPS = R.get("fps", 12)
LIGHTS = spec.get("lights")  # a scene with lights is lit only by them, and renders in EEVEE
if LIGHTS:
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "16"))
else:
    scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x = R.get("width", 960)
scene.render.resolution_y = R.get("height", 540)
scene.render.fps = FPS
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
if LIGHTS:
    world.use_nodes = True
    a = LIGHTS.get("ambient", 0.05)
    world.node_tree.nodes["Background"].inputs[0].default_value = (a, a, a, 1)

_mats = {}


def material(glow=0.0, blend=False):
    """One shared material per glow level: color and opacity come from the object's own color."""
    key = (glow, blend)
    if key not in _mats:
        m = bpy.data.materials.new(f"pz{glow}{blend}")
        if blend and hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"  # smooth see-through, for the beam
        m.use_nodes = True
        nt = m.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        info = nt.nodes.new("ShaderNodeObjectInfo")
        nt.links.new(info.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(info.outputs["Alpha"], bsdf.inputs["Alpha"])
        bsdf.inputs["Roughness"].default_value = 0.9
        if glow:
            nt.links.new(info.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = glow
        _mats[key] = m
    return _mats[key]
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
# burn the camera name, lens, frame and the shot's note into each picture
scene.render.use_stamp = True
for k in ("date", "time", "render_time", "filename", "scene", "memory", "hostname", "marker", "sequencer_strip"):
    setattr(scene.render, "use_stamp_" + k, False)
scene.render.use_stamp_camera = True
scene.render.use_stamp_lens = True
scene.render.use_stamp_frame = True
scene.render.use_stamp_note = True
scene.render.stamp_font_size = 14


def rgba(c, default=(0.5, 0.5, 0.52, 1.0)):
    c = list(c or default)
    return c + [1.0] if len(c) == 3 else c


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.parent = parent
    e.location = loc
    return e


_prims = {}


def mesh(op, color, loc=(0, 0, 0), parent=None, scale=None, rot=None, name=None, glow=0.0, **kw):
    """Add one primitive. loc, rot and scale are local to the parent."""
    k = (op.idname(), tuple(sorted(kw.items())))
    if k not in _prims:  # build each shape once; operators get slower as the set grows
        op(**kw)
        tmp = bpy.context.object
        _prims[k] = tmp.data.copy()
        bpy.data.objects.remove(tmp)
    data = _prims[k].copy()
    o = bpy.data.objects.new(name or "m", data)
    scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    if rot:
        o.rotation_euler = [rad(a) for a in rot]
    if scale:
        o.scale = scale
    o.color = rgba(color)
    o.data.materials.append(material(glow))
    return o


def dome(color, r, loc, parent, tilt, sides=8, rings=5):
    """Half a sphere with flat sides, one of them facing +y, tipped back by tilt (radians): the
    hair cap the viewer draws. Open underneath; the head fills it."""
    k = ("dome", r, sides, rings)
    if k not in _prims:
        verts = [(0.0, 0.0, r)]
        for i in range(1, rings + 1):
            t = math.pi / 2 * i / rings
            for j in range(sides):
                p = math.pi / sides + 2 * math.pi * j / sides
                verts.append((r * math.sin(p) * math.sin(t), r * math.cos(p) * math.sin(t), r * math.cos(t)))
        faces = [(0, 1 + (j + 1) % sides, 1 + j) for j in range(sides)]
        for i in range(rings - 1):
            a, b = 1 + i * sides, 1 + (i + 1) * sides
            faces += [(a + j, a + (j + 1) % sides, b + (j + 1) % sides, b + j) for j in range(sides)]
        me = bpy.data.meshes.new("dome")
        me.from_pydata(verts, [], faces)
        me.update()
        _prims[k] = me
    o = bpy.data.objects.new("m", _prims[k].copy())
    scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    o.rotation_euler.x = tilt
    o.color = rgba(color)
    o.data.materials.append(material(0.0))
    return o


def box(name, pos, size, rot=None, color=None, parent=None, glow=0.0, shape=None):
    if shape == "cylinder":
        o = mesh(bpy.ops.mesh.primitive_cylinder_add, color, pos, parent, None, rot, name, glow, vertices=48, radius=0.5, depth=1)
        ax = min(range(3), key=lambda i: size[i])
        for v in o.data.vertices:
            x, y, z = v.co
            q = [(z, x, y), (y, z, x), (x, y, z)][ax]
            v.co = [q[i] * size[i] for i in range(3)]
        return o
    if shape in ("round", "nose"):  # a rod along y; "nose" tapers forward
        o = mesh(bpy.ops.mesh.primitive_cylinder_add, color, pos, parent, None, rot, name, glow, vertices=20, radius=0.5, depth=1)
        for v in o.data.vertices:
            x, y, z = v.co
            t = 0.22 if shape == "nose" and z > 0 else 1.0
            v.co = [x * size[0] * t, z * size[1], -y * size[2] * t]
        return o
    if shape == "flame":  # a cone, point up
        return mesh(bpy.ops.mesh.primitive_cone_add, color, pos, parent, size, rot, name, glow, vertices=7, radius1=0.5, radius2=0, depth=1)
    return mesh(bpy.ops.mesh.primitive_cube_add, color, pos, parent, size, rot, name, glow, size=1)


def family(root):
    out = [root]
    for c in root.children:
        out += family(c)
    return out


def block_figure(name, pose, height, color, parent):
    """The old stand-in in four boxes; used only when a rigged model fails to load."""
    k = height / 1.75
    for pn, p, s in [("legs", (0, 0, 0.44), (0.32, 0.20, 0.88)), ("torso", (0, 0, 1.18), (0.42, 0.24, 0.60)),
                     ("head", (0, 0, 1.62), (0.20, 0.22, 0.24)), ("nose", (0, 0.13, 1.62), (0.05, 0.06, 0.05))]:
        box(f"{name}.{pn}", [v * k for v in p], [v * k for v in s], color=color, parent=parent)


def figure(name, o, pose, parent):
    """A jointed low-poly person, the same shapes the viewer draws. Faces +y; feet at the origin.
    Sizes are written y-up as in the viewer: P() turns (x, up, back) into Blender's (x, -back, up)."""
    k = o.get("height", 1.75) / 1.75
    b = {"slim": 0.85, "heavy": 1.28}.get(o.get("build"), 1.0)
    sit = pose == "sit"
    c = rgba(o.get("color"), (0.6, 0.6, 0.62, 1.0))
    al = c[3]
    sk = list(o["skin"]) + [al] if o.get("skin") else c
    dk = [c[0] * 0.5, c[1] * 0.5, c[2] * 0.5, al]
    hc = list(o["hair_color"]) + [al] if o.get("hair_color") else [c[0] * 0.3, c[1] * 0.3, c[2] * 0.3, al]
    root = empty(name + ".root", parent)
    root.scale = (k, k, k)
    up = empty(name + ".up", root, (0, 0, 0.9))  # everything above the hips, so the figure can lean

    def P(op, col, x, y, z, par=root, scale=None, **kw):
        return mesh(op, col, (x, -z, y), par, scale, **kw)

    def cyl(col, rt, rb, h, x, y, z, par=root, n=6, open_=False, scale=None):
        return P(bpy.ops.mesh.primitive_cone_add, col, x, y, z, par, scale, vertices=n, radius1=rb, radius2=rt,
                 depth=h, end_fill_type="NOTHING" if open_ else "NGON")

    def ico(col, r, x, y, z, par=root, sub=1, scale=None):
        return P(bpy.ops.mesh.primitive_ico_sphere_add, col, x, y, z, par, scale, subdivisions=sub, radius=r)

    def bx(col, sx, sy, sz, x, y, z, par=root):
        return P(bpy.ops.mesh.primitive_cube_add, col, x, y, z, par, (sx, sz, sy), size=1)

    cyl(c, 0.2 * b, 0.15 * b, 0.52, 0, 0.27, 0, up, scale=(1, 0.62, 1))
    hip = cyl(dk, 0.15 * b, 0.16 * b, 0.16, 0, 0.9, 0, scale=(1, 0.62, 1))
    cyl(sk, 0.05, 0.05, 0.08, 0, 0.57, 0, up)
    head = empty(name + ".head", up, (0, 0, 0.6))  # the head turns on the neck
    ico(sk, 0.115, 0, 0.12, 0, head, sub=2)
    cyl(sk, 0.006, 0.018, 0.044, 0, 0.1, -0.104, head, n=4)  # the nose: a small wedge with its ridge forward
    face = {}
    if o.get("face"):
        for d in (-1, 1):
            bx([0.95, 0.94, 0.9, al], 0.034, 0.018, 0.012, d * 0.042, 0.137, -0.104, head)
            face[f"pupil{d}"] = bx([0.03, 0.03, 0.04, al], 0.013, 0.016, 0.01, d * 0.042, 0.137, -0.111, head)
            face[f"brow{d}"] = bx(hc, 0.04, 0.009, 0.016, d * 0.043, 0.163, -0.104, head)
            face[f"lip{d}"] = bx([0.4, 0.14, 0.13, al], 0.02, 0.009, 0.012, d * 0.026, 0.05, -0.094, head)
        bx([0.4, 0.14, 0.13, al], 0.036, 0.009, 0.014, 0, 0.05, -0.097, head)
        for m in face.values():
            m["home"] = list(m.location)
    else:
        for d in (-1, 1):
            bx(hc, 0.028, 0.02, 0.02, d * 0.042, 0.14, -0.106, head)

    def limb(par, x, y, r, l1, l2, col):
        a = empty(name + ".limb", par, (x, 0, y))
        cyl(col, r, r * 0.85, l1, 0, -l1 / 2, 0, a)
        j = empty(name + ".joint", a, (0, 0, -l1))
        cyl(col, r * 0.85, r * 0.7, l2, 0, -l2 / 2, 0, j)
        return a, j

    legs, arms = [], []
    for d in (-1, 1):
        a, j = limb(root, d * 0.09 * b, 0.9, 0.075 * b, 0.42, 0.42, dk)
        f = empty(name + ".ankle", j, (0, 0, -0.42))
        bx(hc, 0.09, 0.06, 0.22, 0, -0.03, -0.05, f)
        a.rotation_mode = "ZYX"  # the order the viewer turns things in
        legs.append((a, j, f))
    for d in (-1, 1):
        a, j = limb(up, d * (0.2 * b + 0.05), 0.5, 0.05 * b, 0.29, 0.27, c)
        ico(sk, 0.045, 0, -0.30, 0, j)
        arms.append((a, j))
    extra = []  # (meshes, show): a scarf at the neck, things held in a hand
    red = [0.8, 0.04, 0.05, al]
    if o.get("scarf"):
        extra.append(([cyl(red, 0.1, 0.125, 0.1, 0, 0.55, 0, up, n=9), bx(red, 0.09, 0.34, 0.03, 0.06, 0.36, -0.145, up)], o["scarf"]))
    for h in o.get("held", []):  # {hand: r|l, size, pos, color, show}; the arm points down its own -z
        j = arms[1 if h["hand"] == "r" else 0][1]
        extra.append(([box(name + ".held", h["pos"], h["size"], h.get("rot"), h["color"], j)], h.get("show", [0, None])))
    if o.get("hair"):
        dome(hc, 0.132, (0, 0, 0.12), head, 0.61)  # a flat side forward, tipped back: the fringe clears the brows
        if o["hair"] == "long":
            bx(hc, 0.21, 0.32, 0.08, 0, 0.0, 0.1, head)
        if o["hair"] == "ponytail":  # tied high at the back, hanging free; act() swings it
            cyl([0.75, 0.06, 0.07, al], 0.04, 0.04, 0.035, 0, 0.235, 0.125, head, n=8)
            tail = empty(name + ".tail", head, (0, -0.145, 0.235))
            ico(hc, 0.062, 0, -0.03, 0.02, tail, scale=(1, 1.1, 1))
            cyl(hc, 0.06, 0.035, 0.26, 0, -0.16, 0.035, tail, n=7)
            cyl(hc, 0.035, 0.006, 0.14, 0, -0.36, 0.035, tail, n=7)
        if o["hair"] == "bun":
            ico(hc, 0.06, 0, 0.23, 0.1, head)
    if o.get("hat") == "cap":
        cyl(hc, 0.125, 0.128, 0.05, 0, 0.23, 0, head, n=8)
        bx(hc, 0.17, 0.02, 0.12, 0, 0.21, -0.16, head)
    if o.get("hat") == "brim":
        cyl(hc, 0.11, 0.12, 0.1, 0, 0.26, 0, head, n=8)
        cyl(hc, 0.23, 0.23, 0.015, 0, 0.21, 0, head, n=10)
    if o.get("coat") and not sit:
        cyl(c, 0.16 * b, 0.25 * b, 0.5, 0, 0.68, 0, open_=True, scale=(1, 0.7, 1))
    if sit:
        root.location.z = -0.43 * k
        for a, j, _ in legs:
            a.rotation_euler.x, j.rotation_euler.x = math.pi / 2, -math.pi / 2
        for a, j in arms:
            a.rotation_euler.x, j.rotation_euler.x = 0.45, 0.7
    up.rotation_mode = hip.rotation_mode = "ZYX"
    return {"root": root, "hip": hip, "legs": legs, "arms": arms, "up": up, "head": head, "tail": bpy.data.objects.get(name + ".tail"), "face": face, "extra": extra, "k": k}


def glb_figure(name, path, height, color, parent):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    if not pts:
        raise RuntimeError("no mesh in " + path)
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    # stand the model on its feet at the origin; glTF models face -Y in Blender, a figure faces +Y
    root = empty(name + ".model", parent)
    for o in new:
        if o.parent is None:
            o.location -= Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
            o.parent = root
        if o.type == "MESH":
            o.color = rgba(color)
    s = height / max(hi.z - lo.z, 1e-6)
    root.scale = (s, s, s)
    root.rotation_euler.z = math.pi


# ---- build the set
timed, keyed, walkers, lamps = [], [], [], []
for i, o in enumerate(spec.get("objects", [])):
    kind, name = o["kind"], o.get("name", f"{o['kind']}{i}")
    if kind == "box" and o.get("pivot"):
        node = empty(name, loc=o["pivot"])
        box(name + ".m", [o["pos"][j] - o["pivot"][j] for j in range(3)], o["size"], None, o.get("color"), node)
        if o.get("rot"):
            node.rotation_euler = [rad(a) for a in o["rot"]]
        if o.get("keys"):
            keyed.append((node, o, True))
    elif kind == "box":
        node = empty(name)
        arr = o.get("array", {"count": 1, "step": [0, 0, 0]})
        for n in range(arr["count"]):
            m = box(f"{name}.{n}", [o["pos"][j] + arr["step"][j] * n for j in range(3)], o["size"], o.get("rot"),
                    o.get("color"), node, o.get("glow", 0.0), o.get("shape"))
        if o.get("keys"):
            keyed.append((m, o, False))
    elif kind == "beam":
        a, b = Vector(o["from"]), Vector(o["to"])
        d = b - a
        node = mesh(bpy.ops.mesh.primitive_cone_add, o.get("color", [1, 0.95, 0.85, 0.15]), (a + b) / 2, name=name,
                    glow=o.get("glow", 0.5 if LIGHTS else 0.0), vertices=24, radius1=o.get("r0", 0.1),
                    radius2=o.get("r1", 2.0), depth=d.length, end_fill_type="NOTHING")
        node.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        node.display.show_shadows = False
        node.visible_shadow = False  # the beam is light, it must not block light
        node.data.materials[0] = material(o.get("glow", 0.5 if LIGHTS else 0.0), blend=True)
    elif kind == "figure":
        node = empty(name, loc=o["pos"])
        node.rotation_euler.z = rad(o.get("facing", 0))
        pose = o.get("pose", "stand")
        w = {"o": o, "node": node, "limbs": None, "sit": None, "heads": []}
        body = empty(name + ".body", node)
        if o.get("glb") and os.path.exists(o["glb"]) and pose == "stand":
            try:
                glb_figure(name, o["glb"], o.get("height", 1.75), o.get("color"), body)
            except Exception as e:  # a stand-in is never worth a failed run
                print("previz: glb failed, using a block figure:", e)
                block_figure(name, pose, o.get("height", 1.75), o.get("color"), body)
        else:
            f = figure(name, o, pose, body)
            w["heads"].append(f["head"])
            if pose == "stand":
                w["limbs"] = f
            for ms, sh in f["extra"]:
                timed.append((ms, sh, None))
        w["body"] = family(body)
        if any(k.get("pose") == "sit" for k in o.get("path", [])):
            seat = empty(name + ".sit", node)
            w["heads"].append(figure(name + ".s", o, "sit", seat)["head"])
            w["sit"] = family(seat)
        walkers.append(w)
    else:
        raise SystemExit(f"previz: unknown kind {kind!r}")
    fam = family(node)
    if o.get("show"):
        timed.append((fam, o["show"], o.get("fade")))
    for m in fam:  # remember each part's own opacity, for fades
        m["alpha"] = m.color[3]

if LIGHTS:  # powers are relative; these watts make power 1 read like the viewer
    for n, l in enumerate(LIGHTS.get("list", [])):
        kind = {"spot": "SPOT", "area": "AREA"}.get(l["kind"], "POINT")
        data = bpy.data.lights.new(f"light{n}", kind)
        data.color = l.get("color", [1, 1, 1])
        power = l.get("power", 1)
        if kind == "SPOT":
            data.energy = power * 150000
            data.spot_size = rad(l.get("angle", 30))
            data.spot_blend = 0.35
        elif kind == "AREA":
            data.shape = "RECTANGLE"
            data.size, data.size_y = l.get("size", [4, 4])
            data.energy = power * 800
        else:
            data.energy = power * 300
        ob = bpy.data.objects.new(f"light{n}", data)
        scene.collection.objects.link(ob)
        ob.location = l["pos"]
        if l.get("show"):
            lamps.append((ob, l["show"]))
        if l.get("look_at"):
            ob.rotation_euler = (Vector(l["look_at"]) - Vector(l["pos"])).to_track_quat("-Z", "Y").to_euler()

cams = {}
for c in spec["cameras"]:
    data = bpy.data.cameras.new(c["name"])
    data.lens = c.get("lens", 35)
    data.sensor_width = 36
    data.clip_end = 500
    cam = bpy.data.objects.new(c["name"], data)
    scene.collection.objects.link(cam)
    cams[c["name"]] = (cam, c)

# the cut: each shot is a camera and a length; without a cut list, every camera plays once
shots = [(s["camera"], s["seconds"]) for s in spec.get("cut", []) if s["camera"] in cams] or [
    (c["name"], c.get("cut") or (c.get("move") or {}).get("seconds") or 3) for c in spec["cameras"]]

clamp = lambda v: min(max(v, 0.0), 1.0)
ease = lambda u: u * u * (3 - 2 * u)  # ease in and out, as the viewer does
mix = lambda a, b, u: [a[j] + (b[j] - a[j]) * u for j in range(len(a))]


def span(keys, T):
    i = 0
    while i < len(keys) - 1 and T >= keys[i + 1]["t"]:
        i += 1
    a, b = keys[i], keys[min(i + 1, len(keys) - 1)]
    return i, a, b, (clamp((T - a["t"]) / (b["t"] - a["t"])) if b["t"] > a["t"] else 0.0)


def act(T):
    """Put everything where the scene says it is at second T. Mirrors the viewer's act()."""
    seen = {}
    for fam, show, fade in timed:
        on = T >= show[0] and (show[1] is None or T < show[1])
        u = clamp((T - show[0]) / fade) if fade and on else 1.0
        for m in fam:
            seen[m.name] = on
            m.color[3] = m["alpha"] * u
    for ob, show in lamps:  # a light can be switched: show = [from, to]
        ob.hide_render = not (T >= show[0] and (show[1] is None or T < show[1]))
    for m, o, hinge in keyed:
        _, a, b, u = span(o["keys"], T)
        u = u if o.get("linear") else ease(u)
        if not hinge:
            pa = a.get("pos", o["pos"])
            m.location = mix(pa, b.get("pos", pa), u)
        ra = a.get("rot") or o.get("rot") or [0, 0, 0]
        m.rotation_euler = [rad(v) for v in mix(ra, b.get("rot") or ra, u)]
    for w in walkers:
        o, path = w["o"], w["o"].get("path")
        moving, dist, lean, arm, head, down = False, 0.0, 0.0, 0.0, 0.0, False
        val = lambda key, d=0.0: d
        if path:
            i, a, b, u = span(path, T)
            A, B = Vector(a["pos"]), Vector(b["pos"])
            val = lambda key, d=0.0, a=a, b=b, u=ease(u): a.get(key, d) + (b.get(key, d) - a.get(key, d)) * u
            lean = a.get("lean", 0) + (b.get("lean", 0) - a.get("lean", 0)) * u
            arm = a.get("arm", 0) + (b.get("arm", 0) - a.get("arm", 0)) * u
            head = a.get("head", 0) + (b.get("head", 0) - a.get("head", 0)) * ease(u)
            dist = sum((Vector(path[j]["pos"]) - Vector(path[j + 1]["pos"])).length for j in range(i)) + (B - A).length * u
            w["node"].location = A.lerp(B, u)
            moving = 0 < u < 1 and (B - A).length > 0.01
            if moving and a.get("facing") is None:
                w["node"].rotation_euler.z = math.atan2(-(B.x - A.x), B.y - A.y)  # face where it walks
            else:
                fa = a["facing"] if a.get("facing") is not None else o.get("facing", 0)
                fb = b.get("facing")
                w["node"].rotation_euler.z = rad(fa if fb is None else fa + (fb - fa) * ease(u))  # turn, do not snap
            down = a.get("pose") == "sit"
        for h in w["heads"]:  # nod: + looks up. tilt: + toward the figure's right shoulder
            h.rotation_euler = (rad(val("nod")), rad(val("tilt")), rad(head))
        L = w["limbs"]
        if L:
            c, k = val("crouch"), L["k"]  # crouch: 0 stands, 1 sits, anything between hovers; the feet stay where they are
            q, phase, go = gait.REST, 0.0, 0.0
            if path and not c:
                if "gait" not in w:
                    w["gait"] = gait.plan(path, k)
                q, phase, go = gait.at(w["gait"], path, T)
                hold = 1 - min(max(abs(arm), abs(val("arm2"))) / 20, 1)  # a reaching hand stays on what it reaches for
                q = [v * hold if 1 <= n <= 3 else v for n, v in enumerate(q)]
            v = math.sin(phase * math.pi * 2)
            for n, (a_, j_, f_) in enumerate(L["legs"]):  # the legs lean back against the sway, so the feet stay
                th, kn, ft = q[4 + n * 3:7 + n * 3]
                a_.rotation_euler, j_.rotation_euler.x, f_.rotation_euler.x = (rad(th), -q[1] / 0.84, 0), -rad(kn), -rad(ft + th - kn)
            for n, (a_, j_) in enumerate(L["arms"]):
                a_.rotation_euler.x, j_.rotation_euler.x = rad(q[10 + n * 2]), rad(q[11 + n * 2])
            L["up"].rotation_euler = (-rad(lean + q[3]), 0, rad(q[2]))
            L["hip"].rotation_euler = (-rad(q[3]), 0, rad(q[2]))  # the hips turn with the chest, or their edges cross
            if L.get("tail"):  # lifts behind her when she walks, sways with the stride
                L["tail"].rotation_euler = (-0.12 - go * (0.33 + 0.12 * abs(v)), 0.3 * v * go + 0.04 * math.sin(T * 2.1) * (1 - go), 0.0)
            if arm:
                L["arms"][1][0].rotation_euler.x, L["arms"][1][1].rotation_euler.x = rad(arm), rad(val("elbow", 6))
            if val("arm2"):
                L["arms"][0][0].rotation_euler.x, L["arms"][0][1].rotation_euler.x = rad(val("arm2")), rad(val("elbow2", 6))
            th = c * math.pi / 2
            L["root"].location = (-q[1] * k, -0.42 * math.sin(th) * k, (q[0] - 0.42 * (1 - math.cos(th))) * k)
            if c:
                for a_, j_, f_ in L["legs"]:
                    a_.rotation_euler.x, j_.rotation_euler.x, f_.rotation_euler.x = th, -th, 0
                for n, (a_, j_) in enumerate(L["arms"]):
                    if not (arm if n else val("arm2")):
                        a_.rotation_euler.x, j_.rotation_euler.x = 0.45 * c, 0.7 * c
            F = L["face"]
            if F:
                sm, br, ex, ey = val("smile"), val("brow"), val("eyes"), val("eyesv")
                for d in (-1, 1):
                    q = F[f"lip{d}"]; h = q["home"]
                    q.location = (h[0] + d * 0.006 * max(sm, 0), h[1], h[2] + 0.013 * sm)
                    q.rotation_euler.y = -d * 0.6 * sm
                    q = F[f"brow{d}"]; h = q["home"]
                    q.location.z = h[2] - 0.008 * br
                    q.rotation_euler.y = -d * 0.45 * br
                    q = F[f"pupil{d}"]; h = q["home"]
                    q.location = (h[0] + 0.009 * ex, h[1], h[2] + 0.005 * ey)
        if w["sit"]:
            for m in w["body"]:
                seen[m.name] = seen.get(m.name, True) and not down
            for m in w["sit"]:
                seen[m.name] = seen.get(m.name, True) and down
    for name, on in seen.items():
        bpy.data.objects[name].hide_render = not on


def curve(keys, f, T):
    """A smooth pass through the keys (Catmull-Rom by time): the camera never stops at a key unless two keys match."""
    i, a, b, u = span(keys, T)
    p1, p2 = a[f], b[f]
    h = (b["t"] - a["t"]) or 1.0
    def slope(j):
        if j <= 0 or j >= len(keys) - 1:
            return [0.0] * len(p1)
        l, r = keys[j - 1], keys[j + 1]
        if keys[j][f] == l[f] or keys[j][f] == r[f]:  # a hold starts or ends here
            return [0.0] * len(p1)
        return [(y - x) / (r["t"] - l["t"]) for x, y in zip(l[f], r[f])]
    m1, m2 = slope(i), slope(min(i + 1, len(keys) - 1))
    h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
    return [h00*x + h10*h*mx + h01*y + h11*h*my for x, y, mx, my in zip(p1, p2, m1, m2)]


def aim(cam, c, sec):
    """camera.path = [{t, pos, look, lens?, roll?}]: dolly, track, crane, orbit, zoom. shake = handheld, in meters."""
    if c.get("path"):
        keys = [{"t": k["t"], "pos": k["pos"], "look": k["look"], "lens": [k.get("lens", c.get("lens", 35))], "roll": [k.get("roll", 0)]} for k in c["path"]]
        pos, look = curve(keys, "pos", sec), curve(keys, "look", sec)
        cam.data.lens = curve(keys, "lens", sec)[0]
        roll = curve(keys, "roll", sec)[0]
    else:
        m = c.get("move")
        u = ease(clamp(sec / m["seconds"])) if m else 0.0
        pos = mix(c["pos"], m.get("pos", c["pos"]), u) if m else c["pos"]
        look = mix(c["look_at"], m.get("look_at", c["look_at"]), u) if m else c["look_at"]
        roll = 0
    k = c.get("shake", 0)
    if k:
        w = lambda f, q: math.sin(sec * f + q) + 0.5 * math.sin(sec * f * 2.3 + q * 1.7)
        pos = [pos[0] + k * w(3.1, 0), pos[1] + k * w(2.7, 1.3), pos[2] + k * w(3.7, 2.1)]
        look = [look[0] + k * w(2.3, 4), look[1], look[2] + k * w(2.9, 5)]
    cam.location = pos
    q = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y")
    cam.rotation_euler = (q @ Quaternion((0, 0, 1), rad(roll))).to_euler()


def ffmpeg(*args):
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)
        return True
    except Exception as e:
        print("previz: ffmpeg failed:", e)
        return False


frames_dir = os.path.join(out_dir, "frames")
stills, clips, start, frame_no = [], [], 0.0, 0
for n, (cam_name, seconds) in enumerate(shots, 1):
    cam, c = cams[cam_name]
    tag = f"{n:02d}_{cam_name}"
    count = max(1, round(seconds * FPS))
    scene.camera = cam
    scene.render.stamp_note_text = c.get("note", "")
    shot_dir = os.path.join(frames_dir, tag)
    probe = [int(count * 0.06), count // 2, count - 1] if "--probe" in argv else None
    for f in (probe or ([count // 2] if stills_only else range(count))):
        act(start + f / FPS)
        aim(cam, c, f / FPS)
        scene.frame_set(frame_no + f + 1)
        scene.render.filepath = os.path.join(shot_dir, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    still = os.path.join(out_dir, tag + ".png")
    if probe:
        args = []
        for f in probe:
            args += ["-i", os.path.join(shot_dir, f"{f:04d}.png")]
        ffmpeg(*args, "-filter_complex", "hstack=inputs=3,scale=1440:-1", still)
        continue
    shutil.copy(os.path.join(shot_dir, f"{count // 2:04d}.png"), still)  # the still is the shot's middle frame
    stills.append(still)
    if not stills_only:
        clip = os.path.join(out_dir, tag + ".mp4")
        if ffmpeg("-framerate", str(FPS), "-i", os.path.join(shot_dir, "%04d.png"), "-c:v", "libx264",
                  "-pix_fmt", "yuv420p", "-crf", "20", clip):
            clips.append(clip)
    start += seconds
    frame_no += count

if "--save-blend" in argv:  # the set as it stands on the last frame; large when a rigged stand-in is imported
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"))

if len(clips) > 1:
    listing = os.path.join(frames_dir, "cut.txt")
    with open(listing, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(p)}'\n" for p in clips)
    ffmpeg("-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", os.path.join(out_dir, "cut.mp4"))
if len(stills) > 1:
    args = []
    for s in stills:
        args += ["-i", s]
    ffmpeg(*args, "-filter_complex", f"hstack=inputs={len(stills)}", os.path.join(out_dir, "sheet.png"))
if "--keep-frames" not in argv:
    shutil.rmtree(frames_dir, ignore_errors=True)
print("previz: done", out_dir)
