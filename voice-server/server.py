"""Precinema's voice server: a caption in, a spoken line out, with emotion.

VoxCPM2 speaks (through VoxCPM.cpp's command-line tool). This puts HTTP in front of it and keeps
everything it makes, because on a computer without a graphics card a line takes longer to make than
to say. Python's standard library only.

A voice is a description. The first time it is used the model designs it and says a sample line, and
that recording is the reference for every later line: the same person each time, while the direction
in front of the line ("cheerful, a little proud") changes how they say it.
"""
import hashlib, json, os, subprocess, sys, tempfile, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

DATA = Path(os.environ.get("VOICE_DATA", "/data"))
ENGINE = os.environ.get("VOICE_ENGINE", "voxcpm_tts")
PORT = int(os.environ.get("VOICE_PORT", "8795"))
THREADS = os.environ.get("VOICE_THREADS") or str(max(1, min(8, (os.cpu_count() or 4) // 2)))
STEPS = os.environ.get("VOICE_STEPS", "10")
LONGEST = 300  # characters: a caption, not a chapter
PATIENCE = int(os.environ.get("VOICE_TIMEOUT", "1200"))  # seconds for one line

# The author's own conversion of openbmb/VoxCPM2 (Apache-2.0), at one revision, checked by its hash.
MODEL_FILE = "voxcpm2-q8_0-audiovae-f16.gguf"
MODEL_URL = f"https://huggingface.co/bluryar/VoxCPM-GGUF/resolve/7a16c13bad65c5505e38df153d69e02f96eb3960/{MODEL_FILE}"
MODEL_BYTES = 2637762816
MODEL_SHA256 = "12f94668d98c666dbb8994f9e466d3b64feb6f03b0788fb3bd090f47da1a4b52"

SAMPLE = "Hello there. I was hoping you would come by today, there is something I want to show you."
DEFAULT_VOICE = "a friendly adult, clear and natural"
one_at_a_time = threading.Lock()


class Refused(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def model():
    return DATA / "models" / MODEL_FILE


def ready():
    return model().is_file()


def plain(text, longest):
    """One line of words. Parentheses are how the model is given directions, so a line can't hold any."""
    text = " ".join(str(text or "").replace("(", " ").replace(")", " ").replace("（", " ").replace("）", " ").split())
    if len(text) > longest:
        raise Refused(400, f"Too long: {len(text)} characters, {longest} at most")
    return text


def speak(text, out, reference=None):
    """Run the engine once. The file appears under its name only when it is whole."""
    if not ready():
        raise Refused(503, "The voice model isn't here yet. Run: docker compose run --rm voices download")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        wav = Path(tmp) / "line.wav"
        cmd = [ENGINE, "--model-path", str(model()), "--text", text, "--output", str(wav), "--threads", THREADS,
               "--inference-timesteps", STEPS, "--retry-badcase"]
        if reference:
            cmd += ["--reference-audio", str(reference)]
        try:
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=PATIENCE)
        except subprocess.TimeoutExpired:
            raise Refused(504, f"The line took longer than {PATIENCE} seconds")
        if run.returncode or not wav.is_file() or wav.stat().st_size < 100:
            print(run.stderr[-2000:], file=sys.stderr, flush=True)
            raise Refused(500, "The voice model failed on this line; the server's log says why")
        wav.replace(out)


def key(*parts):
    return hashlib.sha256("\0".join([MODEL_SHA256, STEPS, *parts]).encode()).hexdigest()[:24]


def line(text, voice="", feel="", who=""):
    """The file with this line, made now if it was never said this way before."""
    text, voice, feel, who = plain(text, LONGEST), plain(voice, 200) or DEFAULT_VOICE, plain(feel, 120), plain(who, 60)
    if not text:
        raise Refused(400, "Nothing to say")
    person = key("voice", who.lower(), voice)
    reference = DATA / "voices" / f"{person}.wav"
    out = DATA / "lines" / f"{key('line', person, feel, text)}.wav"
    if not out.is_file():
        with one_at_a_time:
            if not reference.is_file():
                speak(f"({voice}){SAMPLE}", reference)
            if not out.is_file():
                speak(f"({feel}){text}" if feel else text, out, reference)
    return out


def ours(origin):
    """Pages on this computer may ask. Any other site open in the browser may not."""
    return not origin or urlparse(origin).hostname in ("localhost", "127.0.0.1", "::1")


class Handler(BaseHTTPRequestHandler):
    server_version = "PrecinemaVoices"

    def reply(self, status, body, kind="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        origin = self.headers.get("Origin")
        try:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            if origin and ours(origin):
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Headers", "content-type")
            self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the page was closed; the line is kept for next time

    def answer(self, work):
        if not ours(self.headers.get("Origin")):
            return self.reply(403, {"error": "Only pages on this computer can use this server"})
        try:
            work()
        except Refused as e:
            self.reply(e.status, {"error": str(e)})
        except (ValueError, TypeError, AttributeError):
            self.reply(400, {"error": "Not a request this server understands"})

    def do_OPTIONS(self):
        self.answer(lambda: self.reply(200, {}))

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/health":
            return self.answer(lambda: self.reply(200, {"ok": True, "model": ready()}))
        if url.path == "/line":
            return self.answer(lambda: self.reply(200, line(q.get("text"), q.get("voice"), q.get("feel"), q.get("who")).read_bytes(), "audio/wav"))
        self.reply(404, {"error": "Try /health, /line or POST /v1/audio/speech"})

    def do_POST(self):
        """The shape OpenAI's speech route has, so other tools can use the server too."""
        def work():
            size = int(self.headers.get("Content-Length") or 0)
            if size > 20000:
                raise Refused(413, "Too long")
            ask = json.loads(self.rfile.read(size))
            if ask.get("response_format", "wav") != "wav":
                raise Refused(400, "Only wav")
            self.reply(200, line(ask.get("input"), ask.get("voice"), ask.get("instructions")).read_bytes(), "audio/wav")
        if urlparse(self.path).path != "/v1/audio/speech":
            return self.reply(404, {"error": "Try /v1/audio/speech"})
        self.answer(work)

    def log_message(self, fmt, *args):
        # What is said stays out of the log: a film's lines are its maker's business.
        print(self.command, urlparse(self.path).path, args[1] if len(args) > 1 else "", flush=True)


def download():
    if ready():
        return print("The voice model is already here.")
    model().parent.mkdir(parents=True, exist_ok=True)
    part, seen, done, said = model().with_suffix(".part"), hashlib.sha256(), 0, -1
    print(f"Downloading {MODEL_FILE}, {MODEL_BYTES / 1e9:.1f} GB, from huggingface.co", flush=True)
    with urllib.request.urlopen(MODEL_URL) as src, open(part, "wb") as dst:
        while chunk := src.read(1 << 20):
            dst.write(chunk); seen.update(chunk); done += len(chunk)
            if done * 20 // MODEL_BYTES != said:
                said = done * 20 // MODEL_BYTES
                print(f"  {said * 5}%", flush=True)
    if seen.hexdigest() != MODEL_SHA256:
        part.unlink()
        sys.exit("The file isn't the one expected, so it was thrown away. Try again.")
    part.replace(model())
    print("Ready.")


if __name__ == "__main__":
    if sys.argv[1:] == ["download"]:
        download()
    else:
        print(f"Voices on port {PORT}, {THREADS} threads, model {'ready' if ready() else 'not downloaded yet'}", flush=True)
        ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
