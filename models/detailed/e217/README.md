# E217 (Yokosuka and Sobu Rapid lines), low poly

15 cars in the Yokosuka blue and cream livery, as the sets ran after their renewal: an 11-car basic set (cars 1 to 11, with the two double-deck Green cars as cars 4 and 5) and a 4-car add-on set (cars 増1 to 増4). Built on the E231-1000 generator, since the E217 is the E231's predecessor with the same 2,950 mm wide stainless body, four double doors a side and 20 m cars. The curved cab is its own part, measured on photos.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The Yokosuka blue is flat dark grey (`livery_stripe`) and the cream is flat mid grey (`livery_stripe_2`), only to show where the livery colours go. The picture holds no livery colour, only light shading along the edges of the bands, so both materials can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, door and lamp unit of the cab front. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow sets Y-46 (cars 1 to 11) and Y-126 (cars 増1 to 増4); the set number stands in the corner of the windscreen.
- The two double-deck Green cars (cars 4 and 5) use the shared body in `generators/detailed/texkit/double_deck.py`: one smooth side from end to end, curved upper windows that reach into the roof, narrow single doors, the Green car sign beside each door, and the blue, cream and blue band between the decks. One side has four lower windows and the other has five.

## Formation

formation.json lists the cars front to rear, car 増4 first, with a 0.4 m gap where the two sets meet (between cars 増1 and 11). Car 1 is at the Kurihama end.

| Car | File | Type | Notes |
|---|---|---|---|
| 増4 | `car_p4_kuha_e217_2000` | KuHa E217-2000 | cab, headlights lit |
| 増3 | `car_p3_moha_e217_2000` | MoHa E217-2000 | pantograph |
| 増2 | `car_p2_moha_e216_2000` | MoHa E216-2000 | |
| 増1 | `car_p1_kuha_e216_2000` | KuHa E216-2000 | cab (coupled end, lamps off), toilet, turned round |
| 11 | `car11_kuha_e217_0` | KuHa E217 | cab (coupled end, lamps off), toilet, semi cross seats |
| 10 | `car10_saha_e217_0` | SaHa E217 | semi cross seats |
| 9 | `car09_moha_e217_0` | MoHa E217 | pantograph, semi cross seats |
| 8 | `car08_moha_e216_1000` | MoHa E216-1000 | |
| 7 | `car07_saha_e217_2000` | SaHa E217-2000 | |
| 6 | `car06_saha_e217_2000` | SaHa E217-2000 | |
| 5 | `car05_saro_e217_0` | SaRo E217 | double-deck Green car, toilet |
| 4 | `car04_saro_e216_0` | SaRo E216 | double-deck Green car |
| 3 | `car03_moha_e217_2000` | MoHa E217-2000 | pantograph |
| 2 | `car02_moha_e216_2000` | MoHa E216-2000 | |
| 1 | `car01_kuha_e216_2000` | KuHa E216-2000 | cab, tail lamps lit, toilet, turned round |

## Cab

- **Shape:** one smooth surface, curved in plan, upright up to the waist and leaning back above it. A crisp edge down each side, 1.27 m from the middle, then soft cheeks that run into the side walls 0.56 m behind the front. The silver cap over the roof ends 1.65 m behind the front, with the silver plates on the roof's shoulders behind it.
- **Front:** a black panel level with the face (1.90 to 3.54 m, large round lower corners, its top following the roof) with the two windscreens, the gangway door with its window, two wipers, footholds and one unit with three headlights above the door. The train number display is behind the windscreen on the viewer's left, the destination display on the right.
- **Stripes on the face:** blue 1.41 to 1.52 m, cream 1.52 to 1.71 m and blue 1.71 to 1.775 m, from 0.49 m beside the middle round the corners onto the sides without a step.
- **Below the face:** two silver foot boards, the tail lamps in the cut-out above the coupler, and a thin silver skirt with uprights and a bar that stands further forward. The space between skirt and cab is open, with only the coupler, its box and the brackets in it. Car 増4 has its headlights lit and car 1 its tail lamps; the cabs where the two sets meet have both off.
- **Sides:** the cab side window with a slanted front edge and a black rubber frame, the joint of the cab cap 0.87 m behind the front, and a plain stainless crew door with a rail on each side and a step below it.
- No JR mark and no E217 logo, as on the E531 and the E231 sets.

## Body

- Width 2.95 m, roof 3.575 m, lower edge of the sides 0.93 m, level with the foot of the cab.
- Four double doors a side: at 3.83, 7.49, 12.47 and 17.44 m on the cab cars, 2.53, 7.51, 12.49 and 17.47 m on the others. Large windows with a pane bar between the doors, as on the model photos.
- Stripes: blue, cream and blue under the windows (1.41 to 1.775 m), broken at the doors; cream (3.01 to 3.09 m) under blue (3.09 to 3.18 m) along the top.
- Roof: ribbed, with one arched air conditioning unit (8.70 to 12.04 m on the cab cars), one square ventilator per car and raised strips along both edges. A single arm pantograph on cars 3, 9 and 増3. A thick and a thin aerial on the cab cars.
- Underfloor boxes of the cab cars from a side view of a model; those of the other cars follow the related E231-1000.
- Car ends: a raised frame round the gangway door.
- Colours: Yokosuka blue (16, 72, 196) and cream (240, 228, 196), the same as on the E235-1000.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E231-1000. Crew doors stay shut and part of the body. The ordinary cars have four double doors a side; the Green cars have one door a side near each end.

## QC check

- `generators/detailed/texkit/check.py` on all 15 cars: door parts and clips the same; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- Cab cars looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.
- Laid over a head-on photo of set R-37, a platform photo of set Y-33 and a three-quarter photo of a model, with the camera fitted to each: the face, black panel, windscreens, door, lamps, stripes, side window, crew door and foot boards line up. The profile was measured on a side photo of set Y-47. Car 4 was laid over a platform photo of a SaRo E216 the same way (28 window corners, 2 pixels off on average in a 960 pixel wide picture): the windows, doors, signs, band and the bottom of the lower deck line up. That photo shows the side with four lower windows; the other side follows the E231-1000's.
- Triangles: 5,428 (car 7) to 8,868 (car 4).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e217/` (`e217_cab.py` is the cab) and builds on `generators/detailed/e231-1000/`. `python e217_lowpoly.py CARS` builds the shapes, then `python e217_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture). Both take car names at the end to build only those. The shared drawing code is in `generators/detailed/texkit/`.

## Not checked

- The car type order, pantograph cars, semi cross seat cars and toilet cars are from the Wikipedia formation tables; which way round each toilet sits in the real cars, and which end of car 増1 has its toilet, was not checked.
- The photos differ on the lower edge of the skirt: it sits a few centimetres lower on set Y-47 than on set R-37, and the model is in between.
- Car 5's toilet is a plain box behind the end section without a window; no layout was found for it.
- Interiors are simplified and not checked against photos of the inside.

Sources: the user's references (photos of set R-37 head-on, set Y-33 on a platform, set Y-47 from the side and a depot line-up; photos of Tomix models: a side view of a cab car, two cab fronts, the 4-car and 7-car sets); a platform photo of a SaRo E216 at Ichikawa on asahi-net.or.jp/~eg6f-tkhs (used for measuring only); Wikipedia (Japanese), "JR東日本E217系電車"; Wikipedia, "E217 series"; Niconico Pedia, "E217系".
