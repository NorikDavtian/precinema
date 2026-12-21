"""One-time edits for the last shot fixes, then the film page and the story meeting page."""
import os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
MEET = "/private/tmp/claude-501/s/414890873235/scratchpad/meeting/"
PG = ".pg{color:#ededee;text-decoration:none;font-size:13px;padding:9px 12px;border-radius:6px;background:rgba(255,255,255,.08)}</style>"


def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        if b in s:
            continue
        assert s.count(a) == 1, (s.count(a), a[:90])
        s = s.replace(a, b)
    open(path, "w").write(s)


edit("make3.py", [
    ("sc = [(2.8, [hm[0] - .15, hm[1] - .25, hm[2] - .25]), (3.4, [hm[0] - .3, hm[1] - .3, hm[2] - .42]), (4.3, [hm[0] - .22, hm[1] - .2, hm[2] - .78])]",
     "sc = [(2.8, [hm[0] - .18, hm[1] - .18, hm[2] - .2]), (3.4, [hm[0] - .42, hm[1] - .1, hm[2] - .16]), (3.9, [hm[0] - .42, hm[1] - .1, hm[2] - .2]), (4.7, [hm[0] - .36, hm[1] - .12, hm[2] - .5])]"),
    ("pt((1.0, 3.4, 2.5), .03, None, (1, .9, .78))]",
     "pt((1.0, 3.4, 2.5), .03, None, (1, .9, .78)), pt((.1, 3.9, 2.3), .07, [1.1, None], (1, .9, .78))]"),
    ("[pt((.2, 1.5, 2.6), .05)", "[pt((-.3, 1.2, 2.3), .12, [1.6, None], (1, .9, .78)), pt((.2, 1.5, 2.6), .05)"),
])
edit("film3.py", [(
    'shutil.copy(os.path.expanduser("~/code/precinema/viewer/index.html"), "film/index.html")',
    '''import re
h = open(os.path.expanduser("~/code/precinema/viewer/index.html")).read()
assert '<label class="file">' in h
h = h.replace('<label class="file">', '<a class="pg" href="meeting.html">Story meeting</a><label class="file">', 1)
h = h.replace("</style>", "''' + PG + '''", 1)
h = re.sub("<title>.*?</title>", "<title>Dark Times</title>", h)
open("film/index.html", "w").write(h)''')])

m = open(MEET + "index.html").read()
i, j = m.index('<div class="rule"></div><h2>Your choice'), m.index('<aside aria-label="Transcript">')
m = m[:i] + '''<div class="rule"></div><h2>What you changed</h2><div class="ends"><div class="end"><span class="lb">The miss</span><h3>Mila is caught</h3><p>She fires and the bullet passes the governor's ear. The crowd points her out before a second shot, and Anton tears out the film to give her five seconds of dark.</p></div>
<div class="end"><span class="lb">The hit</span><h3>The governor dies</h3><p>The same bullet, the same face. The picture cuts to black at the moment it lands.</p></div></div></div>
''' + m[j:]
m = m.replace('<span class="lb">Crew Call / Story meeting</span>', '<span class="lb">Dark Times / Story meeting</span><span class="grow"></span><a class="pg" href="index.html">Watch the previz</a>')
m = m.replace("14 shots · 69 s · second draft", "How the first draft was argued out").replace("</style>", PG, 1)
assert "Watch the previz" in m and "How the first draft" in m
open("film/meeting.html", "w").write(m)
for k in ("booth", "empty", "full", "reels", "aisle", "reel", "seat"):
    shutil.copy(MEET + k + ".jpg", "film/" + k + ".jpg")
print("packed")
