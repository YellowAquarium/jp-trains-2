# E259 (Narita Express, 12 cars, 6 + 6)

The E259 as the 12-car Narita Express, two sets of six coupled cab to cab: white, with a black window band, red roof shoulders, a dark cab top and the black N'EX front. The whole set was rebuilt on 27 December, and the front door now opens outwards for a gangway between two coupled sets.

The cars carry their full colours. The generator also writes them with the red in grey (`livery_stripe`), to be recoloured.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, door outlines with their steps and handles, body joints and hatches, car type and number, signs beside the doors, roof joints, equipment box doors, fans and grilles, wheel faces, and the joints, bolts and frames of the front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`. Beside each side display stand its two small lamps.
- The signs beside the doors are squares of one size with a thin gap between them.
- The lettering and the aircraft on the front, the name along the cab sides, and the aircraft with the lettering at the rear end of the cab cars are part of the picture, and read the right way round on both sides.
- Car numbers follow sets Ne016 (cars 1 to 6) and Ne017 (cars 7 to 12).

## Formation

Car 12 leads towards Narita Airport.

| Car | File | Type | Number | Notes | Triangles |
|---|---|---|---|---|---|
| 12 | `car12_kuro_e259` | KuRo E259 | E259-17 | Green car, cab leading, headlamps lit | 29,986 |
| 11 | `car11_moha_e259_500` | MoHa E259-500 | E259-517 | two pantographs, the rear one folded, wheelchair space | 11,339 |
| 10 | `car10_moha_e258_500` | MoHa E258-500 | E258-517 |  | 10,156 |
| 9 | `car09_moha_e259` | MoHa E259 | E259-17 | pantograph | 10,867 |
| 8 | `car08_moha_e258` | MoHa E258 | E258-17 |  | 10,186 |
| 7 | `car07_kuha_e258` | KuHa E258 | E258-17 | cab coupled to car 6, turned round | 30,658 |
| 6 | `car06_kuro_e259` | KuRo E259 | E259-16 | Green car, cab coupled to car 7, 0.5 m gap before it | 30,046 |
| 5 | `car05_moha_e259_500` | MoHa E259-500 | E259-516 | two pantographs, the rear one folded, wheelchair space | 11,432 |
| 4 | `car04_moha_e258_500` | MoHa E258-500 | E258-516 |  | 10,036 |
| 3 | `car03_moha_e259` | MoHa E259 | E259-16 | pantograph | 10,852 |
| 2 | `car02_moha_e258` | MoHa E258 | E258-16 |  | 10,069 |
| 1 | `car01_kuha_e258` | KuHa E258 | E258-16 | cab at the rear, turned round, tail lamps lit | 30,660 |
| | Total | | | | 206,287 |

## Body

- **Section:** 2,946 mm wide, floor at 1.14 m, roof at 3.655 m and cab top at 4.05 m. The side curves in to the foot, and the red shoulder runs up to a dull red roof.
- **Doors:** single-leaf doors, 0.935 m wide, set 5 cm into the side with a step, placed for each car. The crew door has a curved rail either side, two handles and a step.
- **Windows:** see-through glass set into the black band, with a thin rubber round each pane.
- **Roof:** aerials on red bases, a ventilator on every car, and the pantographs. The cooling units are under the floor.

## Front

- **One smooth surface:** the front, the round corners, the shelf under the side windows, the cab top and the sides are one surface, and the shading directions come from that surface itself, so no edge shows between them. The windscreen leans back to the top of the cab 2.1 m behind the face, and the cab top falls to the roof of the car over the next 2.5 m.
- **Colours:** the black panel and the dark cab top meet the white in one even curve from the foot of the front to the roof, and a white arch stands between them and the side windows. Every colour border, window and lamp cover is cut into the surface, so nothing floats above it or flickers.
- **Lamps:** a dark five-sided cover either side, with two lit units over a slim tail lamp.
- **Skirt:** a thin plate with a white wing above and below a dark lip that runs round the front, and open space behind it. The gap between it and the body is open too, with the coupler standing in it.
- **Coupler:** the tight-lock kind, a node of its own called `coupler` on both cab cars. A square tapered pole stands 0.19 m out of one half of the flat face and a matching hole lies in the other half, so two of them fit into each other and the faces touch when two sets stand 0.54 m apart. The electric coupler hangs under it, with one roll cover.
- **Cab:** a desk under the windscreen, two side windows either side with a slanted post, a seat, and a dark back wall behind the crew doors.

## Gangway between two sets

Every cab car carries two door leaves in the black front and folded bellows behind them. Only one of the two sets sends its bellows out, over to the folded frame of the other.

- The leaves, `gangway_door_L` and `gangway_door_R`, hang on two arms each, `gangway_arm_top_` and `gangway_arm_low_` with the same letter. The arms turn on pins inside the opening and keep their length, and are bent round its edge. They lift the leaf out of the front, hold it for a moment, and swing it aside, and stay out of sight behind it from the side. There it springs back a little and comes to rest outside, in front of the white corner and clear of the lamps, with its lettering still facing forwards.
- Then `gangway_head`, the frame, moves forward along the car, and `gangway`, the bellows, stretches behind it.
- While they are folded, the bellows are scaled down to a thousandth, and a plain sleeve behind the frame stands in for them. They come back to full size in the first hundredth of a second of `gangway_out`. Folded that tightly they would show as dots through the white front.
- Four clips: `gangway_doors_out` and `gangway_doors_in`, 2.5 seconds each, with the leaves open at 2.0 seconds, and `gangway_out` and `gangway_in` for the bellows, 1.25 seconds each. Play them only between two coupled sets that stand 0.54 m apart, once the couplers are at rest: the doors of both cars, the bellows of one. Fold it all in before the sets part. They are not part of the door clips.
- `extras.gangway` on the car's root node lists the nodes, the clips and the times.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors are left shut and stay part of the body. Each leaf slides 0.97 m to the solid wall beside its doorway.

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

- One .glb per car and `formation.json` (cars front to rear, car 12 first, with a 0.5 m gap between the two sets).
- The generator: `generators/detailed/jre-express/` holds the parts shared with the E257 sets (`shell.py` the surface of the front, `car.py` the body and running gear, `pictures.py` the pictures) and `e259_front.py`, `e259_cars.py` and `e259_pictures.py` for this set. In `generators/detailed/e259/`, `python e259_lowpoly.py CARS` builds the shapes, then `python e259_textures.py CARS OUT` writes `OUT/full` (full colours, the cars here), `OUT/base` (the red in grey) and `OUT/flat` (the same shape without a picture). Shared code for pictures is in `generators/detailed/texkit/`. The lettering needs matplotlib.
- Metres, Y up, the car along X, the rail top at height 0. Cab cars have the middle of the face at x = 0.

## Checked

- `generators/detailed/texkit/check.py` on all 12 cars: no surfaces sharing a plane, displays present, no broken shading on the fronts, the roofs or the sides.
- The front looked at in a high gloss from both sides: no dents and no edges in the reflections.
- Every door leaf and clip on every car, and every file with the glTF validator: no errors and no warnings.
- The doors have been checked in a renderer and in the viewer, not in the game.

## Simplified or not known

- The shape of the arms and the places of their pins, the number of folds in the bellows and the pace of the gangway are estimates, and so is which of the two sets sends its bellows out.
- Which part of the lamp cover shows red at the rear is an estimate.
- Bogies, equipment boxes, seats and the cab desk are simple blocks.

## Sources

- Japanese and English Wikipedia, JR東日本E259系電車 and E259 series, for the types, the order of the cars and the main measurements.
