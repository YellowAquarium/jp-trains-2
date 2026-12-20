# E233-1000 (Keihin-Tohoku and Negishi lines), low poly

10 cars, built from the E233-3000 generator: the same wide body, doors, windows, cab and detail level, with sky blue in place of the Shonan green and orange, long bench seats, no toilets and no Green cars.

## Front destination display, the same on every E233 (20 December)

- The E233-1000 now has the same front destination display as every other E233 set, as in your depot line-up photo: 1.34 m by 0.26 m lit, in a black frame 1.42 m by 0.32 m, its top 3.42 m above the rail. The size is the one measured on the E233-7000 photo.
- The tail lamps sit just outboard of the frame, 0.785 m from the centre line.
- No red squares beside the display: on the real trains they show a rapid service.
- Only the cab cars changed.

## Rounded cab corners (20 December)

- The cab corners of the E233-1000 are now one rounded edge all the way round, from the bottom of the white pillars, over the top corners and across the roof edge, as on the E233-3000. Before, the corner was two flat bevels patched with many thin triangles, which showed as streaks, and at the top corners the face was wider than the body and stuck out past it.
- The face's outer edge is the body section moved 7 cm inwards down the sides and 4 to 5 cm over the top corners, so the glazing still holds the headlights high in its corners. The rounded edge then runs 8 cm back along the side in 6 facets; the rest of the nose side is straight.
- The glazed area keeps at least a 10 cm white pillar down the sides and 6 cm at the top, so its top corners are a little rounder than before. Lamps, displays and stripes are where they were.
- Only the cab cars changed (cars 1 and 10); the middle cars, stickers, doors and their clips are as before.
- Check: `e233_wholecheck.py` and `e233_roundcheck.py` in the generator's `tools/` find no see-through points at the cab corners, and every car passes the whole car check in full colour and in grey.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colour is a flat grey, only to show where it goes, with the same grey and material name as the E231-500 and E233-3000: the sky blue is dark grey (`livery_stripe`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Cab corner slits closed (20 December)

- The top cab corners of the E233-1000 had thin see-through slits, 13 spots on each cab car, because the corner pieces ran straight past the bends in the cab face. The corner pieces are now split at every height where the face bends or steps back, so they follow it exactly. It is the same fix as on the E231-500 (19 December) and the E233-5000.
- Only the cab cars changed (cars 1 and 10); each gains 152 triangles. The middle cars, the car number stickers, the doors and their clips, the destination displays and formation.json are as before.
- Check: `tools/e233_wholecheck.py` (it runs `tools/gapcheck.py` with the E233 cab shape) finds no see-through points on any cab car, and every car passes the whole car check, in full colour and in grey. Close-ups of every cab corner and of the gangway ends were looked over by eye as well.
- The QC tools are in `generators/detailed/e233-1000/tools/`: `e233_wholecheck.py GEN_DIR SET_DIR`, and the close-up sheets `corners.py`, `e233_joints.py` and `e233_topcorner_ba.py` (run them under `xvfb-run -a`).

## Destination displays (17 December)

- Front: a lit panel 0.90 m wide and 0.15 m tall at the top centre of the black band above the windscreen, between the headlights and level with them, in a black frame.
- Sides: the destination display above the middle window of each car is now 0.80 m by 0.14 m (it was 0.46 m by 0.06 m); its frame cuts into the bottom of the upper stripe.
- Sizes are estimates from photos of the E233-3000, which has the same cab; I found no published dimensions.
- Each car now carries its car number sticker once; the earlier files had the same sticker twice in the same place.

## Doors (15 December)

Every passenger door now opens, and a script can open and close the doors on either side. Crew doors in the cabs are left shut and stay part of the body. Shut, every car looks exactly as it did before: the same surfaces in the same places and colours.

### How the doors are built

- Each door leaf is its own node, a child of the car's root node, with its own mesh. The node's translation is the leaf's pivot, at the centre of the leaf when shut. Move the node and the whole leaf moves.
- Names: `door_L1a`, `door_L1b`, `door_R2` and so on. L or R is the side, the number counts the doorways along that side from the x = 0 end of the car, and a and b are the two leaves of a double door (a is the one nearer x = 0). A single leaf has no letter.
- Sides: left and right are as seen looking towards the x = 0 end of the car. In the glTF file that makes +Z the left side and -Z the right side (Y is up and the car runs along +X). In formation.json a car with `"flip": true` is turned round in the train, so on that car the train's left is the car's right.
- Each leaf node carries `extras.door`: `side` ("left" or "right"), `number`, `leaf` ("a", "b" or empty) and `openOffset`, the move from shut to fully open in metres along the glTF axes.
- The car's root node carries `extras.doors`: the leaf names for each doorway on each side, the clip names and the timings.

### Clips

Every car has six animation clips that move only the door leaves:

| Clip | What it does |
|---|---|
| `doors_open_left`, `doors_open_right`, `doors_open_both` | open the doors on that side, 2.0 seconds |
| `doors_close_left`, `doors_close_right`, `doors_close_both` | shut them again, 2.5 seconds |

Each clip is a translation track per leaf with eased keys (slow start, slow finish), so it plays as it is with linear interpolation. Play an open clip and hold its last frame to keep the doors open, then play the matching close clip. The close clips start from fully open.

### Scripting

- With the clips: in three.js, for example, `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "doors_open_left"))` with `clampWhenFinished = true` and `setLoop(THREE.LoopOnce)`; other glTF engines load the clips under the same names.
- Without the clips: set each leaf node's position to its shut position plus `openOffset` times a value from 0 (shut) to 1 (open). The shut position is the node's translation in the file.
- To open the doors on the platform side of a train, pick left or right for each car from the platform side and swap it on cars with `"flip": true`.

### This set

- Every car has four double doors a side (16 leaves). Each pair parts from the middle and the leaves slide into the wall either side.

### Not checked

- The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them. I checked them only in the renderer here.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e233-1000/` (`python e233_1000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-1000` so the script picks the right greys.

## Not checked

- The car numbers and which cars carry pantographs (one on each MoHa E233) are from memory; I could not find the formation in the sources I read.
- The sky blue is a standard value, not sampled from a photo.

Sources: the existing E233-3000 generator; the E233 series page on the Locomotive Wiki (fandom), which confirms the E233-1000 runs on the Keihin-Tohoku and Negishi lines with the standard wide body.
