# Precinema

**Block a scene in the time it takes to describe it. Watch it in 3D before a single frame is paid for.**

![The last shot of the example: one projector beam, a man in his seat, and the house filling around him](docs/img/hero.png)

Precinema turns one small JSON file into a staged, moving, cut-together scene: a set, people who
walk and sit, lights, and cameras with real lenses. You watch it live in the browser,
orbit the set, try a longer lens, trim a shot, and copy the result straight back into the file.

No video is rendered to look at it. Nothing is paid for. Change a number and reload.

| | |
|---|---|
| ![Tomas walks down the aisle under the beam](docs/img/walk.png) | ![The close shot: he turns his head as a guest arrives behind him](docs/img/face.png) |
| Shot B: he walks toward a 50 mm lens, the beam over his head | Shot E: he hears a seat fold behind him and looks |

## Install

### With an agent: one line

Add Precinema to Claude Code as a plugin:

```text
/plugin install precinema --marketplace NorikDavtian/precinema
```

Then ask it to open the previz. The `precinema` skill, the concept illustrator's and storyboard artist's
tool, clones this repo if it isn't there, serves the viewer and gives you the link. Already in this repo?
Open it in Claude Code, and the skill is there. For a whole film crew to go with it, see [The crew](#the-crew).

### By hand

Nothing to build: the viewer is one HTML file. Clone the repo and serve it:

```bash
git clone https://github.com/NorikDavtian/precinema.git && cd precinema
python3 -m http.server 8792 --bind 127.0.0.1
```

Then open:

- <http://127.0.0.1:8792/viewer/> for the cinema hall example
- <http://127.0.0.1:8792/films/no-dark/player/> for the whole film, Dark Times

## A whole film: Dark Times

[`films/no-dark/`](films/no-dark/) is a four-ending thriller made entirely this way: 62 shots, four cuts of about two and a half minutes, camera moves, lights, captions and a score, all from data. Open <http://127.0.0.1:8792/films/no-dark/player/> once the server from [Install](#install) is running. Why we think this is the next wave: [Code to video](https://norik.io/posts/code-to-video) (source: [docs/code-to-video.md](docs/code-to-video.md)).

## Thirty seconds to a scene

With the server from [Install](#install) running, open <http://127.0.0.1:8792/viewer/>. The cinema hall example
plays at once.

## What you can do with it

- **Watch the cut.** Shots play in order at the lengths the scene file gives them.
- **Look through any camera** at its real focal length, on a 36 mm sensor.
- **See every camera in the set.** "Cameras in 3D" shows each one as a numbered body with the path
  it travels. The one shooting now is orange, and a monitor in the corner shows what it sees. Click a
  camera to go to its shot.
- **Play a whole film.** A film file joins many scenes into one or more cuts, with captions, so two
  endings can be compared, and music tied to its shots.
- **Cast it with 2D cutouts.** Cut a character sheet with one command and the character stands in the set as themselves, seen from the right side, walking and running. Or drop a portrait on a block figure's head. See [Cutouts](docs/scene-format.md#cutouts-the-character-from-their-sheet).
- **Try a lens.** Step from 14 to 135 mm and see the frame change.
- **Retime the cut.** Pick a shot in the bar, make it shorter or longer, copy the cut list.
- **Find a new angle.** Fly to it in free orbit and copy the view as a camera.
- **Light it.** A scene with lights is lit only by them; `L` switches on a work light to block by.
- **Watch it like a film.** The viewer is laid out as the Cnemai player page: the picture with its controls on it, and a rail of the shots, each with a thumbnail, lens, note and time. Pick a row to jump to the shot.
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
coat, a name tag, and can walk a path, lean, reach, sit and turn their head. Anything can appear
on cue and fade in. Lights are a spot, an area or a point, and any box can glow. The whole format is one page: [docs/scene-format.md](docs/scene-format.md).

Because it is data, an agent can write it. That is the point: a director describes the scene,
an agent stages it, and everyone looks at the same set before a render is ordered.

## Keys

| Key | Does |
|---|---|
| Space | Play and pause |
| `,` and `.` | One frame back, one frame forward |
| `0` | The cut |
| `1` to `9` | Look through that camera |
| `F` | Cameras in 3D, with the monitor |
| `[` and `]` | Wider lens, longer lens |
| `G` | Frame guides |
| `L` | Work light, in a scene with lights |
| `N` | Name tags |

Drop a scene file on the picture to open it, or pass `?scene=path/to/scene.json`.

## The crew

The 28 crew roles have their own repo now: [AI Film Production Team](https://github.com/NorikDavtian/ai-film-production-team).

```text
/plugin install ai-film-production-team --marketplace NorikDavtian/ai-film-production-team
```

Its Concept and Previz Artist can stage scenes here. The older `film-crew` plugin in this repo still
works but gets no updates. If you have it, install the new one and remove it, because the skills overlap:

```text
/plugin uninstall film-crew@precinema
```

## Stills and clips, when you need files

`blender/previz.py` renders the same scene with the Blender you already have, with no window
open. For each shot of the cut it writes a still and a clip, then joins the clips into `cut.mp4`
and the stills into a contact sheet.

```bash
blender -b -P blender/previz.py -- examples/hall/scene_v4.json out
```

It needs Blender 4.x and `ffmpeg` on the path. Add `--stills-only` for one frame per shot.

The renderer plays what the viewer plays: paths, leaning, reaching and sitting, objects that
appear and fade in, hinged props, shaped figures, lights and the cut list. It leaves out name
tags, and a rigged stand-in holds its first pose. A scene with lights renders in EEVEE, with
shadows the viewer does not draw; a scene without them renders flat in Workbench.

A large set takes time to build before the first frame: the hall, about 1,500 parts, takes two
and a half minutes to build and then about 1.5 seconds a frame.

## What is in here

| Path | What |
|---|---|
| `viewer/index.html` | The live 3D viewer |
| `blender/previz.py` | The headless Blender renderer |
| `blender/gait.py` | How a figure walks and runs, the same as in the viewer. Ported from [Gait Motion](https://github.com/na-bey/gait-motion), MIT |
| `plugin/skills/` | `precinema`, the skill for this tool, and the older film crew, which has [moved](#the-crew). `.claude/skills` links here |
| `.claude-plugin/marketplace.json`, `plugin/.claude-plugin/plugin.json` | The plugins that install them |
| `films/no-dark/` | A whole film: generators, 62 scene files, the player with four endings, the music and its credits |
| `docs/code-to-video.md` | The post: code to video, and the architecture of the previz |
| `docs/scene-format.md` | The scene format, and what each tool supports |
| `docs/tutorials/dark-times-on-cnemai/` | Step-by-step log of making Dark Times on Cnemai, for an onboarding walkthrough series |
| `examples/hall/scene_v4.json` | The cinema hall, lit: six shots, a folding seat, a head turn, the house filling |
| `examples/hall/make_scene_v4.py` | The script that wrote version 4 from version 3's set |
| `examples/hall/scene_v3.json` | The version before lights: five shots, evenly lit |
| `examples/hall/scene_v1.json` | The first static version: three cameras, nothing moves |
| `examples/hall/make_scene_v1.py` | The script that wrote version 1 |

## A rigged stand-in

A figure with a `glb` key is replaced by a rigged model. The viewer looks for it at
`viewer/standin.glb`; the Blender renderer reads the path in the scene file. Models are not
kept in this repo.

## Rough edges

- `pose: "sit"` snaps from standing to seated; use `crouch` for a figure that sits down on camera.
- Camera moves ease the way Blender's do, but the match is approximate.
- The viewer loads three.js from a CDN, so it needs a network connection.
