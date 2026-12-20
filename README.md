# Precinema

**Block a scene in the time it takes to describe it. Watch it in 3D before a single frame is paid for.**

![The cinema hall in free orbit: every camera drawn as a wire frame, with a monitor showing what the cut sees](docs/img/hero.png)

Precinema turns one small JSON file into a staged, moving, cut-together scene: a set, people who
walk and sit, a beam of light, and cameras with real lenses. You watch it live in the browser,
orbit the set, try a longer lens, trim a shot, and copy the result straight back into the file.

No video is rendered to look at it. Nothing is paid for. Change a number and reload.

| | |
|---|---|
| ![Tomas walks down the aisle toward an 85 mm lens](docs/img/walk.png) | ![The close shot on his face as a guest fades in behind him](docs/img/face.png) |
| Shot B: he walks toward an 85 mm lens | Shot E: the close-up, a guest arriving behind him |

## Thirty seconds to a scene

```bash
git clone git@github.com:NorikDavtian/precinema.git && cd precinema
python3 -m http.server 8792 --bind 127.0.0.1
```

Open <http://127.0.0.1:8792/viewer/>. The cinema hall example plays at once.

There is nothing to install and nothing to build: the viewer is one HTML file.

## What you can do with it

- **Watch the cut.** Shots play in order at the lengths the scene file gives them.
- **Look through any camera** at its real focal length, on a 36 mm sensor.
- **Orbit the set freely** with every camera drawn as a wire frame, and a monitor in the corner
  showing what the cut sees at that moment.
- **Try a lens.** Step from 14 to 135 mm and see the frame change.
- **Retime the cut.** Pick a shot in the bar, make it shorter or longer, copy the cut list.
- **Find a new angle.** Fly to it in free orbit and copy the view as a camera.
- **Step by frame**, slow down to quarter speed, switch on thirds and a safe area.
- **Link to a moment:** `?view=free&t=12.6&paused=1` opens that view at that second.

## A scene is just data

```json
{
  "film": "House Lights", "scene": "2, the hall",
  "objects": [
    {"kind": "box", "name": "floor", "pos": [0, 0, -0.05], "size": [17, 27, 0.1]},
    {"kind": "beam", "name": "beam", "from": [0, -13, 4], "to": [0, 13, 4], "r0": 0.1, "r1": 3},
    {"kind": "figure", "name": "Tomas", "height": 1.72, "hat": "cap", "coat": true,
     "pos": [0, -6.3, 1.76],
     "path": [{"t": 2, "pos": [0, -6.3, 1.76]}, {"t": 6, "pos": [0, -1, 1.1]}]}
  ],
  "cameras": [
    {"name": "B_up_the_aisle", "lens": 85, "pos": [0.25, 7.9, 1.25], "look_at": [0, -5, 2.7],
     "move": {"seconds": 3, "pos": [0.25, 7.4, 1.3], "look_at": [0, -3, 2.4]}}
  ],
  "cut": [{"camera": "B_up_the_aisle", "seconds": 3}]
}
```

Meters, z up, seconds. Boxes can hinge and move on keys. Figures have a build, hair, a hat, a
coat, a name tag, and can walk a path, lean, reach and sit. Anything can appear on cue and fade
in. The whole format is one page: [docs/scene-format.md](docs/scene-format.md).

Because it is data, an agent can write it. That is the point: a director describes the scene,
an agent stages it, and everyone looks at the same set before a render is ordered.

## Keys

| Key | Does |
|---|---|
| Space | Play and pause |
| `,` and `.` | One frame back, one frame forward |
| `0` | The cut |
| `1` to `9` | Look through that camera |
| `F` | Free orbit with the monitor |
| `[` and `]` | Wider lens, longer lens |
| `G` | Frame guides |
| `N` | Name tags |

Drop a scene file on the picture to open it, or pass `?scene=path/to/scene.json`.

## Stills and clips, when you need files

`blender/previz.py` renders the same scene with the Blender you already have, with no window
open. For each shot of the cut it writes a still and a clip, then joins the clips into `cut.mp4`
and the stills into a contact sheet.

```bash
blender -b -P blender/previz.py -- examples/hall/scene_v3.json out
```

It needs Blender 4.x and `ffmpeg` on the path. Add `--stills-only` for one frame per shot.

The renderer plays what the viewer plays: paths, leaning, reaching and sitting, objects that
appear and fade in, hinged props, shaped figures and the cut list. It leaves out name tags, and
a rigged stand-in holds its first pose.

## What is in here

| Path | What |
|---|---|
| `viewer/index.html` | The live 3D viewer |
| `blender/previz.py` | The headless Blender renderer |
| `docs/scene-format.md` | The scene format, and what each tool supports |
| `examples/hall/scene_v3.json` | The cinema hall: five shots, a folding seat, an arriving audience |
| `examples/hall/scene_v1.json` | The first static version: three cameras, nothing moves |
| `examples/hall/make_scene_v1.py` | The script that wrote version 1 |

## A rigged stand-in

A figure with a `glb` key is replaced by a rigged model. The viewer looks for it at
`viewer/standin.glb`; the Blender renderer reads the path in the scene file. Models are not
kept in this repo.

## Rough edges

- A figure snaps from standing to seated, and turns in one frame.
- Figures cannot bend their knees while standing, so a low reach stops short.
- Camera moves ease the way Blender's do, but the match is approximate.
- The viewer loads three.js from a CDN, so it needs a network connection.
