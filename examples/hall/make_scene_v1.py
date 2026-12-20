"""Writes scene.json for the House Lights hall. Meters, z up. Screen at +y, booth at -y."""
import json,os
SEAT=[0.34,0.30,0.33,1]; WALL=[0.16,0.14,0.15,1]; FLOOR=[0.10,0.09,0.10,1]
GHOST=[0.75,0.65,0.91,0.55]; TOMAS=[0.93,0.90,0.85,1]
RAFEL=os.environ.get("PREVIZ_STANDIN","")  # optional path to a rigged .glb stand-in
o=[]
o.append({"kind":"box","name":"floor","pos":[0,0,-0.05],"size":[17,27,0.1],"color":FLOOR})
o.append({"kind":"box","name":"wall_l","pos":[-8.5,0,4],"size":[0.2,27,8],"color":WALL})
o.append({"kind":"box","name":"wall_r","pos":[8.5,0,4],"size":[0.2,27,8],"color":WALL})
o.append({"kind":"box","name":"wall_screen","pos":[0,13.4,4],"size":[17,0.2,8],"color":WALL})
o.append({"kind":"box","name":"screen","pos":[0,13.2,4.2],"size":[11.5,0.1,4.9],"color":[0.94,0.90,0.85,1]})
# back wall with the booth window: two piers, a sill, a header
o.append({"kind":"box","name":"back_low","pos":[0,-13.4,1.8],"size":[17,0.2,3.6],"color":WALL})
o.append({"kind":"box","name":"back_high","pos":[0,-13.4,6.4],"size":[17,0.2,3.2],"color":WALL})
o.append({"kind":"box","name":"back_l","pos":[-4.9,-13.4,4.2],"size":[7.2,0.2,1.2],"color":WALL})
o.append({"kind":"box","name":"back_r","pos":[4.9,-13.4,4.2],"size":[7.2,0.2,1.2],"color":WALL})
o.append({"kind":"box","name":"projector","pos":[0,-14.2,4.1],"size":[0.6,1.0,0.7],"color":[0.45,0.45,0.48,1]})
rows=[]
for i in range(9):                       # row A nearest the screen, raked up toward the booth
    y=6.5-i*1.6; z=i*0.22
    rows.append((y,z))
    o.append({"kind":"box","name":f"step{i}","pos":[0,y-0.2,z/2],"size":[16.6,1.6,max(z,0.02)],"color":FLOOR})
    for side in (-1,1):                  # six seats each side of a center aisle
        x0=side*1.3
        o.append({"kind":"box","name":f"seat{i}{'L' if side<0 else 'R'}","pos":[x0,y,z+0.25],"size":[0.62,0.6,0.5],"color":SEAT,"array":{"count":6,"step":[side*0.78,0,0]}})
        o.append({"kind":"box","name":f"back{i}{'L' if side<0 else 'R'}","pos":[x0,y-0.34,z+0.62],"size":[0.62,0.1,0.75],"color":SEAT,"array":{"count":6,"step":[side*0.78,0,0]}})
o.append({"kind":"beam","name":"beam","from":[0,-13.3,4.15],"to":[0,13.1,4.2],"r0":0.12,"r1":3.1,"color":[1,0.95,0.85,0.13]})
seat=lambda row,n,side:[side*(1.3+0.78*n),rows[row][0]+0.02,rows[row][1]+0.02]
# the returning audience: a few, scattered
for row,n,side in [(2,3,-1),(3,1,1),(4,4,1),(5,0,-1),(5,2,-1),(6,5,1),(7,2,1),(3,5,-1)]:
    o.append({"kind":"figure","name":f"ghost_{row}_{n}","pos":seat(row,n,side),"facing":0,"pose":"sit","color":GHOST})
# Tomas comes down the aisle toward row F (row index 5)
o.append({"kind":"figure","name":"Tomas","pos":[0,rows[6][0],rows[6][1]],"facing":0,"pose":"stand","height":1.72,"color":TOMAS,"glb":RAFEL})
cams=[
 {"name":"A_wide_low","lens":18,"pos":[-6.6,10.5,0.7],"look_at":[1.0,-6,2.6],"note":"A  wide, low, from the screen corner",
  "move":{"seconds":4,"pos":[-5.2,10.5,0.9],"look_at":[1.0,-6,2.6]}},
 {"name":"B_over_rows","lens":35,"pos":[5.6,-11.5,5.4],"look_at":[-1.2,8,3.2],"note":"B  over the rows, toward the screen",
  "move":{"seconds":4,"pos":[4.2,-11.5,5.4],"look_at":[-1.2,8,3.2]}},
 {"name":"C_beam_push","lens":50,"pos":[0.9,-12.6,4.5],"look_at":[0,2,2.0],"note":"C  along the beam, push in on Tomas",
  "move":{"seconds":4,"pos":[0.7,-7.5,3.4],"look_at":[0,-3.1,2.4]}},
]
json.dump({"film":"Crew Call / House Lights","scene":"2, the hall","render":{"width":960,"height":540,"fps":12,"background":[0.015,0.014,0.018]},"objects":o,"cameras":cams},open("scene.json","w"),indent=1)
print(len(o),"objects")
