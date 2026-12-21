# Standing rules for every agent on Dark Times

Dark Times (code name *No Dark*) is a thriller in one cinema, about two and a half minutes, with four endings. The previz in the open Precinema repo (`films/no-dark/`) is the spec: its shots, lenses, camera moves, timing and lines are already decided. Render what the previz shows, and don't rewrite the story.

## Frame and look
- 21:9, always. Never change a shot's shape.
- Period: an occupied city in the 1940s. Wool coats, caps, a hand-cranked projector booth.
- Match the concept frames on the Look and sound page: hyperreal, film grain, haze in the projector beam, muted greens and teal walls against warm amber tungsten.
- The beam is the key light in the hall. The booth is lit by one tungsten work lamp and the projector.

## Cast and places
- Name every sheet that appears in the shot in `conditionOn`: Anton, Mila, the governor, the general, the watcher, the old man, the hall and the booth.
- Mila always wears her red scarf and red ponytail. Anton is the projectionist in the booth. The governor sits in the one reserved seat, and nobody sits before he does.
- To carry the set from shot to shot, pass the approved frame of the previous angle in `refStills`.

## Shots
- One simple action per clip, in one continuous take. Use the shot's lens in millimeters and the previz camera move.
- Put the lines from the previz captions in quotes, one speaker per shot where possible.
- Sound: write in projector whir, reel clicks and the hall's murmur. No music in renders; the score is added in the cut.
- Every render goes on its own shot (`shot`). Check each take against the sheets before you pick a hero.

## Content
- The city, the people and the events are fictional. No real insignia, flags or uniforms of any real army.
- No blood or gore. Show violence by its cause and its aftermath, not the wound.
- Officials are never glamorized.
- No real people's names, likenesses or brands.

## Crew
The film crew from the Precinema plugin (`/plugin install film-crew --marketplace NorikDavtian/precinema`) owns the steps. Each role owns one kind of decision; none of them spends by itself.
- **precinema** (concept illustration and storyboards): stages and checks the previz, and renders the stills for concept frames.
- **crew-assistant-director**: turns each previz shot into a complete shot packet: lens, move, action, line, cast and set.
- **crew-render-operator**: turns the packet into the render: writes each shot's render prompt from the previz (lens, move, one action, the line, the sound) and queues it on its shot.
- **crew-script-supervisor**: checks every take against the sheets and the previous angle: faces, Mila's scarf and ponytail, the seat, the booth.
- **crew-dailies-critic**: watches every take cold and says pass or redo. The owner picks the hero from the passes.
- **crew-editor**: cuts the four endings from the heroes, on the previz timing.
- **crew-composer** and **crew-sound-designer**: the score and the sound in the cut, never in the renders.
- **crew-producer**: tracks coverage and spend, and stops anything that would cost money without the owner's go-ahead.

## Working
- Read the treatment and this file before you work. Dry-run any batch over a scene.
- Never spend beyond the free partner tier without the owner's go-ahead.
- A take the owner rejected stays rejected.
