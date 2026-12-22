# 209-3000 (Hachiko and Kawagoe lines), low poly

4 cars, built with the shared low poly kit like the E231 and other 209 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 209-3000 is the narrow body 4-car version of the 209-0 built for the Hachiko and Kawagoe lines, so the set uses the narrow 2.80 m body of the E231-800 with the 209-0 cab front.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the yellow-green is dark grey (`livery_stripe`) and the orange is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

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

- Width 2.80 m with straight sides, height to the roof 3.655 m, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge (1,000 mm back to back, as the other sets).
- The roof curve from the cant rail to the crest is smoothed, with three steps for each step of the kit's section, so it reads as a curve.
- Four double doors a side, 1.30 m wide, 4.82 m apart. Middle cars: doors at 2.77, 7.59, 12.41 and 17.23 m from the car end. Cab cars: a crew door at 0.98 m, then doorways at 2.80, 7.62, 12.44 and 17.26 m. Positions measured off the side views of the model set and checked with an overlay.
- Windows: a 1.96 m window between each pair of doors, split into two panes with a transom across one of them, as on the photo of the real cars; a small window at each car end.
- Roof: one AU720A air conditioning unit in the middle of the roof and no roof vents; a lozenge pantograph on the MoHa 209-3000; a radio aerial on the cab cars.
- A small destination display high on each side over the middle window, with the door indicator lamp beside it.

## Cab front

- White FRP face with a rounded edge all the way round it, onto the sides and over the roof: 9 cm down the sides, easing to 5 cm over the top, in four facets. The white wraps back 0.40 m onto the sides, where the stainless body starts.
- A large black panel with rounded corners, set 3 cm back in the white frame, from 1.25 to 3.42 m. It holds the one-piece windscreen (2.20 to 3.38 m) with the destination display (middle) and the train number display (left, seen from the front) behind its top edge, and the set number card and the wipers behind and on the glass.
- Across the black panel below the windscreen: orange (1.64 to 1.84 m) over yellow-green (1.55 to 1.64 m).
- Two framed lamp boxes under the band, each with the headlight inside and the tail lamp outside.
- White lower lip with a seam line and a small grille, the coupler in a notch in the middle, and a silver skirt plate hung low in front of the bogie.
- No JR mark, as on the other sets.
- The face leans back 3.5 cm per metre above 1.22 m and is upright below.
- Heights and widths read off the user's head-on photo at Kawagoe (taken at 280 px per metre on a 2.80 m body) and checked against the photo heading to Hachioji; see the front overlay in the delivery.

## Livery

- Sides, all cars: orange (1.63 to 1.82 m) over yellow-green (1.55 to 1.63 m) below the windows, broken at the passenger doors and carried across the crew door; a yellow-green band along the top of the sides (3.08 to 3.27 m), following the curve of the roof edge and running the length of the car.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/gapcheck.py`, which reads the rounded edge from the generator).
- Whole-car check on all 4 cars, full colour and base: all pass (`tools/wholecheck.py`).
- Close-ups of both cab corners on both cab cars, the cab tops, the lower front, the pantograph, the doors fully open and the joint between cars 1 and 2 from both sides were looked over.

## Triangle counts (per car)

| Car | Triangles |
|---|---|
| KuHa 208-3000 and KuHa 209-3000 (cab) | 5,449 and 5,458 |
| MoHa 208-3000 | 5,320 |
| MoHa 209-3000 (pantograph) | 5,594 |

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/209-3000/` (`python e209_3000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `209-3000` so the script picks the right greys. The overlay, view and QC tools are in its `tools/` folder.

## Not checked

- The PS28 pantograph is modelled as a plain lozenge pantograph, like the one on the JNR 381 set, not from a drawing of the PS28.
- The window and stripe heights on the sides are read off the photo of the real cars and the model set, not from a drawing; the window layout is the one in the photo (two panes, one with a transom), which the model set does not show.
- Underfloor equipment is the kit's standard layout for each car type, not the real 209-3000 layout.
- Seats are plain long benches; no wheelchair spaces are modelled.

Sources: the user's references (a photo of a set heading to Hachioji, a head-on photo at Kawagoe, a roof view and side views of a 4-car model set, a photo of a Nambu Line 209 for the shape and a 10-car 209-0 model set as a general reference); Wikipedia, "209 series" (formation, car ends, pantograph); JR Rolling Stock, "209 series 3000" page (2,800 mm width, four double doors a side, fixed windows between the doors, AU720A air conditioner, no roof vents, the pantograph on the MoHa 209-3000).
