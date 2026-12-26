# The scene format

A scene is one JSON file. Units are meters, z is up, angles are degrees, times are seconds
on the cut's clock. Colors are `[r, g, b, a]` from 0 to 1.

The live viewer and `blender/previz.py` both play everything on this page, with three
exceptions, marked below: name tags are viewer-only, the title is viewer-only, the two tools
find a rigged stand-in in different places, and cutouts and portraits are viewer-only (Blender draws the block figure).

## Top level

| Key | Meaning |
| --- | --- |
| `film`, `scene` | Shown in the viewer's title bar |
| `render` | `{width, height, fps, background, aspect}`. `aspect` is the frame in the viewer, as `"21:9"`; leave it out for 16:9. A lens keeps its height in the frame, so a wider frame shows more at the sides. The Blender renderer takes its frame from `width` and `height` |
| `objects` | Everything on the set |
| `cameras` | The cameras |
| `cut` | `[{camera, seconds}]`: the shots in order. Without it, every camera plays once |
| `lights` | `{ambient, list}`: see Lights. Without it, the scene is evenly lit |

## Objects

Every object has `kind`, a `name`, and may have `show: [from, to]` (`to` may be `null`)
to exist only for part of the scene, with `fade` seconds to fade in.

### `box`

| Key | Meaning |
| --- | --- |
| `pos`, `size`, `color` | Center, full size, color |
| `rot` | `[x, y, z]` rotation |
| `array` | `{count, step}`: repeat the box along a step |
| `shape` | `cylinder` (a disc, flat along its thinnest side), `round` (a rod along y), `nose` (a rod that tapers toward +y) or `flame` (a cone, point up). Leave out for a box |
| `cutaway` | `true` makes it see-through in "Cameras in 3D", so a wall does not hide the set. Viewer only |
| `glow` | The box gives off its own color at this strength, such as a screen or a lamp. It does not light other things |
| `keys` | `[{t, pos, rot}]`: move and turn over time, eased between keys. `"linear": true` on the box keeps a steady speed |
| `pivot` | A point the box hinges on; `keys` then only need `rot` |

### `beam`

A cone of light: `from`, `to`, `r0` (radius at `from`), `r1` (radius at `to`), `color`.
Both the viewer and Blender draw it.

### `figure`

| Key | Meaning |
| --- | --- |
| `pos`, `facing`, `height`, `color` | Feet position, heading (0 faces +y), height, clothing |
| `pose` | `stand` or `sit` |
| `build` | `slim`, `heavy`, or leave out |
| `hair` | `short`, `long`, `bun`, `ponytail` (swings when they walk). Every style sits on one cap: a straight fringe above the brows, down to the nape at the back |
| `face` | `true` adds eyes, brows and a mouth that can act. Every figure has a small wedge nose, with or without a face |
| `scarf` | `[from, to]`: a red scarf worn during that time |
| `held` | `[{hand, size, pos, rot, color, show}]`: boxes in a hand, `r` or `l`. With the arm hanging, the hand is at about z -0.3 |
| `hat` | `cap`, `brim` |
| `coat` | `true` for a long coat |
| `skin`, `hair_color` | `[r, g, b]` |
| `label` | Name tag text in the viewer's free orbit; `false` hides it. Defaults to `name` |
| `path` | `[{t, pos, facing, pose, gait, lean, arm, head}]`: walk or run between keys |
| `cutout` | The character's own pictures in place of the block figure: see Cutouts |
| `portrait`, `portrait_size` | One picture on the block figure's head: see Portraits |
| `glb` | A rigged model to use in place of a standing figure. The viewer loads `viewer/standin.glb`; Blender loads the file at this path and holds its first pose |

On a path, a figure turns to face where it walks unless the key sets `facing`. `pose: "sit"`
on a key seats it from that key on. `lean` bends it forward at the hips and `arm` raises the
right arm, both in degrees, blended between keys. `head` turns the head on the neck, in degrees,
positive to the figure's left. A change of `facing` between two keys is a smooth turn.

### Cutouts: the character from their sheet

A figure can be drawn with the character's own pictures instead of blocks. It stays in the 3D set: a flat
card that stands where the figure stands, turns to whichever camera is looking, and shows the view of the
sheet that camera would see. Viewer only.

```json
{"kind": "figure", "name": "Boss", "height": 1.76, "pos": [0, 2, 0], "facing": 180,
 "cutout": {"front": "cast/boss/front.png", "front_left": "cast/boss/front_left.png",
            "left": "cast/boss/left.png", "back": "cast/boss/back.png",
            "close": {"front": {"src": "cast/boss/face.png", "at": [0.4955, 0.9289, 0.3298]}}}}
```

| Key in `cutout` | Meaning |
| --- | --- |
| `front`, `front_left`, `left`, `back_left`, `back`, `back_right`, `right`, `front_right` | One transparent picture each, trimmed to the body. `left` is a character looking at the left edge of the picture. Any of them may be missing: the nearest one is used, mirrored for the other side |
| `close` | By view, a sharper portrait laid over the head when a camera is near: `src`, and `at`, its center x, center y (from the feet) and width, as parts of the body picture |
| `from` | How far up the body the pictures start, 0 to 1, for a sheet that is cut off at the thigh. Nothing is drawn below, so stand the figure behind something |

A picture's path is relative to the scene file. A cutout walks, runs, sits, crouches and leans by the same keys as the
block figure. `arm`, `elbow`, `head`, the face keys, `held`, `hat`, `coat` and `scarf` do nothing on one: it wears and holds
what the sheet shows. Until a picture loads, or when none does, the block figure stands there.

Cut a sheet with `tools/cutout.swift` (macOS 14 or later; it runs on the machine and sends nothing):

```bash
swift tools/cutout.swift boss-sheet.jpg cast/boss --views front,front_left,left,back,face,face_left
```

It writes one picture per panel and `cutout.json`, the `cutout` object ready to paste. `--grid` and `--cols` say how the
sheet is laid out when it is not three panels by two.

### Portraits: a face on a block figure

The quick way: `"portrait": "cast/boss/face.png"` puts one picture on a block figure's head, turned to the camera. The body
keeps every key a block figure has. From behind, the block head shows. `portrait_size` scales it; 1.3 heads unless given.
A picture with a transparent background goes on as it is; a plain photo is cut to an oval, so crop it near the head.

Or drop a picture on the stage: it goes on the nearest block head, in every shot that has that figure, until the page is
reloaded. Name it as `portrait` in the scene file to keep it.

More path keys, all blended between keys and 0 when left out:

| Key | Meaning |
| --- | --- |
| `crouch` | 0 stands, 1 sits, anything between hovers. The feet stay put, so `pos` is the feet, about 0.42 m in front of the seat |
| `arm`, `elbow` | Right arm raised forward, and bent, in degrees |
| `arm2`, `elbow2` | The same for the left arm |
| `nod`, `tilt` | Head up (positive) or down; head toward a shoulder |
| `smile`, `brow`, `eyes`, `eyesv` | With `face`: mouth up or down, brows angry (positive) or worried, eyes sideways, eyes up. About -1 to 1 |

### How a figure walks

Keys say where a figure is and when; the legs follow from that. Both renderers draw the same pose for
the same moment, and a moment always gives the same pose, so scrubbing works.

- **Walk or run.** Up to 2.1 m/s it walks, above that it runs. `gait: "walk"` or `gait: "run"` on a key
  decides for the stretch that starts there. The speeds are for a figure 1.75 m tall and scale with `height`.
- **Stride.** The faster it goes, the longer the stride and the quicker the steps: a walk at 1.3 m/s takes about
  1.4 m for two steps, a run at 4.5 m/s about 3 m.
- **Feet.** The foot that carries the weight stays where it landed while the body passes over it, and follows
  the floor when the path climbs or drops. A stretch that goes against `facing` is walked backward.
- **Setting off and stopping.** Every walk starts and ends as the feet pass each other, and the pose settles in
  0.3 seconds. A move too short for one step is made standing.
- **Reaching.** With `arm` or `arm2` raised, the walk doesn't sway, twist or lean the body, so a hand stays on
  what it holds.

Limits: a figure that moves sideways steps in place, so its feet slide. A figure with `crouch` above 0 keeps its
legs in the crouch and slides. A `glb` model plays its own walk.

The walk and run are ported from [Gait Motion](https://github.com/na-bey/gait-motion) (MIT). Its notice is in the
code: the `gait:start` block of `viewer/index.html`, and `blender/gait.py`. Change the two together.

## Lights

```json
"lights": {"ambient": 0.012, "list": [
  {"kind": "spot", "pos": [0, -13.3, 4.15], "look_at": [0, 13.1, 4.2], "angle": 15, "power": 1, "color": [1, 0.96, 0.88]},
  {"kind": "area", "pos": [0, 12.9, 4.2], "look_at": [0, -13, 2.5], "size": [11.5, 4.9], "power": 1}
]}
```

| Key | Meaning |
|---|---|
| `ambient` | Light from everywhere, 0 to 1. Keep it near 0 for a dark room |
| `kind` | `spot` (a cone, `angle` degrees wide), `area` (a glowing panel, `size` wide and high), or `point` |
| `pos`, `look_at` | Where it is and where it aims; a point light needs only `pos` |
| `power` | Relative brightness; 1 is a sensible start |
| `color` | `[r, g, b]` |
| `show` | `[from, to]`: the light is on only during that time, for a flare or a blackout |

`exposure` beside `ambient` multiplies every light in the viewer only, to match a dark scene to the renderer.

A scene with `lights` is lit only by them. The two tools do not match exactly: Blender renders
real shadows and a true area light, and the viewer draws no shadows and stands an area light in
with a point set back behind the panel. Judge the mood in both, and the final look in Blender.
A `beam` is drawn, not a light: pair it with a spot along the same line. Keep cameras outside
the beam's cone, or it washes over the frame.

## Cameras

| Key | Meaning |
|---|---|
| `name`, `note` | The name and the line stamped on the frame |
| `lens` | Focal length in mm on a 36 mm sensor |
| `pos`, `look_at` | Where it stands and what it aims at |
| `move` | `{seconds, pos, look_at}`: where it ends up, eased in and out |

| `path` | `[{t, pos, look, lens, roll}]`: a smooth move through every key, used in place of `move`. Two equal keys in a row hold still |
| `shake` | Handheld drift in meters, about 0.006 to 0.025 |

A camera's clock starts when its shot starts in the cut.

## A film

A film is many scenes on one clock. `film.json` lists the shots and one or more cuts; each shot is
its own scene file beside it, `<shot>.json`, with its clock starting at 0 and one camera. An
optional `<shot>.jpg` is its thumbnail.

```json
{
  "title": "No Dark",
  "shots": {
    "01": {"title": "The photograph", "note": "Pulls back to Mila.", "seconds": 5,
           "camera": {"lens": 50, "pos": [0, 0, 1.6], "look_at": [0, 2, 1.6], "path": []},
           "captions": [{"at": 1.6, "len": 2.2, "who": "Mila", "line": "You still show their films."}]}
  },
  "cuts": {
    "A": {"title": "The miss", "shots": ["01", "02", "A30"]},
    "B": {"title": "The hit", "shots": ["01", "02", "B30"]}
  }
}
```

Cuts can share shots, which is how two endings are compared. The viewer opens `film.json` beside
the page, or `?scene=path/to/film.json`; a film cannot be opened by dropping the one file, since its
shots are separate. It starts in "Cameras in 3D": every camera of the cut is a numbered body with
its path, and the one shooting now is orange. Shots are built as they are needed, and playback
drops frames rather than slowing down. Films are viewer-only: the Blender renderer takes one shot's
scene file at a time. Leave `path` out of a camera that does not move. A film sets its frame with
`"aspect": "21:9"` beside `title`; it holds for every shot, and the shots' own `aspect` is not read.

### Voices

`voices` on the film says who sounds how, and `feel` on a caption says how that line is said. A voice
server on your computer speaks them: [voices.md](voices.md).

### Music

`music` in `film.json` is one list for every cut. A cue starts on a shot, so it plays in each cut that
has the shot and moves with it when a shot is made longer or shorter.

```json
"music": [
  {"src": "music/wait.mp3", "shot": "10", "stop": {"B27": 1.42, "S24": 0.95}},
  {"src": "music/loss.mp3", "shot": "C36", "at": 1}
]
```

| Field | Meaning |
|---|---|
| `src` | The audio file, relative to `film.json`. MP3 plays everywhere |
| `shot` | The shot it starts on. A cut without that shot does not play the cue |
| `at` | Seconds into that shot, 0 if left out |
| `stop` | `{shot: seconds}`: where it is cut dead. The first one reached in the cut counts; without any it plays to the end of the file |

Cues may overlap. Trim, level and fade the file itself; the viewer plays it as it is. The browser
allows no sound before the first click or key. Music plays at normal speed only, is silent while
paused or while a shot is being built, and is viewer-only: the Blender renderer writes silent clips.
