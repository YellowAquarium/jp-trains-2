# E131-0 (Boso area), low poly

2 cars, built with the shared low poly kit like the other sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The E131-0 runs on the lines round Chiba (Uchibo, Sotobo, Narita and Kashima lines). This set is the base for the E131-500, E131-600 and E131-200 sets, which use the same body and cab.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the Boso blue is dark grey (`livery_stripe`) and the Boso yellow is mid grey (`livery_stripe_2`); on the cab front the yellow and blue dots are light grey (`livery_dot`) and grey (`livery_dot_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds.

## Formation

Car 1 leads; car 2 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuMoHa E131 | cab, single arm pantograph at its inner end |
| 2 | KuHa E130 | cab, toilet at its inner end (no window there) |

## Body

- Width 2.95 m, height to the roof 3.62 m (Wikipedia), on 1,067 mm gauge. The cars are 20 m over the couplers, like the other sets.
- The wide stainless body of the E233 family, with the side carried down to a sill at 0.92 m as in the drawing, and one smooth roof curve from the top of the side to the crest.
- Doors and windows read off the user's K.Y. Chung drawing of the E131-0 at true scale (45.75 px to the metre).
  - Cab cars: the cab side window (0.40 to 1.22 m from the front), the crew door just behind it (centred at 1.70 m), then four double doors 1.30 m wide at 3.71, 7.32, 12.26 and 17.20 m. The window between the first and second doorway is small; the other two are large two-pane windows with the bar a third of the way along.
  - Middle cars: four double doors at 2.66, 7.55, 12.45 and 17.34 m, a large two-pane window between each pair and a small window at each end (E131-200 middle car drawing).
- Roof: one air conditioning unit at 8.5 to 12.7 m on every car; aerials and a horn cover on the front of the cab roof; a side destination display in the top band.

## Cab front

- A white frame round a black panel set back 3.5 cm, from 1.16 to 3.50 m and 2.69 m wide, with 0.30 m top corners. The white carries on round the cab corner as one rounded edge, onto the first 0.32 m of the side, as on the E233 sets.
- Two windscreens either side of the through door, from 1.88 m up to the top of the panel; the top part is dark, with the round headlight and the three small tail lamps behind it on each side. Wipers parked under each windscreen.
- The through door in the middle: a black leaf with its window, in a silver frame 0.86 m wide up to 3.14 m; the destination display above it.
- The dot pattern below each windscreen (see Livery).
- Below the panel: white either side of the door down to the sill, then the dark under-front with the coupler and the electric coupler box, and a black skirt in two blocks that slope back towards the bottom, with chamfered outer corners.
- Heights and widths read off the front view of the drawing at true scale and checked against the photos (`e131-0_overlay_front.png` and the photo comparisons in the delivery).

## Livery

- Sides: yellow (1.645 to 1.755 m) over blue (1.41 to 1.645 m) under the windows, broken at the doors; a blue line (3.10 to 3.19 m) over a yellow band (3.005 to 3.10 m) along the top of the side, the length of the car and over the doors (drawing).
- Front: four rows of dots under each windscreen, yellow along the top row and down the edge towards the door, blue inside, as in the drawing and the photo.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors and the through door on the cab front stay shut.

## QC check

- Cab face join on every cab car: no see-through points (`tools/e131_wholecheck.py`, which runs `tools/gapcheck.py` with this cab's shape).
- Whole-car check on every car, full colour and base: all pass.
- Close-ups of every cab corner of both cab cars, the doors fully open and the joint between cars 1 and 2 from both sides were looked over (`tools/corners.py`, `tools/e131_doors_joint.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear, the last car turned round).
- One generator builds all four E131 sets: `generators/detailed/e131/` (`python e131_lowpoly.py <out dir> 0`). It builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e131-0` so the script picks the right greys.
- `tools/e131_overlay.py` draws the front and side overlays against the E131-0 drawing; `tools/e131_overlay_rows.py` draws side overlays against any side drawing at a given scale.

## Not checked

- The cab cars are 20 m long like the other sets; the real cars are 19.57 m over the body, so the plain wall at the inner end is about 0.28 m longer than on the real car.
- The pattern of windows is the same on both sides of each car; the drawing shows one side of each car. The bar in the large windows is put a third of the way along from the cab end on both sides.
- The toilet is shown on both sides as plain wall; the drawing shows the KuHa E130 from one side only.
- The seats are plain long benches; the real cars have transverse seat bays away from the cab.
- Underfloor equipment is the kit's standard layout for each car type, not the real E131 layout.
- The pantograph is shown raised; the drawing shows it lowered.

Sources: the user's references (a K.Y. Chung side and front drawing of both cars, a photo of set R06, a photo of a model of the 2-car set); Wikipedia, "E131 series" (dimensions, formation, pantograph, toilet, seating).
