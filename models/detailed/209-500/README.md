# 209-500 (Keiyo Line), low poly

10 cars, built with the shared low poly kit at the same detail level as the other JR East sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 209-500 is the wide body forerunner of the E231, so it shares the E231 family's body, doors and cab shell, with its own front, windows and livery.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The Keiyo red is flat dark grey (`livery_stripe`), only to show where the line colour goes; the Musashino and Sobu-Chuo liveries go in the same places. The picture holds no livery colour, only light shading along the edges of the bands, so the material can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, window bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing of the cab front. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow set 34.

## Formation

Car 1 leads; car 10 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa 209-500 | cab |
| 2 | SaHa 209-500 | |
| 3 | MoHa 209-500 | pantograph |
| 4 | MoHa 208-500 | |
| 5 | SaHa 209-500 | |
| 6 | SaHa 209-500 | |
| 7 | SaHa 209-500 | |
| 8 | MoHa 209-500 | pantograph |
| 9 | MoHa 208-500 | |
| 10 | KuHa 208-500 | cab |

The pantograph cars (3 and 8, each pantograph at the end away from car 1) follow a photo of a 10-car Keiyo model set; the other car types are placed to give four motor cars and six trailers, as on the real sets. I could not find a published car by car formation, so the car types and which end is car 1 are not checked.

## Body

- Width 2.95 m with the lower tumblehome of the E231, height to the roof 3.575 m, lower edge of the body 0.93 m, level with the foot of the cab, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge.
- Four double doors a side, 1.30 m wide, at the E231 positions; a crew door right behind the cab front on the cab cars.
- Windows: a single pane between the first two doors, windows with two thin bars between the other doors, and a small fixed window at each car end.
- Roof: ribbed, with one arched air conditioning unit that follows the roof, a raised strip along each edge, one small ventilator at the end away from the cab on the cab cars and at the car 1 end on the others, a single arm pantograph on each MoHa 209-500 and two post aerials on the cab cars.
- Car ends: a raised frame round the gangway door.
- A small destination display on each side, in the top band (model set photo).

## Cab front

- White shell shared with the E231 sets: one smooth, even rim round the black glass that runs into the sides and the roof. The grey of the roof starts where the red top band starts.
- One-piece black glazing with a blue sun band, the train number display (left) and the destination display (middle) along its top, and two wipers.
- A red band (1.42 to 1.765 m) running round the corners onto the sides, and a black lamp band under it (1.125 to 1.40 m) with a framed lamp box at each end: tail lamp outside, headlight inside.
- Lower front: a small lamp box at each lower corner with a white plate beside it, the coupler, and a white skirt with a cut-out in the middle (top edge 0.66 m, cut-out down to 0.42 m). The space between the skirt and the cab is open, with only the coupler, its frame and the skirt brackets in it.
- No JR mark, as on the other sets.
- Heights measured on the photo of a Keiyo set at the platform, with the camera fitted to it.

## Livery (full colour cars)

- Keiyo red band below the windows (1.39 to 1.765 m), broken at the doors, and a red band above the windows (2.97 to 3.18 m) running the length of the car. The crew door is bare stainless.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- `generators/detailed/texkit/check.py` on all 10 cars: door parts, pivots and clips unchanged; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- Cab cars looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.
- Laid over the platform photo of a Keiyo set, a front drawing and the side of a 209-0 model set, with the camera fitted to each: the glass, displays, bands, lamps, skirt, doors and windows line up.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/209-500/` and builds on `generators/detailed/e231-commuter/`, which the E231 family's commuter cars share, and on `generators/detailed/e231-1000/`. `python e209_500_lowpoly.py CARS` builds the shapes, then `python e209_500_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture). The shared drawing code is in `generators/detailed/texkit/`.

## Not checked

- Underfloor boxes follow the closely related E231-0, not a drawing of the 209-500.

Sources: the user's references (a photo of Keiyo set 34 at a platform, front drawings of the 209-500, a photo of a Keihin-Tohoku set, a photo of a 10-car Keiyo model set and a side view of a 10-car 209-0 model set); 4gousya.net (car numbers).
