# Voices

A film's characters can speak their captions, with emotion. A small server on your computer makes each
line with [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) and keeps the audio; the viewer only plays it.
Without the server a film shows its captions, as always.

## Start it

You need Docker, with about 4 GB of memory free for it. From the repo:

```bash
cd voice-server
docker compose build
docker compose run --rm voices download
docker compose up -d
```

`download` fetches the voice model once: `voxcpm2-q8_0-audiovae-f16.gguf`, 2.6 GB, from
[bluryar/VoxCPM-GGUF](https://huggingface.co/bluryar/VoxCPM-GGUF) on Hugging Face. It is pinned to one
revision and its checksum is checked. Nothing else downloads it.

Then open a film with `&voices=` at the end of the address:
`http://127.0.0.1:8792/viewer/?scene=../my-film/film.json&voices=`

## In the film file

```json
"voices": {
  "Mila": "a warm young woman, soft and close",
  "Tomas": "an old man, dry and slow"
},
"shots": {
  "01": {"captions": [{"at": 1.6, "len": 2.2, "who": "Mila", "line": "You still show their films.", "feel": "surprised, quietly happy"}]}
}
```

- `voices`: who sounds how, in words. The model designs the voice the first time and that recording holds
  it from line to line. Change the words and it is a new voice. Someone not listed stays silent.
- `feel`: how this line is said. Leave it out for a plain reading.

A line starts at its caption's `at` and plays to its end, at normal speed only. The sound button and `M`
mute it with the music. A line longer than its caption runs on, so give it room: about 15 characters a second.

## What to expect

- **It is slow without a graphics card.** A line can take several times its own length to make, and a
  character's first line also designs the voice. Lines are made one at a time, then kept: the second
  viewing plays at once.
- The build uses the processor only. A build for NVIDIA cards is not here yet.
- The model may read a direction differently each time. A kept line doesn't change.
- To make everything again: `docker compose run --rm --entrypoint sh voices -c 'rm -r /data/lines /data/voices'`.

## The server

It listens on this computer only (`127.0.0.1:8795`), and answers pages opened from this computer, not
other sites. A line is 300 characters at most. The log doesn't hold what was said.

| Route | Does |
|---|---|
| `GET /health` | `{"ok": true, "model": true}` once the model is downloaded |
| `GET /line?text=&who=&voice=&feel=` | the line, as a WAV |
| `POST /v1/audio/speech` | the same in OpenAI's shape: `input`, `voice` (a description), `instructions` (the feeling), `response_format` `wav` |

Settings, as environment variables: `VOICE_THREADS`, `VOICE_STEPS` (10; fewer is faster and rougher),
`VOICE_TIMEOUT` (1200 seconds a line).

Its tests need neither Docker nor the model: `python3 -m unittest discover voice-server`.

## Licenses

VoxCPM2 and [VoxCPM.cpp](https://github.com/bluryar/VoxCPM.cpp), the engine that runs it, are Apache-2.0.
Voices here are designed from words. Don't use the server to copy a real person's voice.
