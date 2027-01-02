# E257-500 (Boso limited express, 5-car set)

The 5-car E257-500 in the Boso livery: white, with yellow fronts and doors, a dark window band over Boso blue, and yellow squares on the sides. Both ends have the cab with the gangway door. The whole set was rebuilt on 27 December, and two sets couple up with a gangway that comes out between them.

The cars in this repo are base models: liveries are coloured on afterwards. The blue is flat dark grey (`livery_stripe`) and the yellow flat mid grey (`livery_stripe_2`), only to show where each colour goes, and the picture holds neither. The generator also writes the full colour cars, in blue (40, 81, 173) and yellow (248, 207, 39).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, door outlines with their steps and handles, body joints and hatches, car type and number, signs beside the doors, roof joints, equipment box doors, fans and grilles, wheel faces, and the joints, bolts and frames of the front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`. Beside each side display stand its two small lamps.
- The signs beside the doors are squares of one size with a thin gap between them.
- Car types and numbers follow set NB-05.

## Formation

| Car | File | Type | Number | Notes | Triangles |
|---|---|---|---|---|---|
| 1 | `car01_kuha_e256_500` | KuHa E256-500 | E256-505 | gangway cab, headlamps lit | 22,181 |
| 2 | `car02_moha_e257_1500` | MoHa E257-1500 | E257-1505 | pantograph, wheelchair space | 10,870 |
| 3 | `car03_moha_e256_500` | MoHa E256-500 | E256-505 |  | 10,616 |
| 4 | `car04_moha_e257_500` | MoHa E257-500 | E257-505 | pantograph | 10,973 |
| 5 | `car05_kuha_e257_500` | KuHa E257-500 | E257-505 | gangway cab with the moving gangway, tail lamps lit, turned round | 23,632 |
| | Total | | | | 78,272 |

## Body

- **Section:** 2,946 mm wide, floor at 1.13 m. The side curves in to the foot, and the roof runs over from the side in one smooth curve, with a light grey roof between the white shoulders.
- **Doors:** single-leaf doors, 0.94 m wide, set 2 cm into the side with a step and a gutter over them, placed for each car. The crew door has its rails, two handles and a step.
- **Windows:** see-through glass set into the dark band, with a thin rubber round each pane.
- **Livery on the sides:** the dark band (1.76 m to 2.72 m) and the blue under it run along the windows only; the rest is white. A large yellow square stands at the window band on every car and a smaller one beside the door next to each cab, each with a plain white mark.
- **Roof:** a ventilator and an aerial on every car but car 3, and a pantograph on cars 2 and 4. The cooling units are under the floor.

## Front

- **One smooth surface:** the front, the round corners, the raised cab roof and the sides are one surface, and the shading directions come from that surface itself, so no edge shows between them. At the foot it pulls in under the lamps and comes out again to a lip that runs round the corner, as on the real train. The cab roof drops back to the roof of the car over the first 2.9 m.
- Every colour border, window, lamp cover and frame is cut into that surface, so nothing floats above it or flickers.
- **Colours:** yellow round the outside and over the top, ending in one clean upright line 0.57 m behind the face. The face is light grey under two windscreens in a dark frame.
- **Lamps:** a dark cover in each lower corner with two headlamps, a round tail lamp beside it, and two small lamps in an oval above the gangway.
- **Gangway:** the door is set back in a deep frame, with a window, a handle and a dark display panel. It is on hinges and swings inwards, into a passage through the cab.
- **Coupler:** the tight-lock kind, a node of its own called `coupler` on both cab cars. A square tapered pole stands 0.19 m out of one half of the flat face and a matching hole lies in the other half, so two of them fit into each other and the faces touch when two sets stand 0.54 m apart. The electric coupler hangs under it, with one roll cover.
- **Skirt:** a thin plate, folded along its side, with open space behind it. The gap between it and the body is open too, with the coupler and its frame standing in it. Yellow, with its two notches beside the coupler.
- **Cab:** a desk under the windscreens, dark side windows with a post, and a back wall behind the crew doors, visible through the glass.

## Gangway between two sets

The KuHa E257-500, car 5, carries the gangway that joins it to car 1 of the next set, folded round its door. The doors of both cars open for it.

- First `gangway_door` swings 88 degrees inwards on its hinges, on both cab cars, and rests along the side of the passage.
- Then two nodes of car 5 move: `gangway_head`, the frame, slides 0.335 m forwards, and `gangway`, the bellows, stretches along the car to 11.4 times its folded length. Each carries `extras.gangway` with its move.
- Four clips: `gangway_doors_out` and `gangway_doors_in` on both cab cars, 2.5 seconds each, with the door open at 2.0 seconds, and `gangway_out` and `gangway_in` on car 5, 1.25 seconds each. Play them only between two coupled sets that stand 0.54 m apart, once the couplers are at rest, and fold the gangway in before the sets part. They are not part of the door clips.
- `extras.gangway` on the root node of car 5 lists the nodes, the clips and the times.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors are left shut and stay part of the body. The gangway doors have a clip of their own, see above. Each leaf slides 0.97 m to the solid wall beside its doorway.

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
- The generator: `generators/detailed/jre-express/` holds the parts that the E257 sets share, `e257_front.py` the two fronts, `shell.py` their surface, `car.py` the body and running gear, `e257_cars.py` the cars, `pictures.py` and `e257_pictures.py` the pictures. In `generators/detailed/e257-500/`, `python e257_500_lowpoly.py CARS` builds the shapes, then `python e257_500_textures.py CARS OUT` writes `OUT/full` (full colours), `OUT/base` (the cars here) and `OUT/flat` (the same shape without a picture). Shared code for pictures is in `generators/detailed/texkit/`.
- Metres, Y up, the car along X, the rail top at height 0. Cab cars have the middle of the face at x = 0; the frame of the gangway stands 0.11 m ahead of it.

## Checked

- `generators/detailed/texkit/check.py` on all five cars: no surfaces sharing a plane, displays present, no broken shading on the fronts, the roofs or the sides.
- Both kinds of front looked at in a high gloss from both sides: no dents and no edges in the reflections.
- Every door leaf and clip on every car, and every file with the glTF validator: no errors and no warnings.
- The doors have been checked in a renderer and in the viewer, not in the game.

## Simplified or not known

- The two sides mirror each other, but for the marks on the yellow squares, which read the right way round on both.
- The number of folds in the bellows and the pace of the gangway are estimates.
- Bogies, equipment boxes, seats and the cab desk are simple blocks.
- No JR mark, and no lettering under the white marks.

## Sources

- Japanese Wikipedia, JR東日本E257系電車, for the types, the order of the cars, the numbers and the body width.
