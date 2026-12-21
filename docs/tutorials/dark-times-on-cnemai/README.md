# Tutorial log: making Dark Times on Cnemai

This folder records, step by step, how the film in [`films/no-dark/`](../../../films/no-dark/) is made on
[Cnemai](https://cnemai.com), the studio, by an agent working over MCP. It is the source for an
onboarding tutorial series in a lo-fi screen-walkthrough format.

## Files

- [`steps.json`](steps.json): one entry per step, in order. Steps are added as the film is made.
- [`agents.md`](agents.md): the film's standing rules, as written into Cnemai in step 6.

## Step format

| Field | What it holds |
|---|---|
| `n` | Step number, in order |
| `chapter` | The episode the step belongs to, such as "3. Render scene 1" |
| `title` | A short heading for the screen |
| `says` | One or two sentences of narration |
| `call` | The call the agent made, simplified for the screen. Ids are replaced by names, and long prompts are cut with `…`. Multiline is allowed. |
| `result` | What came back, simplified |
| `file` | Optional: a file in this folder that the step shows in full |

A walkthrough player can type `call` out line by line, then show `result`, with `says` as the caption.
Nothing here holds a secret: no tokens and no private ids.
