"""Writes scene_v4.json: the hall restaged from the cut v3 screening notes.

    python3 examples/hall/make_scene_v4.py

It keeps the set from scene_v3.json (walls, floor, steps, seat backs, armrests, seat pans, beam)
and rewrites everything that plays: the light, Tomas, the audience, the cameras and the cut.

What the screening asked for, and where it is answered here:
  - shorter opening and walk, far more time on the arrival   -> CUT
  - the guests behind Tomas arrive first                     -> ARRIVALS
  - one light: the beam and the screen's bounce              -> LIGHTS
  - arrivals as dark shapes, not see-through figures         -> dark()
  - shot C from behind him, with the reach in view           -> cameras C
  - the filling seats in frame                               -> camera F
  - Tomas notices the first arrival                          -> "head" keys on his path
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "scene_v3.json")))
r2 = lambda v: round(v, 2)
row = lambda i: (r2(6.5 - 1.6 * i), r2(0.22 * i))  # a row's y and its floor height
seat_x = lambda side, n: r2(side * (1.3 + 0.78 * n))  # side: -1 left of the aisle, 1 right
Y5, F5 = row(5)  # row F
TX = 1.3  # Tomas's seat: row F, on the aisle

old = {o.get("name"): o for o in d["objects"]}
props = [o for o in d["objects"] if o["kind"] != "figure"]
for o in props:
    if o["name"].startswith("pan"):
        o.pop("keys", None)
    if o["name"] == "screen":
        o["color"], o["glow"] = [0.80, 0.84, 0.95, 1], 1.0
    if o["name"] == "beam":
        o["color"], o["glow"] = [1, 0.95, 0.85, 0.10], 0.25
# a small lit plate on each aisle end of row F, so the row he stops at is marked
for side in (-1, 1):
    props.append({"kind": "box", "name": f"rowF_plate{side}", "pos": [r2(side * 0.86), r2(Y5 - 0.08), r2(F5 + 0.45)],
                  "size": [0.03, 0.14, 0.14], "color": [1, 0.72, 0.38, 1], "glow": 1.6})

LIGHTS = {"ambient": 0.012, "list": [
    {"kind": "spot", "name": "projector", "pos": [0, -13.3, 4.15], "look_at": [0, 13.1, 4.2], "angle": 15,
     "power": 1.0, "color": [1, 0.96, 0.88]},
    {"kind": "area", "name": "screen bounce", "pos": [0, 12.9, 4.2], "look_at": [0, -13, 2.5], "size": [11.5, 4.9],
     "power": 1.0, "color": [0.80, 0.86, 1.0]},
]}


def dark(c):  # an arrival is a dark shape against the beam
    return [r2(c[0] * 0.3), r2(c[1] * 0.3), r2(c[2] * 0.3), 1]


def guest(name, side, n, i, t, look):
    y, f = row(i)
    g = {"kind": "figure", "name": name, "pos": [seat_x(side, n), r2(y + 0.02), r2(f + 0.02)], "facing": 0,
         "pose": "sit", "show": [r2(t), None], "fade": 1.2}
    g.update(look)
    g["color"] = dark(g["color"])
    return g


def look_of(name):
    o = old[name]
    return {k: o[k] for k in ("height", "color", "build", "hair", "hat", "coat") if k in o}


# ARRIVALS: (name, side, seat, row, second). The two behind Tomas come first.
named = [("Mrs. Vale", 1, 1, 6, 9.2), ("Luc", 1, 2, 7, 9.9), ("Old Marek", 1, 1, 3, 10.9), ("The kid", -1, 0, 5, 11.3),
         ("Ines", -1, 3, 2, 11.7), ("Josef", -1, 2, 5, 12.1), ("Dara", 1, 4, 4, 12.4), ("Ana", -1, 5, 3, 12.7)]
guests = [guest(nm, s, n, i, t, look_of(nm)) for nm, s, n, i, t in named]
taken = {(s, n, i) for _, s, n, i, _ in named} | {(1, 0, 5)}
rng = random.Random(4)
palette = [[0.78, 0.42, 0.46], [0.42, 0.50, 0.62], [0.50, 0.68, 0.56], [0.86, 0.70, 0.36], [0.55, 0.44, 0.70],
           [0.40, 0.62, 0.70]]
fixed = [(1, 1, 7), (1, 0, 8), (1, 2, 6), (-1, 0, 6), (-1, 1, 7)]  # around and behind Tomas
free = [(s, n, i) for s in (-1, 1) for n in range(6) for i in range(9) if (s, n, i) not in taken and (s, n, i) not in fixed]
rng.shuffle(free)
for k, (s, n, i) in enumerate(fixed + free[:13]):
    look = {"height": r2(rng.uniform(1.5, 1.85)), "color": rng.choice(palette) + [1], "label": False}
    for key, options in (("build", ["slim", "heavy", None]), ("hair", ["short", "long", "bun", None]),
                         ("hat", ["cap", "brim", None, None])):
        v = rng.choice(options)
        if v:
            look[key] = v
    guests.append(guest(f"Guest {k + 1}", s, n, i, 10.4 + k * 0.27, look))

# each guest's seat folds down just before the guest fades in; Tomas folds his own by hand
fold = {(g["pos"][0], r2(g["pos"][1] - 0.02)): (g["show"][0] - 0.6, 0.5) for g in guests}
fold[(TX, Y5)] = (5.9, 1.0)
for o in props:
    if o["name"].startswith("pan"):
        key = (o["pos"][0], r2(o["pos"][1] + 0.02))
        if key in fold:
            t, dur = fold[key]
            o["keys"] = [{"t": 0, "rot": [80, 0, 0]}, {"t": r2(t), "rot": [80, 0, 0]}, {"t": r2(t + dur), "rot": [0, 0, 0]}]

stand = [TX, r2(Y5 + 0.55), F5]  # in front of his seat, facing it
seat = [TX, r2(Y5 + 0.02), r2(F5 + 0.02)]
sit = lambda t, head=0: {"t": t, "pos": seat, "facing": 0, "pose": "sit", "head": head}
tomas = {k: v for k, v in old["Tomas"].items() if k not in ("path", "show", "pos")}
tomas.update(show=[1.0, None], pos=[0, row(7)[0], row(7)[1]], path=[
    {"t": 1.0, "pos": [0, row(7)[0], row(7)[1]]},
    {"t": 3.6, "pos": [0, r2(Y5 + 0.55), F5]},  # down the aisle to row F
    {"t": 4.3, "pos": stand, "facing": 180},  # into the row, turning to the seat
    {"t": 4.5, "pos": stand, "facing": 180},
    {"t": 5.1, "pos": stand, "facing": 180, "lean": 25, "arm": 75},  # hand on the upright seat
    {"t": 5.9, "pos": stand, "facing": 180, "lean": 25, "arm": 75},
    {"t": 6.9, "pos": stand, "facing": 180, "lean": 45, "arm": 45},  # he presses it down
    {"t": 7.4, "pos": stand, "facing": 180},
    {"t": 7.8, "pos": stand, "facing": 0},
    sit(8.3), sit(9.5), sit(10.3, -55),  # he hears the seat behind him and looks
    sit(11.2, -55), sit(12.2), sit(16.0)])

cameras = [
    {"name": "A_wide_low", "lens": 18, "pos": [-6.6, 10.5, 0.7], "look_at": [1.0, -6, 2.6],
     "note": "A  the empty hall, one light",
     "move": {"seconds": 1, "pos": [-6.3, 10.5, 0.75], "look_at": [1.0, -6, 2.6]}},
    {"name": "B_up_the_aisle", "lens": 50, "pos": [0.3, 2.6, 1.95], "look_at": [0, -3.6, 2.95],
     "note": "B  he walks toward us, the beam over his head",
     "move": {"seconds": 2, "pos": [0.3, 2.4, 1.95], "look_at": [0, -2.4, 2.6]}},
    {"name": "C_behind_reach", "lens": 35, "pos": [-0.7, r2(Y5 + 3.0), r2(F5 + 1.05)], "look_at": [1.1, Y5, r2(F5 + 1.0)],
     "note": "C  from behind: he turns into row F and reaches for the seat",
     "move": {"seconds": 2.5, "pos": [-0.5, r2(Y5 + 2.6), r2(F5 + 1.05)], "look_at": [1.2, Y5, r2(F5 + 1.0)]}},
    {"name": "D_seat_detail", "lens": 35, "pos": [0.3, r2(Y5 + 0.1), r2(F5 + 1.45)], "look_at": [TX, r2(Y5 - 0.02), r2(F5 + 0.6)],
     "note": "D  detail: his hand folds the seat down",
     "move": {"seconds": 2, "pos": [0.35, r2(Y5 + 0.12), r2(F5 + 1.4)], "look_at": [TX, r2(Y5 + 0.02), r2(F5 + 0.55)]}},
    {"name": "E_face_close", "lens": 85, "pos": [1.1, r2(Y5 + 2.6), r2(F5 + 1.2)], "look_at": [1.6, Y5, r2(F5 + 1.18)],
     "note": "E  close on his face: he sits, hears them, looks",
     "move": {"seconds": 5, "pos": [1.15, r2(Y5 + 2.1), r2(F5 + 1.2)], "look_at": [1.55, Y5, r2(F5 + 1.18)]}},
    {"name": "F_house_fills", "lens": 28, "pos": [-3.2, 5.2, 1.6], "look_at": [0.8, -2.6, 2.3],
     "note": "F  the house fills around him",
     "move": {"seconds": 3, "pos": [-2.9, 4.7, 1.65], "look_at": [0.8, -2.6, 2.3]}},
]
CUT = [("A_wide_low", 1), ("B_up_the_aisle", 2), ("C_behind_reach", 2.5), ("D_seat_detail", 2), ("E_face_close", 5),
       ("F_house_fills", 3)]

d.update(scene="2, the hall · previz cut v4", lights=LIGHTS, objects=props + guests + [tomas], cameras=cameras,
         cut=[{"camera": c, "seconds": s} for c, s in CUT])
d["render"]["background"] = [0.004, 0.004, 0.006]
json.dump(d, open(os.path.join(HERE, "scene_v4.json"), "w"), indent=1)
print("wrote scene_v4.json:", len(guests), "guests,", sum(s for _, s in CUT), "seconds")
