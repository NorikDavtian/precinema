"""Pack the scenes into one film the viewer opens: film/film.json and film/<shot>.json."""
import json, os, glob, shutil, subprocess
SEC = json.load(open("scenes3/seconds.json")); os.makedirs("film", exist_ok=True)
T = {"01": ("The photograph", "Pulls back from the photo and arcs to grown Mila, in the same red scarf."),
"02": ("Over Anton's shoulder", "Creeps in on Mila while he winds a reel."), "03": ("Over Mila's shoulder", "From his winding hands up to his face. The hands stop."),
"04": ("Over Anton's shoulder, closer", "Pushes in as she steps toward him."), "05": ("Over Mila's shoulder, closer", "He searches her face."),
"06": ("She won't move", "Locked off, the tightest shot of the talk."), "07": ("The scarf", "He reaches to straighten it. She steps back and the gap opens."),
"08": ("The rehearsal", "Locked off. The reel runs out and the screen goes dark: the one rule."), "09": ("The snap", "Whips up with his hand to the projector lamp."),
"10": ("Reserved", "From the card on the seat, up Mila's arm to her smile."), "11": ("The governor walks in", "Tracks backward down the aisle ahead of him. Everyone stands."),
"12": ("He begins to sit", "Arcs around him, and stops when he stops."), "13": ("His face", "Direct close-up. Nobody may sit before he does. He listens, then smiles."),
"14": ("Mila sinks", "From the handbag to her face, then down with the whole row."), "15": ("The gap", "Handheld. Anton pulls the film loose from the second projector."),
"16": ("Four faces", "Out through the booth window. Backs laugh; four faces look the wrong way."), "17": ("The watcher", "From a laughing neighbor to the man who isn't, and the hand in his coat."),
"18": ("He understands", "Pushes to Anton's eyes, then whips to the nearly empty reel."), "19": ("It slips", "Lunges with his hand, and overshoots as the film slips."),
"20": ("The light stays on", "He snaps it in. The lamp flares across his face."), "21": ("The pistol goes back", "Locked off. The steady light is the story."),
"22": ("Disgust", "Pushes in on her glare, then drops with the scarf."), "23": ("She leaves", "From the booth. The watcher follows her look up to us."),
"B24": ("The watchers rush the booth", "Tracks back ahead of them, then finds Mila. She understands."), "B25": ("The door", "Handheld. Anton braces against it and keeps the film running."),
"B26": ("The governor turns", "Low arc around him as he rises toward the noise."), "B27": ("In the light", "Arcs behind the pistol. Mila fires."),
"B28": ("The bullet", "Slow motion, alongside it down the aisle."), "B29": ("Full circle", "360 degrees around the bullet inside the beam."),
"B30": ("The hit", "Races ahead to his face, the same close-up as shot 13. His smile stops. Black."), "B31": ("Everyone faces us", "The reverse of shot 16. The reserved seat folds."),
"A30": ("The miss", "An old man sits too soon. The governor tilts his head to listen, and the bullet passes his ear."), "A31": ("He points", "From the governor's stare to the old man, then along his arm to Mila."),
"A32": ("They give her up", "Pulls back and rises as every arm comes up."), "A33": ("Caught", "Rises with the pistol, then is forced down with her wrist."),
"A34": ("Father and daughter", "Cranes from Mila's face up to Anton in the window."), "A35": ("Anton gives her the dark", "He lets go of the door and tears out the film."), "A36": ("Five seconds", "No camera. The dark she asked for."),
"S24": ("The bag drops", "Falls with her handbag. The pistol slides into the light."), "S25": ("The canvas comes off", "Pulls back with the canvas. The shape from shot 1."),
"S26": ("The same motion", "Slides from the turning reel to the crank."), "S27": ("They are still laughing", "From the faces up to the booth window."),
"S28": ("The front rows fall", "Tracks fast along the officers. Seats fold, hats fly."), "S29": ("Everyone runs", "High and wide. Stray shots tear the screen."),
"S30": ("She sees who he is", "Pushes slowly to her face."), "S31": ("One line", "Over the gun, down the aisle. Mila covers the governor."),
"S32": ("The choice", "From his hand on the crank to his eyes on the film."),
"C33": ("He keeps turning", "Locked on the hand."), "C34": ("The general dies", "The close-up from shot 13. The frame empties and his hat falls through it."),
"C35": ("Crossfire", "Cranes up to her smile. The screen catches fire behind her. White."), "C36": ("His hand comes off", "Pushes past it to the reel, still turning."),
"C37": ("The scarf", "Her seat folds. The camera sinks with the scarf."), "C38": ("FIN", "Anton alone with the scarf. Pulls back up the aisle."),
"C39": ("The fire", "The reel runs out and there is no dark. Zooms out up the aisle as the fire takes the screen and lights the hall."),
"D33": ("He gives her the dark", "Whips with his hand from the crank to the film."), "D34": ("The general escapes", "Low and locked. He crawls out without his hat."),
"D35": ("He makes himself the target", "From the burning screen around to his calm face."), "D36": ("She looks back", "Over her shoulder. The flashes in the window stop."),
"D37": ("His last act is his job", "Follows his hand to the film, then up to the photograph."), "D38": ("FIN", "Past the crank and out of the window. Nobody is left."),
"D39": ("The fire", "The reel runs out and there is no dark. Zooms out over the empty rows as the fire takes the screen and lights the hall.")}
C = {"02": [(1.6, 2.2, "Mila", "You still show their films.")], "03": [(1.4, 1.7, "Anton", "It kept you alive."), (3.2, 1.7, "Mila", "It kept you quiet.")],
"04": [(.4, 1.8, "Anton", "What do you want, Mila?"), (3.2, 3.6, "Mila", "The governor. Five seconds' dark when the reel ends.")], "05": [(.7, 1.9, "Anton", "And if I refuse?")],
"06": [(1.2, 2.2, "Mila", "Then I do it in the light.")], "07": [(3.2, 1.6, "Anton", "Five seconds.")]}
SEC["A36"] = 5
if not os.path.exists("scenes3/A36.json"):
    d = json.load(open("scenes3/A35.json")); c = d["cameras"][0]; e = c["path"][-1]
    d.update(scene="A36", lights={"ambient": 0, "list": []}); d["objects"] = [o for o in d["objects"] if not o.get("glow")]
    d["objects"] = [{**o, "keys": None} if 0 else o for o in d["objects"] if o["kind"] == "box" and not o.get("keys")]
    c.update(name="A36", pos=e["pos"], look_at=e["look"], path=[{**e, "t": 0}, {**e, "t": 5}], shake=0); d["cut"] = [{"camera": "A36", "seconds": 5}]; d["render"]["background"] = [0, 0, 0]
    json.dump(d, open("scenes3/A36.json", "w"))
import copy
bk = copy.deepcopy(json.load(open("scenes3/A36.json"))); bk["scene"] = "B30b"; bk["cameras"][0]["name"] = "B30b"; bk["cut"] = [{"camera": "B30b", "seconds": 1}]
json.dump(bk, open("scenes3/B30b.json", "w")); SEC["B30b"] = 1; T["B30b"] = ("Black", "Cut to black at the moment it lands.")
shots = {}
for k, n in SEC.items():
    d = json.load(open(f"scenes3/{k}.json"))
    for o in d["objects"]:
        if o["name"] in ("wall_l", "wall_r", "bwall", "bl", "br", "back_high", "back_low", "back_l", "back_r"): o["cutaway"] = True
    d["lights"]["exposure"] = d["lights"].get("exposure") or {"09": 7, "15": 5, "19": 7, "20": 5, "B25": 4.5, "B26": 1.5, "A31": 1.3, "A33": 1.1, "17": 1.8, "18": 1.7, "21": 1.8, "22": 2.4, "10": 2.4, "A35": 1.8, "A34": 2.6}.get(k, 5 if k < "08" else 1.5 if k in ("11", "12", "13", "14") else 2.4)
    if k in ("11", "12", "13", "14"): d["lights"]["ambient"] = 0.28
    json.dump(d, open(f"film/{k}.json", "w"), separators=(",", ":"))
    shots[k] = dict(title=T[k][0], note=T[k][1], seconds=n, camera={q: v for q, v in d["cameras"][0].items() if q != "name"}, captions=[dict(at=a, len=l, who=w, line=x) for a, l, w, x in C.get(k, [])])
sh = [f"{i:02d}" for i in range(1, 24)] + [f"B{i}" for i in range(24, 30)]
SH = [f"{i:02d}" for i in range(1, 24)] + [f"S{i}" for i in range(24, 33)]
json.dump(dict(title="Dark Times", aspect="21:9", shots=shots, cuts=dict(A=dict(title="The miss", shots=sh + ["A30", "A31", "A32", "A33", "A34", "A35", "A36"]), B=dict(title="The hit", shots=sh + ["B30", "B30b", "B31"]), C=dict(title="The general dies", shots=SH + [f"C{i}" for i in range(33, 40)]), D=dict(title="The general escapes", shots=SH + [f"D{i}" for i in range(33, 40)]))), open("film/film.json", "w"), separators=(",", ":"))
for k in SEC:
    p = f"probe/sheet/t_{k}.jpg"
    if os.path.exists(p): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-vf", "scale=352:-1", "-q:v", "4", f"film/{k}.jpg"])
import re
h = open(os.path.expanduser("~/code/precinema/viewer/index.html")).read()
assert '<label class="file">' in h
h = h.replace('<label class="file">', '<a class="pg" href="look.html">Look and sound</a><a class="pg" href="meeting.html">Story meeting</a><label class="file">', 1)
h = h.replace("</style>", ".pg{color:#ededee;text-decoration:none;font-size:13px;padding:9px 12px;border-radius:6px;background:rgba(255,255,255,.08)}</style>", 1)
h = re.sub("<title>.*?</title>", "<title>Dark Times</title>", h)
open("film/index.html", "w").write(h)
print(len(shots), "shots")
subprocess.run(["python3", "music.py"], check=True)
