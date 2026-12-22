# Dark Times: a whole film as code

Code name *No Dark*, which is why it lives in `films/no-dark/`.

A 21:9 thriller in one cinema, blocked, lit, shot, cut and scored as previz, with four endings.
Nothing here was rendered as video to watch it: the film plays live in the browser from data.

**The story.** In an occupied city, Anton runs the projector at the theater where the governor and his
generals will watch a film tonight. His daughter Mila, red scarf and ponytail, has her own plan for the
same night, and neither knows about the other's. The four endings split on one moment:

| Ending | What happens | Length |
|---|---|---|
| A, The miss | Mila's shot misses the governor by an ear, and she is caught before a second | 2:37 |
| B, The hit | Her shot lands | 2:20 |
| C, The general dies | Anton opens up from the booth with a hand-cranked gun; the general dies, and so does Mila, in the crossfire | 2:47 |
| D, The general escapes | Mila escapes; Anton does not | 2:47 |

C and D reach FIN over a holed, burning screen and then go one shot further, the opposite of the dark Mila asks
for: the camera zooms out up the aisle as the fire takes the whole screen, the projector goes out, and the hall
stays lit, brighter than anywhere else in the film. In C Anton stands in it with the scarf; in D nobody is left.
The city, people and events are fictional.

## Watch it

```bash
python3 -m http.server 8792 --bind 127.0.0.1
```

Open <http://127.0.0.1:8792/films/no-dark/player/>, pick an ending under the picture, and click
**♪ Turn on sound**. **Look and sound** shows the cast and scene stills and the music list, and
**Story meeting** shows how the crew argued the story into shape.

## What is in here

| Folder | What it holds |
|---|---|
| `generators/` | The Python that writes the film. `make_no_dark.py`, `make3.py` and `make_cd.py` write each shot as a scene file; `gun.py` builds the crank gun, the holes, the flames and the fire after FIN; `film3.py` joins the shots into four cuts; `music.py` trims and places the score; `sheet.py`, `shoot.sh` and `run3.sh` render stills in Blender (never more than two at once). They carry the absolute paths of the machine they were written on: change the folder at the top before running them. |
| `scenes/` | 62 scene files, one per shot, and `seconds.json` with their lengths: the set, the people and their paths, the lights, the camera and its move. See `docs/scene-format.md`. |
| `player/` | The film as it plays: the viewer, `film.json` (shots, cuts, music), a still and a scene file per shot, the look page and its images, and the music. |
| `sound/` | The cue sheet, and the credits for the music. |

## Credits

Music by Kevin MacLeod (incompetech.com), licensed under
[Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/), trimmed and leveled:
Dark Times, The Escalation, Iron Horse, Lost Time, Promises to Keep. Full list in `sound/CREDITS.md`.

## Known weak spots

- **The shootout doesn't read yet.** In C and D the gun fires in short, small flashes, and the hall
  doesn't react: the officers stay seated and nobody runs. Only the holes in the screen show it.
- Some stills on the look page are weak (the red scarf in 05, the hunched pose in 07, the photo in 03).
- There are no sound effects yet, so after Mila's shot ending A plays half a minute in silence.
