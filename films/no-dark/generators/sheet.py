"""Draw every shot in the viewer itself: 5 moments a shot into probe/sheet/, the middle one as its rail thumbnail."""
import http.server, subprocess, threading, os, sys, base64, json, re
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("probe/sheet", exist_ok=True)
html = open(os.path.expanduser("~/code/precinema/viewer/index.html")).read(); open("film/index.html", "w").write(html)
only = sys.argv[1:]
JS = """<script>addEventListener('error',e=>fetch('/log',{method:'POST',body:String(e.message)+e.lineno}));
(async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms));while(!film||!film.cur)await W(100);playing=false;frame=()=>{};await W(300);const only=%s;
const ids=only.length?only:Object.keys(film.shots),out=document.createElement('canvas');out.width=2520;out.height=216;const q=out.getContext('2d');renderer.setPixelRatio(1);renderer.setSize(924,396,false);
for(const id of ids){try{const cut=Object.keys(film.cuts).find(k=>film.cuts[k].shots.includes(id));if(cut!==cutName)await playCut(cut,0);view='cut';while(!world(id))await W(30);dress();
 const c=cams.find(c=>c.userData.name===id),n=film.shots[id].seconds;work.visible=false;rig.visible=false;helpers.forEach(h=>h.visible=false);tags.forEach(x=>x.visible=false);renderer.setScissorTest(false);renderer.setViewport(0,0,924,396);
 for(let j=0;j<5;j++){const t=[.02,.27,.5,.75,.98][j]*n;act(t);pose(c,t);renderer.render(scene,c);q.drawImage(renderer.domElement,j*504,0,504,216);if(j===2)await fetch('/save/t_'+id,{method:'POST',body:renderer.domElement.toDataURL('image/jpeg',.82)})}
 await fetch('/save/s_'+id,{method:'POST',body:out.toDataURL('image/jpeg',.85)})}catch(e){await fetch('/log',{method:'POST',body:id+' '+e.stack})}}
await fetch('/done',{method:'POST',body:''})})()</script>""" % json.dumps(only)
done = threading.Event()
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a): super().__init__(*a, directory="film")
    def log_message(s, *a): pass
    def do_GET(s):
        if s.path.startswith("/sheet"):
            b = html.replace("</body>", JS + "</body>").encode(); s.send_response(200); s.send_header("content-type", "text/html"); s.end_headers(); s.wfile.write(b)
        else: super().do_GET()
    def do_POST(s):
        b = s.rfile.read(int(s.headers.get("content-length") or 0)); s.send_response(200); s.end_headers()
        if s.path == "/done": done.set()
        elif s.path == "/log": print(b.decode())
        else:
            n = re.sub(r"\W", "", s.path[6:]); open(f"probe/sheet/{n}.jpg", "wb").write(base64.b64decode(b.split(b",")[1]))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
p = subprocess.Popen(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--use-angle=metal", "--user-data-dir=/private/tmp/claude-501/s/414890873235/scratchpad/chr", "--window-size=1500,1000", f"http://127.0.0.1:{srv.server_port}/sheet.html"], stderr=subprocess.DEVNULL)
print("ok" if done.wait(200) else "timeout"); p.terminate()
for f in os.listdir("probe/sheet"):
    if f.startswith("t_"): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "probe/sheet/" + f, "-vf", "scale=352:-1", "film/" + f[2:]])
