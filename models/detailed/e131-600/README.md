# E131-600 (Utsunomiya and Nikko lines), low poly

3 cars, made from the E131-0 set (same body, cab, doors and windows) with the Utsunomiya and Nikko line formation, pantographs and livery. The cars are the same generator as the E131-0, `e131_lowpoly.py`, with the `600` option.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the brown is dark grey (`livery_stripe`) and the yellow is mid grey (`livery_stripe_2`); on the cab front the yellow and rust dots are light grey (`livery_dot`) and grey (`livery_dot_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds.

## Formation

Car 1 leads; car 3 is turned round (`"flip": true`). Order and car types from Wikipedia: car 1 at the Kuroiso end.

| Car | Type | Notes |
|---|---|---|
| 1 | KuMoHa E131-600 | cab, two single arm pantographs: the main one at its inner end (raised) and the frost pantograph over the cab (lowered) |
| 2 | MoHa E131-600 | middle car, single arm pantograph at its car 1 end |
| 3 | KuHa E130-600 | cab, toilet at its inner end (no window there) |

## Differences from the E131-0

- Three cars, with a middle car (MoHa E131-600) that the E131-0 does not have.
- Two pantographs on the KuMoHa: tetsudo.com says the frost pantograph sits at the front end of the car, and Wikipedia gives two pantographs on that car and one on the MoHa.
- Livery in yellow and brown: brown (1.41 to 1.645 m) under a yellow band (1.645 to 1.755 m) under the windows; a brown line over a yellow band along the top of the side, in the same places as the E131-0 colours (photos).
- The dots on the front are in the same pattern as on the E131-0, yellow along the top and the edge, rust inside (photos).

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

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors and the through door on the cab front stay shut.

## QC check

- Cab face join on every cab car: no see-through points (`tools/e131_wholecheck.py`, which runs `tools/gapcheck.py` with this cab's shape).
- Whole-car check on every car, full colour and base: all pass.
- Close-ups of every cab corner of both cab cars, the doors fully open and the joint between cars 1 and 2 from both sides were looked over (`tools/corners.py`, `tools/e131_doors_joint.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear, the last car turned round).
- One generator builds all four E131 sets: `generators/detailed/e131/` (`python e131_lowpoly.py <out dir> 600`). It builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e131-600` so the script picks the right greys.
- `tools/e131_overlay.py` draws the front and side overlays against the E131-0 drawing; `tools/e131_overlay_rows.py` draws side overlays against any side drawing at a given scale.

## Not checked

- Where exactly the frost pantograph and the MoHa's pantograph sit along the roof; the photos do not show it clearly.
- The rest is as in the E131-0 README (20 m cars, both sides alike, standard underfloor equipment, plain long benches).

Sources: the user's references (two photos of sets TN5 and TN10, and the E131-0 references); Wikipedia, "E131 series"; tetsudo.com report on the 600 subseries.
