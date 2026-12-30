# Changelog

## 2026-12-29

- Precinema moved to the `cnemai` organization. The install line is now `/plugin install precinema --marketplace cnemai/precinema`, and the clone address is `https://github.com/cnemai/precinema.git`. The old address still redirects.

## 2026-12-27

- The film crew has its own repo, AI Film Production Team. The previz installs alone with `/plugin install precinema --marketplace NorikDavtian/precinema`; the older `film-crew` plugin still works but gets no updates (#42).

## 2026-12-26

- A page that hosts the viewer can keep a dropped portrait and hand it back next time. Opened on its own, the viewer still forgets it on reload (#40).

## 2026-12-24

- Characters can stand in the previz as themselves: `cutout` draws a figure with 2D pictures cut from its character sheet, turned to the camera and showing the matching side, and it walks, runs and sits like the block figure. `portrait`, or a picture dropped on the stage, puts just a face on a block figure's head. `tools/cutout.swift` cuts a sheet on a Mac (#37).

## 2026-12-22

- Block figures walk with their feet on the floor, and run. The heel lands, the knee gives, the foot stays where it landed, and stride and pace follow the speed on the path. Above 2.1 m/s a figure runs, or `gait` on a key decides. The viewer and the Blender renderer move the same way, and Dark Times plays with the new walk (#35).
- Dark Times endings C and D close one shot past FIN: the camera zooms out as the fire takes the whole screen and lights the hall, the opposite of the dark. Both run 2:47 now, and the film is 62 shots (#34).

## 2026-12-21

- The block figure no longer reads as if it has a beak: its hair is a cap with a straight fringe above the brows, tipped back to cover the nape, and its nose is a small wedge. The viewer and the Blender renderer draw the same shapes, and Dark Times plays and shows its 60 stills with the new face (#31).

## 2026-12-20

- The `precinema` skill clones and serves the viewer itself, so the one plugin line is the whole install; it now leads with concept illustration and storyboards (#27).
- The README opens with how to install the previz and the crew skills (#23), under scannable subheadings (#25).
- A step-by-step log of making Dark Times on Cnemai, for an onboarding walkthrough series, is in `docs/tutorials/dark-times-on-cnemai/` (#21).
- The README and the code to video doc link the published article on norik.io (#19).
- The film in `films/no-dark/` is titled Dark Times; No Dark stays its code name (#18).
- No Dark, a four-ending film made as previz, is in `films/no-dark/`; the crew skills install as the `film-crew` plugin; and a post on code to video (#17).
- A film can carry music: cues tied to shots, with a stop point for each ending. The viewer gets a sound button, and `M` mutes (#15).
- A film can set its frame, such as 21:9, and a box can be a `flame`, in the viewer and the Blender renderer (#13).
- The viewer fits a phone screen, also for a film with many shots (#11).
- The viewer plays a whole film with more than one cut, and "Cameras in 3D" shows every camera in the set with its path. Cameras can follow a path with zoom, roll and handheld; figures can half-sit, act with their face and hold things. The film crew is in the repo as skills: 28 roles, `film-crew` to run them, and `precinema` for the tool (#10).

## 2026-12-19

- The viewer takes the Cnemai player layout: controls on the picture, and a rail of shot cards with thumbnails beside it (#7).
- Lights: a scene can carry an ambient level and spot, area and point lights, and any box can glow. The viewer gets a work light (`L`); the Blender renderer switches to EEVEE for a lit scene. Figures can turn their head on a path. The hall example is restaged as cut v4, with the script that wrote it (#5).
- The Blender renderer plays what the viewer plays: paths, lean, reach and sit, timed appearance and fades, hinged props, shaped figures and the cut list (#3). It now writes one still and one clip per shot, named `NN_<camera>`, plus `cut.mp4`. The viewer keeps a seated figure's legs bent. The repo is renamed Precinema.
- First version: the live 3D viewer, the headless Blender renderer, the scene format, and the cinema hall example (#1).
