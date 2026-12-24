# JR Central N700S (Tokaido Shinkansen, J set), low poly

16 cars in white with the Tokaido blue lines, 404.7 m long. The nose, body, roof and running gear are the set's own, in `generators/detailed/n700s/`.

The set keeps its colours, because the N700S runs in one livery here. The blue is a material of its own (`blue`), and the picture holds no blue stripe.

## Picture and displays

- Every car carries one picture inside its .glb (4096 x 2048 on the cab cars, 4096 x 1024 on the others), drawn in code in the style of a model railway car: window frames, door outlines and door glass, grab rails, sills, car number plates and signs, car numbers, skirt panels with their grilles, covers and bolts, roof panels, wheel faces, the seams of the nose cover, and the glazing and lamps of the cab. No photo or drawing is copied into it.
- The side displays are plain dark panels for the game to fill, with their own material `display_side_destination`: a small one above the first window and a wide one above the last window, on both sides. The N700S has no display on its front.
- Car numbers follow set J1, and the set number stands in the corner of the windscreen. No JR mark and no N700S mark, as before.

## Formation

Car 1 leads with its headlamps on; car 16 is turned round with its tail lamps on. formation.json lists the cars front to rear.

| Car | File | Type | Windows a side | Triangles |
|---|---|---|---|---|
| 1 | `car01_743` | 743 (Tc), cab | 13 | 23,641 |
| 2 | `car02_747` | 747 | 20 | 12,838 |
| 3 | `car03_746_500` | 746-500, toilets | 18 | 12,064 |
| 4 | `car04_745` | 745 | 20 | 13,024 |
| 5 | `car05_745_300` | 745-300, pantograph, toilets | 18 | 12,562 |
| 6 | `car06_746` | 746 | 20 | 13,118 |
| 7 | `car07_747_400` | 747-400, wide door, toilets | 15 | 11,366 |
| 8 | `car08_735` | 735, Green | 18 | 12,044 |
| 9 | `car09_736` | 736, Green, toilets | 16 | 11,306 |
| 10 | `car10_737` | 737, Green | 18 | 11,852 |
| 11 | `car11_746_700` | 746-700, wide door, toilets | 13 | 10,576 |
| 12 | `car12_745_600` | 745-600, pantograph | 20 | 13,334 |
| 13 | `car13_745_500` | 745-500, toilets | 18 | 12,312 |
| 14 | `car14_746_200` | 746-200 | 20 | 12,876 |
| 15 | `car15_747_500` | 747-500, toilets | 17 | 11,602 |
| 16 | `car16_744` | 744 (T'c), cab | 15 | 24,579 |
| | Total | | | 219,094 |

## Nose

- One smooth surface, from the tip to 10.7 m behind it, where it becomes the body section without a step. Its shape was read off photos and drawings with a camera fitted to each one. The shading directions come from that surface itself, so no edges show between its faces.
- **Cab:** a narrow rounded pod with steep sides; its back sinks into the roof just ahead of the crew door.
- **Shoulders:** flat, with no raised rim, running from the roof past the doors in one wide sweep and curving in towards the lamps, where the groove fades and leaves a soft spine down the middle.
- **Sides:** a steep face under the shoulder, 1.32 to 1.47 m from the middle beside the cab, and the wing swelling out below it to full width.
- **Tip:** wide, blunt and rounded, 0.75 m above the rail on the white and grey line.
- **Windscreen:** one grey frame round the front pane and the two side panes, which rise above the front pane; clear glass with a simple driver's cab behind it; one wiper.
- **Lamps:** the N700S shape, pointed at the front, two round lamps in a dark well.
- **Blue lines:** the long wedge above the wing, its rear point behind the crew door, and the two body lines, which start as slanted points by the doors.
- Glass, frame, lamps and lines are cut into the surface itself, so nothing floats above it or flickers.

## Body

- Width 3.36 m, roof 3.60 m, white down to 0.745 m, grey skirt below. The side is one smooth curve up to the roof.
- Windows with rounded corners, 2.08 to 2.61 m above the rail. Their places, and those of the doors, follow the 16-car side drawing listed under Sources, car by car.
- A pale hood level with the body closes each gap between cars.
- **Skirt:** the whole length of the car. Over a bogie only its thin side stands, with open space behind it and the wheels showing below.
- **Roof:** covers over the cable joints near the car ends, a cable along the middle between them, two taller covers with insulators where cars 8 and 9 meet, and a radio fin at the inner end of cars 1 and 16.
- **Cars 5 and 12:** a single arm pantograph on a ramped pedestal between two tall smooth side plates that stand on the roof edge.
- Wheels at 1,360 mm back to back for 1,435 mm gauge.

## Doors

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

- The N700S has plug doors. Each leaf first steps 0.06 m into the car (the first quarter of the clip), then slides 0.76 m along the inside of the wall (1.0 m for the wide doors by the wheelchair spaces on car 7 and car 11). This is a simplified version of the real door's movement. `openOffset` holds only the end position, so a script that moves the node straight there skips the step in; the clips have the full path.
- Doors a side: one on the cab cars (car 1 and car 16, at the end away from the nose), one on each Green car (cars 8 to 10), three on car 7 and car 11, two on the other cars. Each leaf slides the way that keeps it clear of the windows and the car end.
- Behind each pair of doors there is now a plain vestibule (floor, flat ceiling and end panels) and the door opening has reveals, a header and a step, so you see an inside through an open door. These are hidden while the doors are shut.
- The doors are cut out of the side wall, so the wall is now split into pieces between the doors. It looks the same shut.

### Not checked

- The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them. I checked them only in the renderer here.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/n700s/`: `n700s_nose.py` is the nose surface, `n700s_lowpoly.py` the cars, `n700_layout16.json` the window and door places. `python n700s_lowpoly.py CARS` builds the shapes, then `python n700s_textures.py CARS OUT` writes `OUT/full`, `OUT/base` (the same here, as the set keeps its colours) and `OUT/flat` (the same shape without a picture). Both take car names at the end to build only those. Shared code is in `generators/detailed/texkit/`.
- Metres, Y up, the car along X, the nose tip at x = 0, the rail top at height 0. Cab cars are 27.35 m long, the others 25.0 m.

## Checked

- `generators/detailed/texkit/check.py` on all 16 cars: door parts and clips the same as before, no surfaces sharing a plane, side displays present, no flicker from 100 m or 300 m (tried on cars 1, 2, 5, 8, 9, 11, 12, 15 and 16).
- Every car looked at from three directions every 3 m with the glass closed: no visible slit or hole.
- The nose laid over six pictures through a camera fitted to each: a three-quarter photo of set J30, a head-on photo, a side photo of an N700S for the Nishi Kyushu line, a photo of set J2 from above, and N700 renders from the front and the side.

## Simplified or not known

- Beside the pod the side photo and the three-quarter photos don't agree on how full the tip is; the model lies between them, up to about 9 cm out at the very tip.
- The cable covers follow the N700 side drawing, because I found no clear roof photo of every N700S car.
- The pantograph pedestal is read off one photo from a distance; its insulators and arm are simplified.
- The interior is basic: floor, lit ceiling, seat blocks and plain vestibules.

## Sources

- The reference pictures supplied for the set: six photos and illustrations of the N700, N700A and N700S, the N700S CG, the 16-car N700 side drawing by K.Y.Chung (CC BY-NC-ND 4.0), the JR Central N700S nose design sheet, and the FlatPyramid listing "Shinkansen N700" (preview renders only, including its three wireframe renders).
- JR Central N700S page, railway.jr-central.co.jp/train/shinkansen/n700s/: cab cars 27,350 mm, intermediate cars 25,000 mm, width 3,360 mm, height 3,600 mm, nose 10.7 m, 16 cars, 1,323 seats.
- JR Rolling Stock, jrrollingstock.travel.coocan.jp, and English and Japanese Wikipedia (N700S): the J set formation and car types, bogie centres 17,500 mm, wheelbase 2,500 mm, wheels 860 mm, seat pitch 1,040 mm ordinary and 1,160 mm Green.
- Wikimedia Commons photos: N700S 722-8102 front-side (side overlay), JR Central N700S front at Kyoto, 2018-07-27 (three-quarter overlay), N700S-J1 (front overlay), N700S J0 at Tokyo Station, N700S at Kikugawa (door and window heights), N700S-8000 721-8001 (2022-09-17).
- Wikimedia Commons, "Series-N700S-J2.jpg" by MaedaAkihiko (CC BY-SA 4.0): set J2 from above, used for measuring only.
