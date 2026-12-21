"""Dark Times, draft 3, on the Director's camera plan. 23 shared shots, ending A (the miss), ending B (the hit)."""
import math, random, json, copy, os
src = open("make_no_dark.py").read(); src = src[:src.index("# 1 the photograph")]
for a, b in [("sec=5, booth=True, house=False):", "sec=5, booth=True, house=False, proj=0.9, r1=3.1, run=None):"),
             ('"from": [P1, -13.2, 4.15]', '"from": [proj, -13.2, 4.15]'), ("r1=3.1, color", "r1=r1, color"),
             ('"pos": [P1, -13.1, 4.15]', '"pos": [proj, -13.1, 4.15]'),
             ('full = (tag == "p2" and k == 0) or (tag == "p1" and k == 1)', 'full = (tag == "p2" and k == 0) or (tag == "p1" and k == 1) or (tag == "p2" and proj == 0.0 and k == 1)'),
             ('if tag == "p1": s["keys"]', 'if run != "none" and tag == ("p2" if proj == 0.0 else "p1"): s["keys"]'),
             ("scenes/", "scenes3/")]:
    assert src.count(a) >= 1, a; src = src.replace(a, b)
exec(src)
os.makedirs("scenes3", exist_ok=True)
fl = lambda y: r2(min(1.76, max(0, 0.22 * (6.5 - y) / 1.6)))
FACE = dict(face=True)
ANTON.update(FACE, height=1.76); WAT.update(FACE); GOVR.update(FACE, color=[0.34, 0.35, 0.37, 1])
MIL = dict(height=1.66, build="slim", color=[0.22, 0.32, 0.46, 1], skin=SKIN[:3], hair="ponytail", hair_color=[0.32, 0.15, 0.07], coat=True, **FACE)
OLD = dict(height=1.66, build="slim", color=[0.4, 0.36, 0.28, 1], skin=[0.84, 0.68, 0.58], hair="short", hair_color=[0.75, 0.75, 0.74], **FACE)
S1 = [0, None]
OFF = dict(color=[.3, .31, .34, 1], hat="cap", hair="short", hair_color=[.12, .11, .11])
BAG = dict(hand="l", size=[0.1, 0.26, 0.2], pos=[0, 0, -0.43], color=[0.16, 0.08, 0.06, 1])
def GUN(show=S1): return [dict(hand="r", size=[0.035, 0.05, 0.2], pos=[0, 0.02, -0.4], color=[0.3, 0.31, 0.35, 1], show=show), dict(hand="r", size=[0.035, 0.12, 0.045], pos=[0, -0.05, -0.32], color=[0.12, 0.12, 0.13, 1], show=show)]
def act(name, look, keys, **k):
    """keys: (t, pos, facing, {crouch, arm, head, nod, smile...}); values carry forward."""
    out, st = [], {}
    for t, p, f, *d in keys:
        st = {**st, **(d[0] if d else {})}
        out.append({"t": r2(t), "pos": [r2(v) for v in p], "facing": f, **st})
    return dict(kind="figure", name=name, pos=out[0]["pos"], facing=keys[0][2], pose="stand", label=False, path=out, **{**look, **k})
def feet(q, h=1.75):  # feet of someone whose hips rest on seat q, facing the screen
    x, y, z = seat(*q); return [x, r2(y + 0.42 * h / 1.75), r2(z - 0.02)]
def headpos(p, f, crouch, lean, h):
    k = h / 1.75; th = crouch * math.pi / 2; a = math.radians(lean)
    back = -0.42 * math.sin(th) * k + 0.72 * k * math.sin(a); up = (0.9 - 0.42 * (1 - math.cos(th)) + 0.72 * math.cos(a)) * k
    F = math.radians(f); return [p[0] - math.sin(F) * back, p[1] + math.cos(F) * back, p[2] + up]
def crowd(fn, skip=(), sec=5, rows=range(9), seed=7):
    """fn(i, s, n, rng) -> list of (t, facing, {...}) for that person."""
    rng = random.Random(seed); out = []
    pal = [[.42, .27, .26], [.26, .32, .42], [.28, .38, .31], [.45, .37, .2], [.35, .27, .42], [.26, .38, .42], [.42, .4, .37]]
    for i in range(9):
        for s in (-1, 1):
            for n in range(6):
                gone = rng.random() < 0.18; h = rng.uniform(1.55, 1.8); col = rng.choice(pal); hr = rng.choice(["short", "long", "bun", "short"]); hc = rng.choice([[.24, .15, .1], [.42, .3, .16], [.1, .08, .08], [.5, .48, .45]]); ph = rng.random()
                if (s, n, i) in skip or gone or i not in rows: continue
                f = feet((s, n, i), h)
                keys = [(t, f if fc < 90 and fc > -90 else [f[0], f[1], f[2]], fc, d) for t, fc, d in fn(i, s, n, ph)]
                look = dict(height=r2(h), color=col + [1], skin=[.66, .52, .42], hair=hr, hair_color=hc)
                if i < 2: look.update(OFF, height=r2(max(h, 1.7)))
                out.append(act(f"c{s}{n}{i}", look, keys)); TAKEN.add((s, n, i))
    return out
TAKEN = set()
def hall(people, taken=(), **k):
    objs, L = room(open_=set(taken) | TAKEN, **k); TAKEN.clear(); return objs + people, L
def put(id_, sec, objs, L, path, shake=0, amb=0.012, lens=35):
    keys = [dict(t=t, pos=[r2(v) for v in p], look=[r2(v) for v in l], lens=le, roll=(ro[0] if ro else 0)) for t, p, l, le, *ro in path]
    c = dict(name=id_, lens=keys[0]["lens"], pos=keys[0]["pos"], look_at=keys[0]["look"], path=keys, shake=shake)
    json.dump({"film": "Dark Times", "scene": id_, "render": {"width": 960, "height": 540, "fps": 12, "background": [0.004, 0.004, 0.006]},
               "lights": {"ambient": amb, "list": L}, "objects": objs, "cameras": [c], "cut": [{"camera": id_, "seconds": sec}]}, open(f"scenes3/{id_}.json", "w"))
    SEC[id_] = sec
SEC = {}
WARM = (1, 0.8, 0.58); COOL = (0.84, 0.9, 1)
BL = [pt((1.0, -16.45, 4.9), 0.05, None, WARM), pt((-0.4, -16.2, 5.3), 0.14, None, WARM), pt((-1.5, -14.4, 5.3), 0.07, None, WARM)]
gs, ms = seat(*GOV), seat(*MILA); gf, mf = feet(GOV, 1.8), feet(MILA, 1.66)
SEATS = [GOV, MILA] + W
flick = lambda q, pw, sec: [pt(q, pw * (1.0 if j % 3 else 0.6), [r2(j * 0.35), r2((j + 1) * 0.35)], COOL) for j in range(int(sec / 0.35) + 1)]

# ---------- the booth, day
def booth(sec, **k): return room(booth=True, sec=sec, run="none", lit=[[99, 100]], **k)
STAND = [box("stand", [0.42, -15.72, 3.35], [0.08, 0.08, 0.9], TIN), box("wr", [0.42, -15.72, 3.86], [0.46, 0.46, 0.05], TIN, shape="cylinder"), box("wf", [0.42, -15.72, 3.9], [0.36, 0.36, 0.05], [0.14, 0.09, 0.06, 1], shape="cylinder")]
def spin(sec, stop=None):
    ks = [{"t": r2(j * 0.25), "rot": [0, 0, j * 60]} for j in range(int((stop or sec) / 0.25) + 1)]
    return [box("wk", [0.42, -15.72, 3.935], [0.4, 0.05, 0.02], [0.75, 0.75, 0.78, 1], keys=ks)]
AP, MP, MP2 = [0.95, -15.66, 2.9], [-0.75, -15.5, 2.9], [-0.22, -15.58, 2.9]
wind = lambda sec, stop=None, d={}: [(r2(j * 0.4), AP, 92, {"arm": 48 + 12 * (j % 2), "elbow": 30, "nod": -12, **d}) for j in range(int((stop or sec) / 0.4) + 1)]
# 1
o, L = booth(5)
o += LOOSE + [act("Mila", MIL, [(0, [0.7, -15.2, 2.9], 60), (1.0, [0.7, -15.2, 2.9], 60), (2.7, [-0.95, -14.35, 2.9], 60, {"head": 0}), (3.3, [-0.95, -14.35, 2.9], 38, {"head": 10}), (3.9, [-0.95, -14.35, 2.9], 38), (4.7, [-0.95, -14.35, 2.9], 170, {"head": -20, "brow": 0.5})], scarf=S1)]
COVER = [box("cv0", [-1.8, -14.72, 3.35], [.42, .62, .9], [.3, .29, .24, 1]), box("cv1", [-1.8, -14.72, 3.88], [.28, .5, .2], [.34, .33, .27, 1]), box("cvh", [-1.55, -14.8, 3.62], [.14, .03, .03], [.72, .52, .22, 1]), box("cvg", [-1.49, -14.8, 3.69], [.04, .04, .15], [.45, .22, .12, 1])]
o += COVER
put("01", 5, o, L + BL, [(0, (-1.62, -14.05, 4.42), (-1.71, -13.5, 4.42), 50), (0.9, (-1.6, -14.1, 4.42), (-1.7, -13.5, 4.42), 50), (3.4, (-0.5, -15.9, 4.55), (-1.2, -14.0, 4.35), 34), (5, (-0.1, -15.95, 4.55), (-1.05, -14.2, 4.32), 34)])
OA = lambda dz=0: None
# 2, 4, 6: over Anton's shoulder
o, L = booth(4)
o += STAND + spin(4) + [act("Anton", ANTON, wind(4)), act("Mila", MIL, [(0, MP, -92, {"nod": -14}), (1.2, MP, -92), (1.9, MP, -92, {"nod": 4, "brow": 0.6}), (4, MP, -92)], scarf=S1)]
put("02", 4, o, L + BL, [(0, (1.72, -16.25, 4.72), (-0.6, -15.4, 4.2), 30), (4, (1.5, -16.15, 4.68), (-0.65, -15.42, 4.25), 33)])
o, L = booth(7)
o += STAND + [act("Anton", ANTON, [(0, AP, 92, {"nod": 0})]), act("Mila", MIL, [(0, MP, -92, {"brow": 0.4}), (1.8, MP, -92), (3.6, MP2, -92, {"brow": 1}), (7, MP2, -92, {"nod": 5})], scarf=S1)]
put("04", 7, o, L + BL, [(0, (1.62, -16.15, 4.66), (-0.6, -15.45, 4.3), 36), (1.8, (1.6, -16.13, 4.66), (-0.5, -15.45, 4.32), 37), (4.5, (1.35, -16.0, 4.6), (-0.2, -15.55, 4.4), 46), (7, (1.3, -15.97, 4.58), (-0.2, -15.56, 4.42), 52)])
o, L = booth(4)
o += STAND + [act("Anton", ANTON, [(0, AP, 92)]), act("Mila", MIL, [(0, MP2, -92, {"brow": 1.1, "nod": 5})], scarf=S1)]
put("06", 4, o, L + BL, [(0, (1.28, -16.0, 4.56), (-0.16, -15.56, 4.44), 62), (4, (1.28, -16.0, 4.56), (-0.16, -15.56, 4.44), 62)])
# 3, 5, 7: over Mila's shoulder
o, L = booth(5)
o += STAND + spin(5, 1.5) + [act("Anton", ANTON, wind(5, 1.5) + [(1.9, AP, 92, {"arm": 45, "nod": 0, "brow": -0.5}), (5, AP, 92, {"arm": 20, "brow": -0.9})]), act("Mila", MIL, [(0, MP, -92)], scarf=S1)]
put("03", 5, o, L + BL, [(0, (-1.5, -15.84, 4.62), (0.5, -15.6, 3.75), 34), (1.3, (-1.5, -15.84, 4.62), (0.5, -15.6, 3.8), 34), (3.2, (-1.5, -15.84, 4.6), (0.75, -15.58, 4.42), 36), (5, (-1.42, -15.83, 4.6), (0.75, -15.58, 4.45), 38)])
o, L = booth(3)
o += STAND + [act("Anton", ANTON, [(0, AP, 92, {"brow": -0.8, "eyes": -0.6}), (1.2, AP, 92, {"eyes": 0.6}), (3, AP, 92, {"eyes": 0})]), act("Mila", MIL, [(0, MP2, -92)], scarf=S1)]
put("05", 3, o, L + BL, [(0, (-1.05, -15.9, 4.6), (0.75, -15.6, 4.48), 40), (3, (-0.98, -15.89, 4.6), (0.78, -15.6, 4.5), 44)])
o, L = booth(5)
A2 = [0.5, -15.5, 2.9]; M3 = [-0.85, -15.45, 2.9]
o += [act("Anton", ANTON, [(0, A2, 92, {"brow": -0.8}), (1.5, A2, 92, {"arm": 78, "elbow": 8}), (2.6, A2, 92), (5, A2, 92, {"arm": 60, "brow": -1.1, "nod": -8})]), act("Mila", MIL, [(0, MP2, -92, {"brow": 0.6}), (1.7, MP2, -92), (2.5, M3, -92, {"brow": 1}), (5, M3, -92)], scarf=S1)]
put("07", 5, o, L + BL, [(0, (-0.75, -16.15, 4.55), (0.35, -15.5, 4.42), 48), (1.6, (-0.75, -16.2, 4.5), (0.0, -15.5, 4.32), 46), (3.1, (-0.4, -16.62, 4.5), (-0.15, -15.4, 4.3), 24), (5, (-0.35, -16.65, 4.52), (-0.15, -15.4, 4.3), 24)])

# ---------- rehearsal
m = act("Mila", MIL, [(0, mf, 0, {"crouch": 1})], scarf=S1)
o, L = hall([m], [MILA], lit=[[0, 2.6]], sec=5)
put("08", 5, o, L + [pt((1.0, -2.6, 2.9), 0.07, [0, 2.6])], [(0, (-0.5, -13.12, 4.5), (0.6, 0, 1.9), 40), (5, (-0.5, -13.12, 4.5), (0.6, 0, 1.9), 40)])
STRIP = box("strip", [P2 - 0.37, -14.3, 4.4], [0.014, 0.03, 0.42], FILM, rot=[25, 0, 0]); GATE = box("gate", [P2 - 0.34, -14.0, 4.12], [0.06, 0.12, 0.16], TIN)
def snap(keys, rots, show=S1):
    """The loose film and the hand that brings it home. keys = hand, rots = film angle."""
    return [STRIP, GATE, dict(box("flap", [P2 - 0.38, -14.2, 4.0], [0.014, 0.03, 0.42], FILM), pivot=[P2 - 0.38, -14.2, 4.21], keys=[{"t": t, "rot": [a, 0, 0]} for t, a in rots]),
            hand("h", keys), mv("fa", [0.075, 0.36, 0.075], ANTON["color"], [(t, [p[0] - 0.03, p[1] + 0.22, p[2] - 0.05]) for t, p in keys], rot=[-12, 0, 0])]
LAMP = lambda t: [box("lampglow", [P2, -13.49, 4.15], [0.13, 0.04, 0.13], [1, 0.95, 0.8, 1], glow=4, show=[t, None]), box("vent", [P2 - 0.305, -13.85, 4.3], [0.02, 0.2, 0.14], [1, 0.9, 0.7, 1], glow=3, show=[t, None])]
flare = lambda t, p=(-0.75, -14.05, 4.45), w=0.07: [pt(p, w, [t, t + 0.17], (1, 0.95, 0.85)), pt(p, w * 0.25, [t + 0.17, t + 0.3], (1, 0.95, 0.85)), pt(p, w, [t + 0.3, None], (1, 0.95, 0.85))]
H0, H1, H2 = [P2 - 0.47, -13.62, 3.62], [P2 - 0.44, -13.95, 3.84], [P2 - 0.43, -14.14, 3.88]
o, L = room(sec=4, lit=[[99, 100]], run="none")
o += snap([(0, H0), (0.9, H0), (1.4, H1), (1.8, H2), (2.5, H2), (3.1, H0)], [(0, 42), (1.4, 42), (1.8, 12)]) + LAMP(2.3)
put("09", 4, o, L + [pt((-1.2, -14.9, 4.9), 0.06, None, WARM)] + flare(2.3, (-0.7, -13.7, 4.6), 0.05), [(0, (-1.5, -14.7, 4.0), (-0.38, -13.95, 3.75), 40), (1.0, (-1.5, -14.7, 4.0), (-0.38, -13.95, 3.75), 40), (1.8, (-1.45, -14.62, 4.3), (-0.38, -14.1, 4.12), 44), (2.6, (-1.5, -14.5, 4.4), (-0.3, -13.8, 4.25), 40), (4, (-1.45, -14.45, 4.4), (-0.3, -13.8, 4.25), 42)])
RS = [1.75, gs[1] - 0.62, 0.66]
o, L = hall([act("Mila", MIL, [(0, RS, 160, {"arm": 62, "elbow": 22, "head": 45}), (2.2, RS, 160), (3.0, RS, 160, {"head": -5, "nod": 18, "smile": 1})], scarf=S1)], sec=5, proj=0.0, lit=[[0.4, None]])
o += [box("card", [1.3, gs[1] - 0.45, 1.3], [0.34, 0.03, 0.18], [0.95, 0.95, 0.92, 1], glow=0.35), box("ink", [1.3, gs[1] - 0.47, 1.3], [0.22, 0.01, 0.03], [0.1, 0.1, 0.1, 1])]
put("10", 5, o, L + [pt((0.7, 1.0, 2.9), 0.16, [0.4, None])], [(0, (1.1, 1.55, 1.55), (1.32, gs[1] - 0.3, 1.25), 48), (1.2, (1.1, 1.55, 1.6), (1.36, gs[1] - 0.3, 1.28), 48), (3, (0.95, 1.1, 2.4), (1.7, RS[1], 2.1), 44), (5, (0.95, 1.0, 2.55), (1.72, RS[1], 2.14), 48)])

# ---------- the governor
HL = [pt((0, -8, 5.5), 0.35, None, WARM), pt((0, -2, 5.2), 0.35, None, WARM), pt((0, 4, 4.8), 0.35, None, WARM)]
DOOR = [box("doorway", [0, -13.27, 2.7], [1.3, 0.04, 1.9], [1, 0.93, 0.8, 1], glow=1.6), box("doorL", [-0.95, -12.95, 2.7], [0.06, 0.65, 1.9], [0.3, 0.16, 0.12, 1])]
stand_ = lambda i, s, n, ph: [(0, 0, {"head": s * 35 if ph < .8 else 0})]
o, L = hall(crowd(stand_, skip=[GOV, MILA]) + [act("Mila", MIL, [(0, mf, 0, {"head": 60}), (2.5, mf, 0, {"head": 85}), (5.2, mf, 0, {"head": 10}), (7, mf, 0, {"head": 0, "brow": 1})], scarf=S1)], [GOV, MILA], sec=7, house=True)
o += DOOR + [act("Gov", GOVR, [(0, [0, -8.6, 1.76], 0, {"nod": 4}), (7, [0.1, 2.4, 0.55], 0)])]
o[-1]["path"] = [{"t": r2(j * 0.5), "pos": [r2(0.1 * j / 14), r2(-8.6 + 11 * j / 14), fl(-8.6 + 11 * j / 14 - .3)], "facing": 0, "nod": 4} for j in range(15)]
cam11 = [(t, (x, -8.6 + 11 * t / 7 + d, fl(-8.6 + 11 * t / 7 + d) + 1.35), (0.05, -8.6 + 11 * t / 7, fl(-8.6 + 11 * t / 7) + 1.42), le) for t, x, d, le in [(0, -0.1, 3.4, 28), (1.5, -0.2, 2.9, 28), (3.5, -0.35, 2.4, 30), (5.2, -0.3, 2.2, 32), (7, -0.1, 2.0, 36)]]
put("11", 7, o, L + HL, cam11, amb=0.05)
OPEN = [GOV, (1, 0, 1), (1, 1, 1), (1, 0, 0), (1, 1, 0), (-1, 0, 1), (-1, 0, 0), (-1, 0, 2)]
def gsit(i, s, n, ph): return [(0, 0, {}), (1.6 + ph * .2, 0, {}), (2.4 + ph * .2, 0, {"crouch": 0.35}), (2.7 + ph * .2, 0, {"crouch": 0.3})]
o, L = hall(crowd(gsit, skip=OPEN + [MILA]) + [act("Gov", GOVR, [(0, [0.45, 3.2, 0.44], -60, {}), (1.0, gf, -60, {}), (1.5, gf, 0, {}), (2.5, gf, 0, {"crouch": 0.5, "lean": 12}), (4, gf, 0)])], [GOV], sec=4, house=True)
put("12", 4, o, L + HL, [(0, (-0.55, 1.4, 2.3), (1.1, 3.6, 1.85), 34), (1.4, (-1.0, 3.8, 2.1), (1.25, 3.6, 1.8), 30), (2.6, (0.2, 5.5, 1.85), (1.3, 3.6, 1.68), 36), (4, (0.25, 5.4, 1.85), (1.3, 3.55, 1.66), 38)], amb=0.05)
H13 = headpos(gf, 0, 0.5, 12, 1.8); E13 = [H13[0] + 0.05, H13[1] + 0.95, H13[2] + 0.02]
def freeze(i, s, n, ph): return [(0, 0, {}), (0.1 + ph * .3, 0, {}), (0.7 + ph * .5, 0, {"crouch": 0.45})]
o, L = hall(crowd(freeze, skip=OPEN + [MILA], rows=range(2, 9)) + [act("Gov", GOVR, [(0, gf, 0, {"crouch": 0.5, "lean": 12, "eyesv": 0}), (1.5, gf, 0, {"eyes": -1}), (2.4, gf, 0, {"eyes": -1, "tilt": 5}), (3.2, gf, 0, {"eyes": 0.8, "tilt": 5}), (4.0, gf, 0, {"eyes": 0, "tilt": 0}), (5.0, gf, 0, {"smile": 1}), (6, gf, 0)])], [GOV], sec=6, house=True)
put("13", 6, o, L + HL + [pt((H13[0] - .9, H13[1] + 1.5, H13[2] + .5), 0.022, None, (1, .9, .78))], [(0, (H13[0] + .3, H13[1] + 2.0, H13[2] - .25), (H13[0], H13[1], H13[2] - .25), 44), (4, E13, H13, 65), (6, E13, H13, 65)], amb=0.05)
def sit14(i, s, n, ph): return [(0, 0, {"crouch": 0.45}), (2.0 + ph * .3, 0, {}), (2.7 + ph * .3, 0, {"crouch": 1})]
C14 = [(1, 0, 4), (1, 1, 4), (1, 0, 3), (1, 1, 3)]
o, L = hall(crowd(sit14, skip=SEATS + C14) + [act("Mila", MIL, [(0, mf, 0, {"crouch": 0.45, "arm2": 40, "elbow2": 45, "arm": 40, "elbow": 45, "brow": 1}), (2.1, mf, 0), (2.9, mf, 0, {"crouch": 1})], scarf=S1), ], [MILA], sec=4, house=True)
hb = [mf[0], mf[1] - .02, mf[2] + 0.92]
o += [mv("bag", [0.3, 0.12, 0.2], [0.2, 0.09, 0.06, 1], [(0, hb), (2.1, hb), (2.9, [hb[0], hb[1], hb[2] - .28])])]
hh = headpos(mf, 0, .45, 0, 1.66)
put("14", 4, o, L + HL, [(0, (1.05, mf[1] + 1.25, hb[2] + .25), hb, 46), (0.6, (1.05, mf[1] + 1.25, hb[2] + .3), hb, 46), (1.8, (1.02, mf[1] + 1.2, hh[2] + .03), hh, 50), (2.2, (1.02, mf[1] + 1.2, hh[2] + .02), hh, 50), (3.1, (1.02, mf[1] + 1.2, hh[2] - .22), (hh[0], hh[1] - .2, hh[2] - .27), 50), (4, (1.02, mf[1] + 1.2, hh[2] - .22), (hh[0], hh[1] - .2, hh[2] - .27), 52)], amb=0.05)

# ---------- the trap
A15 = [-0.95, -13.95, 2.9]
o, L = room(sec=5)
o += [box("thread", [P2 - 0.37, -14.28, 4.3], [0.014, 0.03, 0.62], FILM, rot=[25, 0, 0], show=[0, 2.4])] + [dict(b, show=[2.4, None]) for b in LOOSE] + [act("Anton", ANTON, [(0, A15, -112, {"arm": 30, "brow": -0.4}), (1.4, A15, -112), (2.2, A15, -112, {"arm": 82}), (2.7, A15, -112, {"arm": 70}), (3.6, A15, -112, {"arm": 8}), (5, A15, -112, {"head": 60})])]
put("15", 5, o, L + [pt((-1.5, -14.9, 5.0), 0.1, None, WARM)], [(0, (-1.75, -15.75, 4.8), (0.75, -14.3, 4.6), 36), (1.0, (-1.75, -15.7, 4.78), (0.6, -14.3, 4.55), 36), (2.6, (-1.75, -15.4, 4.6), (-0.45, -14.1, 4.25), 36), (5, (-1.7, -15.25, 4.6), (-0.6, -14.05, 4.3), 38)], shake=0.012)
def laugh(sec, head=0): return lambda i, s, n, ph: [(r2(ph * .2 + j * .18), 0, {"crouch": 1.0 if j % 2 else 0.93, "lean": 8 if j % 4 < 2 else -2, "head": 8 if j % 5 < 2 else -8}) for j in range(int(sec / .18) + 2)]
def wt(k, keys, **kw): q = W[k]; f = 100 if q[0] > 0 else -100; p = feet(q, 1.8); p[1] = r2(p[1] - .25); return act(f"w{k}", WAT, [(t, p, f, {"crouch": 1, **d}) for t, d in keys], **kw)
def four(sec, which=(0, 1, 2, 3)): return [wt(k, [(0, {"head": (62 if W[k][0] > 0 else -62) - 22, "brow": .7}), (sec * .5, {"head": (62 if W[k][0] > 0 else -62) + 12}), (sec, {"head": (62 if W[k][0] > 0 else -62)})]) for k in which]
wl = lambda p: [pt((seat(*q)[0] - .35 * q[0], seat(*q)[1] - 1.1, seat(*q)[2] + 1.7), p) for q in W]
MS = lambda d={}: act("Mila", MIL, [(0, mf, 0, {"crouch": 1, **d})], scarf=S1)
GS = act("Gov", GOVR, [(0, gf, 0, {"crouch": 1})])
o, L = hall(crowd(laugh(6), skip=SEATS + CLEAR, sec=6) + four(6) + [MS(), GS], SEATS, sec=6)
P16 = [(0, (-0.6, -13.9, 4.75), (0.3, 1, 2.0), 28), (3.8, (-0.3, -9.0, 4.2), (0.2, 0.4, 1.35), 54), (6, (-0.28, -8.6, 4.15), (0.2, 0.4, 1.35), 56)]
put("16", 6, o, L + wl(0.25) + [pt((1.2, -2.6, 3.0), 0.035)], P16)
w0 = feet(W[0], 1.8); w0[1] = r2(w0[1] - .25); hw = headpos(w0, 100, 1, 0, 1.8)
N0 = (1, 3, 4); n0 = feet(N0, 1.7); hn = headpos(n0, 0, 1, 0, 1.7)
def near(sec): return [(1, 1, 4), (1, 0, 4), (1, 1, 5), (1, 2, 5), (1, 0, 5), (1, 1, 3), (1, 0, 3)] + SEATS
nb = lambda sec: act("nb", dict(height=1.7, color=[.45, .37, .2, 1], skin=SKIN[:3], hair="short", hair_color=[.5, .36, .18], face=True), [(r2(j * .18), n0, 25, {"crouch": 1 if j % 2 else .94, "lean": 8 if j % 4 < 2 else -4, "head": 20, "smile": 1.3, "brow": -1}) for j in range(int(sec / .18) + 2)])
o, L = hall(crowd(laugh(5), skip=near(5) + [N0], sec=5) + [nb(5), wt(0, [(0, {"head": 25, "brow": .8, "eyes": -.8}), (2, {"eyes": .8}), (3.2, {"head": 55, "arm": 12, "elbow": 100}), (4, {"arm": 22, "elbow": 118}), (5, {"eyes": 0})])], SEATS + [N0], sec=5)
cw = [hw[0] - 1.15, hw[1] - 1.0, hw[2] + .08]
put("17", 5, o, L + flick((hw[0] - 1.0, hw[1] - .7, hw[2] + .6), .035, 5), [(0, cw, (hn[0], hn[1], hn[2] - .02), 52), (0.9, cw, (hn[0], hn[1], hn[2] - .02), 52), (2.2, cw, hw, 56), (3.2, cw, hw, 56), (4.2, (cw[0], cw[1], cw[2] - .1), (hw[0], hw[1] - .05, hw[2] - .2), 42), (5, (cw[0], cw[1], cw[2] - .1), (hw[0], hw[1] - .05, hw[2] - .2), 44)], shake=.008)
A18 = [-0.95, -13.85, 2.9]; ha = headpos(A18, 0, 0, 0, 1.76)
o, L = room(sec=5)
o += LOOSE + [act("Anton", ANTON, [(0, A18, -12, {"brow": -.3, "eyes": -.7, "nod": -8}), (1.2, A18, -12, {"eyes": .7}), (2.3, A18, -12, {"brow": -1.3, "eyes": 0}), (3.0, A18, -12, {"head": -70, "nod": 0}), (5, A18, -12)])]
put("18", 5, o, L + flick((-0.5, -12.6, 4.9), .03, 5) + [pt((-.1, -13.7, 5.1), .04, None, WARM)], [(0, (-0.55, -12.15, 4.45), ha, 40), (2.8, (-0.72, -12.8, 4.5), ha, 48), (3.0, (-0.72, -12.8, 4.5), ha, 48), (3.4, (-0.6, -12.85, 4.6), (0.53, -14.45, 4.67), 50), (5, (-0.52, -13.0, 4.62), (0.53, -14.45, 4.67), 56)], shake=.01)
o, L = room(sec=3)
o += snap([(0, H0), (.5, H0), (.9, H1), (1.2, [H1[0], H1[1] - .08, H1[2] + .03]), (1.6, [H1[0] + .02, H1[1] + .02, H1[2] - .3]), (3, [H1[0] + .02, H1[1] + .05, H1[2] - .34])], [(0, 42), (.9, 42), (1.2, 28), (1.5, 62), (2.0, 30), (2.5, 50), (3, 42)])
put("19", 3, o, L + [pt((-1.2, -14.9, 4.9), .07, None, WARM)], [(0, (-1.5, -14.5, 4.3), (-.4, -13.8, 3.9), 44), (.6, (-1.5, -14.5, 4.3), (-.4, -13.8, 3.9), 44), (1.1, (-1.15, -14.5, 4.25), (-.4, -14.15, 4.2), 50), (1.7, (-1.15, -14.4, 4.1), (-.4, -14.0, 3.7), 48), (3, (-1.12, -14.38, 4.1), (-.4, -14.0, 3.72), 50)], shake=.014)
A20 = [-0.92, -13.72, 2.9]; h20 = headpos(A20, 0, 0, 6, 1.76)
o, L = room(sec=4, proj=0.0)
o += snap([(0, H1), (.35, H2), (4, H2)], [(0, 42), (.35, 12)])[:3] + LAMP(1.5) + [act("Anton", ANTON, [(0, A20, -125, {"arm": 66, "elbow": 14, "lean": 6, "brow": -1.2, "nod": -15}), (.4, A20, -125, {"arm": 74}), (2.4, A20, -125, {"nod": -5}), (3.4, A20, -125, {"nod": 4, "brow": -.4, "lean": 0})])]
put("20", 4, o, L + [pt((-1.4, -15.0, 4.9), .025, None, WARM)] + flare(1.5, (-.55, -14.3, 4.5), .045), [(0, (-.95, -14.75, 4.25), (-.42, -14.1, 4.0), 46), (.7, (-.95, -14.78, 4.28), (-.43, -14.1, 4.05), 46), (1.7, (-.75, -15.0, 4.5), h20, 54), (4, (-.75, -14.9, 4.5), h20, 62)], shake=.006)
o, L = hall(crowd(laugh(4), skip=near(4) + [N0], sec=4) + [nb(4), wt(0, [(0, {"head": 50, "brow": .8, "arm": 30, "elbow": 95}), (1.2, {"brow": .3}), (2.6, {"arm": 22, "elbow": 122}), (4, {"arm": 15, "elbow": 100, "eyes": -.6})], held=GUN([0, 2.5]))], SEATS + [N0], sec=4, proj=0.0)
c21 = [cw[0] - .1, cw[1] - .15, cw[2] - .05]; l21 = (hw[0] - .03, hw[1], hw[2] - .2)
put("21", 4, o, L + flick((hw[0] - 1.0, hw[1] - .7, hw[2] + .6), .035, 4), [(0, c21, l21, 50), (4, c21, l21, 50)])

# ---------- the misreading
TURN = {"crouch": 1, "head": 75, "nod": 22, "brow": 1.3}
hm = headpos(mf, 60, 1, 0, 1.66)
o, L = hall(crowd(laugh(5), skip=SEATS + CLEAR, sec=5) + [act("Mila", MIL, [(0, mf, 60, TURN), (1.9, mf, 60), (2.6, mf, 60, {"arm": 60, "elbow": 110}), (3.3, mf, 60, {"arm": 60, "elbow": 30}), (4.2, mf, 60, {"arm": 10, "elbow": 20})], scarf=[0, 2.8])], SEATS, sec=5, proj=0.0)
sc = [(2.8, [hm[0] - .18, hm[1] - .18, hm[2] - .2]), (3.4, [hm[0] - .42, hm[1] - .1, hm[2] - .16]), (3.9, [hm[0] - .42, hm[1] - .1, hm[2] - .2]), (4.7, [hm[0] - .36, hm[1] - .12, hm[2] - .5])]
# cloth, not a bar: a knot in the fist and thin folds below it, each a little later than the one above
for n, (dx, dy, dz, size) in enumerate([(0, 0, .1, [.07, .06, .06]), (.012, .0, .03, [.085, .018, .1]), (-.018, .014, -.05, [.075, .014, .1]), (.016, -.01, -.13, [.085, .012, .1]), (-.01, .012, -.205, [.06, .01, .08]), (.05, .02, -.02, [.045, .012, .2])]):
    lag = .07 * n
    o += [mv(f"sc{n}", size, RED, [(2.8, [sc[0][1][0] + dx, sc[0][1][1] + dy, sc[0][1][2] + dz])] + [(t + lag, [p[0] + dx, p[1] + dy, p[2] + dz]) for t, p in sc[1:]], glow=.3, show=[2.8, None])]
put("22", 5, o, L + flick((hm[0] - .9, hm[1] - 1.1, hm[2] + .5), .035, 5), [(0, (hm[0] - 1.35, hm[1] - 1.25, hm[2] + .25), hm, 46), (2.4, (hm[0] - 1.05, hm[1] - .98, hm[2] + .22), hm, 60), (4.2, (hm[0] - 1.1, hm[1] - 1.0, hm[2] + .1), (hm[0] - .1, hm[1] - .1, hm[2] - .28), 38), (5, (hm[0] - 1.1, hm[1] - 1.0, hm[2] + .1), (hm[0] - .1, hm[1] - .1, hm[2] - .3), 38)])
SCARF = [box("sc", [ms[0] - .05, ms[1], ms[2] + .5], [.36, .24, .08], RED, glow=.4), box("sc2", [ms[0] - .27, ms[1] - .05, ms[2] + .38], [.05, .12, .24], RED, glow=.4)]
wk = [{"t": r2(j * .5), "pos": [0.1, r2(-2.0 - 7.0 * j / 14), fl(-2.0 - 7.0 * j / 14 + .2)], "facing": 180, "nod": 24, "brow": 1.3, "arm2": 12, "elbow2": 80} for j in range(15)]
o, L = hall(crowd(laugh(7), skip=SEATS + CLEAR, sec=7) + [GS, dict(act("Mila", MIL, [(0, wk[0]["pos"], 180)], held=[BAG]), path=wk), wt(0, [(0, {"head": 40, "brow": .8}), (3.5, {"head": 50}), (5.2, {"head": 72, "nod": 24})])] + four(7, (1, 2, 3)), SEATS, sec=7, proj=0.0)
o += SCARF
put("23", 7, o, L + wl(.06) + [pt((1.2, -2.7, 3.1), .03), pt((.2, -5.0, 4.2), .14), pt((.1, -9.6, 4.3), .12)], [(0, (-.55, -13.1, 4.65), (.3, -2, 2.2), 38), (3.6, (-.5, -12.9, 4.6), (.1, -5.6, 2.7), 36), (4.7, (-.5, -12.7, 4.6), (.3, -6.0, 2.8), 38), (5.9, (-.45, -12.4, 4.55), (hw[0] - .5, hw[1], hw[2]), 62), (7, (-.4, -12.0, 4.5), (hw[0] - .3, hw[1], hw[2]), 70)], shake=.008)

# ---------- both endings: the bullet
M9 = [0, -9.0, 1.76]
o, L = hall(crowd(laugh(4), skip=SEATS + CLEAR, sec=4) + [GS], SEATS, sec=4, proj=0.0)
for k, (x, d) in enumerate([(-.55, 0), (.55, .25), (-.5, .6), (.5, .85)]):
    o.append(act(f"w{k}", WAT, [(d * .3, [x * .7, -1.5 + d * 2, 1.15], 180), (2.1 + d, [x * 1.25, -9.3, 1.76], 180), (3.1 + d, [x * .6, -13.1, 1.76], 180)], show=[0, r2(3.1 + d)]))
    for q in o[-1]["path"]: q["lean"] = 14
o += DOOR + [act("Mila", MIL, [(0, M9, 180, {"head": 25, "brow": 1}), (1.2, M9, 180, {"head": -20}), (2.6, M9, 180, {"head": 0, "nod": 30}), (3.6, M9, 180, {"brow": -1.2})], held=[BAG])]
put("B24", 4, o, L + [pt((.4, -11, 3.9), .07, None, WARM), pt((0, -5, 4.0), .12)], [(0, (.35, -9.9, 2.6), (0, -4, 2.2), 26), (1.2, (.5, -11.4, 2.3), (0, -7, 2.5), 28), (2.2, (.45, -11.6, 2.5), (0, -9, 3.1), 34), (4, (.3, -10.7, 2.85), (0, -9, 3.3), 50)], shake=.01)
AD = [-1.72, -14.45, 2.9]; had = headpos(AD, -90, 0, -6, 1.76)
def door(sec): return [box("jamb", [-2.14, -14.45, 4.0], [.02, 1.1, 2.2], [.5, .4, .3, 1]), box("bdoor", [-2.1, -14.45, 3.95], [.06, .95, 2.1], [.3, .16, .12, 1], keys=[{"t": r2(j * .12), "pos": [-2.1 + (.05 if j % 5 in (0, 2) else 0), -14.45, 3.95]} for j in range(int(sec / .12) + 2)])]
shk = lambda sec, d={}: [(r2(j * .12), [AD[0] + (.05 if j % 5 in (0, 2) else 0), AD[1], AD[2]], -90, {"lean": -8, "head": -20, "brow": -1.2, "arm": 8, **d}) for j in range(int(sec / .12) + 2)]
o, L = room(sec=3, proj=0.0)
o += door(3) + LAMP(0) + [act("Anton", ANTON, shk(3))]
put("B25", 3, o, L + [pt((-.3, -15.2, 5.1), .07, None, WARM)] + flick((-.6, -14.0, 4.6), .02, 3), [(0, (-.5, -15.6, 3.3), (-1.65, -14.5, 3.1), 26), (1.4, (-.75, -15.4, 4.2), (-1.7, -14.45, 4.1), 30), (3, (-.85, -15.15, 4.55), had, 40)], shake=.025)
# the governor, up and turned to the noise
G = [0.75, 3.5, 0.44]; GC, GLEAN = .35, 4
HG = headpos(G, 180, GC, GLEAN, 1.8); EG = [HG[0] - .05, HG[1] - .95, HG[2] + .02]
OM = (1, 0, 1)
def up(i, s, n, ph): return [(0, 0, {"crouch": 1}), (.9 + ph * .5, 0, {}), (1.7 + ph * .6, 0, {"crouch": .4, "head": s * 60})]
o, L = hall(crowd(up, skip=SEATS + [OM, (1, 0, 0), (1, 1, 0), (1, 1, 1), (-1, 0, 0), (-1, 0, 1), (-1, 1, 0)], sec=3) + [act("Gov", GOVR, [(0, gf, 0, {"crouch": 1}), (.4, gf, 0), (1.3, [G[0] + .2, G[1], G[2]], 90, {"crouch": .3}), (2.1, G, 180, {"crouch": GC, "lean": GLEAN, "brow": .6})])], SEATS, sec=3, proj=0.0)
put("B26", 3, o, L + [pt((-.3, 1.2, 2.3), .12, [1.6, None], (1, .9, .78)), pt((.2, 1.5, 2.6), .05), pt((0, 6.2, 1.2), .05, None, COOL)], [(0, (1.3, 7.7, 1.35), (1.2, 3.4, 1.5), 28), (1.5, (.1, 6.4, 1.15), (.95, 3.4, 1.6), 26), (3, (-.55, .9, 1.0), (.8, 3.8, 1.95), 27)])
# bullet line: muzzle -> the governor's face, as it stands before anyone moves
MZ = [.21, -8.28, 3.02]; by = lambda y: [r2(MZ[0] + (HG[0] - MZ[0]) * (y - MZ[1]) / (HG[1] - MZ[1])), y, r2(MZ[2] + (HG[2] - MZ[2]) * (y - MZ[1]) / (HG[1] - MZ[1]))]
def bullet(keys, show=S1):
    P = [(t, by(y)) for t, y in keys]; out = []
    for nme, sz, off, shp, col in [("bb", [.055, .1, .055], 0, "round", [.85, .55, .2, 1]), ("bn", [.055, .075, .055], .087, "nose", [.95, .7, .35, 1]), ("bt", [.012, .5, .012], -.3, "round", [1, .9, .7, .35])]:
        o = mv(nme, sz, col, [(t, [p[0], p[1] + off, p[2]]) for t, p in P], glow=.9 if nme != "bt" else 1.5, linear=True, show=show); o["shape"] = shp; out.append(o)
    return out
aim_ = {"arm": 86, "elbow": 3, "brow": 1.3, "arm2": 14, "elbow2": 75}
half = lambda i, s, n, ph: [(0, 0 if ph < .7 else s * 40, {"crouch": .3 + .25 * ph, "head": s * 55 * (ph > .3)}), (9, 0 if ph < .7 else s * 40, {"crouch": .26 + .25 * ph, "head": s * 60 * (ph > .3)})]
SK = SEATS + [OM]
GV = lambda k=[(0, {})]: act("Gov", GOVR, [(t, G, 180, {"crouch": GC, "lean": GLEAN, "brow": .5, **d}) for t, d in k])
om = feet(OM, 1.66); OMP = [om[0] - .1, om[1] + .05, om[2]]
OMAN = lambda k=[(0, {})]: act("Old", OLD, [(t, OMP, 180, {"crouch": .42, "brow": -1.3, **d}) for t, d in k])
o, L = hall(crowd(half, skip=SK) + [GV(), OMAN(), act("Mila", MIL, [(0, M9, 0, {"arm": 45, "elbow": 10, "brow": 1.3, "arm2": 14, "elbow2": 75}), (.9, M9, 0, aim_), (1.45, M9, 0), (1.55, M9, 0, {"arm": 97}), (2, M9, 0, {"arm": 90})], held=[BAG] + GUN())], SK, sec=2, proj=0.0)
o += bullet([(1.45, -8.28), (2, -7.9)], [1.45, None]) + [box("flash", [MZ[0], MZ[1] + .05, MZ[2]], [.2, .24, .2], [1, .8, .4, 1], glow=8, show=[1.42, 1.6], shape="cylinder")]
ML = [pt((.5, -7.6, 3.9), .03, None, COOL), pt((-.4, -10.2, 4.0), .04, None, WARM)]
put("B27", 2, o, L + ML + [pt((MZ[0], MZ[1] + .1, MZ[2] + .1), .14, [1.42, 1.6], (1, .8, .45)), pt((0, 0, 4), .1)], [(0, (1.5, -8.75, 3.2), (.1, -8.8, 3.15), 34), (.4, (1.35, -9.2, 3.25), (.12, -8.6, 3.1), 32), (1.2, (.62, -9.95, 3.4), (.25, -6, 2.8), 25), (2, (.42, -9.3, 3.22), (.28, -5, 2.75), 24)])
R1 = 4.1; BLT = [pt((.2, 2.2, 3.2), .05, None, COOL), pt((.1, -4.5, 4.2), .1, None, COOL), pt((.1, -1, 3.9), .08, None, COOL)]
glint = lambda keys: []
o, L = hall(crowd(half, skip=SK) + [GV(), OMAN()], SK, sec=3, proj=0.0, r1=R1)
y28 = lambda t: -7.9 + 5.9 * t / 3
o += bullet([(0, y28(0)), (3, y28(3))])
rel = lambda y, dx, dy, dz: [by(y)[0] + dx, y + dy, by(y)[2] + dz]
put("B28", 3, o, L + BLT, [(t, rel(y28(t), *d), rel(y28(t), *e), le) for t, d, e, le in [(0, (.14, -1.35, .16), (0, 2.5, -.2), 24), (.8, (.6, -.75, .1), (0, .5, 0), 24), (1.7, (.72, .12, .05), (-.1, .02, 0), 24), (2.4, (.5, -.45, .08), (0, .3, 0), 24), (3, (.02, -.62, .1), (0, .6, -.02), 24)]])
y29 = lambda t: -2.0 + 3.8 * t / 4
o, L = hall(crowd(half, skip=SK) + [GV(), OMAN(), act("Mila", MIL, [(0, M9, 0, aim_)], held=[BAG] + GUN())], SK, sec=4, proj=0.0, r1=R1)
o += bullet([(0, y29(0)), (4, y29(4))])
rng = random.Random(3)
dust = [box(f"d{j}", [rng.uniform(-.7, .9), rng.uniform(-2.6, 2.6), rng.uniform(1.9, 3.1)], [.012] * 3, [1, .97, .9, 1], glow=1.2) for j in range(90)]
orb = []
for j in range(17):
    t = j * .25; a = math.radians(-90 + 360 * (ease_ := (t / 4))); R = .62 - .1 * math.sin(math.pi * t / 4)
    c = rel(y29(t), R * math.cos(a), R * math.sin(a), .1 + .06 * math.sin(2 * math.pi * t / 4)); orb.append((t, c, rel(y29(t), 0, .04, 0), 24 + 2 * t / 4, 15 * math.sin(math.pi * t / 4)))
put("B29", 4, o + dust, L + BLT + [pt((-.2, -8, 4.1), .06, None, WARM)], orb)
# the face. identical until 2.0 in both cuts
def face(sec, hit):
    o, L = hall(crowd(half, skip=SK) + [GV([(0, {}), (.9, {"brow": .2}), (1.7, {"smile": 1, "brow": 0})] + ([(2.0, {}), (2.35, {"eyesv": 1, "smile": .6}), (2.7, {"smile": -.5, "brow": -1.2})] if hit else [(2.0, {}), (2.1, {"eyes": 0}), (2.6, {"eyes": -1, "tilt": -14, "lean": 4, "smile": 1}), (4, {"smile": .4})])),
                 OMAN([(0, {})] if hit else [(0, {}), (2.0, {}), (2.3, {"crouch": 1}), (4, {})])], SK, sec=sec, proj=0.0, r1=R1)
    end = HG[1] - .13
    o += bullet([(0, 1.8), (2.1, 2.45), (2.98, end)] if hit else [(0, 1.8), (2.1, 2.45), (2.98, end), (3.4, 5.2)])
    put("B30" if hit else "A30", sec, o + dust, L + BLT + [pt((HG[0] - .9, HG[1] - 1.5, HG[2] + .5), .022, None, (1, .9, .78)), pt((OMP[0] + .2, OMP[1] - 1.1, 2.4), .02, None, (1, .9, .78))],
        [(0, rel(1.8, 0.0, -.62, .1), rel(1.8, 0, .04, 0), 26), (.35, rel(1.8, -.28, -.1, .12), (HG[0], HG[1], HG[2]), 34), (1.2, EG, HG, 65), (sec, EG, HG, 65)])
face(3, True); face(4, False)

# ---------- ending B: after
o, L = hall(crowd(lambda i, s, n, ph: [(0, 180, {"nod": 6})], skip=[GOV, MILA]), [], sec=5, proj=0.0)
for b in o:
    if b["name"].startswith("pan") and r2(b["pos"][0]) == gs[0] and abs(b["pos"][1] - gs[1]) < .1: b["rot"] = [0, 0, 0]; b["keys"] = [{"t": 0, "rot": [0, 0, 0]}, {"t": 2.9, "rot": [0, 0, 0]}, {"t": 3.9, "rot": [80, 0, 0]}]
put("B31", 5, o, L + [pt((x, y, z), .1) for x, y, z in [(0, -10, 5), (-3, -5, 4.6), (3, -5, 4.6), (0, 0, 4)]] + [pt((.6, 1.6, 2.6), .05, None, (1, .9, .75))], [(0, P16[0][1], P16[0][2], 28), (1.6, P16[0][1], P16[0][2], 28), (5, (.0, -6.4, 4.5), (gs[0] - .2, gs[1], .95), 62)])
# ---------- ending A: the miss
point = lambda t0, step: lambda i, s, n, ph: [(0, 180, {"head": 0}), (t0 + i * step + ph * .2, 180, {"arm": 1}), (t0 + .5 + i * step + ph * .2, 180, {"arm": 92 + 8 * ph, "elbow": 2})]
hold = lambda i, s, n, ph: [(0, 180, {"arm": 92 + 8 * ph, "elbow": 2})]
hom = headpos(OMP, 180, 1, 0, 1.66)
o, L = hall(crowd(half, skip=SK) + [act("Gov", GOVR, [(0, G, 180, {"crouch": .3, "brow": .5, "tilt": -8}), (.9, G, 300, {"crouch": 0, "head": 15, "nod": -22, "brow": 1.4, "tilt": 0}), (3, G, 300)]), OMAN([(0, {"crouch": 1, "nod": 12}), (1.1, {"lean": -12}), (1.7, {"lean": -12, "arm": 1}), (2.2, {"arm": 98, "elbow": 2, "lean": 0})])], SK, sec=3, proj=0.0)
hg2 = headpos(G, 300, 0, 0, 1.8)
put("A31", 3, o, L + [pt((.4, 2.6, 2.8), .05, None, (1, .9, .78)), pt((1.0, 3.4, 2.5), .03, None, (1, .9, .78)), pt((.1, 3.9, 2.3), .07, [1.1, None], (1, .9, .78))], [(0, (2.0, 4.6, 1.5), hg2, 38), (.9, (2.0, 4.65, 1.5), hg2, 40), (1.6, (-.15, 3.7, 1.75), (hom[0], hom[1], hom[2] - .1), 42), (2.2, (-.15, 3.65, 1.75), (hom[0], hom[1], hom[2] - .12), 42), (3, (.35, 3.2, 1.9), (.1, -7, 2.9), 32)])
o, L = hall(crowd(point(.2, .25), skip=SK) + [act("Gov", GOVR, [(0, G, 180, {})]), act("Mila", MIL, [(0, M9, 0, {**aim_, "arm": 60}), (1.5, M9, 0, {"arm": 25})], held=[BAG] + GUN())], SK, sec=4, proj=0.0)
put("A32", 4, o, L + ML + [pt((0, -5.5, 4.2), .12), pt((-3, -4, 4.2), .1), pt((3, -4, 4.2), .1), pt((0, 0, 3.8), .12)], [(0, (.22, -10.0, 3.45), (.05, -6, 2.9), 44), (.8, (.22, -10.1, 3.5), (.05, -6, 2.9), 42), (4, (0, -11.9, 4.4), (0, -4.5, 2.2), 28)])
WB = [.42, -9.5, 1.76]; h9 = headpos(M9, 0, 0, 0, 1.66)
o, L = hall([act("Mila", MIL, [(0, M9, 0, {"arm": 25, "elbow": 4, "brow": 1.3}), (1.1, M9, 0, {"arm": 88}), (1.7, M9, 0), (2.2, M9, 0, {"arm": 28, "brow": -1}), (3, M9, 0, {"head": 25})], held=[BAG] + GUN()), act("w0", WAT, [(0, [.5, -10.9, 1.76], 0, {"brow": 1, "arm2": 10}), (1.1, WB, 5, {"arm2": 50}), (1.6, WB, 8, {"arm2": 84, "elbow2": 2}), (1.75, WB, 8), (2.2, WB, 8, {"arm2": 30}), (3, WB, 8)])], [], sec=3, proj=0.0)
put("A33", 3, o, L + [pt((-.6, -7.3, 4.0), .06, None, COOL), pt((.9, -8.0, 3.2), .03, None, COOL), pt((-.5, -11, 4.2), .04, None, WARM)], [(0, (.55, -7.15, 2.6), (.1, -9, 2.9), 30), (1.1, (.6, -7.1, 3.2), (.15, -9, 3.15), 36), (1.5, (.62, -7.2, 3.3), (.28, -9.2, 3.25), 44), (1.8, (.62, -7.2, 3.3), (.28, -9.2, 3.25), 44), (2.3, (.55, -7.3, 2.9), (.2, -9, 3.05), 38), (3, (.5, -7.4, 2.95), (.12, -9, 3.12), 44)], shake=.01)
A34 = [-.75, -13.75, 2.9]
o, L = hall([act("Mila", MIL, [(0, M9, 180, {"nod": 10, "brow": -1}), (1.2, M9, 180, {"nod": 32}), (4, M9, 180)], held=[]), act("w0", WAT, [(0, [.5, -8.85, 1.76], 180, {"arm": 22, "brow": .8})]), act("w1", WAT, [(0, [-.5, -8.85, 1.76], 180, {"arm2": 22, "brow": .8})]), act("Anton", ANTON, [(0, A34, 5, {"nod": -22, "brow": -1.3})])], [], sec=4, proj=0.0)
ha4 = headpos(A34, 0, 0, 0, 1.76)
put("A34", 4, o, L + [pt((.5, -10.3, 3.7), .035, None, (1, .9, .78)), pt((-.7, -12.6, 5.2), .06, None, WARM), pt((-1.2, -14.8, 5.2), .08, None, WARM)], [(0, (.95, -10.2, 2.75), (0, -9, 3.3), 40), (1.2, (.95, -10.2, 2.8), (0, -9, 3.32), 42), (2.4, (.5, -8.8, 3.75), (-.4, -12.5, 4.3), 38), (4, (.2, -9.6, 3.95), ha4, 95)])
A35 = [-1.2, -13.95, 2.9]; A36 = [-.92, -13.95, 2.9]; h35 = headpos(A35, 0, 0, 0, 1.76)
o, L = room(sec=3, proj=0.0, lit=[[0, 2.6]])
OUT = [0, 2.6]
for l in L: l["show"] = OUT
o += door(3) + [dict(b, show=OUT) for b in LAMP(0)] + [box("thread", [P2 - .37, -14.28, 4.3], [.014, .03, .62], FILM, rot=[25, 0, 0], show=[0, 2.45]), act("Anton", ANTON, [(0, A35, -20, {"arm2": 60, "brow": -1.3, "nod": -18}), (1.3, A35, -20), (1.7, A35, -80, {"nod": -4, "arm2": 10, "brow": 0}), (2.1, A36, -118, {"arm": 60, "elbow": 5}), (2.35, A36, -118, {"arm": 86}), (2.6, A36, -118, {"arm": 60})])]
put("A35", 3, o, L + [pt((-.6, -13.0, 4.9), .03, OUT, COOL), pt((-.9, -15.1, 5.0), .05, OUT, WARM)], [(0, (-.6, -12.65, 4.45), h35, 44), (1.3, (-.7, -12.9, 4.5), h35, 54), (1.75, (-.7, -12.9, 4.5), (h35[0] + .1, h35[1], h35[2]), 50), (2.2, (-1.0, -13.05, 4.6), (-.42, -14.2, 4.3), 40), (3, (-1.0, -13.05, 4.6), (-.42, -14.2, 4.3), 40)], shake=.008, amb=0)
json.dump(SEC, open("scenes3/seconds.json", "w"))
sh = [f"{i:02d}" for i in range(1, 24)] + [f"B{i}" for i in range(24, 30)]
print("shots", len(SEC), "A", sum(SEC[k] for k in sh + ["A30", "A31", "A32", "A33", "A34", "A35"]) + 5, "B", sum(SEC[k] for k in sh + ["B30", "B31"]) + 1)
