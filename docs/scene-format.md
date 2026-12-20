# The scene format

A scene is one JSON file. Units are meters, z is up, angles are degrees, times are seconds
on the cut's clock. Colors are `[r, g, b, a]` from 0 to 1.

The live viewer and `blender/previz.py` both play everything on this page, with three
exceptions, marked below: name tags are viewer-only, the title is viewer-only, and the two tools
find a rigged stand-in in different places.

## Top level

| Key | Meaning |
| --- | --- |
| `film`, `scene` | Shown in the viewer's title bar |
| `render` | `{width, height, fps, background}` |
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
| `glow` | The box gives off its own color at this strength, such as a screen or a lamp. It does not light other things |
| `keys` | `[{t, pos, rot}]`: move and turn over time |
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
| `hair` | `short`, `long`, `bun` |
| `hat` | `cap`, `brim` |
| `coat` | `true` for a long coat |
| `skin`, `hair_color` | `[r, g, b]` |
| `label` | Name tag text in the viewer's free orbit; `false` hides it. Defaults to `name` |
| `path` | `[{t, pos, facing, pose, lean, arm, head}]`: walk between keys |
| `glb` | A rigged model to use in place of a standing figure. The viewer loads `viewer/standin.glb`; Blender loads the file at this path and holds its first pose |

On a path, a figure turns to face where it walks unless the key sets `facing`. `pose: "sit"`
on a key seats it from that key on. `lean` bends it forward at the hips and `arm` raises the
right arm, both in degrees, blended between keys. `head` turns the head on the neck, in degrees,
positive to the figure's left.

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

A camera's clock starts when its shot starts in the cut.
