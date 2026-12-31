# E231-500 (Yamanote Line)

11 cars, built with the shared kit at the same detail level as the other JR East sets: see-through windows, a lit interior, bogies, roof gear and passenger doors that open. It shares the E231 family's body, doors and cab shell, with its own front.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The Yamanote green is flat dark grey (`livery_stripe`), only to show where the line colour goes. The picture holds no livery colour, only light shading along the edges of the bands, so the material can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, window bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing and lamp units of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow set 501.

## Formation

Car 1 leads; car 11 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa E231-500 | cab |
| 2, 5, 8 | SaHa E231-500 | |
| 3, 6, 9 | MoHa E231-500 | pantograph, at the end away from car 1 |
| 4, 7, 10 | MoHa E230-500 | |
| 11 | KuHa E230-500 | cab |

## Body

- Width 2.95 m with the lower tumblehome of the E231, height to the roof 3.575 m, lower edge of the body 0.93 m, level with the foot of the cab, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge. The front of the cab cars stands 0.30 m behind the end of the car's 20 m: the doors are at the same places as on the E231-0, the front is further back.
- Four double doors a side, 1.30 m wide; a crew door right behind the cab front on the cab cars.
- Windows: a single pane between the first two doors of the cab cars, two-pane windows between the other doors, and a small fixed window at each car end.
- Roof: ribbed, with one arched air conditioning unit that follows the roof, a raised strip along each edge, a single arm pantograph on each MoHa E231 and two post aerials on the cab cars. No ventilators.
- Car ends: a raised frame round the gangway door.
- A small destination display on each side, in the top band.

## Cab front

- White shell shared with the other E231 sets: an even rim round the front opening and soft top corners. The shell is one slab whose back edge goes straight up from the side over the shoulder to the top, on the same line as the front end of the green top band. It is level with the sides and the roof all the way round, with only a thin joint of 8 mm between them.
- The black glazing and the green panel under it lie in one opening with rounded lower corners: glass down to 1.84 m, green from 1.84 to 1.475 m. The train number display (left) and the destination display (middle) are along the top, the set number is in white at the lower left.
- Two separate lamp units (1.17 to 1.40 m) in a thin pale frame, with a round inner top corner: headlight in the long outer pane, tail lamp in the short inner pane.
- The skirt is one rounded white sheet, 3.5 cm thick: a tall plate that runs on under the coupler (top at 0.57 m), an upright tab on each side of the coupler (0.74 m), and rounded corners that run back into short sides. The sides curve in under the car all the way down, from an upright top edge to the lower edge of the front plate, and their rear ends are rounded. The space behind it is open, with only the coupler, its frame and the dark skirt brackets in it.
- No JR mark, as on the other sets.

## Livery (full colour cars)

- Yamanote green band below the windows (1.325 to 1.72 m), broken at the doors, and a green band above the windows (2.98 to 3.18 m). The crew door is green from 1.33 m up. The white of the front is plain down its sides.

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

- `generators/detailed/texkit/check.py` on all 11 cars: door parts, pivots and clips unchanged; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- Cab cars looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e231-500/` and builds on `generators/detailed/e231-commuter/` and `generators/detailed/e231-1000/`. `python e231_500_set_lowpoly.py CARS` builds the shapes, then `python e231_500_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture), and `python ../texkit/outward.py OUT` turns every surface to face outwards. The shared drawing code is in `generators/detailed/texkit/`.

## Not checked

- The front heights are good to a few centimetres.
- Underfloor boxes follow the closely related E231-0. The six-door cars the sets once ran with are not modelled.

Sources: 2nd-train.net (car numbers); Wikipedia, "E231 series".
