# E231-0 (Joban Line), low poly

15 cars (10-car base set and 5-car add-on set), built from the E231-500 generator: the same wide body, doors, windows and detail level, with the suburban E231 cab front and the Joban livery. No Green cars.

## In this repo: base livery

The cars in this repo are base models for Subway Builder 2, which colours liveries on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the E231-500 and E233-3000: the Joban teal is dark grey (`livery_stripe`) and the yellow-green line is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## QC check (19 December)

- The cab face join was checked with the gap check from `generators/detailed/e231-0/tools/gapcheck.py`: no see-through points on any of the four cab cars, so they are unchanged.
- The whole-car check (`tools/wholecheck.py`) found an older duplicate node outside the scene on the 11 middle cars. It is removed (`tools/drop_orphans.py`); nothing in the scene changed. All 15 cars pass.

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

## Cab and livery (14 December)

- **Cab front:** the suburban E231 layout on the same face shell. A large black glazed area with rounded corners, with the number display, destination display and a black panel along its top; a white gap; the plain teal band with the yellow-green line under it, with no JR mark; a white strip; a full-width black lamp band with a framed lamp box at each end (tail lamp outside, headlight inside); a white lower panel with a dark grille line; the coupler and the skirt.
- **Heights:** read off the photo at Ueno, scaled to the 0.93 m to 3.46 m face: glazing 1.83 to 3.37 m, teal 1.52 to 1.75 m, yellow-green 1.45 to 1.52 m, lamp band 1.16 to 1.41 m. Lamp widths from the Bandai box art.
- **Sides, all 15 cars:** teal band with the yellow-green line under it below the windows (1.45 to 1.75 m), and a teal band above the windows (2.98 to 3.16 m). On the cab cars the lower band runs round from the front onto the side, and the crew door is teal below its window, as in the side drawing.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e231-0/` (`python e231_0_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e231-0` so the script picks the right greys.

## Not checked

- The order of the car types (which cars carry pantographs, where the trailers sit) is from memory, not from a source.
- The face shell (its rake and corner curves) is the E231-500 one; only the layout on it is new.
- The skirt is the E231-500 skirt, not the black skirt with white strips on the box art.
- No toilets are modelled.

Sources: the user's photo of an E231-0 at Ueno, bound for Toride; K.Y. Chung (Nanyue Express), E231-0 side drawing; Bandai B Train Shorty E231 Joban Line box art; Wikimedia Commons, JREast-E231-Mato111.jpg (Chabata_k); the existing E231-500 generator; Wikipedia, "E231 series".
