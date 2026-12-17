# E233-1000 (Keihin-Tohoku and Negishi lines), low poly

10 cars, built from the E233-3000 generator: the same wide body, doors, windows, cab and detail level, with sky blue in place of the Shonan green and orange, long bench seats, no toilets and no Green cars.

## In this repo: base livery

The cars in this repo are base models for Subway Builder 2, which colours liveries on afterwards. The livery colour is a flat grey, only to show where it goes, with the same grey and material name as the E231-500 and E233-3000: the sky blue is dark grey (`livery_stripe`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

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

- I don't know how Subway Builder 2 loads trains or whether it plays glTF animation clips. The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them, but I haven't tried them in the game.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e233-1000/` (`python e233_1000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-1000` so the script picks the right greys.

## Not checked

- The car numbers and which cars carry pantographs (one on each MoHa E233) are from memory; I could not find the formation in the sources I read.
- The sky blue is a standard value, not sampled from a photo.

Sources: the existing E233-3000 generator; the E233 series page on the Locomotive Wiki (fandom), which confirms the E233-1000 runs on the Keihin-Tohoku and Negishi lines with the standard wide body.
