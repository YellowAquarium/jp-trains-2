# JR East E531 (Joban Line and Ueno-Tokyo Line), low poly

15 cars in the Joban blue: a 10-car base set (cars 1 to 10, with the two double-deck Green cars as cars 4 and 5) and a 5-car add-on set (cars 11 to 15). Its own body, cab, doors and windows, read off the side view of KuHa E531-5.

The E531 keeps its colours here, because as far as I know it runs in one livery. The blue is a material of its own (`blue`) and the picture holds no blue, only light shading along the edges of the bands.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, door buttons, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, display frame and lamps of the cab front. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow sets K425 (cars 1 to 10) and K451 (cars 11 to 15); the set number stands in the corner of the windscreen.

## Formation

Car 1 is at the Ueno end and leads with its headlamps on. Cars 10 and 11 meet cab to cab with their lamps off, 0.4 m apart, and car 15 is turned round with its tail lamps on. formation.json lists the cars front to rear. Whole train 299.7 m.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e530_0` | KuHa E530-0 | cab, headlamps lit, toilet, semi cross seats | 7,309 |
| 2 | `car02_moha_e530_0` | MoHa E530-0 | semi cross seats | 6,310 |
| 3 | `car03_moha_e531_1000` | MoHa E531-1000 | pantograph | 6,376 |
| 4 | `car04_saro_e530_0` | SaRo E530-0 | double-deck Green car | 8,840 |
| 5 | `car05_saro_e531_0` | SaRo E531-0 | double-deck Green car, toilet | 8,652 |
| 6 | `car06_saha_e530_2000` | SaHa E530-2000 | | 5,758 |
| 7 | `car07_moha_e530_2000` | MoHa E530-2000 | | 5,728 |
| 8 | `car08_moha_e531_2000` | MoHa E531-2000 | pantograph | 6,396 |
| 9 | `car09_saha_e531_0` | SaHa E531-0 | semi cross seats | 6,294 |
| 10 | `car10_kuha_e531_0` | KuHa E531-0 | cab (coupled end), toilet, semi cross seats, turned round | 7,358 |
| 11 | `car11_kuha_e530_2000` | KuHa E530-2000 | cab (coupled end), toilet | 6,955 |
| 12 | `car12_moha_e530_1000` | MoHa E530-1000 | | 5,782 |
| 13 | `car13_moha_e531_0` | MoHa E531-0 | pantograph, semi cross seats | 6,928 |
| 14 | `car14_saha_e531_0` | SaHa E531-0 | semi cross seats | 6,216 |
| 15 | `car15_kuha_e531_1000` | KuHa E531-1000 | cab, tail lamps lit, semi cross seats, turned round | 7,548 |
| | Total | | | 102,450 |

## Cab

- **Shape:** one smooth surface with a slight curve in plan (5 cm at the edges), upright up to the waist and leaning back above it. The white frame is 4 cm wide beside the black panel and rounds softly into the side walls and the roof; it ends 0.485 m behind the front.
- **Front:** a black panel level with the frame, with rounded upper corners and an arched top that follows the roof; the one-piece windscreen (2.32 to 3.115 m); above it a frame with the train number and destination displays between two square tail lamps, and a round headlamp on either side; two wipers.
- **Below the panel:** the white band with the blue corners, level with the blue band on the sides (1.42 to 1.82 m), and the stainless foot with its shallow step and the cut-out for the coupler.
- **Skirt:** a thin white plate that leans back, with short uprights beside the coupler. The space between skirt and cab is open, with only the coupler and the brackets in it.
- **Sides:** the cab side window, a stainless crew door with a rail on each side and a step below it.
- No JR mark, as on the other sets.

## Body

- Width 2.95 m, upright sides up to 3.30 m, roof 3.62 m, lower edge of the sides 0.93 m, level with the foot of the cab.
- Four double doors a side: at 3.71, 7.33, 12.26 and 16.82 m on the cab cars with a toilet, 17.18 m for the last one on car 15, and 2.62, 7.54, 12.46 and 17.38 m on the other cars. Large windows with slim pane bars.
- Bands: blue under the windows, broken at the doors, and blue along the top (3.137 to 3.297 m) with gaps for the speaker plates and the side display, a door lamp behind the display, and a bright strip up to the gutter.
- Roof: ribbed, with one arched air conditioning unit, one square ventilator per car and raised strips along both edges. A thin aerial and two thick ones on the cab cars.
- Cars 3, 8 and 13: a single arm pantograph with its knee towards car 1, and the high voltage gear for the alternating current section behind it (arrester, circuit breaker and insulators), in simple shapes.
- Underfloor boxes of the cab cars from the side view of KuHa E531-5, those of the motor cars from side views of a KATO model. Light grey running gear, as on that model.
- Double-deck Green cars: the shared body in `generators/detailed/texkit/double_deck.py`, with the wide blue band between the decks. One side has four lower windows and the other has five.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. The doors are built with the shared kit, so they work exactly as on the other JP Trains sets (see the Doors section in the E235-1000 README for the full description):

- Each door leaf is its own node, a child of the car's root node, named `door_L1a`, `door_L1b`, `door_R2a` and so on. L or R is the side, the number counts the doorways along that side from the x = 0 end, and a and b are the two leaves of a double door (a is nearer x = 0). A single leaf has no letter.
- Left and right are as seen looking towards the x = 0 end of the car: glTF +Z is left, -Z is right. On a car with `"flip": true` in formation.json, the train's left is the car's right.
- Each leaf node carries `extras.door` (`side`, `number`, `leaf`, `openOffset`); the root node carries `extras.doors` with the leaf names, clip names and timings.
- Six clips per car: `doors_open_left`, `doors_open_right`, `doors_open_both` (2.0 s) and `doors_close_left`, `doors_close_right`, `doors_close_both` (2.5 s), eased.

This set:

- Commuter cars have four double doors a side (16 leaves); the leaves part from the middle and slide into the wall.
- The Green cars (cars 4 and 5) have two single-leaf doors a side, sliding towards the middle of the car.
- The crew doors on the cab cars stay shut and are part of the body.
- The doors use only standard glTF nodes and animations, and I checked them only in the renderer here.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e531/` (`e531_cab.py` is the cab). `python e531_lowpoly.py CARS` builds the shapes, then `python e531_textures.py CARS OUT` writes `OUT/full` and `OUT/base` (the same here, as the set keeps its colours) and `OUT/flat` (the same shape without a picture). Both take car names at the end to build only those. Shared code is in `generators/detailed/texkit/` and `generators/detailed/e231-1000/`.
- Metres, Y up, the car along X, the face of a cab car at x = 0, the rail top at height 0. Cab cars are 19.82 m long, the others 20.0 m.

## Checked

- `generators/detailed/texkit/check.py` on all 15 cars: door parts and clips the same; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- Cab cars looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.
- Laid over a head-on photo of set K425, a three-quarter photo, and side photos of a model MoHa E531 and SaRo E531, with the camera fitted to each. The panel, windscreen, lamps, bands, frame, skirt, doors, windows, roof unit, aerials and the Green car's windows, doors, signs and band line up.

## Not checked

- Toilet cars: on the real cars the sides differ (toilet on one side, wheelchair space on the other). The model has the side layout of the side view on both sides.
- Car 15 (no toilet): the last door and window come from the side drawing.
- Trailers (cars 6, 9 and 14): the underfloor boxes are a simple guess; no side view was found.
- The front drawing shows a second skirt for the add-on sets, with a notch for a sensor. The model has the base set's skirt on every cab.
- Interiors are simplified and not checked against photos of the inside.

Sources: the user's references (the side view of KuHa E531-5, the front drawing of both cabs, the K425 photo, a three-quarter photo, the side drawings and the box art of KATO's set K403); product photos and the formation chart of KATO 10-1844 at Hobby Search (1999.co.jp, used for measuring only); Wikipedia (Japanese), "JR東日本E531系電車".
