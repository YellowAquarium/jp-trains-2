# Keikyu New 1000 (second generation 1000 series, stainless cars with the red film), low poly

8 cars in the look of the stainless sets with the red film livery and the white line, as on the photo of the train running as 301. Built with the shared low poly kit at the same detail level as the JR sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. Shapes and sizes come from a side and front drawing of the earlier painted cars, which share the body, the front and the door and window layout.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The New 1000 has run in several liveries, so the livery colours are flat greys, only to show where each colour goes: the red film (and the red crew door) is dark grey (`livery_stripe`), and the white line on the sides and the white band on the front are mid grey (`livery_stripe_2`). The bare stainless stays as it is. Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

The 8-car formation of the stainless sets (6 motored cars, 2 trailers, five pantographs). Car 1 leads; car 8 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | M2uc (DeHa) | cab, Uraga end |
| 2 | M1u (DeHa) | two pantographs |
| 3 | Tu (SaHa) | |
| 4 | M1u' (DeHa) | one pantograph |
| 5 | M2s (DeHa) | |
| 6 | Ts (SaHa) | |
| 7 | M1s (DeHa) | two pantographs |
| 8 | M2sc (DeHa) | cab, Shinagawa end |

## Body

- Cars 18 m over the couplers (`length` in `formation.json`), body 17.5 m, 2.80 m wide with straight sides, roof crown 3.60 m above the rail, floor about 1.15 m; on 1,435 mm gauge (wheels 1,360 mm back to back, 125 mm wide treads, 0.86 m wheels, 2.1 m wheelbase, bogie centres 12.0 m apart).
- Three double doors a side, 1.30 m wide and 1.85 m high, centred 3.345 m from each body end and 5.405 m apart; a 2.325 m window between doors (with a 75 mm centre pillar) and a 1.455 m window at each car end. On the cab cars a crew door, then the "KEIKYU" panel in place of a window.
- Roof: one air conditioning unit (7.95 to 11.45 m), small roof boxes, single arm pantographs with their knees pointing to the car ends (two on each M1 car at the set's ends, one on the middle M1 car), and two train radio aerial frames on the cab cars.
- A small destination display on each side above the windows.

## Livery

- Sides: red film below the windows with a thin white line (1.57 to 1.66 m), bare stainless round the windows (1.76 to 3.00 m) and a red band above them up to the roof. The door leaves carry the same bands. Light grey roof.
- Cab cars: all red ahead of the crew door and on the crew door; behind it a bare stainless panel with "KEIKYU" in black, its front edge slanting back as it rises, with red ahead of the slant.

## Cab front

- Upright below the white band and leaning back above it, and bowed outward in plan: the face is 0.12 m further back at its edges than in the middle. The corners are smooth curves that carry on from the bowed face and run into the sides and the roof without a crease, and the top of the face curves over into the roof. The shape was matched by setting the camera of a three-quarter photo of the train running as 024 from known points on it (headlights, lamps, the white band and the crew door) and laying the model over the photo with the same camera. The corner is made of 12 narrow steps so it reads as one smooth radius. The back edge of the black glazing and the white band is one flowing curve traced from the three-quarter photo of 024: it runs up the corner about a third of the way round, with red curving round behind it to the crew door, leans forward slightly at the bottom of the white band, and at the top curves forward to meet the face's rounded top edge in the same direction, so the black's top edge carries on from it without a kink and then runs just inside the face's top. The curve is cut exactly into the corner surface, so it has no steps.
- Black glazed upper half: the gangway door on the viewer's left with its window, the wide windscreen in front of the driver, one long display across the top and a headlight at each end of it. The black reaches the edges of the face, so it runs on round the corners as one surface, and it stops where the face curves over into the roof, with red above. Only the gangway door's inner edge shows, as a fine line down the white band and the red below it.
- White band across the front with "1000" on the right in black; no run number.
- Red lower half with an oval express lamp at each side; the tail lamp sits in the same housing.
- Silver skirt round a dark coupler pocket, with the coupler and its lower cover. The skirt follows the cab: its front bows back towards the edges like the face above it, its sides narrow towards the bottom, and its outer edges round off into the sides.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has three double doors a side (12 leaves). Crew doors stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/gapcheck.py`).
- Whole-car check on all 8 cars, full colour and base: all pass (`tools/wholecheck.py`).
- Close-ups of both cab corners on both cab cars (including the top corners), the doors fully open, and the joint between cars 1 and 2 from both sides were looked over, and the set was compared with the photo of 301 from about the same viewpoint.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/keikyu-1000/` (`python keikyu_1000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `keikyu-1000` so the script picks the right greys.

## Sources

- Photo of the train running as 301: livery, the "KEIKYU" panel, and the front display. Three-quarter photo of the train running as 024: the curve of the front and its corners.
- Side and front drawing of the 5th batch painted cars by K.Y. Chung (Nanyue Express), front photos (run numbers 501 and 801) and a model set: proportions, door and window positions, roof gear and the front.
- English Wikipedia, Keikyu N1000 series: batches, body material and the 8-car formations.
- Japanese Wikipedia, 京急1000形電車 (2代): door size, window widths and the car end to door distance.
