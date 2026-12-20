# The scene format

A scene is one JSON file. Units are meters, z is up, angles are degrees, times are seconds
on the cut's clock. Colors are `[r, g, b, a]` from 0 to 1.

The **Viewer** column says what the live viewer plays. The **Blender** column says what
`blender/previz.py` renders today. The renderer is behind the viewer (issue #2).

## Top level

| Key | Meaning | Viewer | Blender |
|---|---|---|---|
| `film`, `scene` | Shown in the title bar | yes | no |
| `render` | `{width, height, fps, background}` | fps, background | yes |
| `objects` | Everything on the set | yes | partly |
| `cameras` | The cameras | yes | yes |
| `cut` | `[{camera, seconds}]`: the shots in order. Without it, every camera plays once | yes | no |

## Objects

Every object has `kind`, a `name`, and may have `show: [from, to]` (`to` may be `null`)
to exist only for part of the scene, with `fade` seconds to fade in. `show` and `fade`
are viewer-only.

### `box`

| Key | Meaning | Viewer | Blender |
|---|---|---|---|
| `pos`, `size`, `color` | Center, full size, color | yes | yes |
| `rot` | `[x, y, z]` rotation | yes | yes |
| `array` | `{count, step}`: repeat the box along a step | yes | yes |
| `keys` | `[{t, pos, rot}]`: move and turn over time | yes | no |
| `pivot` | A point the box hinges on; `keys` then only need `rot` | yes | no |

### `beam`

A cone of light: `from`, `to`, `r0` (radius at `from`), `r1` (radius at `to`), `color`.
Both the viewer and Blender draw it.

### `figure`

| Key | Meaning | Viewer | Blender |
|---|---|---|---|
| `pos`, `facing`, `height`, `color` | Feet position, heading (0 faces +y), height, clothing | yes | yes |
| `pose` | `stand` or `sit` | yes | yes |
| `build` | `slim`, `heavy`, or leave out | yes | no |
| `hair` | `short`, `long`, `bun` | yes | no |
| `hat` | `cap`, `brim` | yes | no |
| `coat` | `true` for a long coat | yes | no |
| `skin`, `hair_color` | `[r, g, b]` | yes | no |
| `label` | Name tag text; `false` hides it. Defaults to `name` | yes | no |
| `path` | `[{t, pos, facing, pose, lean, arm}]`: walk between keys | yes | no |
| `glb` | A rigged model to use in place of the figure | `viewer/standin.glb` | the file at that path |

On a path, a figure turns to face where it walks unless the key sets `facing`. `pose: "sit"`
on a key seats it from that key on. `lean` bends it forward at the hips and `arm` raises the
right arm, both in degrees, blended between keys.

## Cameras

| Key | Meaning |
|---|---|
| `name`, `note` | The name and the line stamped on the frame |
| `lens` | Focal length in mm on a 36 mm sensor |
| `pos`, `look_at` | Where it stands and what it aims at |
| `move` | `{seconds, pos, look_at}`: where it ends up, eased in and out |

A camera's clock starts when its shot starts in the cut.
