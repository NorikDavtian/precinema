"""Endings C (the general dies) and D (the general escapes). Shared S24 to S32, then C33 to C39 or D33 to D39."""
exec(open("make3.py").read()); exec(open("gun.py").read())
base_put = put
def put(id_, sec, o, L, path, ex=2.4, **k):
    base_put(id_, sec, o, L, path, **k); p = f"scenes3/{id_}.json"; d = json.load(open(p)); d["lights"]["exposure"] = ex; json.dump(d, open(p, "w"))
AG = [-.60, -14.40, 2.9]                                  # Anton at the crank
def cranker(sec, ang, ts, extra=(), end=None, **kw):
    """Anton turning the crank; end = [(t, {...})] after he lets go at end[0][0]."""
    stop = end[0][0] if end else sec + 1; base = {"lean": 6, "brow": 1.2, "arm2": 60, "elbow2": 20}
    ks = [(t, AG, 0, {**base, "arm": 62 + 10 * math.cos(math.radians(ang(t))), "elbow": 26 - 14 * math.sin(math.radians(ang(t)))}) for t in ts[::2] if t < stop]
    for t, d in extra:
        for i, k in enumerate(ks):
            if k[0] >= t: ks[i] = (*k[:3], {**k[3], **d})
    return act("Anton", ANTON, ks + [(t, AG, 0, d) for t, d in (end or [])], **kw)
front = lambda t, r: [r.uniform(-5, 5), r.uniform(4.6, 6.4), r.uniform(.6, 1.1)]
BLG = [pt((-1.2, -14.9, 4.9), .07, None, WARM), pt((-.3, -15.6, 5.2), .06, None, WARM)]
WIN = [pt((-.9, -14.6, 4.9), .1, None, WARM)]
FILLH = [pt((0, -5.5, 4.2), .12), pt((-3, -2, 4.0), .1), pt((3, -2, 4.0), .1)]
def duck(i, s, n, ph): return [(0, 0, {"crouch": 1, "lean": 52, "nod": -10}), (9, 0, {})]
def down(i, s, n, ph): return [(0, 0, {"crouch": 1, "lean": 74}), (9, 0, {})]
def offs(i, s, n, ph): return down(i, s, n, ph)
CIV = range(2, 9)
def fold(objs, when):
    """seat pans fold up as their officer falls: when(x, y) -> time or None"""
    for b in objs:
        if b["name"].startswith("pan") and b.get("rot") == [0, 0, 0]:
            t = when(b["pos"][0], b["pos"][1])
            if t is not None: b["keys"] = [{"t": 0, "rot": [0, 0, 0]}, {"t": t, "rot": [0, 0, 0]}, {"t": t + .45, "rot": [80, 0, 0]}]
EXITS = lambda show=S1: [box(f"exit{s}", [s * 7.2, 13.24, 1.1], [1.1, .06, 2.2], [1, .9, .72, 1], glow=1.4, show=show) for s in (-1, 1)]

# S24 the watcher takes her arm; the bag drops and the pistol slides into the light
o, L = hall(crowd(laugh(3), skip=SEATS + CLEAR, rows=range(6, 9), sec=3), SEATS, sec=3, proj=0.0)
o += [act("Mila", MIL, [(0, M9, 180, {"nod": 22, "brow": 1.2, "arm2": 12, "elbow2": 60}), (.7, M9, 180), (1.0, M9, 200, {"arm2": 20, "elbow2": 5, "nod": 0, "brow": -1, "head": 30}), (3, M9, 205)]),
      act("w0", WAT, [(0, [.55, -7.6, 1.76], 180, {"arm": 30}), (.75, [.45, -8.5, 1.76], 160, {"arm": 70, "elbow": 5, "brow": 1}), (3, [.45, -8.5, 1.76], 160)])]
o += [mv("bag", [.12, .3, .22], [.22, .1, .07, 1], [(0, [-.27, -9.16, 2.5]), (.95, [-.27, -9.16, 2.5]), (1.3, [-.34, -9.5, 1.88]), (3, [-.34, -9.5, 1.88])]),
      mv("gunb", [.05, .24, .06], [.5, .51, .56, 1], [(1.3, [-.3, -9.55, 1.82]), (2.0, [.06, -10.15, 1.8]), (3, [.1, -10.2, 1.8])], show=[1.3, None]), mv("gung", [.05, .07, .14], [.2, .2, .22, 1], [(1.3, [-.3, -9.46, 1.81]), (2.0, [.06, -10.06, 1.79]), (3, [.1, -10.11, 1.79])], show=[1.3, None])]
put("S24", 3, o, L + ML + [pt((.1, -10.9, 3.0), .2, [1.0, None], COOL), pt((.2, -11.0, 3.6), .08, None, COOL)], [(0, (.3, -11.3, 3.1), (0, -9, 3.05), 36), (.9, (.3, -11.3, 3.0), (0, -9, 2.9), 36), (1.7, (.25, -11.4, 2.5), (0, -9.8, 1.9), 34), (3, (.22, -11.3, 2.35), (.08, -10.1, 1.82), 42)], shake=.01)

# S25 the canvas comes off
g, *_ = crank_gun(3, ()); CV = [.36, .33, .25, 1]
for b in g: b["show"] = [1.35, None]
o, L = room(sec=3, proj=0.0)
o += g + [mv("canvas", [.5, 1.1, .5], CV, [(0, [GX, GY - .75, 3.98]), (1.0, [GX, GY + .1, 3.98]), (1.35, [GX, GY + .1, 3.98]), (1.8, [GX + .1, GY - .7, 3.9]), (2.3, [GX + .25, GY - 1.4, 3.2]), (3, [GX + .25, GY - 1.45, 3.0])]),
          mv("canvas2", [.6, .8, .9], CV, [(0, [GX, GY - .85, 3.45]), (1.0, [GX, GY, 3.45]), (1.35, [GX, GY, 3.45]), (1.8, [GX + .1, GY - .9, 3.4]), (2.3, [GX + .25, GY - 1.5, 3.1]), (3, [GX + .25, GY - 1.5, 3.0])]),
          act("Anton", ANTON, [(0, [-.95, -15.25, 2.9], 0, {"arm": 60, "arm2": 60, "lean": 16, "brow": 1}), (1.0, [-.85, -14.5, 2.9], 0), (1.3, [-.7, -14.5, 2.9], 10, {"arm2": 80, "arm": 80, "lean": 12}), (1.9, [-.5, -14.75, 2.9], 20, {"arm": 30, "arm2": 30, "lean": -8}), (3, AG, 0, {"arm": 20, "lean": 0, "nod": -8})])]
put("S25", 3, o, L + BLG, [(0, (-1.95, -14.9, 4.75), (-1.0, -13.9, 3.9), 30), (1.3, (-1.95, -14.9, 4.75), (-.95, -13.7, 3.95), 30), (3, (-1.9, -15.75, 4.95), (-.8, -13.6, 4.05), 28)], ex=5, shake=.012)

# S26 reel to crank
g, grip, ang, ts = crank_gun(2, ((1.35, None),)); G0 = grip(0)
o, L = room(sec=2, proj=0.0)
o += g + [act("Anton", ANTON, [(0, [-.7, -15.6, 2.9], 0, {"arm": 15, "elbow": 20, "arm2": 30, "elbow2": 20, "lean": 4, "brow": 1}), (.45, [-.7, -15.5, 2.9], 0), (1.1, AG, 0, {"arm": 70, "elbow": 22, "arm2": 60, "lean": 6})] + [(t, AG, 0, {"arm": 62 + 10 * math.cos(math.radians(ang(t))), "elbow": 26 - 14 * math.sin(math.radians(ang(t)))}) for t in ts if t > 1.3])]
put("S26", 2, o, L + BLG + [pt((-1.4, -14.6, 4.7), .03, None, WARM)], [(0, (-1.4, -14.5, 4.75), (-.36, -14.45, 4.67), 38), (.45, (-1.4, -14.5, 4.75), (-.4, -14.42, 4.62), 38), (1.1, (-1.2, -14.85, 4.75), tuple(G0), 40), (2, (-1.2, -14.8, 4.7), tuple(G0), 46)], ex=5)

# S27 laughing faces, then the window flashes over them
f27 = ((1.3, None),); g, _, ang, ts = crank_gun(3, f27); fx, fl27 = fire_fx(3, f27, front)
o, L = hall(crowd(laugh(3), skip=[MILA, GOV], rows=range(4, 9), sec=3) + [cranker(3, ang, ts)], [GOV, MILA], sec=3, proj=0.0)
put("S27", 3, o + g + fx, L + fl27 + WIN + FILLH + [pt((-1.0, -11.8, 4.4), .25, [1.35, None], (1, .78, .42))], [(0, (-.5, .6, 2.35), (-1.6, -3.5, 2.3), 34), (1.0, (-.5, .4, 2.5), (-1.6, -4.2, 2.6), 34), (1.9, (-.45, -.6, 3.2), (-.9, -13.4, 4.15), 48), (3, (-.45, -1.4, 3.5), (-.95, -13.4, 4.15), 70)], shake=.006)

# S28 along the front row
tx = lambda x: .25 + (x + 5.2) / 10.4 * 2.1
def fall(i, s, n, ph):
    x = seat(s, n, i)[0]; t = tx(x) + ph * .12 + i * .08
    return [(0, 0, {"crouch": 1, "head": 0}), (max(.02, t - .25), 0, {"head": -35}), (t, 0, {"lean": -6}), (t + .4, 0, {"lean": 78, "crouch": 1.15}), (9, 0, {})]
P = crowd(fall, skip=[GOV], rows=range(0, 2), sec=3) + crowd(lambda i, s, n, ph: [(0, 0, {"crouch": 1}), (tx(seat(s, n, i)[0]) * .8, 0, {}), (tx(seat(s, n, i)[0]) * .8 + .4, 0, {"lean": 60})], skip=[MILA, GOV], rows=range(2, 5), sec=3)
o, L = hall(P + [act("Gov", GOVR, [(0, gf, 0, {"crouch": 1}), (1.3, gf, 0, {"head": -40, "brow": -1}), (1.7, gf, 0, {"crouch": .8, "lean": 40}), (3, gf, 0)])], [GOV], sec=3, proj=0.0)
fold(o, lambda x, y: tx(x) + .35 if y > 4 else None)
swp = lambda t, r: [(t - .25) / 2.1 * 10.4 - 5.2 + r.uniform(-.4, .4), r.uniform(4.6, 6.3), r.uniform(.7, 1.2)]
fx, _ = fire_fx(3, ((.1, 2.6),), swp, shells=False)
for q in [p for p in P if p["name"][-1] == "0"]:            # hats tumble
    h0 = headpos(q["pos"], 0, 1, 0, 1.75); t = next(k["t"] for k in q["path"] if k.get("lean") == -6)
    o.append(dict(mv("cap" + q["name"], [.26, .26, .08], [.16, .17, .19, 1], [(t, [h0[0], h0[1], h0[2] + .16]), (t + .2, [h0[0] + .1, h0[1] + .25, h0[2] + .36]), (t + .75, [h0[0] + .25, h0[1] + .75, .1])], show=[r2(t), None]), shape="cylinder"))
put("S28", 3, o + fx, L + FILLH + [pt((x, 8.6, 2.2), .1, None, COOL) for x in (-4, 0, 4)], [(0, (-5.4, 9.2, 1.75), (-4.4, 5.5, 1.1), 28), (.3, (-5.0, 9.2, 1.75), (-3.9, 5.5, 1.1), 28), (2.4, (4.2, 9.2, 1.75), (4.6, 5.5, 1.1), 28), (3, (4.7, 9.4, 1.7), (4.4, 5.3, 1.05), 28)], shake=.014)

# S29 the civilians run; stray shots tear the screen
def runners(sec, rows=CIV, seed=3, t0=0.0, skip=()):
    rng = random.Random(seed); out = []
    for i in rows:
        for s in (-1, 1):
            for n in range(6):
                if rng.random() < .22 or (s, n, i) in skip: continue
                x, y, z = feet((s, n, i), 1.7); t = t0 + rng.uniform(0, .7); X = s * rng.uniform(6.2, 7.3); v = rng.uniform(4, 5.2)
                ks = [(0, [x, y, z], 0, {"crouch": .5, "lean": 30}), (max(.01, t), [x, y, z], None, {"crouch": 0, "lean": 24})]; q = [x, y, z]; T = max(.02, t)
                for p in ([X, y, z], [s * 7.1, 9, 0], [s * 7.2, 13.0, 0]):
                    n_ = max(1, int(abs(p[1] - q[1]) / 1.6))
                    for m_ in range(1, n_ + 1):
                        w = [q[0] + (p[0] - q[0]) * m_ / n_, q[1] + (p[1] - q[1]) * m_ / n_, 0]; w[2] = fl(w[1]); last = ks[-1][1]; T += max(.05, math.dist(w[:2], last[:2]) / v); ks.append((T, w, None))
                    q = p
                out.append(act(f"r{s}{n}{i}", dict(height=1.68, color=rng.choice([[.42, .27, .26], [.26, .32, .42], [.28, .38, .31], [.45, .37, .2], [.35, .27, .42]]) + [1], skin=[.66, .52, .42], hair=rng.choice(["short", "long", "bun"]), hair_color=[.24, .15, .1]), ks, show=[0, r2(T)]))
    return out
o, L = hall(crowd(down, skip=[GOV], rows=range(0, 2), sec=3) + runners(3, skip=SEATS), [], sec=3, proj=0.0)
hs = lambda t, r: [r.uniform(-4.8, 4.8), 13.0, r.uniform(2.3, 6)] if r.random() < .6 else front(t, r)
fx, fl29 = fire_fx(3, ((0, 1.7),), hs, shells=False)
put("S29", 3, o + ebox()[0] + EXITS() + fx + holes(12, .15, 1.8), L + FILLH + fl29 + [pt((s * 6.8, 10, 2.6), .2, None, WARM) for s in (-1, 1)], [(0, (-.5, -11.2, 5.2), (0, 6, 1.6), 26), (3, (-.45, -12.9, 4.7), (0, 6, 1.8), 25)], shake=.008)

# S30 she sees who her father is
o, L = hall(crowd(down, rows=range(7, 9), skip=CLEAR, sec=3), [], sec=3, proj=0.0)
put("S30", 3, o + [act("Mila", MIL, [(0, M9, 180, {"nod": 4, "brow": 1.3, "arm": 25, "elbow": 40}), (.8, M9, 180, {"nod": 30}), (2.0, M9, 180, {"brow": -1.1}), (3, M9, 180, {"brow": -1.3, "smile": .25})], held=GUN())],
    L + [pt((.55, -10.6, 3.9), .2, None, WARM)] + [pt((-.6, -11.5, 4.6), .12, [r2(a), r2(a + .08)], (1, .78, .42)) for a in (.1, .32, .5, .78, 1.0)], [(0, (.38, -11.1, 2.75), (0, -9, 3.2), 42), (3, (.26, -10.5, 2.9), (0, -9, 3.28), 62)])

# S31 she covers him
MG = [.42, 2.25, fl(2.25)]; run = [(0, [0, -6.5, fl(-6.5)], 0, {"arm": 30, "elbow": 60, "lean": 12})] + [(.2 + j * .17, [.42 * j / 14, -6.5 + 8.75 * j / 14, fl(-6.5 + 8.75 * j / 14)], 0) for j in range(1, 15)]
GUP = [(0, gf, 0, {"crouch": 1, "lean": 45}), (1.4, gf, 0), (2.6, G, 180, {"crouch": GC, "lean": GLEAN, "brow": -.4})]
def wrise(t0, sec, tgt, which=(1, 2, 3), start=1.0):
    out = []
    for k in which:
        q = feet(W[k], 1.8); f = math.degrees(math.atan2(-(tgt[0] - q[0]), tgt[1] - q[1]))
        out.append(act(f"w{k}", WAT, [(0, q, f * .3, {"crouch": start, "brow": 1}), (t0 + k * .1, q, f * .3), (t0 + .6 + k * .1, q, f, {"crouch": 0}), (t0 + 1.0 + k * .1, q, f, {"arm": 86, "elbow": 3}), (max(sec, t0 + 1.5), q, f)], held=GUN([t0 + .5, None])))
    return out
g, grip, ang, ts = crank_gun(4, ((0, .9),)); fx, fl31 = fire_fx(4, ((0, .9),), front)
o, L = hall(crowd(down, rows=range(0, 2), skip=[GOV], sec=4) + [act("Mila", MIL, run + [(2.9, MG, 0, {"lean": 0, "arm": 70, "elbow": 10}), (3.2, MG, 0, {"arm": 86, "elbow": 3}), (4, MG, 0)], held=GUN()), act("Gov", GOVR, GUP)] + wrise(2.3, 4, MG), [], sec=4, proj=0.0)
put("S31", 4, o + g + fx + holes(12), L + fl31 + BLG + FILLH + [pt((.2, .6, 3.2), .12, None, COOL)], [(0, (-1.15, -15.35, 4.75), (-.75, -8, 3.2), 26), (1.0, (-1.12, -15.1, 4.72), (-.4, -3, 2.5), 28), (2.8, (-.75, -12.9, 4.6), (.35, 2.2, 1.9), 60), (4, (-.7, -12.6, 4.55), (.5, 2.5, 1.75), 100)], ex=2.2)

# S32 the hand stops. his eyes go to the film
hA = headpos(AG, 0, 0, 6, 1.76)
def choice(sec, fire, extra=(), end=None):
    g, grip, ang, ts = crank_gun(sec, fire); fx, fl_ = fire_fx(sec, fire, front, tracers=False)
    o, L = room(sec=sec, proj=0.0); return o + g + fx + [cranker(sec, ang, ts, extra, end)], L + BLG + fl_ + [pt((-1.5, -14.0, 4.9), .04, None, COOL)], grip
o, L, grip = choice(3, ((0, .55),), [(1.4, {"brow": -1.1, "nod": 0}), (1.9, {"head": -28, "eyes": .9})])
put("S32", 3, o, L, [(0, (-1.25, -14.75, 4.78), tuple(grip(9)), 44), (.8, (-1.25, -14.75, 4.78), tuple(grip(9)), 44), (1.25, (-1.6, -13.75, 4.72), (hA[0] - .05, hA[1], hA[2] - .05), 34), (1.7, (-.95, -13.05, 4.62), hA, 42), (3, (-.9, -13.08, 4.62), hA, 52)], ex=2.3)

# ---------- C: the general dies
o, L, grip = choice(3, ((.9, None),), [(0, {"brow": 1.3})])
put("C33", 3, o, L, [(0, (-1.25, -14.75, 4.78), tuple(grip(0)), 44), (3, (-1.25, -14.75, 4.78), tuple(grip(0)), 44)], ex=5)
o, L = hall(crowd(down, rows=range(0, 2), skip=[GOV, OM], sec=4) + [act("Gov", GOVR, [(0, G, 180, {"crouch": GC, "lean": GLEAN, "brow": .4}), (.5, G, 180, {"smile": .9, "brow": 0}), (1.7, G, 180, {"eyesv": 1}), (2.0, G, 180, {"smile": -.5, "brow": -1.2}), (2.3, [G[0], G[1], G[2] - .7], 180, {"crouch": 1, "lean": -30}), (2.5, [G[0], G[1], G[2] - 1.5], 180)], show=[0, 2.5])], [], sec=4, proj=0.0)
o += [dict(box("hat", [HG[0], HG[1] - .1, HG[2] + .5], [.28, .28, .09], [.16, .17, .19, 1], keys=[{"t": t, "pos": [HG[0] + dx, HG[1] - .1, r2(HG[2] + dz)], "rot": [a, b, 0]} for t, dx, dz, a, b in [(2.45, -.05, .5, 0, 0), (2.95, .03, .1, 60, 30), (3.4, .08, -.6, 150, 60)]], show=[2.45, 3.4]), shape="cylinder")] + holes(12)
F, FL = flames(4, .15, t0=2.8, grow=.5); E, EL = ebox(2.4); o += F + E
put("C34", 4, o, L + FL + EL + BLT + [pt((HG[0] - .9, HG[1] - 1.5, HG[2] + .5), .022, None, (1, .9, .78))] + [pt((HG[0], HG[1] - 2, HG[2] + .8), .1, [a, a + .07], (1, .8, .5)) for a in (1.8, 1.96, 2.12, 2.28, 2.44)], [(0, EG, HG, 65), (4, EG, HG, 65)])

hM = headpos(MG, 180, 0, 0, 1.66); F, FL = flames(4, .4, grow=.6)
E35 = [hM[0] - .1, hM[1] - 1.7, hM[2] + .1]
rr = random.Random(9); X = []
for j in range(16):
    t = 1.3 + j * .14; y = rr.uniform(3.2, 7); z = rr.uniform(1.9, 3.1); s = rr.choice((-1, 1)); X.append(mv(f"xf{j}", [2.2, .03, .03], [1, .85, .5, 1], [(t, [-s * 6, y, z]), (t + .16, [s * 6, y, z + .3])], glow=2, linear=True, show=[r2(t), r2(t + .16)]))
o, L = hall(crowd(down, rows=range(0, 2), sec=4) + [act("Mila", MIL, [(0, MG, 0, {"arm": 60, "elbow": 10}), (.8, MG, 180, {"arm": 20, "brow": -.8}), (1.6, MG, 180, {"nod": 14}), (2.3, MG, 180, {"smile": 1, "brow": -.3}), (4, MG, 180)], held=GUN())], [], sec=4, proj=0.0)
o += holes(18) + F + X + [box("white", [E35[0] + .05, E35[1] + .5, E35[2]], [3, .02, 2], [1, 1, 1, 1], glow=1.4, show=[3.45, None])]
put("C35", 4, o, L + FL + [pt((hM[0] - .6, hM[1] - 1.6, hM[2] + .7), .16, None, WARM)] + [pt((hM[0] + rr.choice((-1.2, 1.2)), hM[1] - .8, hM[2] + .5), .1, [r2(1.3 + j * .28), r2(1.37 + j * .28)], (1, .85, .6)) for j in range(8)], [(0, (hM[0] - .25, hM[1] - 2.1, hM[2] - .75), (hM[0], hM[1], hM[2] - .55), 34), (2.0, (E35[0], E35[1], E35[2]), (hM[0], hM[1], hM[2]), 40), (4, (E35[0], E35[1] + .1, E35[2]), (hM[0], hM[1], hM[2]), 44)])

o, L, grip = choice(3, ((0, .25),), end=[(.8, {"arm": 66, "elbow": 22, "brow": -1.3, "lean": 4}), (1.3, {"arm": 40, "elbow": 20, "arm2": 20}), (1.9, {"arm": 6, "arm2": 4, "nod": -14, "lean": 0}), (3, {})])
q = o[-1]["path"]; q[-2]["pos"] = [-.75, -15.2, 2.9]; q[-1]["pos"] = [-.75, -15.7, 2.9]; q[-1]["nod"] = -25
put("C36", 3, o, L, [(0, (-1.25, -14.75, 4.78), tuple(grip(9)), 44), (.9, (-1.25, -14.75, 4.78), tuple(grip(9)), 42), (2.2, (-1.35, -14.4, 4.75), (-.36, -14.43, 4.6), 38), (3, (-1.1, -14.42, 4.72), (-.36, -14.44, 4.65), 42)], ex=5)

sf = [ms[0] - .05, ms[1], ms[2]]; AF = fl(sf[1])
o, L = hall(crowd(down, rows=range(0, 2), sec=4), [MILA], sec=4, proj=0.0)
for b in o:
    if b["name"].startswith("pan") and r2(b["pos"][0]) == ms[0] and abs(b["pos"][1] - ms[1]) < .1: b["rot"] = [0, 0, 0]; b["keys"] = [{"t": 0, "rot": [0, 0, 0]}, {"t": .6, "rot": [0, 0, 0]}, {"t": 1.2, "rot": [80, 0, 0]}]
for n, (dx, dz, sz, lag) in enumerate([(0, .56, [.34, .2, .05], 0), (-.17, .5, [.05, .16, .18], .05), (.13, .55, [.16, .1, .06], .09)]):
    o.append(mv(f"sc{n}", sz, RED, [(0, [sf[0] + dx, sf[1], sf[2] + dz]), (.65 + lag, [sf[0] + dx, sf[1], sf[2] + dz]), (1.2 + lag, [sf[0] - .35 + dx, sf[1] + .05, sf[2] + .45]), (2.1 + lag, [.3 + dx, sf[1] + .12, AF + .04 + .02 * n]), (4, [.3 + dx, sf[1] + .12, AF + .04 + .02 * n])], glow=.45))
F, FL = flames(4, .5, grow=.7)
put("C37", 4, o + holes(18) + F, L + FL + flick((.2, sf[1] - .8, 3.2), .05, 2) + [pt((.2, sf[1] - .8, 3.2), .12, [2.2, None], (1, 1, 1))], [(0, (-.95, sf[1] - 1.5, 2.6), (sf[0], sf[1], sf[2] + .5), 36), (.9, (-.95, sf[1] - 1.5, 2.6), (sf[0], sf[1], sf[2] + .5), 36), (2.2, (-.55, sf[1] - 1.35, 1.75), (.25, sf[1] + .1, AF + .05), 36), (4, (-.5, sf[1] - 1.3, 1.6), (.25, sf[1] + .3, AF + .12), 36)])

AE = [0, 3.0, fl(3.0)]
o, L = hall([act("Anton", ANTON, [(0, AE, 0, {"nod": -18, "arm": 4}), (1.5, AE, 0, {"nod": 12}), (4, AE, 0)], held=[dict(hand="r", size=[.07, .05, .5], pos=[0, 0, -.52], color=RED), dict(hand="r", size=[.14, .05, .16], pos=[.03, 0, -.36], color=RED)])], [], sec=4, proj=0.0)
F, FL = flames(4, .8, grow=1.0)
put("C38", 4, o + holes(18) + F + fin(0), L + FL, [(0, (0, -.4, 3.0), (0, 13, 3.6), 32), (4, (0, -5.6, 3.6), (0, 13, 3.7), 34)], ex=2)

# C39 after FIN: the reel runs out and there is no dark. The fire takes the whole screen and the camera zooms out up the aisle
REEL = 2.4                                                  # the projector goes out; the hall stays lit
def handover(L):
    """The screen's light gives way to the fire's in steps. Cut off with the projector, it would let the dark in for a moment."""
    out = []
    for l in L: out += [{**l, "power": p, "show": w} for p, w in ((1.0, [0, REEL]), (.75, [REEL, 2.9]), (.5, [2.9, 3.4]), (.25, [3.4, 3.9]))] if l["kind"] == "area" else [l]
    return out
o, L = hall([act("Anton", ANTON, [(0, AE, 0, {"nod": 12, "arm": 4}), (6, AE, 0)], held=[dict(hand="r", size=[.07, .05, .5], pos=[0, 0, -.52], color=RED), dict(hand="r", size=[.14, .05, .16], pos=[.03, 0, -.36], color=RED)])], [], sec=6, proj=0.0, lit=[[0, REEL]])
F, _ = flames(6, 1.0); Z, ZL = blaze(6)
put("C39", 6, o + holes(18) + F + fin(0) + Z, handover(L) + ZL, [(0, (0, -5.6, 3.6), (0, 13, 3.7), 34), (6, (0, -12.6, 5.7), (0, 13, 3.5), 28)], ex=2)

# ---------- D: the general escapes
g, grip, ang, ts = crank_gun(3, ()); OUT = [0, 2.0]
o, L = room(sec=3, proj=0.0, lit=[[0, 2.0]])
for l in L: l["show"] = OUT
o += g + [box("thread", [P2 - .37, -14.28, 4.3], [.014, .03, .62], FILM, rot=[25, 0, 0], show=[0, 1.95]), mv("torn", [.014, .03, .5], FILM, [(1.95, [P2 - .45, -14.28, 4.3]), (2.3, [P2 - .75, -14.5, 4.2]), (3, [P2 - .9, -14.6, 3.3])], show=[1.95, None])]
o.append(act("Anton", ANTON, [(0, AG, 0, {"arm": 66, "elbow": 22, "brow": -1.1, "head": -28}), (.6, AG, 0), (1.1, [-.8, -14.45, 2.9], -60, {"arm": 50, "elbow": 10, "head": 0, "brow": -.3}), (1.6, [-.85, -14.45, 2.9], -85, {"arm": 80, "elbow": 6}), (1.95, [-.85, -14.45, 2.9], -85), (2.3, [-.9, -14.5, 2.9], -85, {"arm": 55, "elbow": 40})]))
put("D33", 3, o, L + [dict(l, show=OUT) for l in BLG] + [pt((-1.4, -14.2, 4.9), .05, OUT, WARM), pt((-1.5, -13.4, 4.4), .006, [2.0, None], (.5, .6, 1))], [(0, (-1.25, -14.75, 4.78), tuple(grip(0)), 44), (.6, (-1.25, -14.75, 4.78), tuple(grip(0)), 44), (1.5, (-1.75, -15.2, 4.7), (-.42, -14.28, 4.35), 38), (3, (-1.75, -15.2, 4.7), (-.5, -14.3, 4.3), 40)], ex=5, amb=.004)

NOHAT = {k: v for k, v in GOVR.items() if k != "hat"}; DK = [[99, 100]]
o, L = hall([act("Gov", NOHAT, [(j * .28, [6.6 + .04 * j, 9.4 + .36 * j, 0], 0, {"crouch": .95, "lean": 58 + 8 * (j % 2), "arm": 70 + 25 * (j % 2), "arm2": 95 - 25 * (j % 2), "nod": 20}) for j in range(12)])], [], sec=3, proj=0.0, lit=DK)
o += [box("exitg", [7.2, 13.24, 1.1], [1.1, .06, 2.2], [1, .9, .72, 1], glow=1.4, show=[.4, None]), box("leaf", [7.2, 13.18, 1.1], [1.1, .05, 2.2], [.16, .1, .08, 1], keys=[{"t": 0, "pos": [7.2, 13.18, 1.1]}, {"t": .4, "pos": [7.2, 13.18, 1.1]}, {"t": 1.1, "pos": [8.1, 13.18, 1.1]}])]
put("D34", 3, o, [pt((7.2, 12.4, 1.6), .1, [.5, None], WARM), pt((7.0, 10.6, 1.9), .05, [.8, None], WARM)], [(0, (5.6, 7.9, .35), (7.0, 12, .8), 28), (3, (5.6, 7.9, .35), (7.0, 12, .8), 28)], ex=2.6, amb=.02)

f35 = ((.3, None),); g, grip, ang, ts = crank_gun(4, f35)
fx, fl35 = fire_fx(4, f35, lambda t, r: [r.uniform(-4.5, 4.5), 13.0, r.uniform(2.3, 5)])
o, L = room(sec=4, proj=0.0, lit=DK); F, FL = flames(4, .3, t0=.9, grow=.9); E, EL = ebox(.75); F += E; FL += EL
inc = []
for j in range(9):
    t = 1.5 + j * .27; w = [rr.uniform(-5, 5), rr.uniform(-1, 1), 2.2]; e = [rr.uniform(-1.25, .2), -13.3, rr.uniform(4.3, 4.75)]; dx, dy, dz = [e[i] - w[i] for i in range(3)]
    q = dict(mv(f"in{j}", [.03, 1.2, .03], [1, .85, .5, 1], [(t, w), (t + .2, e)], glow=2, linear=True, show=[r2(t), r2(t + .2)])); R_ = [r2(math.degrees(math.atan2(dz, math.hypot(dx, dy)))), 0, r2(-math.degrees(math.atan2(dx, dy)))]
    for k in q["keys"]: k["rot"] = R_
    inc += [q, box(f"is{j}", [e[0], -13.45, 4.78], [.14, .1, .14], [1, .85, .5, 1], glow=1.4, show=[r2(t + .2), r2(t + .3)])]
put("D35", 4, o + g + fx + inc + holes(18, 0, 2) + F + [cranker(4, ang, ts, [(0, {"brow": .6}), (2.0, {"brow": -.2, "nod": 2})])], fl35 + FL + [pt((-1.4, -14.6, 4.95), .05, None, WARM), pt((-1.2, -13.2, 4.7), .03, [.8, None], (1, .5, .2))], [(0, (-1.5, -14.95, 4.5), (-.2, 13, 2.9), 28), (1.6, (-1.5, -14.8, 4.52), (-.2, 13, 2.9), 32), (2.5, (-1.85, -14.0, 4.6), hA, 34), (4, (-1.75, -13.85, 4.6), hA, 46)], ex=4, amb=.01)

ME = [-7.0, 12.2, 0]; hE = headpos(ME, 180, 0, 0, 1.66); f36 = ((0, 2.5),)
g, _, ang, ts = crank_gun(4, f36); fx, fl36 = fire_fx(4, f36, lambda t, r: [r.uniform(-4, 4), 13, r.uniform(2.3, 5)], shells=False)
o, L = room(sec=4, proj=0.0, lit=DK); F, FL = flames(4, .9)
put("D36", 4, o + g + fx + holes(18) + F + EXITS() + [cranker(4, ang, ts, show=[0, 2.5]), act("Mila", MIL, [(0, [-6.6, 9.6, 0], None, {"lean": 10}), (.9, ME, None, {"lean": 0}), (1.3, ME, 165, {"nod": 10}), (2.6, ME, 165), (3.3, ME, 165, {"nod": -6}), (4, ME, 165)], held=GUN())], fl36 + FL + [pt((-6.4, 12.9, 2.6), .12, None, WARM), pt((-3, -6, 4.5), .12, None, (1, .55, .25)), pt((-.95, -12.9, 4.6), .3, [0, 2.5], (1, .78, .42))], [(0, (-7.75, 13.05, 1.95), (-6.7, 10, 1.5), 24), (1.4, (-7.5, 13.0, 1.85), (-5.6, 4, 2.0), 28), (2.5, (-7.42, 13.1, 1.72), (-1.6, -13.4, 3.6), 48), (4, (-7.42, 13.1, 1.72), (-1.5, -13.4, 3.7), 58)], ex=2.4, amb=.012)

dw = lambda t: 120 * math.exp(-t * 1.1) * math.cos(t * 5)      # the crank settles with no hand on it
g, grip, ang, ts = crank_gun(4, (), angf=lambda t: dw(t)); o, L = room(sec=4, proj=0.0, lit=DK)
A37 = [-.86, -14.5, 2.9]
for l in L: l["show"] = [2.0, None]
o += g + snap([(0, [GX + .25, -14.0, 3.95]), (.7, [GX + .3, -14.1, 3.7]), (1.2, H1), (1.7, H2), (2.5, H2), (3.2, [H2[0], H2[1], 3.2])], [(0, 42), (1.2, 42), (1.7, 12)]) + LAMP(2.0)
put("D37", 4, o, L + flare(2.0, (-1.2, -14.2, 4.6), .07) + [pt((-1.5, -14.8, 4.9), .022, [0, None], WARM), pt((-.9, -13.0, 4.6), .03, None, (1, .5, .2))], [(0, (-1.75, -14.75, 4.45), (GX + .25, -14.0, 3.95), 36), (.7, (-1.7, -14.75, 4.4), (-.62, -14.05, 3.8), 38), (1.8, (-1.5, -14.75, 4.35), (H2[0], H2[1], H2[2] + .1), 42), (2.4, (-1.5, -14.75, 4.4), (H2[0], H2[1], H2[2] + .1), 42), (3.2, (-1.45, -14.7, 4.5), (-1.7, -13.53, 4.42), 48), (4, (-1.5, -14.55, 4.46), (-1.68, -13.53, 4.42), 55)], ex=5)

g, grip, ang, ts = crank_gun(4, (), angf=lambda t: dw(t * .8)); o, L = room(sec=4, proj=0.0); F, FL = flames(4, .85, grow=1.0)
put("D38", 4, o + g + holes(18) + F + fin(0), L + FL + [pt((-1.4, -14.9, 4.9), .05, None, WARM)], [(0, (-.75, -15.5, 4.75), (-.65, -13.4, 4.15), 30), (1.2, (-.72, -15.2, 4.72), (-.6, -10, 4.15), 30), (2.6, (-.55, -13.4, 4.6), (-.2, 13, 4.2), 34), (4, (-.4, -10.5, 4.5), (0, 13, 4.1), 44)], ex=2.4)

# D39 after FIN: the same fire with nobody left to see it. Zooms out from where D38 stopped, over the empty rows
o, L = room(sec=6, proj=0.0, lit=[[0, REEL]]); F, _ = flames(6, 1.0); Z, ZL = blaze(6)
put("D39", 6, o + holes(18) + F + fin(0) + Z, handover(L) + ZL, [(0, (-.4, -10.5, 4.5), (0, 13, 4.1), 44), (6, (0, -12.6, 5.7), (0, 13, 3.5), 28)], ex=2.4)
json.dump(SEC, open("scenes3/seconds.json", "w")); print("C", sum(SEC[k] for k in SEC if k[0] in "SC"), "D", sum(SEC[k] for k in SEC if k[0] in "SD"))
