# Code to video: the next wave in AI filmmaking

*Infrastructure as code made shipping software reproducible. Code to video will do the same for film.*

Read it on norik.io: [Code to video: the next wave in AI filmmaking](https://norik.io/posts/code-to-video).

**Summary:** code to video means describing a film as files (sets, people, cameras, cuts, music) that a
machine can play, diff and rebuild, before anything is generated. This post walks through a whole
four-ending thriller made that way, how its previz works, and why reproducible artifacts will change
AI filmmaking the way infrastructure as code changed how software ships.

---

## Ever generated the perfect shot, and never been able to get it back?

You type a prompt, wait, pay, and get something close. You tweak one word and the character's coat
changes color, the room moves, the camera flips sides. Three hours later you have forty clips, a folder
called `final_v7_REAL`, and no idea which prompt made the one you liked. Change the ending and you start
again.

That is what AI filmmaking looks like right now, and it is exactly what servers looked like before
infrastructure as code. **Code to video** is the way out: the film lives in files first, and generation
comes last.

## What infrastructure as code actually changed

Before Terraform and its cousins, a server was a pet. Someone clicked through a console, installed
things by hand, and the machine drifted until nobody dared touch it. Infrastructure as code didn't make
servers faster. It made them:

- **Reproducible.** Delete it, rebuild it, get the same thing.
- **Reviewable.** A change is a diff someone can read before it ships.
- **Versioned.** Every state has a history, and rolling back is a commit.
- **Plannable.** `terraform plan` shows what will change, and what it will cost, before anything does.
- **Automatable.** Once the system is text, a program, and now an agent, can write it.

Every one of those is missing from AI video today. A generated clip is a pet: you can't rebuild it,
diff it, or plan it.

## Code to video, in one film

To test the idea we made **Dark Times**, a short thriller set in one cinema, entirely as code. A
projectionist, Anton, runs the film for an occupied city's governor and his generals. His daughter
Mila has her own plan for the same night. There are four endings: the miss, the hit, the general dies,
the general escapes.

All four are in [the Precinema repo](https://github.com/NorikDavtian/precinema/tree/main/films/no-dark),
and they play in the browser in a few seconds: 60 shots, four cuts of about two and a half minutes each,
camera moves, lights, captions and a score. Not one frame of video was generated to make or watch them.
Cost so far: zero.

### The lowrez previz is the point

The figures are blocks with faces. The theater is boxes and a projector beam. That's deliberate.

Previz has always been where films get decided: where the camera goes, how long a shot holds, what the
audience sees first. Generation is the expensive, slow, random step. So you do the deciding in the cheap,
fast, exact step, and only generate what's already approved. A block that walks to the right mark at
the right second with an 85 mm lens on it tells you more about a shot than a beautiful clip of the
wrong one.

Because it's low-res, it's instant. You can try four endings in an afternoon. You can hand the whole
thing to a critic, or an agent playing one, and get notes on the cut, not on the rendering.

## The architecture of the previz

Precinema is four layers, each one plain text that the next one reads.

### 1. Generators: Python that writes shots

Small Python scripts write the film. One function builds the hall (rows of seats, the screen, the booth),
another seats a crowd, another makes Anton turn a crank. A shot is a few lines that put people on paths
and a camera on a move:

```python
put("S28", 3, hall(crowd(...)), lights, [(0, cam_from, look_at, 24), (3, cam_to, look_at, 28)])
```

Because shots are made by code, a change ripples. Move the governor's seat once and every shot that
looks at him follows. Lengthen the crank and every gun shot gets it.

### 2. Scene files: one JSON per shot

Each generator writes a scene file: the objects (boxes, beams, figures with heights, hats, coats and
timed paths), the lights (spots, areas, points, each with when it's on), and the cameras, with a real
focal length on a 36 mm sensor and a move over time. It's small enough to read, and it diffs cleanly:

```json
{"kind": "figure", "name": "Mila", "height": 1.62, "hair": "ponytail", "scarf": [0.8, 0.1, 0.1],
 "path": [{"t": 0, "pos": [-6.6, 9.6, 0]}, {"t": 0.9, "pos": [-6.2, 10.4, 0]}]}
```

This is the layer agents write. An agent doesn't need to know how to animate. It needs to know where
someone stands at second two.

### 3. The film file: shots, cuts, endings and music

`film.json` joins the scenes into cuts. A cut is just a list of shots with lengths, so four endings are
four lists that share their first two minutes. Branching a story is as cheap as branching code.

Music is in the same file, tied to shots rather than to seconds:

```json
{"src": "music/wait.mp3", "shot": "10", "stop": {"B27": 1.42, "S24": 0.95}}
```

That cue starts on shot 10 and is cut dead at a different moment in each ending: on the pistol in one,
on the bag hitting the floor in another. Retime a shot and the music moves with it.

### 4. The player: one HTML file

The viewer is a single HTML file using three.js. It reads the film file and the scene files, builds each
set, and plays the cut live: through each camera's real lens, with the shot list beside it like an
editor's rail. **Cameras in 3D** pulls back to show every camera in the set as a numbered body with its
path, with the live one in orange and a monitor of what it sees. You can orbit to a new angle and copy it
as a camera, trim a shot and copy the cut list, step frame by frame, or link to a moment. The score
plays through Web Audio, kept in sync with the picture.

When you do want files (stills for a look page, a turntable of a character) the same scene files render
in Blender, headless.

## Five crafts that code to video makes exact

### Blocking

Blocking is who stands where, when. In Dark Times every person is on a timed path: Mila is at the aisle
seat at 0.0 s, at the rail at 0.9 s, and turned toward the booth by 1.3 s. Leaning, sitting, reaching and
nodding are keyed the same way. Because positions are numbers, continuity holds by construction. The
governor sits in the same seat in all 60 shots because there is only one seat, written once. When the
director says "she should get there a beat later," that's one number, and every camera that sees her
picks it up.

### Camera

Every camera has a real focal length on a full-frame sensor, a position, a point it looks at, and a move
over time: push in, track along a row, arc around a face. The over-the-shoulder talk between Anton and
Mila is two cameras crossing the line correctly because you can see both bodies in 3D. **Cameras in 3D**
shows the whole rig at once. Fly anywhere in free orbit, and **Copy this view as a camera** turns the angle
you found into a line of JSON. A lens change is a diff: "S28, 24 → 28 mm."

### Repeatable setup

Films reuse sets the way software reuses modules. The hall (about 1,500 parts), the crowd, the projector
booth and the hand-cranked gun are each one function, called in every shot that needs them. Rebuild the
film from scratch and you get the same frames. Change the booth window once and it changes in every shot
it appears in. That's the infrastructure-as-code promise, applied to a set: no drift, no "which version of
the room is this."

### Concept illustration

The previz decides where things go. Concept art decides what they look like. For Dark Times the crew wrote
a cast and a scene list, and stills were made for each: character sheets for Anton, Mila, the governor
and the generals, and one frame per key scene at 21:9. They live on the film's **Look and sound** page,
next to the music. Blender renders the same scene files as lit stills, so the concept frame and the
blocking agree on the camera. When generation comes, the sheets are the references and the previz is
the staging.

### Dynamic storyboarding

A storyboard is usually a wall of drawings you redraw when anything changes. Here the storyboard moves.
Each shot in the rail has a thumbnail, a lens, a one-line note and a time, and it plays as a cut, with
music. Make a shot shorter and the board retimes. Branch the ending and you have a second board that
shares the first two minutes. Captions run like subtitles, so you read the scene while you watch it. It's
the board, the animatic and the edit decision list in one, and it's still just files.

## Reproducible artifacts change how films are made

Put those four layers together and filmmaking gets the properties software got:

| Infrastructure as code | Code to video |
|---|---|
| Rebuild the server from the file | Rebuild the shot from the scene file, same frame every time |
| Review a diff before it ships | Review a cut change in a pull request: "S28 is 0.5 s longer, camera 4 mm wider" |
| Branch, test, merge | Branch the ending, screen both, merge the one that works |
| `plan` before `apply` | Previz before you pay for a single render |
| Modules you reuse | A hall, a crowd, a crank gun, reused across 60 shots |
| CI runs on every commit | Critics score every cut |

The generated video doesn't go away. It becomes the last step, the `apply`: the approved previz shot,
its camera, its blocking and its timing go to a video model as the spec, not a prompt it has to guess
from. That's what makes it consistent (we wrote about
[consistency in AI filmmaking](https://norik.io/posts/how-to-achieve-consistency-in-ai-film-making)
before), and it's why a reshoot is a re-run, not a reroll.

## A crew of agents that work in files

Once the film is text, agents can do real crew jobs on it. We built a crew of 28 roles: head writer,
director, director of photography, previz artist, editor, composer, sound designer, continuity,
producer, an audience panel and a film critic, each with its own brief and its own lane. They argue the
story in a story meeting, block it in previz, screen it, and score the cuts, and the filmmaker approves
every step that costs money.

They're a plugin now, [AI Film Production Team](https://github.com/NorikDavtian/ai-film-production-team). If your agent
runs Claude Code, install the whole crew:

```text
/plugin install ai-film-production-team --marketplace NorikDavtian/ai-film-production-team
```

Then ask it to start a film. More on how these agents fit together in
[agentic video workflow](https://norik.io/posts/agentic-video-workflow) and
[2D image to code to AI video](https://norik.io/posts/2d-image-to-code-to-ai-video-workflow).

## Where Cnemai comes in

Precinema is where a film gets decided. [Cnemai](https://cnemai.com) is where it gets made.

Cnemai is the studio for taking an idea, a script, a brief or a song to a finished cut: a Copilot that
plans with you, cast and location sheets that keep characters the same from shot to shot, takes you can
compare, and a real editor with versions you can roll back. Your agent can drive it too, through its
MCP connection, exporting a cut as data, editing it, and importing it back: code to video, all the way to
the final film.

**If you're an AI filmmaker, get your hands on it.** Start at [cnemai.com](https://cnemai.com).

### More on Cnemai

- [How to achieve consistency in AI filmmaking](https://norik.io/posts/how-to-achieve-consistency-in-ai-film-making)
- [Agentic video workflow](https://norik.io/posts/agentic-video-workflow)
- [2D image to code to AI video](https://norik.io/posts/2d-image-to-code-to-ai-video-workflow)
- [Cnemai](https://cnemai.com)

---

The next wave of AI video won't be a better prompt box. It'll be films you can rebuild, review and
branch, made by people and agents working on the same files. Clone the repo, open Dark Times, and change
an ending.
