# E257-2000 (Odoriko, 9-car set)

The 9-car E257-2000 in the Odoriko livery: white, with a black window band between two bands of blue, and the blue sweep that rises along the end cars. Car 1 has the streamlined cab and car 9 the cab with the gangway door. The whole set was rebuilt on 27 December.

The cars in this repo are base models: liveries are coloured on afterwards. The blue is flat dark grey (`livery_stripe`), only to show where it goes, and the picture holds no blue. The generator also writes the full colour cars, in blue (0, 122, 176).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, door outlines with their steps and handles, body joints and hatches, car type and number, signs beside the doors, roof joints, equipment box doors, fans and grilles, wheel faces, and the joints, bolts and frames of the front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`. Beside each side display stand its two small lamps.
- The signs beside the doors are squares of one size with a thin gap between them.
- Car types and numbers follow set NA-13.

## Formation

Car 1 is at the Izukyu-Shimoda end.

| Car | File | Type | Number | Notes | Triangles |
|---|---|---|---|---|---|
| 1 | `car01_kuha_e256_2000` | KuHa E256-2000 | E256-2016 | streamlined cab, headlamps lit | 26,202 |
| 2 | `car02_moha_e256_2100` | MoHa E256-2100 | E256-2116 |  | 10,215 |
| 3 | `car03_moha_e257_2100` | MoHa E257-2100 | E257-2116 | pantograph | 11,402 |
| 4 | `car04_saro_e257_2000` | SaRo E257-2000 | E257-2016 | Green car | 10,593 |
| 5 | `car05_saha_e257_2000` | SaHa E257-2000 | E257-2016 | wheelchair space | 10,076 |
| 6 | `car06_moha_e257_3000` | MoHa E257-3000 | E257-3016 | pantograph | 11,423 |
| 7 | `car07_moha_e256_2000` | MoHa E256-2000 | E256-2016 |  | 10,152 |
| 8 | `car08_moha_e257_2000` | MoHa E257-2000 | E257-2016 | pantograph | 11,432 |
| 9 | `car09_kuha_e257_2100` | KuHa E257-2100 | E257-2116 | gangway cab, tail lamps lit, turned round | 26,655 |
| | Total | | | | 128,150 |

## Body

- **Section:** 2,946 mm wide, floor at 1.13 m. The side curves in to the foot, and the roof runs over from the side in one smooth curve, with a light grey roof between the white shoulders.
- **Doors:** single-leaf doors, 0.94 m wide, set 2 cm into the side with a step and a gutter over them, placed for each car. The crew door has its rails, two handles and a step.
- **Windows:** see-through glass set into the dark band, with a thin rubber round each pane. On the Green car, seven narrow ones and a small one at one end, and three wide ones at the other.
- **Livery on the sides:** blue from 1.46 m to 1.76 m, the black band to 2.72 m and blue again to 3.22 m, on the doors too. On cars 1 and 9 the blue rises from the foot of the body behind the cab and curves into the bands.
- **Roof:** a ventilator and an aerial on the cab cars, aerials on cars 2, 4 and 7, pantographs on cars 3, 6 and 8. The cooling units are under the floor.

## Fronts

- **One smooth surface:** the front, the round corners, the raised cab roof and the sides are one surface, and the shading directions come from that surface itself, so no edge shows between them. At the foot it pulls in under the lamps and comes out again to a lip that runs round the corner, as on the real train. The cab roof drops back to the roof of the car over the first 2.9 m.
- Every colour border, window, lamp cover and frame is cut into that surface, so nothing floats above it or flickers.
- **Streamlined front (car 1):** black from the foot of the face over the top, with one wide windscreen, a blue stripe under it, three wipers and a grab rail, and a dark display panel in a frame.
- **Gangway front (car 9):** the same colours, with two windscreens and the gangway door set back in a deep frame between them, with its window, handle and display panel, and the jumper box under the coupler.
- **Lamps:** a slanted cover in a light rim either side, with a row of four white lamps over a row of four red ones, and two small lamps in an oval at the top.
- **Skirt:** a thin plate, folded along its side, with open space behind it. The gap between it and the body is open too, with the coupler and its frame standing in it. White at the corners and at the foot, dark between, with six holes on one side.
- **Cab:** a desk under the windscreens, dark side windows with a post, and a back wall behind the crew doors, visible through the glass.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors and the gangway door are left shut and stay part of the body. Each leaf slides 0.97 m to the solid wall beside its doorway.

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

## Files

- One .glb per car and `formation.json` (cars front to rear, car 1 first, no gaps).
- The generator: `generators/detailed/jre-express/` holds the parts that the E257 sets share, `e257_front.py` the two fronts, `shell.py` their surface, `car.py` the body and running gear, `e257_cars.py` the cars, `pictures.py` and `e257_pictures.py` the pictures. In `generators/detailed/e257-2000/`, `python e257_2000_lowpoly.py CARS` builds the shapes, then `python e257_2000_textures.py CARS OUT` writes `OUT/full` (full colours), `OUT/base` (the cars here) and `OUT/flat` (the same shape without a picture). Shared code for pictures is in `generators/detailed/texkit/`.
- Metres, Y up, the car along X, the rail top at height 0. Cab cars have the middle of the face at x = 0.

## Checked

- `generators/detailed/texkit/check.py` on all nine cars: no surfaces sharing a plane, displays present, no broken shading on the fronts, the roofs or the sides.
- Both kinds of front looked at in a high gloss from both sides: no dents and no edges in the reflections.
- Every door leaf and clip on every car, and every file with the glTF validator: no errors and no warnings.
- The doors have been checked in a renderer and in the viewer, not in the game.

## Simplified or not known

- Cars 6 and 8 have the layout of car 3, and car 7 that of car 2.
- It is not confirmed that the lower row of lamps is the tail lamps.
- The two sides mirror each other.
- Bogies, equipment boxes, seats and the cab desk are simple blocks.
- No JR mark and no SERIES E257 lettering.

## Sources

- Japanese Wikipedia, JR東日本E257系電車, for the types, the order of the cars, the numbers and the body width.
