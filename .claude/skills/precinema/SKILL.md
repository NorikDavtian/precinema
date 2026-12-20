---
name: precinema
description: "Stages a scene or a whole film in this repo's 3D viewer: writing scene and film files, blocking figures, placing and moving cameras, lighting, captions, checking every shot and rendering stills. Use when making or fixing a previz, blocking, camera placement, or a scene JSON file."
---

# Precinema

A scene is JSON, in meters with z up. The viewer plays it live, so look there first; Blender is only for
files you need to send. Read [docs/scene-format.md](../../../docs/scene-format.md) before writing one: it
is the whole format.

## Make a scene

1. Write a short script that writes the JSON. A set, its people and its cameras share numbers, so compute them once.
2. Build the set at true size, floors included. A figure faces +y at 0, -x at 90, +x at -90.
3. Block with `path` keys. For someone sitting down on camera use `crouch`, with `pos` at the feet.
4. Give each camera a `path` of `{t, pos, look, lens, roll}`. Two equal keys in a row hold still; `shake` is handheld.
5. Work out where a face is, and aim at that point, not at a guess.
6. For a film, write one scene per shot and a `film.json` with the cuts and captions.

## Look at it

```bash
python3 -m http.server 8792 --bind 127.0.0.1
```

Open `http://127.0.0.1:8792/viewer/?scene=<path to the file>`. Files must be under the served folder.
`&view=free` opens "Cameras in 3D", and `&t=12.6&paused=1` a moment.

Check every shot at its start, quarter, middle, three quarters and end. One frame per shot hides most mistakes:

- The face that matters is in frame, lit, and not behind a shoulder, a seat or a wall.
- The camera does not start or travel inside an object.
- An over-the-shoulder shot has the near shoulder in it.
- The story object is visible when the story uses it, and looks like what it is.
- A move that the plan asks for can be seen.
- Dark is readable, except where the story goes black.
- The cut adds up to the length planned.

Then open "Cameras in 3D" and confirm each camera stands where the plan put it.

## Render files

```bash
blender -b -P blender/previz.py -- <scene.json> <out folder> --probe
```

`--probe` writes three moments of each shot side by side. Leave it out for clips. It renders scene files,
not `film.json`. Blender is heavy: check what is already running on the machine before starting another.
