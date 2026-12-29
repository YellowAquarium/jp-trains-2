# 255 (Boso View Express, 9 cars)

The 9-car 255 in its Boso View Express colours: white over a dark line and Pacific blue, sunny yellow round the doors, and a black front under a dark hood. The whole set was rebuilt on 28 December.

It runs in one livery only, so the cars keep their full colours.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, door outlines with their steps and handles, body joints and hatches, car type and number, signs beside the doors, roof joints, equipment box doors, fans and grilles, wheel faces, and the joints, bolts and frames of the front.
- The destination displays on the sides are plain dark panels, left blank, on their own material: `display_side_destination`. The front has none. Beside each side display stand its two small lamps.
- The VIEW marks beside the doors hold the car number and square signs of one size, and read the right way round on both sides, with the number on the side of the door. The lettering and the blue wave on the front are part of the picture too.
- Car numbers follow set Be-02.

## Formation

Car 1 leads.

| Car | File | Type | Number | Notes | Triangles |
|---|---|---|---|---|---|
| 1 | `car01_kuha_254` | KuHa 254 | 254-2 | cab leading, headlamps lit, one door a side | 24,519 |
| 2 | `car02_moha_254` | MoHa 254 | 254-4 | toilet | 12,212 |
| 3 | `car03_moha_255` | MoHa 255 | 255-4 | pantograph | 13,889 |
| 4 | `car04_saro_255` | SaRo 255 | 255-2 | Green car, wheelchair space, toilet | 11,168 |
| 5 | `car05_saha_254` | SaHa 254 | 254-2 | wheelchair space, toilet | 12,212 |
| 6 | `car06_saha_255` | SaHa 255 | 255-2 |  | 12,270 |
| 7 | `car07_moha_254` | MoHa 254 | 254-3 | toilet | 12,149 |
| 8 | `car08_moha_255` | MoHa 255 | 255-3 | pantograph | 13,919 |
| 9 | `car09_kuha_255` | KuHa 255 | 255-2 | cab at the rear, turned round, tail lamps lit, two doors a side, toilet | 24,592 |
| | Total | | | | 136,930 |

## Body

- **Section:** 2,946 mm wide, floor at 1.13 m, roof at 3.69 m. The side curves in to the foot at 0.905 m, leans in a little above the dark line (1.51 m to 1.62 m), and turns at an edge into the slanting strip under the roof.
- **Yellow:** it covers the doors and the ends of the cars and runs up over the edge to the roof, cut into the body along straight lines.
- **Doors:** single-leaf doors, 0.97 m wide, with a tall window, a step and a dark frame. Each car has its door at the end towards car 1, on cars 3 and 8 closer to it than on the others; car 9 has a second one at its gangway end. The crew door has a rail either side, two handles and a step.
- **Windows:** one long dark band a car with see-through panes in pairs, a light post in the middle of each pair. Car 4 has a tall narrow window beside its door as well.
- **Roof:** the cooling unit sits over the door end of every middle car and over the gangway end of cars 1 and 9: dark openings in two rows, covers with hinges, and a sloping end that runs down into the roof. Cars 3 and 8 carry a diamond pantograph at the other end. Every car has a flat ventilator, and the end cars an aerial.
- **Gaps between the cars:** yellow boards beside the gangway close most of the gap.

## Front

- **One smooth surface:** the front, the round corners, the hood and the sides are one surface, and the shading directions come from that surface itself, so no edge shows between them. The edge under the roof starts softly at the corner and sharpens towards the first door.
- **Colours:** the black panel and the hood meet the white in one even curve from the lamps to the roof. Every colour border, window and lamp is cut into the surface, so nothing floats above it or flickers.
- **Lamps:** three headlamps in the middle and a tail lamp either side, in one dark strip with round lower corners, and an oval lamp on the hood.
- **Bar:** a wide bar stands proud under the windscreen, with the wipers above it.
- **Steps and skirt:** a step juts out either side of the coupler. The skirt is a thin plate with an edge down its middle, a cut-out behind which the coupler gear shows, and a slanting rear edge. The gap behind it is open.
- **Cab:** a desk under the windscreen, a seat, a curved window and a sliding pair either side, and a dark back wall behind the crew doors.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors are left shut and stay part of the body. Each leaf slides 1.00 m to the solid wall beside its doorway, and 0.92 m on cars 3 and 8, where the door stands nearer the end of the car.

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
- The generator: `generators/detailed/jre-express/` holds the parts shared with the E257 and E259 sets (`shell.py` the surface of the front, `car.py` the body and running gear, `pictures.py` the pictures) and `e255_front.py`, `e255_cars.py` and `e255_pictures.py` for this set. In `generators/detailed/255/`, `python jre255_lowpoly.py CARS` builds the shapes, then `python jre255_textures.py CARS OUT` writes `OUT/full` (full colours, the cars here), `OUT/base` (the same, as nothing is recoloured) and `OUT/flat` (the same shape without a picture). Shared code for pictures is in `generators/detailed/texkit/`. The lettering needs matplotlib.
- Metres, Y up, the car along X, the rail top at height 0. Cab cars have the middle of the face at x = 0.

## Checked

- `generators/detailed/texkit/check.py` on all 9 cars: no surfaces sharing a plane, displays present, no broken shading on the fronts, the roofs or the sides.
- The front looked at in a high gloss from both sides: no dents and no edges in the reflections.
- Every door leaf and clip on every car, and every file with the glTF validator: no errors and no warnings.
- The doors have been checked in a renderer and in the viewer, not in the game.

## Simplified or not known

- The seats, the washrooms and the cab desk are simple blocks, and their colours and places are estimates.
- The equipment under the floor is placed from the sides that can be seen; the boxes behind it are estimates.
- The top of the cooling units and the pipes on the car ends are simplified.

## Sources

- Japanese and English Wikipedia, JR東日本255系電車 and 255 series, for the types, the order of the cars and the main measurements.
