"""Trims and levels the five tracks into film/music/ and writes the cues into film/film.json. Run after film3.py."""
import json, os, subprocess
S = os.path.expanduser("~/Movies/Crew Call/sound/music/"); os.makedirs("film/music", exist_ok=True)
def cut(out, src, start, length, af):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-t", str(length), "-i", S + src, "-af", af, "-map_metadata", "-1", "-metadata", "title=" + src[:-4] + " (edited)", "-metadata", "artist=Kevin MacLeod (incompetech.com), CC BY 4.0", "-c:a", "libmp3lame", "-b:a", "160k", f"film/music/{out}.mp3"], check=True)
# father and daughter: under the talk
cut("dread", "Dark Times.mp3", 2, 36, "volume=-2dB,afade=t=in:d=1.5")
# the wait: quiet while the governor sits; the track's own hit (3:21.15) lands on the cut to the laughing hall, 31 s in
cut("wait", "The Escalation.mp3", 170.15, 83, "volume='if(lt(t,30.6),2.5,1)':eval=frame,afade=t=in:d=1.5")
# the shootout: thins when the gun stops and Mila sees him (11 s in)
cut("shootout", "Iron Horse.mp3", 0, 20, "volume='if(lt(t,10.8),1,if(lt(t,11.8),1-0.5*(t-10.8),0.5))':eval=frame")
# the last cue of C and of D runs on under the shot after FIN (C39, D39: 6 s) and fades with it
cut("loss", "Lost Time.mp3", 0, 16, "afade=t=in:d=0.8,afade=t=out:st=12:d=4")
cut("release", "Promises to Keep.mp3", 0, 15.5, "volume=3dB,alimiter=limit=0.9,afade=t=in:d=0.3,afade=t=out:st=12:d=3.5")
f = json.load(open("film/film.json"))
f["music"] = [
 dict(src="music/dread.mp3", shot="01", stop={"08": 2.6}),                          # dies with the light
 dict(src="music/wait.mp3", shot="10", stop={"B27": 1.42, "S24": .95}),             # the pistol shot, or the bag hitting the floor
 dict(src="music/shootout.mp3", shot="S26", stop={"S32": .55}),                     # his hand stops
 dict(src="music/loss.mp3", shot="C36", at=1),
 dict(src="music/release.mp3", shot="D36", at=2.5)]                                 # the flashes in the window stop
json.dump(f, open("film/film.json", "w"), separators=(",", ":")); print("music", len(f["music"]))
