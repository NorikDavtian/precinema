"""The crank gun in the booth window, its fire, the generals and what falls. Used by make_cd.py after make3's helpers."""
IRON = [0.2, 0.2, 0.22, 1]; BRASS = [0.72, 0.52, 0.22, 1]
GX, GY, GZ = -1.0, -13.72, 4.02      # the gun's pivot, at the window
TURN_S = 0.8                          # seconds per turn of the crank; six barrels, so six shots a turn
def crank_gun(sec, fire=((0, None),), cover=None, at=(GX, GY, GZ), angf=None):
    """fire = spans when the crank turns. cover = [from, to] when a cloth hides it."""
    x, y, z = at; end = lambda b: sec + .2 if b is None else b
    ang = angf or (lambda t: sum(max(0, min(t, end(b)) - a) for a, b in fire) / TURN_S * 360)
    ts = sorted({r2(j * .05) for j in range(int(sec / .05) + 2)})
    o = []
    for k in range(6):
        kv = [(t, [x + .062 * math.cos(math.radians(ang(t) / 1 + k * 60)), y + .42, z + .062 * math.sin(math.radians(ang(t) + k * 60))]) for t in ts]
        b = mv(f"brl{k}", [.04, .8, .04], IRON if k else BRASS, kv, linear=True); b["shape"] = "round"; o.append(b)
    for n, (dy, w) in enumerate([(.78, .2), (.1, .22)]): o.append(box(f"gring{n}", [x, y + dy, z], [w, .03, w], BRASS, shape="cylinder"))
    o += [box("gbody", [x, y - .14, z], [.22, .34, .22], BRASS, shape="round"), box("gmag", [x, y - .08, z + .26], [.07, .12, .34], IRON),
          box("gpost", [x, y - .02, z - .6], [.09, .09, 1.0], IRON), box("gfoot1", [x, y - .02, 2.95], [.8, .09, .06], IRON), box("gfoot2", [x, y - .02, 2.95], [.09, .8, .06], IRON)]
    cx = x + .17
    grip = lambda t: [cx + .06, y - .16 + .15 * math.sin(math.radians(ang(t))), z + .15 * math.cos(math.radians(ang(t)))]
    o.append(box("gwheel", [cx, y - .16, z], [.025, .34, .34], BRASS, shape="cylinder"))
    for a in (0, 90): o.append(box(f"gspoke{a}", [cx + .016, y - .16, z], [.012, .32, .03], [.9, .75, .4, 1], keys=[{"t": t, "rot": [r2(a - ang(t)), 0, 0]} for t in ts], linear=True))
    o.append(mv("ggrip", [.1, .045, .045], [.35, .18, .1, 1], [(t, grip(t)) for t in ts], linear=True))
    return o, grip, ang, ts
def fire_fx(sec, fire, aims, at=(GX, GY, GZ), seed=5, tracers=True, shells=True):
    """Flash, light, tracers toward aims(t) and shells out of the side."""
    x, y, z = at; rng = random.Random(seed); o, L = [], []; mz = [x, y + .88, z]
    for a, b in fire:
        t = a + .08; b = sec if b is None else b; j = 0
        while t < b:
            e = r2(t + .06); s = rng.uniform(.8, 1.25)
            o.append(box(f"mf{j}", [mz[0], mz[1] + .05, mz[2]], [.17 * s, .34 * s, .17 * s], [1, .8, .4, 1], glow=6, show=[r2(t), e], shape="nose"))
            if j % 2 == 0: L.append(pt([mz[0], mz[1] + .25, mz[2] + .1], .12, [r2(t), r2(t + .09)], (1, .78, .42)))
            q = aims(t, rng)
            if tracers and q:
                dx, dy, dz = [q[i] - mz[i] for i in range(3)]; D = math.hypot(dx, dy, dz); fly = max(.08, D / 75)
                o.append(dict(mv(f"tr{j}", [.03, 1.3, .03], [1, .85, .5, 1], [(t, mz), (t + fly, q)], glow=2, linear=True, show=[r2(t), r2(t + fly)], rot=[r2(math.degrees(math.atan2(dz, math.hypot(dx, dy)))), 0, r2(-math.degrees(math.atan2(dx, dy)))])))
                for kk in o[-1]["keys"]: kk["rot"] = o[-1]["rot"]
                o.append(box(f"pf{j}", q, [.07 * s, .07 * s, .07 * s], [.55, .5, .44, 1], glow=.5, show=[r2(t + fly), r2(t + fly + .12)]))
            if shells:
                vx = rng.uniform(.5, .9); sh = mv(f"sh{j}", [.025, .07, .025], BRASS, [(t + u * .1, [x - .1 - vx * u * .1, y - .1 - .2 * u * .1, z - .05 + .9 * u * .1 - 4.9 * (u * .1) ** 2]) for u in range(6)], glow=.4, show=[r2(t), r2(t + .5)])
                sh["shape"] = "round"; o.append(sh)
            j += 1; t += TURN_S / 6
    return o, L
def fin(t0=0, y=13.1, zc=4.25, s=1.75, show=None):
    """FIN on the theater's screen, in plain strokes."""
    G = {"F": [(-.33, 0, .2, 1.16), (.06, .49, .66, .18), (0, 0, .5, .17)], "I": [(0, 0, .2, 1.16)], "N": [(-.36, 0, .2, 1.16), (.36, 0, .2, 1.16), (0, 0, .19, 1.24, -33)]}
    o = []; x = -1.0 * s
    for j, ch in enumerate("FIN"):
        for k, (dx, dz, w, h, *a) in enumerate(G[ch]):
            o.append(box(f"te{j}{k}", [x + dx * s, y, zc + dz * s], [w * s, .05, h * s], [.05, .05, .07, 1], show=show or [t0, None], **({"rot": [0, a[0], 0]} if a else {})))
        x += {"F": .85, "I": .8}.get(ch, 0) * s
    for n, z in enumerate((-.95, .95)): o.append(box(f"tel{n}", [0, y, zc + z * s], [3.4 * s, .05, .06], [.05, .05, .07, 1], show=show or [t0, None]))
    return o
def holes(n=16, t0=None, t1=None, seed=11, show=None):
    """Torn bullet holes in the screen: dark centers with a burnt rim. They appear between t0 and t1, or are there from the start."""
    rng = random.Random(seed); o = []
    spots = [(-4.6, 5.9), (-3.9, 3.0), (-4.9, 4.4), (4.5, 5.6), (3.8, 2.7), (4.9, 4.0), (-2.6, 6.1), (2.4, 6.2), (-1.2, 2.3), (1.6, 2.2), (-3.2, 5.0), (3.4, 4.9), (.4, 6.3), (-.1, 2.6), (-4.2, 2.2), (4.6, 2.2), (2.9, 3.6), (-2.9, 3.9)][:n]
    for j, (x, z) in enumerate(spots):
        w = rng.uniform(.16, .36); s = show or ([r2(t0 + (t1 - t0) * j / len(spots)), None] if t0 is not None else [0, None])
        o.append(box(f"hr{j}", [x, 13.1, z], [w * 1.7, .02, w * 1.6], [.36, .2, .1, 1], show=s, shape="cylinder"))
        o.append(box(f"hc{j}", [x, 13.08, z], [w, .02, w * 1.15], [.01, .01, .01, 1], show=s, shape="cylinder"))
        for a in (rng.uniform(10, 60), rng.uniform(100, 170)): o.append(box(f"ht{j}{int(a)}", [x, 13.07, z], [w * 2.3, .02, w * .22], [.02, .015, .01, 1], rot=[0, r2(a), 0], show=s))
    return o
def flames(sec, level=1.0, t0=0, grow=None, seed=4):
    """Fire along the screen's lower edge and up its sides. level 0 to 1; grow = level at the end."""
    rng = random.Random(seed); o, L = [], []; grow = level if grow is None else grow; n = int((sec - t0) / .15) + 2
    base = [(x * .55, 1.75, 1.0) for x in range(-10, 11)] + [(-5.7, 2.2 + k * .62, .75 - .07 * k) for k in range(6)] + [(5.7, 2.2 + k * .62, .75 - .07 * k) for k in range(6)]
    for j, (x, z, m) in enumerate(base):
        born = t0 + (0 if level >= 1 else rng.uniform(0, .6) * (sec - t0) * (1 - level))
        for c, (k, col) in enumerate([(1.0, [.95, .28, .05, 1]), (.55, [1, .75, .2, 1])]):
            kv = []
            for i in range(n):
                t = t0 + i * .15; u = min(1, i / max(1, n - 1)); lv = level + (grow - level) * u
                kv.append((t, [x + rng.uniform(-.07, .07), 13.0 - .03 * c, z - .55 + lv * m * (.5 + rng.uniform(0, .5)) * (1 if c == 0 else .62)]))
            f = mv(f"fl{j}{c}", [.5 * k, .06, 1.15 * m * k], col, kv, glow=1.1 if c == 0 else 1.3, linear=True, show=[r2(born), None]); f["shape"] = "flame"; o.append(f)
    for i in range(int((sec - t0) / .2) + 1):
        a = t0 + i * .2; L.append(pt([rng.uniform(-2.5, 2.5), 11.6, 2.4], .5 * rng.uniform(.6, 1.1) * (level + (grow - level) * i * .2 / max(.1, sec - t0)), [r2(a), r2(a + .2)], (1, .5, .2)))
    for j in range(int(26 * max(level, grow))):   # embers
        x = rng.uniform(-5.6, 5.6); a = t0 + rng.uniform(0, max(.1, sec - t0 - .5)); o.append(mv(f"em{j}", [.05, .05, .05], [1, .6, .2, 1], [(a, [x, 12.8, 2.4]), (a + 2.4, [x + rng.uniform(-.8, .8), 12.4, 6.6])], glow=1.4, linear=True, show=[r2(a), r2(a + 2.2)]))
    return o, L

def blaze(sec, t0=.5, full=3.4, seed=6):
    """After FIN the fire leaves the screen's edges and takes all of it. Rows of flame climb from t0 and reach the top at `full`,
    a bed of fire fades in over the letters behind them, and the firelight in the hall rises with them and holds: no dark."""
    rng = random.Random(seed); o, L = [], []
    for n, (w, h, col, a) in enumerate([(11.5, 4.9, [.86, .26, .05, 1], t0), (10.2, 4.1, [1, .5, .1, 1], t0 + .9), (8.2, 3.1, [1, .74, .3, 1], t0 + 1.9), (5.6, 2.0, [1, .93, .7, 1], t0 + 2.7)]):
        o.append(box(f"bed{n}", [0, 13.05 - .004 * n, 4.2], [w, .02, h], col, glow=1.2 + .1 * n, show=[r2(a), None], fade=r2(full - t0)))
    rows = [2.7 + .8 * k for k in range(6)]                   # the last row stands over the screen's top edge
    for k, z in enumerate(rows):
        for j in range(12):
            x = -5.3 + .96 * j + rng.uniform(-.3, .3); born = max(0, t0 + (full - t0) * k / (len(rows) - 1) + rng.uniform(-.3, .3)); m = rng.uniform(.9, 1.5)
            for c, (kk, col) in enumerate([(1.0, [.95, .28, .05, 1]), (.55, [1, .75, .2, 1])]):
                kv = [(r2(born + i * .3), [x + rng.uniform(-.08, .08), 13.0 - .03 * c - .002 * k, z + rng.uniform(-.1, .3) * m]) for i in range(int((sec - born) / .3) + 2)]
                f = mv(f"bz{k}{j}{c}", [r2(.8 * kk * m), .06, r2(1.5 * kk * m)], col, kv, glow=1.1 if c == 0 else 1.3, linear=True, show=[r2(born), None], fade=.35); f["shape"] = "flame"; o.append(f)
    # the light: stepped, since a light has no keys, and in few steps, since every light is worked out for every pixel (65 lost the GPU)
    T1 = full + .9; n = 12; dt = (T1 - t0) / n
    def lamp(a, b, u):
        k = rng.uniform(.92, 1.06)
        L.append(pt([rng.uniform(-1.5, 1.5), 9.5, 5.2], r2((.3 + 3.6 * u) * k), [r2(a), b], (1, .7, .36)))      # the fire, thrown down the hall
        if u: L.append(pt([0, -8, 7.2], r2(3.2 * u * k), [r2(a), b], (1, .84, .58)))                            # its bounce off the ceiling: the walls, and the seat backs the camera sees
    lamp(0, r2(t0), 0)
    for i in range(n): u = (i + 1) / n; lamp(t0 + i * dt, r2(t0 + (i + 1) * dt), u * u * (3 - 2 * u))
    lamp(T1, None, 1)
    for j in range(30):                                        # embers over the whole face
        x = rng.uniform(-5.6, 5.6); a = rng.uniform(t0, sec - .6); z = rng.uniform(2.4, 6.2)
        o.append(mv(f"eb{j}", [.06, .06, .06], [1, .7, .25, 1], [(a, [x, 12.7, z]), (a + 2.4, [x + rng.uniform(-.9, .9), 12.2, z + 2.6])], glow=1.4, linear=True, show=[r2(a), r2(a + 2.2)]))
    o.append(box("ceiling", [0, 0, 8.05], [17, 26.6, .1], [.2, .17, .15, 1], cutaway=True, show=[t0, None], fade=1.5))   # the dark shots have none; a lit hall needs one
    return o, L

def ebox(t=None, sec=4, seed=8):
    """The electrical box under the screen. t = when a shot hits it and it sparks."""
    o = [box("ebox", [.9, 12.95, 1.15], [.7, .2, .9], [.34, .35, .33, 1]), box("eboxd", [.9, 12.83, 1.15], [.5, .02, .7], [.45, .46, .42, 1]), box("epipe", [.9, 13.0, .4], [.07, .07, .8], [.4, .4, .4, 1])]; L = []
    if t is not None:
        rng = random.Random(seed)
        for j in range(30):
            a = t + rng.uniform(0, .9); vx, vz = rng.uniform(-2.2, 2.2), rng.uniform(1.5, 4.5)
            o.append(mv(f"sp{j}", [.05, .05, .05], [1, .9, .55, 1], [(a + u * .1, [.9 + vx * u * .1, 12.7 - .3 * u * .1, 1.3 + vz * u * .1 - 4.9 * (u * .1) ** 2]) for u in range(7)], glow=2, linear=True, show=[r2(a), r2(a + .6)]))
        o.append(box("eflash", [.9, 12.78, 1.2], [.8, .05, 1.0], [1, .95, .7, 1], glow=3, show=[r2(t), r2(t + .12)]))
        for k in (0, .22, .5): L.append(pt([.9, 11.8, 1.8], .6, [r2(t + k), r2(t + k + .1)], (1, .9, .6)))
    return o, L
