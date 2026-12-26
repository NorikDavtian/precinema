"""python3 -m unittest discover voice-server: the server with a stand-in for the model, so nothing is downloaded."""
import json, os, stat, sys, tempfile, threading, unittest, urllib.error, urllib.parse, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import server

FAKE = """#!%s
import json, os, sys
args = sys.argv[1:]
get = lambda k: args[args.index(k) + 1] if k in args else None
open(os.environ["CALLS"], "a").write(json.dumps([get("--text"), get("--reference-audio")]) + "\\n")
if "break" in get("--text"): sys.exit(3)
open(get("--output"), "wb").write(b"RIFF" + get("--text").encode() + b"." * 200)
""" % sys.executable


class Voices(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); root = Path(self.tmp.name)
        fake = root / "engine"; fake.write_text(FAKE); fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
        self.calls = root / "calls"; os.environ["CALLS"] = str(self.calls)
        server.DATA, server.ENGINE = root / "data", str(fake)
        server.model().parent.mkdir(parents=True); server.model().write_bytes(b"x")
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.http.server_port}"

    def tearDown(self):
        self.http.shutdown(); self.http.server_close(); self.tmp.cleanup()

    def get(self, path, origin=None, data=None, **q):
        req = urllib.request.Request(self.base + path + ("?" + urllib.parse.urlencode(q) if q else ""), data=data, headers={"Origin": origin} if origin else {})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read(), dict(e.headers)

    def said(self):
        return [json.loads(l) for l in self.calls.read_text().splitlines()] if self.calls.exists() else []

    def test_a_voice_is_designed_once_and_holds_from_line_to_line(self):
        self.assertEqual(self.get("/line", text="Hi.", who="Mila", voice="a warm young woman", feel="cheerful")[0], 200)
        self.assertEqual(self.get("/line", text="Bye.", who="Mila", voice="a warm young woman", feel="sad")[0], 200)
        design, first, second = self.said()
        self.assertTrue(design[0].startswith("(a warm young woman)")); self.assertIsNone(design[1])
        self.assertEqual([first[0], second[0]], ["(cheerful)Hi.", "(sad)Bye."])
        self.assertEqual(first[1], second[1]); self.assertTrue(first[1])

    def test_a_line_is_made_once(self):
        a = self.get("/line", text="Hi.", feel="calm")[1]; n = len(self.said())
        self.assertEqual(self.get("/line", text="Hi.", feel="calm")[1], a)
        self.assertEqual(len(self.said()), n)

    def test_two_people_with_one_description_are_two_voices(self):
        self.get("/line", text="Hi.", who="A", voice="a man"); self.get("/line", text="Hi.", who="B", voice="a man")
        self.assertEqual(len({ref for _, ref in self.said() if ref}), 2)

    def test_a_line_cannot_smuggle_a_direction(self):
        self.get("/line", text="(shouting) Hello")
        self.assertEqual(self.said()[-1][0], "shouting Hello")

    def test_refusals(self):
        self.assertEqual(self.get("/line", text="")[0], 400)
        self.assertEqual(self.get("/line", text="a" * 301)[0], 400)
        self.assertEqual(self.get("/line", text="break this")[0], 500)
        self.assertFalse(list((server.DATA / "lines").glob("*.wav")))
        self.assertEqual(self.get("/v1/audio/speech", data=b"not json")[0], 400)
        self.assertEqual(self.get("/nowhere")[0], 404)

    def test_other_sites_are_kept_out(self):
        self.assertEqual(self.get("/line", origin="https://example.com", text="Hi.")[0], 403)
        self.assertEqual(self.said(), [])
        ok = self.get("/line", origin="http://localhost:8792", text="Hi.")
        self.assertEqual((ok[0], ok[2]["Access-Control-Allow-Origin"]), (200, "http://localhost:8792"))

    def test_without_the_model_it_says_what_to_run(self):
        server.model().unlink()
        status, body, _ = self.get("/line", text="Hi.")
        self.assertEqual(status, 503); self.assertIn(b"download", body)
        self.assertEqual(json.loads(self.get("/health")[1]), {"ok": True, "model": False})

    def test_the_openai_shape(self):
        ask = json.dumps({"input": "Hi.", "voice": "an old sailor", "instructions": "angry"}).encode()
        self.assertEqual(self.get("/v1/audio/speech", data=ask)[0], 200)
        self.assertEqual(self.said()[-1][0], "(angry)Hi.")


if __name__ == "__main__":
    unittest.main()
