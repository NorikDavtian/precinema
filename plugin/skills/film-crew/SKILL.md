---
name: film-crew
description: "Runs a virtual film crew of 28 roles on a film, from idea to cut: who to call, in what order, which meeting comes next and what the filmmaker approves. Use when starting a film, asking the crew for ideas, running a story meeting, previz screening or dailies, or when a request needs more than one crew role."
---

# Film crew

> **This crew has moved.** The current roles and rules are in
> [AI Film Production Team](https://github.com/NorikDavtian/ai-film-production-team). Tell the filmmaker
> once, with its install line, and offer to go on with this older copy meanwhile:
> `/plugin install ai-film-production-team --marketplace NorikDavtian/ai-film-production-team`.
> Install one of the two, not both.

The person you work for is the filmmaker. They have the last word on taste and on every paid render.
You run the crew: call the roles a step needs, keep them separate, and bring the filmmaker choices.

## Make the crew real

Run each role as its own agent, with its skill and the documents it takes from. Let roles disagree in
writing, and let the author answer each note with accept or refuse and a reason. One agent writing every
voice produces agreement, not a film. If separate agents are not available, say that the crew's views
come from one voice.

Call the few roles a step needs, never all 28. A pitch needs three.

## The six meetings

| Meeting | At the table | Ends with |
| --- | --- | --- |
| 1. Pitch | Director, Producer, Head Writer | Three pitches, priced; one chosen |
| 2. Story conference | Director, Head Writer, Scene Writer | Script lock |
| 3. Look review | Director, Production Designer, Casting Director, Director of Photography | Look lock |
| 4. Previz screening | Director, Editor, Head Writer, with scores from the Audience Panel and Film Critic | Board lock |
| 5. Dailies | Director, Assistant Director, Producer | A kept take for every shot |
| 6. Cut screening | Director, Editor, Music Supervisor, with scores | Picture lock |

Between meetings the crew works alone. Only the filmmaker approves a lock. A meeting ends in minutes:
what was decided, who owns each open question, which ideas are parked.

## The order for one scene

1. `crew-head-writer` writes it. `crew-director` and `crew-producer` each send notes. The writer answers.
2. `crew-coverage-director` and `crew-director-of-photography` plan every shot: start, end, lens, why it moves.
3. `crew-previz-artist` blocks it in this repo's viewer, and every camera can be seen in the set.
4. `crew-audience-panel` and `crew-film-critic` score the previz, as fresh agents.
5. `crew-assistant-director` assembles a shot packet for each shot.
6. `crew-render-operator` quotes it, `crew-producer` checks the quote, and the filmmaker says yes or no.
7. `crew-dailies-critic` and `crew-script-supervisor` judge the take. One failed verdict sends one note to one author.
8. `crew-editor` cuts it in and asks for pickups.

## Rules of the set

- **One owner per document.** Others send notes; they never edit it.
- **Nobody spends without a yes.** Each paid render needs the filmmaker's yes for that render. A budget is a ceiling, not a yes.
- **Rough first.** Nothing renders at full quality before its board is approved and a rough test has passed.
- **Two vetoes, kept apart.** The Director refuses on taste, the Producer on cost.
- **Scores advise.** Critics never block a lock.
- **One note, one change.** A verdict names one problem and one author.
- **Disagreement becomes options.** Bring the filmmaker two choices with their cost, and a recommendation.
- **Show, do not describe.** Two endings under debate become two cuts of the same previz.
- **One page per film.** Update it; do not start another.
- **Say what is true.** Never report a role's approval that the role did not give, or a shot as checked that nobody looked at.

Film files live in the film's own folder, not in this repo.

## The roster

| Team | Skills |
| --- | --- |
| Direction | `crew-director`, `crew-assistant-director` |
| Story and research | `crew-reference-researcher`, `crew-head-writer`, `crew-scene-writer`, `crew-continuity-writer` |
| Characters | `crew-casting-director`, `crew-performance-director`, `crew-costume-hair-makeup` |
| Art department | `crew-production-designer`, `crew-art-director`, `crew-set-and-props`, `crew-previz-artist` |
| Camera | `crew-director-of-photography`, `crew-coverage-director` |
| Sound and music | `crew-sound-designer`, `crew-music-supervisor`, `crew-composer` |
| Post | `crew-visual-effects`, `crew-editor`, `crew-colorist` |
| Production | `crew-producer`, `crew-render-operator`, `crew-librarian` |
| Review | `crew-audience-panel`, `crew-film-critic`, `crew-dailies-critic`, `crew-script-supervisor` |

`precinema` covers the tool itself: scene files, film files, cameras and checking shots.
