# 209-500 (Keiyo Line), low poly

10 cars, built with the shared low poly kit like the E231 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 209-500 is the wide body forerunner of the E231, so the set is built from the E231-0 generator (same 2.95 m body, doors and face shell) with the 209-500's own front, windows and livery.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The Keiyo red is flat dark grey (`livery_stripe`), only to show where the line colour goes; the Musashino and Sobu-Chuo liveries go in the same places. Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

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

The pantograph cars (3 and 8, each pantograph at the car 1 end of its car) follow a photo of a 10-car Keiyo model set; the other car types are placed to give four motor cars and six trailers, as on the real sets. I could not find a published car by car formation, so the car types and which end is car 1 are not checked.

## Body

- Width 2.95 m with the lower tumblehome of the E231, height to the roof 3.655 m, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge.
- Four double doors a side, 1.30 m wide, at the E231 positions; a crew door on the cab cars. A side overlay on a 209-0 model set lines up within a few centimetres.
- Windows: two pane windows between the outer doors, a fixed single pane in the middle of each side and a small fixed window at each car end.
- Roof: the roof and the top of the cab front are curved with more steps than the E231 sets, so they read as smooth curves. One air conditioning unit, roof vents, a single arm pantograph on each MoHa 209-500 and a radio aerial on the cab cars.
- No destination display on the sides.

## Cab front

- White face on the E231 face shell: a large black glazed area with rounded corners, with the train number display (left) and the destination display (middle) along its top; a white gap; a deep red band (1.46 to 1.82 m) running round the corners onto the sides; a white strip; a full width black lamp band with a framed lamp box at each end, tail lamp outside and headlight inside.
- Lower front: a white shelf either side of the coupler just under the face, a small lamp box at each lower corner with a white plate hanging under it, the coupler set back, and a white skirt whose top steps down to a deep cut-out in the middle.
- No JR mark, as on the other sets.
- Heights and widths read off the front drawing of a Musashino set and checked against the photo of a Keiyo set at the platform.

## Livery

- Keiyo red band below the windows (1.46 to 1.82 m), broken at the doors, and a deep red band above the windows from the cant rail to the roof edge (2.97 to 3.20 m), running the length of the car. The crew door is bare stainless.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/gapcheck.py`).
- Whole-car check on all 10 cars, full colour and base: all pass (`tools/wholecheck.py`).
- Close-ups of both cab corners on both cab cars, the doors fully open, and the joint between cars 1 and 2 were looked over.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/209-500/` (`python e209_500_lowpoly.py <out dir>`); it loads `e231_0_lowpoly.py`, `e231_500_lowpoly.py` and `lowpoly_kit.py` from the same folder and builds the full colour cars. `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder; name the out dir `209-500`.
