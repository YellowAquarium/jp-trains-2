# 209-3000 (Hachiko and Kawagoe lines), low poly

4 cars, built with the shared low poly kit like the E231 and other 209 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 209-3000 is the narrow body 4-car version of the 209-0 built for the Hachiko and Kawagoe lines, so the set uses the narrow 2.80 m body of the E231-800 with the 209-0 cab front.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The yellow-green is flat dark grey (`livery_stripe`) and the orange is flat mid grey (`livery_stripe_2`), only to show where the livery colours go. The picture holds no livery colour, only light shading along the edges of the bands, so both materials can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing and lamp units of the cab front. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow set 63.

## Formation

Car 1 leads; car 4 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa 208-3000 | cab, Hachioji end |
| 2 | MoHa 208-3000 | |
| 3 | MoHa 209-3000 | pantograph, at the car 2 end |
| 4 | KuHa 209-3000 | cab, Kawagoe end |

Car numbers, types and ends follow the Wikipedia formation table (car 1 at the Hachioji end, car 4 at the Kawagoe end, one PS28 lozenge pantograph on the MoHa 209-3000). Which end of car 3 the pantograph sits at follows the user's photo of a 4-car model set.

## Body

- Width 2.80 m with straight sides, height to the roof 3.655 m, lower edge of the body 0.90 m, level with the foot of the cab, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge.
- Four double doors a side, 4.82 m apart, with a door button beside each doorway; a crew door with a rail on each side behind the cab front.
- Two-pane windows between the doors, one pane with a bar across it, and a single pane in the middle of the car, as on the photo; a small window at each car end.
- Roof: ribbed, with one arched air conditioning unit and one square ventilator near the end away from car 1. A lozenge pantograph on the MoHa 209-3000, at its car 2 end. Two post aerials on the cab cars.
- Car ends: a raised frame round the gangway door.

## Cab front

- The 209-0 front: a white shell with one smooth, even edge all the way round, running into the sides and the roof, round a black panel set 3 cm into it (2.53 m wide, 1.25 to 3.52 m, large round corners, its top following the roof).
- Windscreen from 2.175 m up, with the displays behind its dark top (train number and destination) and the blue set number card below them, a ledge under the glass and two wipers.
- The orange over yellow-green band lies on the black panel (1.57 to 1.86 m).
- Two framed lamp units under the stripes (1.285 to 1.535 m): tail lamp outside, headlight inside.
- A stepped white lip under the face with the coupler opening, and a plain steel plate hung low in front of the bogie (0.07 to 0.29 m) on steel posts, its ends running back at a slant. The space between the skirt and the cab is open, with only the coupler and the posts in it.
- No JR mark, as on the other sets.

## Livery (full colour cars)

- Orange over yellow-green under the windows (1.55 to 1.82 m), broken at the doors, and a yellow-green band along the top of the sides (3.08 to 3.26 m), broken at the side display. The crew door is plain stainless.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- `generators/detailed/texkit/check.py` on all 4 cars: door parts, pivots and clips unchanged; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- Cab cars looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.
- Laid over a photo of a set heading to Hachioji, with the camera fitted to it: the front, lamps, stripes, skirt plate, posts, doors and side bands line up.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/209-3000/` and builds on `generators/detailed/209-narrow/` (the white front, the pantograph and the roof layout of the narrow 209s) and `generators/detailed/e231-800/` (the body). `python e209_3000_lowpoly.py CARS` builds the shapes, then `python e209_3000_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture). The shared drawing code is in `generators/detailed/texkit/`.

## Not checked

- The windows of the middle cars follow the cab car on the photo, because no reference shows them clearly.
- Underfloor boxes follow the closely related 209-2100 and E231-0.

Sources: the user's references (a photo of a set heading to Hachioji, a head-on photo at Kawagoe, a roof view and side views of a 4-car model set, a photo of a Nambu Line 209 for the shape and a 10-car 209-0 model set as a general reference); Wikipedia, "209 series" (formation, car ends, pantograph); JR Rolling Stock, "209 series 3000" page (2,800 mm width, four double doors a side, fixed windows between the doors, AU720A air conditioner, no roof vents, the pantograph on the MoHa 209-3000).
