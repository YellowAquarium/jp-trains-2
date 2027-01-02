# E231-0 (Joban, Chuo-Sobu and Musashino lines)

The Joban Line set of 15 cars (10-car base set and 5-car add-on set), and two trains of the local lines with cars of their own: 10 cars for the Chuo-Sobu Line and 8 for the Musashino Line. The sections up to the local lines describe the Joban set. All are built with the shared kit at the same detail level as the other JR East sets: see-through windows, a lit interior, bogies, roof gear and passenger doors that open. No Green cars.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the Joban teal is dark grey (`livery_stripe`) and the yellow-green line is mid grey (`livery_stripe_2`). The picture holds no livery colour, only light shading along the edges of the bands, so the materials can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, window bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow sets 101 (cars 1 to 10) and 121 (cars 11 to 15).

## Formation

Car 1 leads the 10-car set and car 11 the 5-car set. Cars 1 and 11 stand as built and the others are turned round (`"flip": true`). There is a 0.5 m gap where the two sets meet, between cars 10 and 11.

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa E230-0 | cab, headlights lit |
| 2, 7, 12 | MoHa E230-0 | |
| 3, 8, 13 | MoHa E231-0 | pantograph |
| 4, 5, 6, 9, 14 | SaHa E231-0 | |
| 10 | KuHa E231-0 | cab (coupled end, lamps off) |
| 11 | KuHa E230-0 | cab (coupled end, lamps off) |
| 15 | KuHa E231-0 | cab, tail lamps lit |

## Body

- Width 2.95 m with the lower tumblehome of the E231, height to the roof 3.575 m, lower edge of the body 0.93 m, level with the foot of the cab, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge.
- Four double doors a side, 1.30 m wide; a crew door right behind the cab front on the cab cars.
- Windows: a single pane between the first two doors of the cab cars, two-pane windows between the other doors, and a small fixed window at each car end.
- Roof: ribbed, with one arched air conditioning unit that follows the roof, a raised strip along each edge, one small ventilator, a single arm pantograph on each MoHa E231 and two post aerials on the cab cars.
- Car ends: a raised frame round the gangway door.
- Underfloor boxes and tanks laid out for each car type.
- A small destination display on each side, in the top band.

## Cab front

- White shell shared with the other E231 sets: an even rim round the black glass and soft top corners. The shell is one slab whose back edge goes straight up from the side over the shoulder to the top, on the same line as the front end of the teal top band. It is level with the sides and the roof all the way round, with only a thin joint of 8 mm between them.
- One-piece black glazing with a blue sun band, the train number display (left) and the destination display (middle) along its top, a white set number plate and two wipers.
- The teal band (1.51 to 1.755 m) with the yellow-green line under it (1.435 to 1.51 m), running round the corners onto the sides, and a black lamp band (1.115 to 1.385 m) with a framed lamp box at each end: tail lamp outside, headlight inside.
- The skirt is a broad white plate with sloped lower corners, 3.5 cm thick, and comes in two shapes. On car 1 its top edge is level at 0.60 m with a shallow dip under the coupler. On cars 10, 11 and 15 the dip is wide and deep, to clear the electric coupler, which car 1 does not have. The space behind it is open, with only the coupler, its frame and the dark skirt brackets in it.
- The coupler is a part of its own (node `coupler`) with a flat face, a tapered pole and a real hole, so the poles of cars 10 and 11 stand in each other's holes and the faces touch. `coupler.py` in the texture kit adds it as the last step (`python coupler.py e231 CAR.glb`, `e231-plain` for car 1).
- No JR mark, as on the other sets.

## Livery (full colour cars)

- Teal band with the yellow-green line under it below the windows (1.435 to 1.755 m), broken at the doors, and a teal band above the windows (2.99 to 3.18 m) running the length of the car. The crew door is teal from 1.44 m up.

## The trains of the local lines

Both share the body, doors, roof, underfloor and front of the Joban set. formation.json holds the Joban set only; the order of these two is in `viewer/formations.json`. What differs:

- **Direction:** the KuHa E231 is car 1 and leads, and the pantograph of each MoHa E231 is at the end away from car 1. Only the last car is turned round.
- **Front:** the shell is painted silver, not white. Both ends have the skirt with the shallow dip and no electric coupler (`e231-plain` in `coupler.py`), as these sets run alone.
- **Chuo-Sobu Line:** one yellow band (`livery_stripe`), 1.435 to 1.755 m on the front and down to 1.378 m on the sides, and a yellow band above the windows. The crew door is yellow from 1.378 m up. The windscreen carries a yellow plate with the number 26 and a small B26 in its lower corner.
- **Musashino Line:** the front band is orange alone (`livery_stripe`, 1.435 to 1.755 m). Below the windows the sides have orange (1.51 to 1.755 m), a thin white line (`livery_stripe_2`, 1.47 to 1.51 m) and a brown band (`livery_stripe_3`, 1.375 to 1.47 m), and above them an orange band. The crew door is bare. The windscreen carries a red plate with MU10.

### Chuo-Sobu Line, set B26

| Car | File | Type | Notes | Painted number | Triangles |
|---|---|---|---|---|---|
| 1 | `car01_kuha_e231_0_chuo_sobu` | KuHa E231-0 | cab, headlights lit | KuHa E231-26 | 9,457 |
| 2 | `car02_moha_e231_0_chuo_sobu` | MoHa E231-0 | pantograph | MoHa E231-51 | 7,439 |
| 3 | `car03_moha_e230_0_chuo_sobu` | MoHa E230-0 |  | MoHa E230-51 | 7,388 |
| 4 | `car04_saha_e231_0_chuo_sobu` | SaHa E231-0 |  | SaHa E231-77 | 7,210 |
| 5 | `car05_moha_e231_0_chuo_sobu` | MoHa E231-0 | pantograph | MoHa E231-31 | 7,490 |
| 6 | `car06_moha_e230_0_chuo_sobu` | MoHa E230-0 |  | MoHa E230-31 | 7,409 |
| 7 | `car07_saha_e231_0_chuo_sobu` | SaHa E231-0 |  | SaHa E231-78 | 7,180 |
| 8 | `car08_moha_e231_0_chuo_sobu` | MoHa E231-0 | pantograph | MoHa E231-52 | 7,556 |
| 9 | `car09_moha_e230_0_chuo_sobu` | MoHa E230-0 |  | MoHa E230-52 | 7,403 |
| 10 | `car10_kuha_e230_0_chuo_sobu` | KuHa E230-0 | cab, tail lamps lit, turned round | KuHa E230-26 | 9,555 |
| | Total | | | | 78,087 |

### Musashino Line, set MU10

| Car | File | Type | Notes | Painted number | Triangles |
|---|---|---|---|---|---|
| 1 | `car01_kuha_e231_0_musashino` | KuHa E231-0 | cab, headlights lit | KuHa E231-32 | 9,495 |
| 2 | `car02_moha_e231_0_musashino` | MoHa E231-0 | pantograph | MoHa E231-63 | 7,494 |
| 3 | `car03_moha_e230_0_musashino` | MoHa E230-0 |  | MoHa E230-63 | 7,443 |
| 4 | `car04_saha_e231_0_musashino` | SaHa E231-0 |  | SaHa E231-95 | 7,263 |
| 5 | `car05_saha_e231_0_musashino` | SaHa E231-0 |  | SaHa E231-96 | 7,347 |
| 6 | `car06_moha_e231_0_musashino` | MoHa E231-0 | pantograph | MoHa E231-64 | 7,602 |
| 7 | `car07_moha_e230_0_musashino` | MoHa E230-0 |  | MoHa E230-64 | 7,293 |
| 8 | `car08_kuha_e230_0_musashino` | KuHa E230-0 | cab, tail lamps lit, turned round | KuHa E230-32 | 9,613 |
| | Total | | | | 63,550 |

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors in the cabs are left shut and stay part of the body.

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

- The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them. They have been checked in a renderer, not in the game.

## QC check

- `generators/detailed/texkit/check.py` on the 15 cars of the Joban set: door parts, pivots and clips unchanged; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- The 18 cars of the local lines went through the same check, with the results of the Joban cars as they stand now, and through the glTF validator.
- Cab cars looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e231-0/` and builds on `generators/detailed/e231-commuter/` and `generators/detailed/e231-1000/`. `python e231_0_lowpoly.py CARS` builds the shapes, then `python e231_0_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture), and `python ../texkit/outward.py OUT` turns every surface to face outwards. The shared drawing code is in `generators/detailed/texkit/`.
- The cars of the local lines come from `e231_0_local_lowpoly.py` and `e231_0_local_textures.py` in the same way, with the line in front: `python e231_0_local_lowpoly.py chuo-sobu CARS`, or `musashino`. The gangways are joined last, with `gangways.py`.

## Not checked

- Which of the five SaHa numbers belongs to which car is not confirmed by a source.
- Some Joban sets have the shallow skirt at all their ends.
- The heights of the bands on the local lines were measured on photos and are good to about 1 cm.

Sources: 4gousya.net (car numbers); Wikipedia, "E231 series".
