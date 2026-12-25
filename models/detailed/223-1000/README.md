# JR West 223-1000 (Kobe and Kyoto lines), low poly

8 cars, a W set, built with the shared low poly kit and the 223 generator, at the same detail level as the other 223 sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. It has no entry in the mod yet; it is listed in the model status sheet as JRW 223-1000.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery is the Kobe livery of the 223-2000 on the same materials, so the greys are the same: the brown round the windows is dark grey (`livery_stripe`), the beige is mid grey (`livery_stripe_2`), the brown line is grey (`livery_stripe_3`), the blue line is a darker grey (`livery_stripe_4`) and the white line is light grey (`livery_stripe_5`). The colours below describe the full colour cars that the generator builds.

## Formation

From Wikipedia. Cars 2 and 8 are turned round (`"flip": true`): car 2 so that its pantograph sits at the end next to the KuHa.

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa 222-1000 | cab, toilet at its inner end |
| 2 | MoHa 223-1000 | pantograph at the end next to car 1 |
| 3, 4 | SaHa 223-1000 | |
| 5 | MoHa 223-1000 | pantograph |
| 6, 7 | SaHa 223-1000 | |
| 8 | KuMoHa 223-1000 | cab, pantograph at its inner end |

## What differs from the 223-2000

- Cab front: the face stands upright from the ledge to the windscreen top, then rolls over into the roof, instead of the 223-2000's raked wedge. The through door, its window and the destination display stay where they are, with the display a little higher (3.15 to 3.37 m).
- Lamps: a dark band either side just under the beige band (1.36 to 1.54 m, 0.54 to 1.12 m out from the centre line), holding two separate rounded rectangular headlamps; the tail lamps sit lower down in slots under a silver ledge bar across the face.
- The Kobe side livery is carried straight across the front and round the corners: the white, brown and blue lines under the windscreens, the beige band under them and silver below.
- Anti-fall plates at both corners, as on the 223-2000. They were fitted later; the train is shown with them.
- Side windows: each long band of windows is split into four separate windows, as on the real 1000. The doors and the openings between them are the 223-2000's.
- Roof: shorter air conditioning units (about 2.4 m, at 5.15 to 7.55 m and 12.45 to 14.85 m).

## QC check

- Cab face, corner and the start of the side on both cab cars: no see-through points (`tools/w223_wholecheck.py`).
- Whole-car check on every car, full colour and base: all pass.
- Close-ups of both corners of both cab cars, the doors fully open and the joint between the first two cars were looked over (`tools/corners.py`, `tools/joint223.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- `python generators/detailed/jrw223/jrw223_lowpoly.py <out dir> 1000` builds the full colour cars; `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder (name the out dir `223-1000`).

## Size

Each car is 6,430 to 10,275 triangles; the whole set is 59,351.

## Not checked

- Only the 8-car W set is modelled; the 1000 also ran as 4-car V sets.
- Which end car 5 carries its pantograph (shown away from car 4), and where the toilet is on the KuHa 222-1000 (shown at its inner end, as on the other 223 sets).
- The lamps' distance from the centre is good to about 5 cm.
- The seats are 2+2 rows along the whole car; underfloor equipment is the kit's standard layout for each car type.

Sources: Wikipedia, "223 series" (formations); Japanese Wikipedia, "JR西日本223系電車" (front and variants).
