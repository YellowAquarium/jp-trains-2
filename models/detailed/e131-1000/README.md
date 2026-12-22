# E131-1000 (Tsurumi line), low poly

3 cars, built with the shared low poly kit at the same detail level as the other sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The E131-1000 is the narrow, straight sided version of the E131 for the Tsurumi line, with its own front (no through door), so it has its own generator rather than the one the other E131 sets share.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the yellow is dark grey (`livery_stripe`), the sky blue (bands and the frame round the cab front) is mid grey (`livery_stripe_2`), and on the cab front the yellow and brown dots are light grey (`livery_dot`) and grey (`livery_dot_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

Car 1 leads; car 3 is turned round (`"flip": true`). Car types, order and pantographs from itreni.net and Hobidas, positions checked on railfile.jp side photos of set T1.

| Car | Type | Notes |
|---|---|---|
| 1 | KuMoHa E131-1000 | cab, Ogimachi end, single arm pantograph (PS33H) at its car 2 end |
| 2 | MoHa E131-1000 | single arm pantograph (PS33H) at its car 3 end |
| 3 | KuHa E130-1000 | cab, Tsurumi end |

Both bogies of the KuMoHa and one bogie of the MoHa are motored (1.5M1.5T); the model shows plain bogies on every car.

## Body

- Width 2.778 m with straight sides from the sill to the cant rail (no lower tumblehome), as on the real cars; height to the roof 3.625 m; the side runs up to about 3.34 m and turns over in one tight curve to a low, nearly flat roof. Cars 20 m over the couplers, on 1,067 mm gauge.
- Doors and windows read off railfile.jp side photos of all three cars of set T1, with the length scale set from the body ends and the height scale from the doorways (both sides of the cab cars checked; the layout is the same, turned round).
  - Cab cars: the cab side window (0.35 to 1.19 m from the front), the crew door centred at 1.70 m, then four double doors 1.30 m wide at 3.74, 7.48, 12.39 and 17.29 m. The long full width cab makes the first door pitch short. A small window between the first and second doorway, a wide window with a split pane between the others, and a small window at the inner end.
  - MoHa: four double doors at 2.71, 7.58, 12.43 and 17.30 m, a wide window with a split pane between each pair and a small window at each end.
  - Windows 1.93 to 2.90 m above the rail.
- Roof: one low air conditioning unit on each car (8.70 to 12.84 m on the cab cars, 7.12 to 11.24 m on the MoHa), the radio aerial over the cab and small aerials further back on the cab cars, and a side destination display in the top band over the middle window.

## Cab front

- A flat, squared face, upright, with a sky blue frame round it: one rounded edge all round (8 cm down the sides, easing to 12 cm over the top) that carries on onto the first 0.30 m of the sides.
- A black panel set back 3 cm in the frame, from 1.195 m up to just under the roof, holding two windscreens (1.91 m up to the top of the panel), the fixed dummy door in the middle with its window, and the destination display above it. The middle door is only a decoration; the cab is full width behind it.
- The headlight (outside) and three small tail lamps (inside) behind the top of each windscreen; a wiper parked across each windscreen, two dark slots under each.
- The dot pattern under each windscreen: four rows of four dots, each row half a pitch nearer the middle than the one above, yellow, with the two outer dots of the lower two rows in brown.
- A sky blue band across the bottom of the face (0.92 to 1.195 m) either side of the black middle column; below it the dark under-front with the coupler and its brackets, and a dark grey skirt with an upright top half, a lower half raked back, and a dip over the coupler.
- Heights and widths read off the user's front three-quarter photo (scaled separately for its two halves) and checked against the side photos.

## Livery

- Yellow below sky blue at waist height (yellow 1.40 to 1.665 m, blue 1.665 to 1.79 m), broken at the doors and the crew door.
- A sky blue line under a yellow line along the top of the sides (3.07 to 3.14 m and 3.15 to 3.22 m), running the length of the car and stopping either side of the side destination display.
- The sky blue frame round the cab front and the dots (see Cab front). The door leaves are bare stainless.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors and the dummy door on the front stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/gapcheck.py`, run by `tools/wholecheck.py`).
- Whole-car check on all 3 cars, full colour and base: all pass (`tools/wholecheck.py`).
- Close-ups of every cab corner of both cab cars, the coupler opening, the cab side window, the cab tops, the pantograph, the doors fully open and the joint between cars 1 and 2 from both sides were looked over (`tools/corners.py`, `tools/e131_1000_doors_joint.py`, `tools/closeup.py`).
- Side overlays on the three side photos and a front overlay on the front photo line up (`tools/e131_1000_ovl_side.py`, `tools/e131_1000_ovl_front.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear, the last car turned round).
- The generator is in `generators/detailed/e131-1000/` (`python e131_1000_lowpoly.py <out dir>`); it loads `lowpoly_kit.py` from the same folder and builds the full colour cars. `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder; name the out dir `e131-1000`.

## Not checked

- The underfloor equipment is the kit's standard set, not the E131-1000's own boxes.
- Set T8 carries track monitoring equipment; the model is a standard set (T1).
- The interior is plain long benches; the free spaces are not modelled.

Sources: the user's photos (three front three-quarter views); railfile.jp side photos of set T1 (KuMoHa E131-1001, MoHa E131-1001, KuHa E130-1001, both sides); itreni.net and Hobidas (formation, pantographs, livery meaning); Wikipedia, "E131 series" and trafficnews.jp (2,778 mm straight body).
