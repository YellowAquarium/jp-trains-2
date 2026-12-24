# 209-1000 (Chuo Line rapid, formerly Joban Line and Chiyoda Line through service), low poly

10 cars, built with the shared low poly kit at the same detail level as the other JR East sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 209-1000 is the narrow subway version of the 209; the E231-800 copied its body and cab, so this set starts from the E231-800 generator and changes what differs.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The orange is flat dark grey (`livery_stripe`), only to show where the livery colour goes: the band across the cab front, the band under the windows and the band along the top of the sides. The picture holds no livery colour, only light shading along the edges of the bands, so the material can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing of the cab front. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow set 81.

## Formation

Car 1 leads; car 10 is turned round (`"flip": true`). The formation is the one the sets ran in on the Chuo Line.

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa 209-1000 | cab, Tokyo end |
| 2 | MoHa 209-1000 | pantograph |
| 3 | MoHa 208-1000 | |
| 4 | SaHa 209-1000 | |
| 5 | MoHa 209-1000 | pantograph |
| 6 | MoHa 208-1000 | |
| 7 | SaHa 209-1000 | |
| 8 | MoHa 209-1000 | pantograph |
| 9 | MoHa 208-1000 | |
| 10 | KuHa 208-1000 | cab, Takao end |

## Body

- Width 2.80 m with straight sides, height to the roof 3.655 m, lower edge of the body 0.90 m, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge (1,000 mm back to back, as the other sets).
- Four double doors a side, 1.30 m wide, in the same places as on the E231-800: 2.50, 7.50, 12.50 and 17.50 m from the car end on the middle cars; a crew door at 1.12 m, then doorways at 2.92, 7.45, 12.50 and 17.50 m on the cab cars. The side view of the 209-0 model set has the same layout.
- Windows: one pane between each pair of doors (the 209-1000 has drop windows and fixed windows, each a single pane, with no centre bar), and a small window at each car end.
- Roof: one arched air conditioning unit that follows the roof, off the middle of the car as on the model photo; no roof vents. A single arm pantograph on each MoHa 209-1000, at the end away from car 1 (model photo). Two post aerials on the cab cars.
- Car ends: a raised frame round the gangway door.
- A small destination display on each side, in the lower part of the top band (model photo).

## Cab front

- Flat front with an emergency gangway door on the co-driver's side (the left as you face the front), the same shell as the E231-800 cab: one smooth, even rim round the black glass that runs into the sides and the roof. The grey of the roof starts where the top band starts.
- Black upper panel with the gangway door window, the wide windscreen, the train number display and the destination display.
- One orange band across the face (1.22 to 1.57 m) from pillar to pillar, with a black lamp housing at each end: tail lamp outside, headlight inside.
- The Chuo Line skirt from the front drawing: its top edge at 0.69 m, a cut in the middle that slopes in from 0.73 m to 0.61 m either side of the centre line and drops to 0.47 m, and cut off lower corners. A small box hangs under the face on the gangway door side. The skirt is a thin plate with wings along the sides, and the space between it and the cab is open, with only the coupler and the skirt posts in it.
- No JR mark, as on the other sets.

## Livery (full colour cars)

- Chuo Line orange vermilion, the same colour as on the E233-0.
- Sides, all cars: one orange band under the windows (1.38 to 1.78 m), broken at the doors, and one orange band along the top of the sides (3.04 to 3.22 m), running onto the curve into the roof. The top band runs from the cab over the crew door; the crew door itself is plain stainless, as on the model photo.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- `generators/detailed/texkit/check.py` on all 10 cars: door parts, pivots and clips unchanged; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- Cab and car ends looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.
- Laid over a front photo of set 81 and a three-quarter photo of a model of the Chuo Line set, with the camera fitted to each: the glass, windows, doors, bands, lamps and roof unit line up.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/209-1000/` and builds on `generators/detailed/e231-800/`. `python jre209_1000_lowpoly.py CARS` builds the shapes, then `python jre209_1000_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture). The shared drawing code is in `generators/detailed/texkit/`.

## Not checked

- The side band heights are set between the 209-0 model set and the 209-1000 model photo, which disagree by a few centimetres; they are not from a drawing of the real cars. The window heights are the other E231 and 209 sets' heights.
- The Joban Line photo shows plain silver sides, while one source describes bands under and over the windows; the base model keeps the Chuo Line bands, so a Joban livery can leave the side bands silver.
- Underfloor equipment is the kit's standard layout for each car type, not the real 209-1000 layout.
- Seats are plain long benches; no wheelchair spaces are modelled.

Sources: the user's references (a photo of a Chuo Line 209, a photo of a Joban Line 209-1000, a depot photo with a Chuo Line 209-1000, a model of the Chuo Line 209-1000, front drawings of the Joban and Chuo Line versions, and a side view of a 10-car 209-0 model set as a general reference); Wikipedia, "209 series" (formation, single arm pantographs on cars 2, 5 and 8, transfer to the Chuo Line); JR Rolling Stock, "209 series 1000" page (2,800 mm body, 1,300 mm doors, drop and fixed windows, emergency gangway on the left); Trafficnews, on the E231-800 and 209-1000 looking alike apart from colour; 4gousya.net (car numbers).
