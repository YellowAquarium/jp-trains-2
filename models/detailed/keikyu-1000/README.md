# Keikyu New 1000 (second generation 1000 series, painted cars), low poly

8 cars of the 5th batch (2006), the last of the painted aluminium sets, built with the shared low poly kit at the same detail level as the JR sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The later stainless sets and the Le Ciel cars are separate models.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The painted New 1000 has run in more than one livery (red and ivory, a sky blue livery for the opening of Haneda Airport Terminal 2, and the Yellow Happy Train), so the livery colours are flat greys, only to show where each colour goes: the Keikyu red body and door leaves are dark grey (`livery_stripe`) and the ivory window band is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

The 8-car formation of the 3rd to 5th batches (6 motored cars, 2 trailers). Car 1 leads; car 8 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | Muc (DeHa) | cab, Uraga end |
| 2 | Tpu (SaHa) | two pantographs |
| 3 | M2u (DeHa) | |
| 4 | M1u (DeHa) | |
| 5 | M1s (DeHa) | |
| 6 | M2s (DeHa) | |
| 7 | Tps (SaHa) | two pantographs |
| 8 | Msc (DeHa) | cab, Shinagawa end |

## Body

- Cars 18 m over the couplers (`length` in `formation.json`), body 17.5 m, 2.80 m wide with straight sides, roof crown 3.60 m above the rail, floor about 1.15 m; on 1,435 mm gauge (wheels 1,360 mm back to back, 125 mm wide treads, 0.86 m wheels, 2.1 m wheelbase, bogie centres 12.0 m apart).
- Three double doors a side, 1.30 m wide and 1.85 m high, centred 3.345 m from each body end and 5.405 m apart; a 2.325 m window between doors (with a 75 mm centre pillar) and a 1.455 m window at each car end. The cab cars have a crew door and a small window behind it in place of the first end window.
- Roof: one air conditioning unit (7.95 to 11.45 m), small roof boxes, two single arm pantographs on each Tp car with their knees pointing to the car ends, and two train radio aerial frames on the cab cars.
- A small destination display on each side above the window band.

## Livery

- Keikyu red body with an ivory window band from 1.73 to 2.95 m. The band runs the full length of the middle cars, crosses the door leaves (red below, ivory above) and starts just behind the crew door on the cab cars. Light grey roof.

## Cab front

- Upright below the ivory band and leaning back above it, with rounded corners.
- Black glazed upper half: the gangway door on the viewer's left with its window, the wide windscreen in front of the driver, the display row (one over the gangway door, the service type and the destination) and a headlight in each top corner. The gangway door's edges show as thin lines down to just below the lamps.
- Ivory band across the front with "1000" in black on the right.
- Red lower half with an oval express lamp at each side; the tail lamp sits in the same housing.
- Silver skirt round a dark coupler pocket, with the coupler and its lower cover.
- Heights and widths read off the front drawing and checked against a front photo; see the overlays in the delivery.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has three double doors a side (12 leaves). Crew doors stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/gapcheck.py`).
- Whole-car check on all 8 cars, full colour and base: all pass (`tools/wholecheck.py`).
- Close-ups of both cab corners on both cab cars (including the top corners), the doors fully open, and the joint between cars 1 and 2 from both sides were looked over.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/keikyu-1000/` (`python keikyu_1000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `keikyu-1000` so the script picks the right greys.

## Sources

- Side and front drawing of the 5th batch by K.Y. Chung (Nanyue Express), front photos (run numbers 501, 301 and 801) and a model set: proportions, door and window positions, roof gear and the front.
- English Wikipedia, Keikyu N1000 series: batches, body material and the 8-car formations.
- Japanese Wikipedia, 京急1000形電車 (2代): door size, window widths and the car end to door distance.
