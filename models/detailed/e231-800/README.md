# E231-800 (Chuo-Sobu Line and Tokyo Metro Tozai Line through service), low poly

10 cars, built with the shared low poly kit like the other E231 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The E231-800 is the narrow subway version of the E231, so its body, cab front and livery are its own.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the other sets: the sky blue is dark grey (`livery_stripe`) and the thin blue line is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

Car 1 leads; car 10 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa E231-800 | cab, Nishi-Funabashi and Tsudanuma end |
| 2 | MoHa E231-800 | pantograph |
| 3 | MoHa E230-800 | |
| 4 | SaHa E231-800 | |
| 5 | MoHa E231-800 | pantograph |
| 6 | MoHa E230-800 | |
| 7 | SaHa E231-800 | |
| 8 | MoHa E231-800 | pantograph |
| 9 | MoHa E230-800 | |
| 10 | KuHa E230-800 | cab, Nakano and Mitaka end |

## Body

- Width 2.80 m with straight sides; the other E231 sets are 2.95 m wide with a lower tumblehome. Height to the roof 3.655 m, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge (1,000 mm back to back, as the other sets).
- Four double doors a side, 1.30 m wide. Middle cars: doors at 2.50, 7.50, 12.50 and 17.50 m from the car end. Cab cars: a crew door at 1.12 m, then doorways at 2.92, 7.45, 12.50 and 17.50 m. Positions measured off a side view of a model set.
- Windows: a two pane window between each pair of doors (one pane on the cab car's first panel), and a small window at each car end.
- Roof: one air conditioning unit in the middle of the roof and no roof vents; a single arm pantograph on each MoHa E231-800, at the far end from car 1 (as on the model set); a radio aerial on the cab cars.
- A small destination display on each side above the middle window.

## Cab front

- Flat front in the 209-1000 style, leaning back slightly above the band, with an emergency gangway door on the co-driver's side (the left as you face the front).
- Black upper panel (1.67 to 3.44 m) with the gangway door window, the wide windscreen in front of the driver, the train number display over the door window and the destination display over the windscreen. The door's inner edge shows as a thin line down the black panel and on down the silver to the bottom of the door.
- Tozai band below the black panel, from pillar to pillar: a thin blue line (1.50 to 1.57 m) over sky blue (1.22 to 1.50 m), with a black lamp housing at each end, tail lamp outside and headlight inside.
- Silver lower lip with the coupler opening, the coupler, and a skirt whose top edge dips in the middle.
- No JR mark, as on the other sets.
- Heights and widths read off the front photo and fitted to a front drawing (its shape only); see the overlays in the delivery.

## Livery

- Sides, all cars: a thin blue line (1.62 to 1.70 m) over a sky blue band (1.38 to 1.62 m) below the windows, broken at the doors; a sky blue band above the windows (3.02 to 3.18 m) running the length of the car. The crew door is sky blue below its window.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/gapcheck.py`).
- Whole-car check on all 10 cars, full colour and base: all pass (`tools/wholecheck.py`).
- Close-ups of both cab corners on both cab cars, the doors fully open, and the joint between cars 1 and 2 from both sides were looked over.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e231-800/` (`python e231_800_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e231-800` so the script picks the right greys.

## Not checked

- One pantograph on each MoHa E231-800 is assumed; the sources say the pantographs are on these cars but not how many each. Their end of the car follows the model set, not a photo of the real cars.
- The window heights are the other E231 sets' heights; the stripe heights on the sides are scaled from the model set, not from a drawing of the real cars.
- Underfloor equipment is the kit's standard layout for each car type, not the real E231-800 layout.
- Seats are plain long benches; no wheelchair spaces are modelled.

Sources: the user's references (a front drawing of a 209-style cab, used for its shape only; a photo of an E231-800 at an angle; a photo of an E231-800 front; a roof view and a side view of a model set); Wikipedia, "E231 series" (formation, width); JR Rolling Stock, "E231 series 800" page (pantographs on the MoHa E231-800, door width, no roof vents, emergency gangway on the co-driver's side); JR East E231 series article on ja.wikid.org (stripe colours, 6M4T).
