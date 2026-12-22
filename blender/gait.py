"""How a block figure walks and runs. Pure numbers: no scene, no clock, no state.

The two tables, the way they are sampled, the hip height taken from the standing leg and the two-bone knee are
ported from Gait Motion (github.com/na-bey/gait-motion). Its license, which goes with every copy:

    MIT License. Copyright (c) 2026 Gait Motion contributors
    Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
    documentation files (the "Software"), to deal in the Software without restriction, including without limitation
    the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and
    to permit persons to whom the Software is furnished to do so, subject to the following conditions:
    The above copyright notice and this permission notice shall be included in all copies or substantial portions
    of the Software.
    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
    THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF
    CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
    DEALINGS IN THE SOFTWARE.

Ours: the stride and the cadence come from the speed on the path, and the standing foot is held to one spot on the
floor. The block between gait:start and gait:end in viewer/index.html is the same code for the viewer: change both.
"""
from math import acos, atan, atan2, cos, exp, floor, hypot, pi, radians, sin, sqrt

# one cycle of one leg, from its landing: (phase, thigh forward, knee bend, toe down), in degrees
WALK = [(0, 22, 5, -17), (0.1, 21, 16, 0), (0.18, 13, 14, 0), (0.33, -5, 5, 0), (0.47, -14, 9, 7), (0.5, -14, 14, 12),
        (0.59375, -2, 44, 54), (0.69, 13, 62, 49), (0.78, 24, 55, 24), (0.88, 25, 19, -10), (0.96, 23, 5, -19), (1, 22, 5, -17)]
RUN = [(0, 24, 19, -6), (0.08, 22, 37, 0), (0.15, 19, 44, 2), (0.24, 6, 37, 14), (0.35, -11, 26, 49), (0.43, -9, 52, 70),
       (0.5, 0, 76, 85), (0.65, 27, 98, 76), (0.75, 40, 75, 32), (0.86, 34, 29, -5), (0.94, 26, 17, -10), (1, 24, 19, -6)]
# a run's hip height over one step, where 85 stands straight
RISE = [(0, 81.8), (0.1, 81.5), (0.2, 80.3), (0.3, 79.8), (0.4, 81.6), (0.5, 83.5), (0.6, 85.1), (0.7, 85.8), (0.8, 86.35), (0.9, 84.45), (1, 81.8)]
LEG, HIP, SOLE, TOE, HEEL = 0.42, 0.9, 0.06, 0.16, 0.06  # the block figure at 1.75 m: thigh and shin, hip, and the foot around its ankle
FADE = 0.3  # seconds from one way of moving to the next
BENT = 0.08 * 180 / pi  # a hanging elbow
REST = [0.0] * 11 + [BENT, 0.0, BENT]


def mix(a, b, w):
    return a + (b - a) * w


def clamp(x, a, b):
    return min(b, max(a, x))


def smooth(x):
    x = clamp(x, 0, 1)
    return x * x * (3 - 2 * x)


def wrap(x):
    return x - floor(x)


def sample(rows, t):
    """Piecewise cubic, flat where the direction turns."""
    t, n, i = wrap(t), len(rows) - 1, 0
    while rows[i + 1][0] < t:
        i += 1
    a, b = rows[i], rows[i + 1]
    h = b[0] - a[0]
    s = (t - a[0]) / h

    def tan(j, k):
        j %= n
        p, q, r = rows[j - 1] if j else rows[n - 1], rows[j], rows[j + 1]
        u, v = (q[k] - p[k]) / (q[0] - p[0] + (0 if j else 1)), (r[k] - q[k]) / (r[0] - q[0])
        return 2 * u * v / (u + v) if u * v > 0 else 0

    return [mix(a[k], b[k], s * s * (3 - 2 * s)) + h * s * (1 - s) * ((1 - s) * tan(i, k) - s * tan(i + 1, k)) for k in range(1, len(a))]


def ankle(d):
    """Where the ankle is over a planted foot pitched toe down by d: (ahead of its flat place, above the floor)."""
    c, s = cos(radians(d)), sin(radians(d))
    return (TOE - TOE * c + SOLE * s, TOE * s + SOLE * c) if d > 0 else (-HEEL + HEEL * c + SOLE * s, SOLE * c - HEEL * s)


def reach(knee):
    return LEG * sqrt(2 + 2 * cos(radians(knee)))


def plan(path, k):
    """Plan a path once: for each key, how the figure moves until the next one (None: it stands). k is its height over 1.75 m."""
    S = []
    for i, a in enumerate(path):
        b = path[i + 1] if i + 1 < len(path) else None
        if not b:
            S.append(None)
            continue
        dt, (x, y, z) = b["t"] - a["t"], [q - p for p, q in zip(a["pos"], b["pos"])]
        d, flat = sqrt(x * x + y * y + z * z), hypot(x, y)
        if not dt > 0 or d <= 0.01 or flat <= 0.01:
            S.append(None)
            continue
        v = flat / dt / k
        run = a["gait"] == "run" if a.get("gait") else v > 2.1
        ahead = 1 if a.get("facing") is None else cos(radians(a["facing"]) - atan2(-x, y))  # which way it looks against which way it goes
        S.append({"t": a["t"], "dt": dt, "v": v, "run": run, "ahead": ahead, "slope": z / flat,
                  "f": 1.2 + 0.06 * v if run else max(0.8 * sqrt(v), v / 1.45)})  # cycles a second: longer strides the faster they go
    i = 0
    while i < len(S):
        if not S[i]:
            i += 1
            continue
        j, n = i, 0
        while S[j]:
            n += S[j]["f"] * S[j]["dt"]
            j += 1
        # set off and stop as the feet pass each other: a whole number of steps, or none when there is no time for one
        steps = max(1, floor(2 * n + 0.5))
        fit = steps / 2 / n
        at = 0.75 if floor((abs(path[i]["pos"][0]) + abs(path[i]["pos"][1])) * 10) % 2 else 0.25
        none = steps == 1 and fit > 1 and S[i]["f"] * fit > 1.7
        for m in range(i, j):
            if none:
                S[m] = None
            else:
                S[m]["f"] *= fit
                S[m]["at"] = at
                at += S[m]["f"] * S[m]["dt"]
        i = j
    return S


def step(p, g):
    """One moment of a cycle. Lengths are for a figure 1.75 m tall; the legs are left, then right."""
    if not g:
        return list(REST)
    run, ahead = g["run"], g["ahead"]
    T, C, full = RUN if run else WALK, g["v"] / g["f"] * ahead, 0.35 if run else 0.59375
    size = min(1, abs(C) / (1.6 if run else 1.1)) * (0.4 if C < 0 else 1)
    D = clamp(0.7 / max(abs(C), 0.01), 0.15, full) if run else full  # how long a foot stays down
    E = C * D  # how far the body goes over it
    land, lean = E * (0.36 if run else 0.42), g["slope"] * (-1 if C < 0 else 1)

    def warp(q):
        return q * full / D if q < D else full + (q - D) * (1 - full) / (1 - D)

    def read(q):
        th, kn, ft = sample(T, q)
        a, b = radians(th), radians(th - kn)
        return {"kn": kn, "ft": ft * size, "z": LEG * (sin(a) + sin(b)), "up": LEG * (cos(a) + cos(b))}

    def bob(q):
        return HIP * sample(RISE, 2 * (q * full / D if q < D else full + (q - D) * (0.5 - full) / (0.5 - D)))[0] / 85

    def down(q):
        r = read(warp(q))
        dz, y = ankle(r["ft"])
        return {**r, "z": land - C * q + dz, "y": y + lean * (land - C * q), "air": 0}

    def leg(o):
        q = wrap(p + o)
        if q < D:
            return {**down(q), "on": True}
        w, r, off, on = (q - D) / (1 - D), read(warp(q)), down(D - 1e-6), down(0)
        s, a, b = clamp(C / (1.6 if run else 1.05), -1, 1.2 if run else 1.4), read(full), read(0)
        floor_y, hip = ankle(r["ft"])[1], bob(wrap(q * 2) / 2) if run else 0.89
        free = smooth((q - D) / 0.06) * smooth((1 - q) / 0.055)
        return {**r, "z": r["z"] * s + mix(off["z"] - a["z"] * s, on["z"] - b["z"] * s, smooth(w)), "on": False,
                "y": floor_y + free * max(0.023 if run else 0.012, (hip - r["up"] - floor_y) * (1 if run else max(0.35, size))) + lean * mix(land - E, land, w),
                "air": smooth(w * 5) * smooth(5 - w * 5)}

    def tall(l, knee):
        return l["y"] + sqrt(max(0.01, reach(knee) ** 2 - l["z"] ** 2))

    legs, half = [leg(0), leg(0.5)], wrap(p * 2) / 2
    if run:  # a long stride rides lower, so the leg reaches at both ends
        h = bob(half) - max([0] + [bob(u * D * 0.9999) - tall(down(u * D * 0.9999), 4) for u in (0, 0.25, 0.5, 0.75, 1)])
    else:
        lead, on = legs[0 if p < 0.5 else 1], down(0)
        h = mix(tall(lead, lead["kn"]), tall(on, on["kn"]) if lead["on"] and half > 0.436 else 0, smooth((half - 0.436) / 0.064) if half > 0.436 else 0)
    a = p * 2 * pi
    out = [h - HIP, 0.0106 * (1.25 if run else 2.3) * sin(a + 0.35), (7.2 if run else 4.3) * size * cos(a - 0.25), (7 if run else 1.5) * ahead]
    far = reach(4)
    near = 0.95 * far
    for l in legs:
        dy, z = h - l["y"], l["z"]
        d = hypot(dy, z)
        dd = mix(min(far, d), d if d < near else far - (far - near) * exp((near - d) / (far - near)), l["air"])
        kn = acos(clamp(dd * dd / (2 * LEG * LEG) - 1, -1, 1))
        out += [(atan2(z, dy) + kn / 2) * 180 / pi, kn * 180 / pi, l["ft"] - atan(lean) * 180 / pi]
    for o in (0, 0.5):
        b, e = cos(2 * pi * (p + o) - 0.19), cos(2 * pi * (p + o) - (0.61 if run else 0.52))
        out += [-(13 + 31 * b if run else (5 + 16 * b) * size), 82 - 16 * e if run else mix(BENT, 20 - 10 * e, size)]
    return out


def under(o, lean):
    """The lowest corner of the feet under the hip, against a floor that rises by lean."""
    low = []
    for i in (4, 7):
        a, b, c, s = radians(o[i]), radians(o[i] - o[i + 1]), cos(radians(o[i + 2])), sin(radians(o[i + 2]))
        z, y = LEG * (sin(a) + sin(b)), -LEG * (cos(a) + cos(b))
        low += [y - e * s - SOLE * c - lean * (z + e * c - SOLE * s) for e in (TOE, -HEEL)]
    return min(low)


def at(S, path, T):
    """The figure at time T: (pose, phase, amount). The pose is hip up, sway to its left, chest turn, lean, then thigh, knee,
    foot for each leg and shoulder, elbow for each arm (meters at 1.75 m, degrees). amount is 0 standing, 1 moving."""
    i = 0
    while i < len(path) - 1 and T >= path[i + 1]["t"]:
        i += 1
    x = T - path[i]["t"]
    g = None if x < 0 else S[i]
    was = S[i - 1] if i else (None if path[0]["t"] > 0 and x >= 0 else g)
    fade = 1 if g is was else smooth(x / min(FADE, g["dt"] if g else FADE))
    p = g["at"] + g["f"] * x if g else (was["at"] + was["f"] * was["dt"] if was else 0)
    A = step(wrap(p), g)
    if fade >= 1:
        return A, p, 1 if g else 0
    pose = [mix(b, a, fade) for a, b in zip(A, step(wrap(p), was))]
    tilt = [0 if not q else q["slope"] * (-1 if q["ahead"] < 0 else 1) for q in (was, g)]
    pose[0] = max(pose[0], -HIP - under(pose, mix(tilt[0], tilt[1], fade)))  # halfway between two gaits the feet may sink
    return pose, p, mix(1 if was else 0, 1 if g else 0, fade)
