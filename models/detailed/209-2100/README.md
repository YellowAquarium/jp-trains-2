# 209-2100 (Boso area), low poly

6 cars (set C6xx), built with the shared low poly kit like the E231 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 209-2100 cars are former Keihin-Tohoku 209-0 cars converted for the lines round Chiba (Uchibo, Sotobo, Narita, Sobu and Kashima lines), so the set uses the narrow straight-sided body of the E231-800 with the 209-0 front as converted for the Boso area.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The Boso yellow is flat dark grey (`livery_stripe`) and the Boso blue is flat mid grey (`livery_stripe_2`), only to show where the livery colours go. The picture holds no livery colour, only light shading along the edges of the bands, so both materials can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing and lamp units of the cab front. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow set C602.

## Formation

Car 1 leads; car 6 is turned round (`"flip": true`). Order and car types follow Wikipedia for the 6-car sets: car 1 at the Chiba end, car 6 at the Awa-Kamogawa and Choshi end.

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa 208-2100 | cab |
| 2 | MoHa 208-2100 | |
| 3 | MoHa 209-2100 | lozenge pantograph |
| 4 | MoHa 208-2100 | |
| 5 | MoHa 209-2100 | lozenge pantograph |
| 6 | KuHa 209-2100 | cab |

The 4-car sets (C4xx) are KuHa 208, MoHa 208, MoHa 209 and KuHa 209, so cars 1, 2, 3 and 6 of this set make one. Each pantograph is at the car 1 end of its car, as on the 6-car model set.

## Body

- Width 2.80 m with straight sides, height to the roof 3.655 m, lower edge of the body 0.90 m, level with the foot of the cab, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge.
- Four double doors a side at 2.66, 7.55, 12.45 and 17.34 m, as on the drawing; a crew door with a rail on each side behind the cab front.
- A large window between each pair of doors, one a single pane and two split into a fixed third and an opening part with a bar across it, and a small window at each car end.
- Roof: ribbed, with one arched air conditioning unit (8.70 to 12.03 m) and one square ventilator near the end away from car 1, as on the drawing and the model photos. A lozenge pantograph on each MoHa 209-2100, at its car 1 end, with its box beside it. Two post aerials on the cab cars.
- Underfloor boxes of the MoHa 209-2100 from the drawing, those of the KuHa from a side view of a model.
- Car ends: a raised frame round the gangway door.

## Cab front

- The 209-0 front: a white shell with one smooth, even edge all the way round, running into the sides and the roof, round a black panel set 3 cm into it (2.53 m wide, 1.25 to 3.52 m, large round corners, its top following the roof).
- Windscreen from 2.175 m up, with the displays behind its dark top (train number, destination and a third one on the driver's side), a ledge under the glass and two wipers.
- The yellow over blue band lies on the black panel (1.57 to 1.86 m).
- Two framed lamp units under the stripes (1.285 to 1.535 m): tail lamp outside, headlight inside.
- A stepped white lip under the face with the coupler opening, and a white skirt (top at 0.74 m) with a deep, slanted opening in the middle, on white posts. The space between the skirt and the cab is open, with only the coupler and the posts in it.
- No JR mark, as on the other sets.

## Livery (full colour cars)

- Boso yellow over blue under the windows (1.51 to 1.82 m), broken at the doors, and a blue line over a yellow band along the top of the sides (3.08 to 3.26 m), broken at the side display.
- A narrow black joint behind the white front, as on the drawing and the model photos.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- `generators/detailed/texkit/check.py` on all 6 cars: door parts, pivots and clips unchanged; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; displays present; no flicker from 100 m or 300 m.
- Cab cars looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.
- Laid over a front and a three-quarter picture of a kit, a close-up photo of a model, a side view of a model KuHa and the side drawing of the MoHa 209-2100, with the camera fitted to each: the front, doors, windows, bands, roof unit, pantograph and underfloor boxes line up.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/209-2100/` and builds on `generators/detailed/209-narrow/` (the white front, the pantograph and the roof layout of the narrow 209s) and `generators/detailed/e231-800/` (the body). `python e209_2100_lowpoly.py CARS` builds the shapes, then `python e209_2100_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture). The shared drawing code is in `generators/detailed/texkit/`.

## Not checked

- The top bands sit about 4 cm higher than on the kit pictures and match the model photo; the two differ.
- The underfloor boxes of the MoHa 208-2100 follow the related E231-0, because no reference shows them.

Sources: the user's references (a MoHa 209-2100 drawing with side, roof and end views; front and three-quarter renders of a 1:80 kit; a photo of an Uchibo Line train; model photos of a KuHa side, a MoHa side, a 6-car set, a two-cab close-up and a 10-car 209-0 set); Wikipedia, "209 series" (formations, car order, pantograph cars, toilet, seating).
