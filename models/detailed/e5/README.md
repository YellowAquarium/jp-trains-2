# JR East E5 (Tohoku and Hokkaido Shinkansen, 10 cars)

10 cars in green and white with the pink stripe, 253 m long. The nose, body, roof and running gear are the set's own, in `generators/detailed/e5/`. The nose cover opens and the coupler slides out, ready for an E6.

The set keeps its colours, because the E5 runs in one livery. Green, white, pink and the grey of the skirt are each a material of their own (`green`, `white`, `pink`, `cover`), so the stripe is easy to change for the H5, which shares the body.

## Picture and displays

- Every car carries one picture inside its .glb (4096 x 2048 on the cab cars, 4096 x 1024 on the others), drawn in code in the style of a model railway car: window frames, door outlines and door glass, grab rails, sills, car number plates and signs, car numbers, skirt panels with their grilles, covers and bolts, the dark strips on the roof, wheel faces, the seams of the nose cover, and the glazing of the cab.
- The side displays are plain dark panels, left blank, with their own material `display_side_destination`. The E5 has no display on its front.
- Car numbers follow set U2, and the set number stands in the corner of the windscreen. The bird emblem beside the end doors and the Gran Class mark are left off, because they are logos.

## Formation

Car 1 (Tokyo end) leads with its headlamps on; car 10 (Aomori end) is turned round with its tail lamps on. formation.json lists the cars front to rear. An E6 joins at car 10, as cars 11 to 17.

| Car | File | Type | Windows a side | Triangles |
|---|---|---|---|---|
| 1 | `car01_e523` | E523, cab, toilets | 6 | 51,581 |
| 2 | `car02_e526_100` | E526-100 | 20 | 16,975 |
| 3 | `car03_e525` | E525, pantograph, toilets | 17 | 16,573 |
| 4 | `car04_e526_200` | E526-200 | 20 | 17,126 |
| 5 | `car05_e525_400` | E525-400, toilets | 13 | 14,279 |
| 6 | `car06_e526_300` | E526-300 | 20 | 17,267 |
| 7 | `car07_e525_100` | E525-100, pantograph, toilets | 17 | 16,423 |
| 8 | `car08_e526_400` | E526-400 | 20 | 17,092 |
| 9 | `car09_e515` | E515, Green, toilets | 15 | 14,471 |
| 10 | `car10_e514` | E514, Gran Class, cab | 6 | 50,972 |
| | Total | | | 232,759 |

## Nose

- One smooth surface, 15 m long, which becomes the body section without a step. The shading directions come from that surface itself, so no edges show between its faces.
- **Cab:** a rounded pod that sinks a little into the roof behind it, with the dark windscreen, side panes, four headlamps in a row and a red tail lamp at each end of the row.
- **Wings:** a clean valley along each side below the green, from under the cover to the corner of the green, and the white shoulder beside it: thin at the front, a slope that falls to one clear edge, and an outer face that runs into the side.
- **Lip:** below the cover, with the round arch in the middle; under it the plough with four holes a side.
- **Stripe:** starts as a slanted point about 5 m behind the tip and runs up to the body line.
- Glass, lamps and colours are cut into the surface itself, so nothing floats above it or flickers.

### Nose cover

The cover is two halves, left and right, as on the real train. It is shut as the file loads.

- Each half is its own node, `nose_cover_L` and `nose_cover_R`, a child of the car's root node. The coupler is a third one, `coupler`, drawn in 0.41 m while the nose is shut.
- Clips: `nose_open` and `nose_close`, 4 seconds each. The halves go back into the nose and turn 40 degrees at the same time, in one smooth motion, until they lie along its side walls with their edges a little ahead of the rim; they never stand out from the shut nose. In the last second the coupler slides out. `nose_close` runs the other way round. Hold the last frame of `nose_open` to keep the nose open.
- Each half carries `extras.nose` with `side`, `openOffset` (metres, glTF axes) and `openTurn` (degrees about the upright axis), the coupler with its `openOffset`; the root node carries `extras.nose` with the names of the parts, the clips and the timings.
- The coupler has a cone on one side and a round hole on the other, the pipe of the air brake under them and the electric connector behind its rounded cover on top. Its face is 0.36 m behind the nose tip when it is out, so two faces touch, with each cone in the hole of the other one, when the noses stand 0.72 m into each other.
- Only cars 1 and 10 have it. In service the cover at car 10 is the one that opens.

## Body

- Width 3.35 m, roof 3.65 m. White from 0.85 m to the pink stripe at 1.88 to 2.03 m, green above it, light grey skirt below. The side is one smooth curve up to the roof.
- Windows with rounded corners, 2.08 to 2.60 m above the rail. Their places, and those of the doors, are set car by car.
- A green hood level with the body closes each gap between cars, with a dark rubber edge and the dampers below it. Inside it, each car end has a pale end wall, black bellows with a steel plate to walk on, and an end door with a window and handle, which can also be seen from the vestibule. They are a node `car_ends` of their own, made by `generators/detailed/texkit/hood_ends.py`.
- **Skirt:** the whole length of the car. Over a bogie only its thin side stands, with open space behind it and the wheels showing below.
- **Roof:** two dark strips along the middle, and a cable from car 3 to car 7 with covers over its joints.
- **Cars 3 and 7:** a single arm pantograph between two tall smooth side plates. The one on car 7 is raised, the one on car 3 is down, as the train runs with one.
- Wheels at 1,360 mm back to back for 1,435 mm gauge.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors in the cabs are left shut and stay part of the body.

### How the doors are built

- Each door leaf is its own node, a child of the car's root node, with its own mesh. The node's translation is the leaf's pivot, at the centre of the leaf when shut. Move the node and the whole leaf moves.
- Names: `door_L1`, `door_R2` and so on. L or R is the side, the number counts the doorways along that side from the x = 0 end of the car.
- Sides: left and right are as seen looking towards the x = 0 end of the car. In the glTF file that makes +Z the left side and -Z the right side (Y is up and the car runs along +X). In formation.json a car with `"flip": true` is turned round in the train, so on that car the train's left is the car's right.
- Each leaf node carries `extras.door`: `side` ("left" or "right"), `number`, `leaf` (empty here) and `openOffset`, the move from shut to fully open in metres along the glTF axes.
- The car's root node carries `extras.doors`: the leaf names for each doorway on each side, the clip names and the timings.

### Clips

| Clip | What it does |
|---|---|
| `doors_open_left`, `doors_open_right`, `doors_open_both` | open the doors on that side, 2.0 seconds |
| `doors_close_left`, `doors_close_right`, `doors_close_both` | shut them again, 2.5 seconds |

Each clip is a translation track per leaf with eased keys (slow start, slow finish), so it plays as it is with linear interpolation. Play an open clip and hold its last frame to keep the doors open, then play the matching close clip. The close clips start from fully open.

### This set

- Sliding doors, one leaf each, set 5 cm into the side, which slide into the wall. Sets U2 and later have these; the first train had plug doors.
- Doors a side: one on cars 9 and 10, two on the others. The doors of car 9 (1.23 m) and the rear door of car 5 (1.05 m) are wider.
- Behind each pair of doors is a plain vestibule, so you see an inside through an open door.

### Not checked

- The doors and the nose cover use only standard glTF nodes and animations, so any engine that reads glTF can use them. They have been checked in a renderer, not in the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e5/`: `nose_kit.py` turns a table of key points into a nose surface, `e5_nose.py` holds that table for the E5, `e5_lowpoly.py` builds the cars. `python e5_lowpoly.py CARS` builds the shapes, then `python e5_textures.py CARS OUT` writes `OUT/full`, `OUT/base` (the same here, as the set keeps its colours) and `OUT/flat` (the same shape without a picture). Both take car names at the end to build only those. Shared code is in `generators/detailed/texkit/`.
- Metres, Y up, the car along X, the nose tip at x = 0, the rail top at height 0. Cab cars are 26.5 m long, the others 25.0 m.

## Checked

- `generators/detailed/texkit/check.py` on all 10 cars: door parts and clips, no surfaces sharing a plane, side displays present, no flicker from 100 m or 300 m.
- Cars 1, 3 and 5 looked at from 60 directions for holes in the shell with the glass closed: only single points underneath the nose.
- glTF validator: no errors.

## Simplified or not known

- The nose is good to about 3 cm, the lip to about 5 cm.
- The first window of car 9 stands a little higher on the real car.
- The coupler and the room behind the cover are simplified; how far the coupler slides, how far the halves turn and how long it all takes are estimates.
- The insulators and arms of the pantographs are simplified.
- The size of the gangways and the colour of the end walls follow the real cars; the look of the end doors, their window and handle is an estimate.
- The interior is basic: floor, lit ceiling, seat blocks and plain vestibules.

## Sources

- JR East E5 page, jreast.co.jp/train/shinkan/e5.html, and JR East's Tohoku Shinkansen seat charts, jreast.co.jp/multi/routemaps/tohokushinkansen.html: 10 cars, Gran Class in car 10, E5 cars 1 to 10 and E6 cars 11 to 17 with the Tokyo end at car 1.
- English and Japanese Wikipedia (E5 and H5 Series Shinkansen): car types, lengths 26.5 m and 25 m, width 3.35 m, height 3.65 m, 860 mm wheels, pantographs on cars 3 and 7, toilets on the odd cars, door types and widths.
- ne.jp/asahi/naga-ten/marron/newpage178.html: car numbers of set U2.
