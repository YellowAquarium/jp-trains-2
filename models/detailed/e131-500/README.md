# E131-500 (Sagami line), low poly

4 cars, made from the E131-0 set (same body, cab, doors and windows) with the Sagami line formation and livery. The cars are the same generator as the E131-0, `e131_lowpoly.py`, with the `500` option.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the aqua is dark grey (`livery_stripe`) and the blue is mid grey (`livery_stripe_2`); on the cab front the white and aqua dots are light grey (`livery_dot`) and grey (`livery_dot_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds.

## Formation

Car 1 leads; car 4 is turned round (`"flip": true`). Order and car types from Wikipedia: car 1 at the Chigasaki end.

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa E130-500 | cab, a small window at its inner end (no toilet) |
| 2 | MoHa E130-500 | middle car, single arm pantograph at its car 1 end |
| 3 | SaHa E131-500 | middle car |
| 4 | KuMoHa E131-500 | cab, single arm pantograph at its inner end |

## Differences from the E131-0

- Four cars, with two middle cars that the E131-0 does not have.
- No toilet, so the KuHa E130-500 has the small window at its inner end like the KuMoHa.
- Livery in two blues: aqua (1.41 to 1.645 m) under a blue band (1.645 to 1.755 m) under the windows; an aqua band over a blue line along the top of the side, in the same places as the E131-0 colours (read off the photo).
- The dots on the front form a pyramid of 15 dots under each windscreen, white on the top two rows and aqua below (photo).
- Inside, the real cars have long benches throughout; the model has long benches in every set.
- A news report (Trafficnews) says the frame round the front is dark blue; the photo shows it white, so it is white here.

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
- One generator builds all four E131 sets: `generators/detailed/e131/` (`python e131_lowpoly.py <out dir> 500`). It builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e131-500` so the script picks the right greys.
- `tools/e131_overlay.py` draws the front and side overlays against the E131-0 drawing; `tools/e131_overlay_rows.py` draws side overlays against any side drawing at a given scale.

## Not checked

- Which middle car carries a pantograph, and where: Wikipedia lists MoHa E130-500 and KuMoHa E131-500 as the motor cars; the pantographs are put on those two, the MoHa's at its car 1 end. The photo is too small to show them.
- The exact shades of the two blues; the photo is small.
- The rest is as in the E131-0 README (20 m cars, both sides alike, standard underfloor equipment).

Sources: the user's references (a photo of a Sagami line set, and the E131-0 references); Wikipedia, "E131 series"; Trafficnews, "JR東日本相模線に30年ぶりの新型車両! 「E131系」電車公開 初の4両編成".
