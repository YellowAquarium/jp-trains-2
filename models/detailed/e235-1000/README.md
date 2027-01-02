# E235-1000 (Yokosuka and Sobu Rapid lines)

The E235-1000 as an 11-car set with a 4-car set coupled behind it. The whole train was rebuilt on 25 December, cab, sides, doors, roof and underfloor, and every car now carries a drawn picture. The cab, body and doors are shared with the E235-0, and the double-deck Green cars with the E231-1000 and E233-3000.

The cars in this repo are base models: liveries are coloured on afterwards. The Yokosuka blue (the frame of the cab, the dots and the blue stripes) is a flat dark grey (`livery_stripe`) and the cream (the panel under the windscreen and the cream stripes) is mid grey (`livery_stripe_2`), only to show where the livery goes. The generator also writes the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines and door buttons, hatches, car type and number, the four-leaf Green car signs, roof seams, air conditioner grilles, underfloor box doors, bogie and wheel faces, and the glazing and lamps of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow sets F-01 (cars 1 to 11) and J-01 (the 4-car set); the set number stands in the corner of the windscreen.

## Formation

Car 11, at the Chiba end, leads with its headlamps on, and car +1, at the Kurihama end, is at the rear with its tail lamps on. Cars 1 and +4 meet cab to cab with their lamps off, 0.5 m apart, as on the line. formation.json lists the cars front to rear.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 11 | `car11_kuha_e235_1000` | KuHa E235-1000 | cab, headlamps lit | 18,703 |
| 10 | `car10_moha_e235_1000` | MoHa E235-1000 | pantograph | 9,550 |
| 9 | `car09_moha_e234_1000` | MoHa E234-1000 |  | 9,385 |
| 8 | `car08_saha_e235_1000` | SaHa E235-1000 |  | 9,388 |
| 7 | `car07_moha_e235_1200` | MoHa E235-1200 | pantograph | 9,448 |
| 6 | `car06_moha_e234_1200` | MoHa E234-1200 | two air tanks on the roof, toilet | 9,337 |
| 5 | `car05_saro_e235_1000` | SaRo E235-1000 | double-deck Green car, toilet | 12,293 |
| 4 | `car04_saro_e234_1000` | SaRo E234-1000 | double-deck Green car, crew room | 12,468 |
| 3 | `car03_moha_e235_1300` | MoHa E235-1300 | pantograph, and a spare folded down | 9,790 |
| 2 | `car02_moha_e234_1300` | MoHa E234-1300 | two air tanks on the roof | 9,373 |
| 1 | `car01_kuha_e234_1000` | KuHa E234-1000 | cab, turned round, lamps off, toilet | 18,419 |
| +4 | `car_p4_kuha_e235_1100` | KuHa E235-1100 | cab, lamps off | 18,881 |
| +3 | `car_p3_moha_e235_1100` | MoHa E235-1100 | pantograph | 9,790 |
| +2 | `car_p2_moha_e234_1100` | MoHa E234-1100 |  | 9,544 |
| +1 | `car_p1_kuha_e234_1100` | KuHa E234-1100 | cab, turned round, tail lamps lit, toilet | 18,591 |
| | Total | | | 184,960 |

For the 11-car set alone, leave out the four `car_p` cars.

## Cab

- **Frame:** one rounded rim round the whole front, 8 cm wide, with true curves at all four corners. Its top is flat and stands 7 cm over the roof, its back edge is one straight upright line 0.38 m behind the front, and its foot slopes back under the car.
- **Front panel:** black and flat, 4.5 cm behind the rim, with a pale bar between the destination display and the windscreen. The lamps are square units, headlamp above and tail lamp below.
- **Lower panel:** cream, with 16 rows of blue squares that grow until they meet like a chess board and then turn into gaps that shrink. They are cut into the panel, so no layer lies on another.
- **Below:** a hollow between the panel and the rim, an opening for the coupler, and a skirt made as one bent plate with a notch. The space behind the skirt is open. The coupler is a part of its own (node `coupler`) with a flat face, a tapered pole and a real hole, so the poles of cars 1 and +4 stand in each other's holes and the faces touch. All four cab cars have an electric coupler with two rows, as sets F-01 and J-01 were built; later sets have it on cars 1 and +4 only. `coupler.py` in the texture kit adds the part as the last step (`python coupler.py e235 CAR.glb`).
- No JR mark, as on the other sets.

## Body

- Width 2.95 m, roof 3.62 m, lower edge of the sides 0.95 m. The sides curve in towards the foot.
- **Stripes:** blue over cream along the roof edge, from above the crew door to the end of the car, and cream over blue under the windows, from behind the crew door. Their ends by the cab are round. The doors are bare metal, and the speaker plates interrupt the cream.
- Four double doors a side on the ordinary cars, with round-cornered windows and pane bars in the wide ones.
- **Air conditioners:** one unit per car, an arched lid on a low casing, 4.09 m long. The Green cars have a shorter one at each end.
- **Green cars:** two decks between single doors, blue, cream and blue stripes between the decks, a smooth raised roof without a radio box. Car 4 has the crew room and its small window at the car 5 end, car 5 the toilet at the car 4 end.
- **Toilets:** cars 1, 5, 6 and +1, each inside the walls behind a plain side without a window, with its waste tank under the floor.
- **Underfloor and roof:** each kind of car has its own layout. The motor cars numbered 1200 and 1300 carry batteries for running in a power cut, so cars 2 and 6 have their air tanks on the roof.
- Pantographs on cars 3, 7, 10 and +3, at the car 1 end of each car. Car 3 has a spare at its other end.

## Doors

Every passenger door now opens, and a script can open and close the doors on either side. Crew doors in the cabs are left shut and stay part of the body.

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

- The commuter cars have four double doors a side (16 leaves). Each pair parts from the middle and the leaves slide into the wall either side.
- The two Green cars (car 4 and car 5) have two single-leaf doors a side, sliding towards the middle of the car.
- The full colour cars have the same doors.

### Not checked

- The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them. They have been checked in a renderer, not in the game.

## Files

- One .glb per car and `formation.json`, which lists each car's file, whether it is turned round, the gap in front of it and its length.
- The generators are `generators/detailed/e235-1000/e235_1000_lowpoly.py` (shape) and `e235_1000_textures.py` (pictures, and the base and full colour versions). The parts shared with the E235-0 are in `generators/detailed/e235/`.
- Metres, Y up, rail top at 0. The wheels are on 1,067 mm gauge, 0.86 m across, 1,000 mm back to back.

## Not certain

- That the 4-car set follows car 11 comes from its being the part that is taken off at Zushi.
- Which underfloor box is which is simplified to blocks and louvres; the layout of KuHa E235 is taken to be the same as that of KuHa E234 without the tank.
- The width of the air tanks on the roof, and the seat colours, are approximate.

## Sources

- Formation and car types: E235 series, English and Japanese Wikipedia, https://en.wikipedia.org/wiki/E235_series and https://ja.wikipedia.org/wiki/JR東日本E235系電車
