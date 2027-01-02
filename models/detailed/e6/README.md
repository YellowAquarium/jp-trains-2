# JR East E6 (Akita Shinkansen Komachi, 7 cars)

7 cars in deep red, white and silver, 149 m long. The nose, body, roof and running gear are the set's own, in `generators/detailed/e6/`. The cars are narrower than those of the other Shinkansen, because the train also runs on the older lines to Akita, so a step folds up below every door. The nose cover opens and the coupler slides out, ready for an E5.

The set keeps its colours, because the E6 runs in one livery. The red of the roof, white, the silver line and the grey of the skirt are each a material of their own (`akane`, `white`, `silver`, `cover`).

## Picture and displays

- Every car carries one picture inside its .glb (4096 x 2048 on the cab cars, 4096 x 1024 on the others), drawn in code in the style of a model railway car: window frames, door outlines and door glass, sills, car numbers and signs, skirt panels with their grilles and bolts, the grey mats on the roof, wheel faces, the seams of the nose cover, and the glazing of the cab.
- The side displays are plain dark panels, left blank, with their own material `display_side_destination`. The E6 has no display on its front.
- Car numbers follow set Z2, and the set number stands in the corner of the windscreen. The emblem on the side is left off, because it is a logo.

## Formation

Car 11 (Tokyo end) leads with its headlamps on; car 17 (Akita end) is turned round with its tail lamps on. formation.json lists the cars front to rear. An E5 stands ahead of car 11, as cars 1 to 10.

| Car | File | Type | Windows a side | Triangles |
|---|---|---|---|---|
| 11 | `car11_e611` | E611, Green, cab | 6 | 37,691 |
| 12 | `car12_e628` | E628, pantograph, toilets, wheelchair space | 10 | 13,233 |
| 13 | `car13_e625` | E625, toilets | 15 | 14,593 |
| 14 | `car14_e625_100` | E625-100, toilets | 15 | 14,473 |
| 15 | `car15_e627` | E627 | 15 | 14,557 |
| 16 | `car16_e629` | E629, pantograph, toilets | 15 | 15,276 |
| 17 | `car17_e621` | E621, cab | 8 | 38,375 |
| | Total | | | 148,198 |

## Nose

- One smooth surface, 14.3 m long, which becomes the body section without a step. The shading directions come from that surface itself, so no edges show between its faces.
- **Cab:** a raised windscreen with its dark frame, and a slanted dark lamp case on each side with two headlamps and a tail lamp.
- **Colours:** the red of the roof runs down over the whole top of the nose, with the silver line along its edge, and ends in a red wedge under the lamps.
- **Lip:** below the cover, with the round arch in the middle; under it the plough with four holes a side.
- Glass, lamps and colours are cut into the surface itself, so nothing floats above it or flickers.

### Nose cover

The cover is two halves, left and right, as on the real train. It is shut as the file loads.

- Each half is its own node, `nose_cover_L` and `nose_cover_R`, a child of the car's root node. The coupler is a third one, `coupler`, drawn in 0.41 m while the nose is shut.
- Clips: `nose_open` and `nose_close`, 4 seconds each. The halves go back into the nose and turn 40 degrees at the same time, in one smooth motion, until they lie along its side walls with their edges a little ahead of the rim; they never stand out from the shut nose. In the last second the coupler slides out. `nose_close` runs the other way round. Hold the last frame of `nose_open` to keep the nose open.
- Each half carries `extras.nose` with `side`, `openOffset` (metres, glTF axes) and `openTurn` (degrees about the upright axis), the coupler with its `openOffset`; the root node carries `extras.nose` with the names of the parts, the clips and the timings.
- The coupler has a cone on one side and a round hole on the other, the pipe of the air brake under them and the electric connector behind its rounded cover on top. Its face is 0.36 m behind the nose tip when it is out, so two faces touch, with each cone in the hole of the other one, when the noses stand 0.72 m into each other.
- Only cars 11 and 17 have it. In service the cover at car 11 is the one that opens, towards car 10 of an E5.

## Body

- Width 2.945 m, roof 3.65 m. White side with the narrow silver line at 1.88 to 2.03 m, which tapers to a point behind the nose; red roof with a silver edge; light grey skirt below.
- Windows with rounded corners, 2.07 to 2.57 m above the rail. Their places, and those of the doors, are set car by car.
- Dark rubber hoods close the gaps between the cars. Inside them, each car end has a pale end wall, black bellows with a steel plate to walk on, and an end door with a window and handle, which can also be seen from the vestibule. They are a node `car_ends` of their own, made by `generators/detailed/texkit/hood_ends.py`.
- **Skirt:** the whole length of the car, raised over the bogies so that the wheels show.
- **Roof:** two grey mats along the middle, and a cable between the pantographs.
- **Cars 12 and 16:** a single arm pantograph on a low streamlined base between two shields, a wide low part with red ends and a thin fin with a notch above it. The one on car 16 is raised, the one on car 12 is down.
- Wheels at 1,360 mm back to back for 1,435 mm gauge, bogie centres 14.15 m, wheelbase 2.5 m.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors in the cabs are left shut and stay part of the body.

### How the doors are built

- Each door leaf and each folding step is its own node, a child of the car's root node, with its own mesh. The node's translation is its pivot: the centre of a door when shut, the hinge of a step. Move or turn the node and the whole part follows.
- Names: `door_L1a` is the door and `door_L1b` its step, and the same with R. L or R is the side; each car has one doorway a side.
- Sides: left and right are as seen looking towards the x = 0 end of the car. In the glTF file that makes +Z the left side and -Z the right side (Y is up and the car runs along +X). In formation.json a car with `"flip": true` is turned round in the train, so on that car the train's left is the car's right.
- Each leaf node carries `extras.door`: `side` ("left" or "right"), `number`, `leaf` (`a` for the door, `b` for the step) and `openOffset`, the move from shut to fully open in metres along the glTF axes. A step stays where it is and turns, so its `openOffset` is 0 and it has `openTurn` as well: the turn from folded to fully up in degrees about the glTF X axis, 90 on the right side and -90 on the left.
- The car's root node carries `extras.doors`: the leaf names for each doorway on each side, the clip names and the timings.

### Clips

| Clip | What it does |
|---|---|
| `doors_open_left`, `doors_open_right`, `doors_open_both` | open the doors on that side, 2.0 seconds |
| `doors_close_left`, `doors_close_right`, `doors_close_both` | shut them again, 2.5 seconds |

Each clip has a translation track for every door and a rotation track for every step, with eased keys (slow start, slow finish), so it plays as it is with linear interpolation. Play an open clip and hold its last frame to keep the doors open, then play the matching close clip. The close clips start from fully open.

### This set

- One sliding door a side on every car, one leaf each, set into the side, which slides into the wall. The doors of cars 11 and 12 are 0.92 m wide, the others 0.73 m.
- **Steps:** below each door hangs a plate, 4 cm thick, in a shallow recess of the side, with its black tread to the outside. It swings up about its upper edge until it lies level just below the sill, 26 cm out from the side. It leads the door: it is up after 0.8 seconds of the opening clip, and in the closing clip it folds down in the last second. Nothing else is needed: it moves with the same clips.
- Behind the plate are the light walls of the recess, with a simplified drive.
- Behind each pair of doors is a plain vestibule, so you see an inside through an open door.
- The crew doors have the same steps, always folded.

### Not checked

- The doors, the steps and the nose cover use only standard glTF nodes and animations, so any engine that reads glTF can use them. They have been checked in a renderer, not in the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e6/`: `nose_kit.py` turns a table of key points into a nose surface, `e6_nose.py` holds that table for the E6, `e6_lowpoly.py` builds the cars. `python e6_lowpoly.py CARS` builds the shapes, then `python e6_textures.py CARS OUT` writes `OUT/full`, `OUT/base` (the same here, as the set keeps its colours) and `OUT/flat` (the same shape without a picture). Both take car names at the end to build only those. Shared code is in `generators/detailed/texkit/`.
- Metres, Y up, the car along X, the nose tip at x = 0, the rail top at height 0. Cab cars are 23.075 m long, the others 20.5 m.

## Checked

- `generators/detailed/texkit/check.py` on all 7 cars: door parts and clips, side displays present, no flicker from 100 m or 300 m.
- All 7 cars looked at from 60 directions for holes in the shell with the glass closed: only single points underneath the nose and beside one display of car 12.
- glTF validator: no errors.

## Simplified or not known

- The nose is good to about 3 cm, the shoulder of the roof behind the windscreen to about 5 cm.
- The hoods between the cars are all black, as on the later sets.
- The coupler and the room behind the cover are simplified; how far the coupler slides, how far the halves turn and how long it all takes are estimates, and so are the insulators and arms of the pantographs.
- The real steps are up before the doors open, and fold down only once the train has set off. Here they move together with the doors. How fast they swing is an estimate.
- The drive of the steps is simplified: two arms, a rod and a box.
- The end walls, gangways and end doors follow those of the E5 in a narrower size, as an estimate.
- The interior is basic: floor, lit ceiling, seat blocks and plain vestibules.

## Sources

- JR East's E6 page and its Tohoku Shinkansen seat charts, jreast.co.jp/multi/routemaps/tohokushinkansen.html: 7 cars, Green Class in car 11, cars 11 to 17 with the Tokyo end at car 11.
- English and Japanese Wikipedia (E6 Series Shinkansen): car types, lengths 23.075 m and 20.5 m, width 2.945 m, height 3.65 m, bogie centres and wheelbase, pantographs on cars 12 and 16, toilets on cars 12, 13, 14 and 16, names of the colours.
- ne.jp/asahi/naga-ten/marron/newpage187.html: car numbers of set Z2.
- jr-shinkansen.net/articles/kurumaisu/: wheelchair space in car 12.
- hotel-ace.co.jp (25 June 2019, video of the steps at Morioka): how the steps hang and that they are up before the doors open. A video on YouTube of an E3 leaving Tokyo (9I-YPTtDWVw): they fold down on the way.
