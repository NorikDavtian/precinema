"""Dark Times, draft 2: one scene file per shot (local time 0), 14 shots plus ending B's 14A and 14B."""
import copy, json, math, os, random
base0 = [o for o in json.load(open("../hall/scene_v4.json"))["objects"] if o["kind"] != "figure"]
r2 = lambda v: round(v, 3)
row = lambda i: (r2(6.5 - 1.6 * i), r2(0.22 * i))
def seat(s, n, i): y, f = row(i); return [r2(s * (1.3 + 0.78 * n)), r2(y + 0.02), r2(f + 0.02)]
GOV, MILA = (1, 0, 2), (1, 0, 5)
W = [(1, 2, 4), (-1, 0, 3), (-1, 3, 4), (1, 4, 3)]
CLEAR = [(1, 0, 3), (1, 1, 3), (1, 0, 4), (1, 1, 4), (1, 1, 5), (1, 0, 6), (1, 0, 7)]  # sight lines
TIN = [0.42, 0.44, 0.46, 1]; DARK = [0.1, 0.1, 0.11, 1]; WALL = [0.13, 0.11, 0.1, 1]; RED = [0.8, 0.04, 0.05, 1]; FILM = [0.6, 0.36, 0.18, 1]
SKIN = [0.86, 0.7, 0.58, 1]; P1, P2 = 0.9, 0.0  # projector 1 runs, projector 2 waits
def box(name, pos, size, color, **k): return dict(kind="box", name=name, pos=[r2(v) for v in pos], size=size, color=color, **k)
def mv(name, size, color, kv, **k): return box(name, kv[0][1], size, color, keys=[{"t": t, "pos": [r2(v) for v in p]} for t, p in kv], **k)
def pt(pos, power, show=None, color=(1, 0.93, 0.84)):
    d = {"kind": "point", "pos": [r2(v) for v in pos], "power": power, "color": list(color)}
    if show: d["show"] = show
    return d
def man(name, pos, facing=0, **k): return dict(kind="figure", name=name, pos=[r2(v) for v in pos], facing=facing, pose=k.pop("pose", "stand"), label=False, **k)
ANTON = dict(height=1.74, color=[0.62, 0.58, 0.5, 1], skin=SKIN[:3], hair="short", hair_color=[0.45, 0.44, 0.43])
MIL = dict(height=1.66, build="slim", color=[0.2, 0.27, 0.36, 1], skin=SKIN[:3], hair="long", hair_color=[0.12, 0.08, 0.06])
GOVR = dict(height=1.8, build="heavy", color=[0.3, 0.31, 0.32, 1], skin=SKIN[:3], hat="cap", hair="short", hair_color=[0.14, 0.14, 0.15])
WAT = dict(height=1.8, color=[0.09, 0.09, 0.1, 1], skin=[0.95, 0.8, 0.68], hair="short", hair_color=[0.06, 0.05, 0.05])
def scarf(p, seated=True, kv=None, name="scarf"):
    """A red band at the neck with a tail down the back; kv moves it with her."""
    h = 0.99 if seated else 1.4
    parts = []
    for n, size, off, shape in [("", [0.25, 0.25, 0.1], (0, 0, h), "cylinder"), ("t", [0.08, 0.04, 0.34], (0.04, -0.15, h - 0.17), None)]:
        at = [(t, [q[j] + off[j] for j in range(3)]) for t, q in (kv or [(0, p)])]
        o = mv(name + n, size, RED, at, glow=0.35)
        if shape: o["shape"] = shape
        parts.append(o)
    return parts
def hand(name, kv, show=None):
    o = mv(name, [0.08, 0.1, 0.05], SKIN, kv)
    if show: o["show"] = show
    return o

def room(lit=None, open_=(), crowd=False, skip=(), sec=5, booth=True, house=False):
    """The set. lit = list of [from, to] when the picture is on the screen; None = always."""
    lit = lit or [[0, None]]
    objs = []
    for o in copy.deepcopy(base0):
        n = o["name"]
        o.pop("keys", None)
        if n in ("projector", "screen", "beam") or n.startswith("rowF"): continue
        if n.startswith(("back", "arm", "pan")) and not n.startswith("back_"): o["color"] = [r2(c * 0.6) for c in o["color"][:3]] + [1]
        objs.append(o)
    objs.append(box("platform", [0, -10.3, 0.88], [16.6, 6.0, 1.76], [0.1, 0.09, 0.1, 1]))
    if not house:
        for k, w in enumerate(lit):
            objs.append(box(f"screen{k}", [0, 13.2, 4.2], [11.5, 0.1, 4.9], [0.8, 0.84, 0.95, 1], glow=1.0, show=w))
            objs.append(dict(kind="beam", name=f"beam{k}", **{"from": [P1, -13.2, 4.15], "to": [0, 13.1, 4.2]}, r0=0.1, r1=3.1, color=[1, 0.95, 0.85, 0.1], glow=0.25, show=w))
    else:
        objs.append(box("screenoff", [0, 13.2, 4.2], [11.5, 0.1, 4.9], [0.5, 0.5, 0.5, 1]))
    taken = set(open_)
    if crowd:
        rng = random.Random(7)
        pal = [[0.3, 0.2, 0.2], [0.2, 0.24, 0.3], [0.22, 0.28, 0.24], [0.32, 0.27, 0.16], [0.25, 0.2, 0.3], [0.2, 0.28, 0.3]]
        for i in range(9):
            for s in (-1, 1):
                for n in range(6):
                    if (s, n, i) in [GOV, MILA] + W + CLEAR or (s, n, i) in skip or rng.random() < 0.18: continue
                    p = seat(s, n, i); taken.add((s, n, i)); ph = rng.random() * 0.2
                    g = man(f"c{s}{n}{i}", p, 0, pose="sit", height=r2(rng.uniform(1.55, 1.82)), color=rng.choice(pal) + [1], skin=[0.6, 0.47, 0.38], hair=rng.choice(["short", "long", "bun"]), hair_color=rng.choice([[0.2, 0.14, 0.1], [0.4, 0.3, 0.16], [0.1, 0.08, 0.08], [0.45, 0.43, 0.4]]))
                    if crowd == "laugh":  # shoulders shaking
                        g["path"] = [{"t": r2(ph + j * 0.17), "pos": [p[0], p[1], r2(p[2] + (0.045 if j % 2 else 0))], "facing": 0, "head": (6 if j % 4 < 2 else -6)} for j in range(int(sec / 0.17) + 3)]
                    objs.append(g)
    opens = {(seat(*q)[0], r2(seat(*q)[1] - 0.02)) for q in taken}
    for o in objs:
        if o["name"].startswith("pan"):
            o["rot"] = [0, 0, 0] if (r2(o["pos"][0]), r2(o["pos"][1] + 0.02)) in opens else [80, 0, 0]
    if booth:
        objs += [box("bfloor", [0, -15.1, 2.85], [4.4, 3.4, 0.1], WALL), box("bwall", [0, -16.8, 4.4], [4.4, 0.1, 3.2], WALL),
                 box("bl", [-2.2, -15.1, 4.4], [0.1, 3.4, 3.2], WALL), box("br", [2.2, -15.1, 4.4], [0.1, 3.4, 3.2], WALL)]
        for x, tag in ((P1, "p1"), (P2, "p2")):
            objs += [box(tag, [x, -14.2, 4.1], [0.6, 1.0, 0.7], [0.22, 0.22, 0.25, 1]), box(tag + "s", [x, -14.2, 3.35], [0.16, 0.16, 0.85], TIN), box(tag + "lens", [x, -13.62, 4.15], [0.14, 0.22, 0.14], TIN)]
            for k, (cy, cz) in enumerate([(-14.45, 4.67), (-13.95, 3.95)]):
                objs.append(box(f"{tag}r{k}", [x - 0.35, cy, cz], [0.03, 0.44, 0.44], TIN, shape="cylinder"))
                full = (tag == "p2" and k == 0) or (tag == "p1" and k == 1)  # P2 is loaded, P1 is nearly out
                objs.append(box(f"{tag}f{k}", [x - 0.372, cy, cz], [0.02, 0.36 if full else 0.15, 0.36 if full else 0.15], [0.12, 0.08, 0.06, 1], shape="cylinder"))
                objs.append(box(f"{tag}h{k}", [x - 0.39, cy, cz], [0.02, 0.08, 0.08], [0.6, 0.6, 0.62, 1], shape="cylinder"))
                for a in (0, 90):
                    s = box(f"{tag}k{k}{a}", [x - 0.385, cy, cz], [0.01, 0.42, 0.025], [0.75, 0.75, 0.78, 1], rot=[a, 0, 0])
                    if tag == "p1": s["keys"] = [{"t": r2(j * 0.25), "rot": [a + j * 75, 0, 0]} for j in range(int(sec / 0.25) + 2)]
                    objs.append(s)
        # P1 is threaded; the photograph by the window: Anton, and a girl in a red scarf
        objs += [box("p1a", [P1 - 0.37, -14.3, 4.36], [0.012, 0.02, 0.42], FILM, rot=[25, 0, 0]),
                 box("photo", [-1.72, -13.52, 4.42], [0.46, 0.02, 0.36], [0.85, 0.78, 0.62, 1]),
                 box("ph_man", [-1.80, -13.535, 4.37], [0.11, 0.01, 0.2], [0.2, 0.18, 0.16, 1]), box("ph_mh", [-1.80, -13.535, 4.51], [0.07, 0.01, 0.08], SKIN),
                 box("ph_girl", [-1.63, -13.535, 4.33], [0.09, 0.01, 0.12], [0.2, 0.27, 0.36, 1]), box("ph_sc", [-1.63, -13.54, 4.405], [0.1, 0.012, 0.03], RED, glow=0.35), box("ph_gh", [-1.63, -13.535, 4.45], [0.06, 0.01, 0.06], SKIN)]
    L = []
    if house: L.append({"kind": "area", "pos": [0, 0, 7.6], "look_at": [0, 0, 0], "size": [12, 22], "power": 1.1, "color": [1, 0.9, 0.75]})
    else:
        for w in lit:
            L += [{"kind": "spot", "pos": [P1, -13.1, 4.15], "look_at": [0, 13.1, 4.2], "angle": 15, "power": 1.0, "color": [1, 0.96, 0.88], "show": w},
                  {"kind": "area", "pos": [0, 12.9, 4.2], "look_at": [0, -13, 2.5], "size": [11.5, 4.9], "power": 1.0, "color": [0.8, 0.86, 1.0], "show": w}]
    return objs, L
LOOSE = [box("loose", [P2 - 0.37, -14.28, 4.3], [0.014, 0.03, 0.5], FILM, rot=[-18, 0, 0]), box("loose2", [P2 - 0.40, -14.2, 3.9], [0.014, 0.03, 0.4], FILM, rot=[14, 0, 0])]
BOOTHLIGHT = pt((-1.2, -15.2, 5.2), 0.09, None, (1, 0.78, 0.52))
def watchers(sec, which=(0, 1, 2, 3), anim=None):
    out = []
    for k in which:
        p = seat(*W[k]); f = 95 if W[k][0] > 0 else -95
        h = (70 if f > 0 else -70)
        kv = (anim or {}).get(k) or [(0, h - 25), (sec * 0.45, h + 12), (sec, h - 15)]
        out.append(man(f"w{k}", p, f, pose="sit", path=[{"t": r2(t), "pos": p, "facing": f, "head": a} for t, a in kv], **WAT))
    return out
def wlights(p=0.02): return [pt((seat(*q)[0] - 0.3 * q[0], seat(*q)[1] - 1.0, seat(*q)[2] + 1.7), p) for q in W]
def save(id_, sec, objs, L, lens, pos, look, pos2=None, look2=None, msec=None, amb=0.012):
    c = {"name": id_, "lens": lens, "pos": pos, "look_at": look, "move": {"seconds": msec or sec, "pos": pos2 or pos, "look_at": look2 or look}}
    json.dump({"film": "Dark Times", "scene": id_, "render": {"width": 960, "height": 540, "fps": 12, "background": [0.004, 0.004, 0.006]},
               "lights": {"ambient": amb, "list": L}, "objects": objs, "cameras": [c], "cut": [{"camera": id_, "seconds": sec}]}, open(f"scenes/{id_}.json", "w"))
os.makedirs("scenes", exist_ok=True)
ms, gs = seat(*MILA), seat(*GOV)

# 1 the photograph, and she pulls away
o, L = room(sec=6)
a, m0, m1 = [-1.28, -14.25, 2.9], [-0.68, -13.95, 2.9], [-0.50, -13.75, 2.9]
o += LOOSE + [man("Anton", a, -62, path=[{"t": 0, "pos": a, "facing": -62}, {"t": 1.6, "pos": a, "facing": -62}, {"t": 2.8, "pos": a, "facing": -62, "arm": 92}, {"t": 3.8, "pos": a, "facing": -62, "arm": 92}, {"t": 4.8, "pos": a, "facing": -62, "arm": 15}], **ANTON),
      man("Mila", m0, 118, path=[{"t": 0, "pos": m0, "facing": 118}, {"t": 3.2, "pos": m0, "facing": 118}, {"t": 3.8, "pos": m1, "facing": 40, "head": -30}], **MIL)] + scarf(None, False, [(0, m0), (3.2, m0), (3.8, m1)])
save("01", 6, o, L + [pt((-1.3, -15.3, 5.2), 0.2, None, (1, 0.82, 0.6))], 30, [-1.75, -15.75, 4.62], [-1.12, -13.9, 4.32], [-1.72, -15.5, 4.62])
# 2 the reel runs out: dark
o, L = room([[0, 2.4]], open_=[MILA], sec=4)
o += [man("Mila", ms, 0, pose="sit", **MIL)] + scarf(ms)
save("02", 4, o, L + [pt((1.0, -2.6, 2.9), 0.06, [0, 2.4])], 60, [-0.7, -13.15, 4.4], [0.9, -0.5, 1.9])
# 3 light returns: she is at the governor's seat
o, L = room([[0.8, None]], sec=5, booth=False)
p = [1.78, 2.5, 0.44]
o += [man("Mila", p, 165, path=[{"t": 0, "pos": p, "facing": 165, "head": 60}, {"t": 2, "pos": p, "facing": 165, "head": 60}, {"t": 2.9, "pos": p, "facing": 165, "head": 0}], **MIL),
      box("card", [1.2, 2.96, 1.53], [0.34, 0.03, 0.16], [0.95, 0.95, 0.92, 1], glow=0.5), hand("h", [(0, [1.5, 2.94, 1.46])]), box("sl", [1.56, 2.76, 1.5], [0.07, 0.36, 0.07], MIL["color"])] + scarf(p, False)
save("03", 5, o, L + [pt((0.9, 0.8, 2.6), 0.07, [0.8, None])], 45, [0.5, -0.2, 2.35], [1.5, 2.8, 1.55], [0.6, 0.15, 2.2])
# 4 the governor sits, from behind her scarf
o, L = room(crowd=True, open_=[MILA, GOV] + W, sec=5)
g0 = [gs[0], gs[1] + 0.5, 0.44]
o += [man("Mila", ms, 0, pose="sit", **MIL), man("Gov", g0, 0, path=[{"t": 0, "pos": [0.3, gs[1] + 0.5, 0.44]}, {"t": 1.3, "pos": g0, "facing": 0}, {"t": 2.4, "pos": gs, "facing": 0, "pose": "sit"}, {"t": 5, "pos": gs, "facing": 0, "pose": "sit"}], **GOVR)] + scarf(ms)
save("04", 5, o, L + [pt((1.7, -2.4, 3.0), 0.02), pt((0.6, 2.0, 2.7), 0.05)], 42, [1.72, -2.75, 2.6], [1.25, 3.0, 1.45], [1.68, -2.6, 2.55])
# 5 the second projector stands unthreaded
o, L = room(sec=5)
a = [-1.0, -13.95, 2.9]
o += LOOSE + [man("Anton", a, -112, path=[{"t": 0, "pos": a, "facing": -112, "arm": 78}, {"t": 2, "pos": a, "facing": -112, "arm": 78}, {"t": 3, "pos": a, "facing": -112, "arm": 5}, {"t": 5, "pos": a, "facing": -112, "arm": 0}], **ANTON)]
save("05", 5, o, L + [pt((-1.5, -14.9, 5.0), 0.12, None, (1, 0.82, 0.6))], 32, [-1.95, -15.6, 4.75], [-0.35, -14.1, 4.28], [-1.8, -15.4, 4.7])
# 6 backs laughing, four faces turned our way
o, L = room(crowd="laugh", open_=[MILA, GOV] + W, sec=6)
o += [man("Mila", ms, 0, pose="sit", **MIL), man("Gov", gs, 0, pose="sit", **GOVR)] + scarf(ms) + watchers(6)
save("06", 6, o, L + wlights(0.09) + [pt((1.2, -2.6, 3.0), 0.04)], 62, [-0.8, -13.1, 4.6], [0.45, 0.6, 1.75], [-0.3, -11.2, 4.5])
# 7 first watcher
o, L = room(crowd="laugh", open_=[MILA, GOV] + W, sec=4)
p = seat(*W[0])
o += watchers(4, (0,), {0: [(0, 95), (1.6, 95), (2.8, 42), (4, 42)]})
flick = lambda q, pw, sec: [pt(q, pw * (1.0 if j % 3 else 0.55), [r2(j * 0.35), r2((j + 1) * 0.35)], (0.86, 0.9, 1)) for j in range(int(sec / 0.35) + 1)]
save("07", 4, o, L + flick((p[0] - 0.9, p[1] - 0.8, p[2] + 1.6), 0.035, 4), 62, [p[0] - 1.25, p[1] - 1.25, p[2] + 1.28], [p[0] + 0.12, p[1], p[2] + 1.14])
# 8 and 12 second watcher: the pistol
def second(id_, sec, back):
    o, L = room(crowd="laugh", open_=[MILA, GOV] + W, sec=sec)
    q = seat(*W[1]); d = (0.95, -0.31)
    at = lambda r, z: [q[0] + d[0] * r, q[1] + d[1] * r, q[2] + z]
    o += watchers(sec, (1,), {1: [(0, -28), (sec * 0.5, -10), (sec, -28)]})
    inn, out = at(0.15, 0.82), at(0.36, 0.72)
    kv = [(0, out), (1.3, out), (2.6, inn), (sec, inn)] if back else [(0, out), (0.7, out), (1.9, inn), (sec, inn)]
    o.append(hand("wh", kv))
    o.append(mv("fore", [0.26, 0.09, 0.09], WAT["color"], [(t, [c[0] + 0.02, c[1] + 0.14, c[2] - 0.05]) for t, c in kv], rot=[0, 0, 60]))
    if back:
        o += [mv("gun", [0.28, 0.05, 0.06], [0.5, 0.52, 0.58, 1], [(t, [c[0] + 0.05, c[1], c[2] + 0.04]) for t, c in kv], show=[0, 2.5]), mv("grip", [0.05, 0.04, 0.12], [0.2, 0.2, 0.22, 1], [(t, [c[0] - 0.04, c[1], c[2] - 0.02]) for t, c in kv], show=[0, 2.5])]
    save(id_, sec, o, L + flick((q[0] + 1.2, q[1] - 0.3, q[2] + 1.6), 0.035, sec), 48, [q[0] + 1.55, q[1] - 0.62, q[2] + 1.15], [q[0], q[1], q[2] + 0.98])
second("08", 3, False); second("12", 4, True)
# 9 Anton understands
o, L = room(sec=5)
a = [-0.95, -13.85, 2.9]
o += LOOSE + [man("Anton", a, 0, path=[{"t": 0, "pos": a, "facing": -20, "head": 0}, {"t": 2, "pos": a, "facing": -20, "head": 0}, {"t": 2.7, "pos": a, "facing": -20, "head": -85}, {"t": 5, "pos": a, "facing": -20, "head": -85}], **ANTON)]
save("09", 5, o, L + [pt((-0.1, -13.8, 5.1), 0.05, None, (1, 0.9, 0.75)), pt((0.2, -15.0, 5.2), 0.05, None, (1, 0.82, 0.6))], 28, [-0.1, -15.6, 4.95], [-0.15, -14.0, 4.5], [-0.12, -15.45, 4.92])
# 10 one gesture
o, L = room(sec=3)
g, e = [P2 - 0.42, -13.78, 3.95], [P2 - 0.42, -14.12, 4.2]
o += [box("strip", [P2 - 0.37, -14.3, 4.4], [0.014, 0.03, 0.42], FILM, rot=[25, 0, 0]),
      dict(box("flap", [P2 - 0.38, -14.2, 4.0], [0.014, 0.03, 0.42], FILM), pivot=[P2 - 0.38, -14.2, 4.21], keys=[{"t": 0, "rot": [40, 0, 0]}, {"t": 0.7, "rot": [40, 0, 0]}, {"t": 1.3, "rot": [12, 0, 0]}]),
      box("gate", [P2 - 0.34, -14.0, 4.12], [0.06, 0.12, 0.16], TIN), hand("h", [(0, [P2 - 0.46, -13.75, 3.8]), (0.7, [P2 - 0.43, -13.95, 3.86]), (1.3, [P2 - 0.43, -14.12, 3.88]), (3, [P2 - 0.43, -14.12, 3.88])]),
      mv("arm_", [0.08, 0.34, 0.08], ANTON["color"], [(0, [P2 - 0.5, -13.55, 3.74]), (0.7, [P2 - 0.47, -13.75, 3.8]), (1.3, [P2 - 0.47, -13.92, 3.82]), (3, [P2 - 0.47, -13.92, 3.82])])]
save("10", 3, o, L + [pt((-1.2, -14.9, 4.9), 0.07, None, (1, 0.82, 0.6))], 44, [-1.75, -14.7, 4.45], [-0.38, -14.13, 4.15])
# 11 the lamp flares on his face
o, L = room(sec=4)
a = [-1.1, -14.3, 2.9]
o += [man("Anton", a, -60, path=[{"t": 0, "pos": a, "facing": -60, "head": -20}, {"t": 1.6, "pos": a, "facing": -60, "head": -20}, {"t": 2.8, "pos": a, "facing": -60, "head": 25}], **ANTON)]
save("11", 4, o, L + [pt((-0.6, -14.6, 5.0), 0.008), pt((-0.35, -14.4, 4.4), 0.06, [1.3, 1.5], (1, 0.97, 0.9)), pt((-0.35, -14.4, 4.4), 0.015, [1.5, 1.65], (1, 0.97, 0.9)), pt((-0.35, -14.4, 4.4), 0.075, [1.65, None], (1, 0.97, 0.9))], 55, [-0.15, -13.62, 4.62], [-1.1, -14.3, 4.47])
# 13 she walks out, past her scarf
o, L = room(crowd="laugh", open_=[MILA, GOV] + W, sec=7)
o += [man("Gov", gs, 0, pose="sit", **GOVR), man("Mila", [0, -1.0, 1.1], 180, path=[{"t": 0, "pos": [0.35, -1.0, 1.1]}, {"t": 0.8, "pos": [0, -1.6, 1.12]}, {"t": 7, "pos": [0, -7.6, 1.78]}], **MIL),
      box("sc", [ms[0], ms[1] + 0.02, ms[2] + 0.5], [0.34, 0.2, 0.07], RED, glow=0.5)] + watchers(7, anim={0: [(0, 45), (7, 78)]})
save("13", 7, o, L + wlights(0.07) + [pt((1.2, -2.7, 3.1), 0.03), pt((0.2, -4.4, 4.0), 0.12), pt((0.1, -9.2, 4.2), 0.14)], 50, [-0.75, -13.1, 4.6], [0.5, -3.2, 2.1])
# 14 ending A: he looks up at us
o, L = room(crowd="laugh", open_=[MILA, GOV] + W, sec=8)
tw = [(0, 0), (4.6, 0), (6.0, 85), (8, 85)]
o += [man("Gov", gs, 0, pose="sit", **GOVR), man("w0", ms, 75, pose="sit", path=[{"t": t, "pos": ms, "facing": 75, "head": -70 + h * 1.15} for t, h in tw], **WAT),
      box("sc", [0.93, ms[1] - 0.12, ms[2] + 0.68], [0.14, 0.34, 0.06], RED, glow=0.6), box("sc2", [0.85, ms[1] - 0.2, ms[2] + 0.5], [0.03, 0.12, 0.36], RED, glow=0.6), box("sh", [0.95, ms[1] - 0.1, ms[2] + 0.73], [0.09, 0.1, 0.05], SKIN)] + watchers(8, (1, 2, 3))
save("14", 8, o, L + wlights(0.02) + [pt((0.5, -3.1, 3.1), 0.045), pt((-1.3, -14.6, 5.1), 0.05, None, (1, 0.82, 0.6))], 34, [-1.42, -14.35, 4.55], [-0.75, -8, 4.1], [0.45, -4.1, 2.75], [1.3, -1.5, 2.2], 6.5)
# 14A ending B: the dark, given
o, L = room([[0, 4.6]], crowd=True, open_=[MILA, GOV] + W, sec=7)
a = [-0.5, -13.95, 2.9]; m = [0.0, -4.7, 1.54]
o += [man("Gov", gs, 0, pose="sit", **GOVR), man("Mila", m, 0, **MIL), man("Anton", [-0.62, -13.8, 2.9], -8, path=[{"t": 0, "pos": [-0.62, -13.8, 2.9], "facing": -8, "head": 0}, {"t": 1.0, "pos": [-0.62, -13.8, 2.9], "facing": -8, "head": 70}, {"t": 2.2, "pos": [-0.62, -13.8, 2.9], "facing": -8, "head": 0}, {"t": 3.6, "pos": [-0.62, -13.8, 2.9], "facing": -8}, {"t": 4.5, "pos": [-0.62, -13.8, 2.9], "facing": -8, "arm": 70}], **ANTON),
      box("sc", [ms[0], ms[1] + 0.02, ms[2] + 0.5], [0.34, 0.2, 0.07], RED, glow=0.5, show=[0, 4.6])]
knock = [pt((-1.6, -16.2, 4.6), 0.14, [r2(t), r2(t + 0.17)], (1, 0.85, 0.6)) for t in (0.5, 0.85, 1.6, 1.95, 2.9, 3.2, 4.1)]
save("14A", 7, o, L + knock + [pt((0.2, -6.2, 4.0), 0.07, [0, 4.6]), pt((0.6, 1.9, 2.8), 0.06, [0, 4.6]), pt((-1.4, -15.0, 5.0), 0.015, [0, 4.6])], 42, [-1.3, -14.95, 4.82], [0.15, -5.0, 2.7], amb=0.004)
# 14B house lights: the governor, then the door
o, L = room(crowd=True, open_=[MILA, GOV] + W, sec=6, house=True)
gg = [gs[0] + 0.05, gs[1] + 0.02, gs[2] - 0.1]
GH = {k: v for k, v in GOVR.items() if k != "hat"}
o += [man("Gov", gg, 12, pose="sit", path=[{"t": 0, "pos": gg, "facing": 14, "head": 28}, {"t": 6, "pos": gg, "facing": 14, "head": 28}], **GH),
      box("hat", [0.55, 3.0, 0.49], [0.25, 0.25, 0.08], [0.14, 0.14, 0.15, 1], shape="cylinder"), box("hatb", [0.55, 3.17, 0.46], [0.17, 0.12, 0.02], [0.14, 0.14, 0.15, 1]),
      box("doorway", [0, -13.27, 2.7], [1.1, 0.04, 1.8], [1, 0.95, 0.85, 1], glow=1.2),
      dict(box("door", [0, -13.2, 2.7], [1.14, 0.06, 1.84], [0.3, 0.16, 0.12, 1]), pivot=[-0.57, -13.2, 2.7], keys=[{"t": 0, "rot": [0, 0, 75]}, {"t": 3.4, "rot": [0, 0, 62]}, {"t": 5.0, "rot": [0, 0, 0]}])]
save("14B", 6, o, L, 40, [0.35, 1.25, 2.1], [1.15, 3.4, 1.25], [0.2, 1.0, 2.3], [0.1, -13, 2.7], 3.6, amb=0.05)
print("ok")
