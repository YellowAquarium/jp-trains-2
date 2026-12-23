# JR West 223-5500 (Fukuchiyama area), low poly

2 cars, an F set, built with the shared low poly kit and the 223 generator, at the same detail level as the other 223 sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. It has no entry in the mod yet; it is listed in the model status sheet as JRW 223-5500.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery is the Kobe livery of the 223-2000 on the same materials, so the greys are the same: the brown round the windows is dark grey (`livery_stripe`), the beige is mid grey (`livery_stripe_2`), the brown line is grey (`livery_stripe_3`), the blue line is a darker grey (`livery_stripe_4`) and the white line is light grey (`livery_stripe_5`). The two orange lines on the through door and the crew doors are grey (`livery_stripe_6`).

## Formation

From Wikipedia. Car 2 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuMoHa 223-5500 | cab, pantograph at its inner end |
| 2 | KuHa 222-5500 | cab, toilet at its inner end |

## What differs from the 223-5000

The 5500 uses the 5000's cab, with its gangway frame, door plate and lamp housings. On top of that:

- Two thin orange lines across the through door and the crew doors, at the bottom of the beige band (photos of KuMoHa 223-5508 in 2009 and set F10 in 2025).
- Anti-fall plates at both corners, as on the 223-2000 (photo of set F10, 2025).

## Checked against

True overlays: a camera fitted to each picture on points from both the face and the side, and the picture laid semi-transparently over the render (`223-5500_overlay_*.png` in the delivery).

- Photo of KuMoHa 223-5508 (Wikimedia Commons, 2009), three-quarter front: 2.5 px mean error. This photo, with the 5007, gave the narrower gangway frame, the lamp housing position, the higher display and the curved skirt bottom (see the 223-5000), and the orange lines' height.
- Photo of set F10 (Wikimedia Commons, 2025), three-quarter front: 5.1 px; face, side doors and windows line up, with the anti-fall plates and the orange lines.
- The user's photo of a test run (set "A02"), laid over a head-on view at true scale: the gangway front lines up. That photo shows the 5000 and 5500 type front, so it was used here.

## QC check

- Cab face, corner and the start of the side on both cab cars: no see-through points (`tools/w223_wholecheck.py`).
- Whole-car check on both cars, full colour and base: all pass.
- Close-ups of both corners of both cab cars, the doors fully open and the joint between the two cars were looked over (`tools/corners.py`, `tools/joint223.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- `python generators/detailed/jrw223/jrw223_lowpoly.py <out dir> 5500` builds the full colour cars; `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder (name the out dir `223-5500`).

## Size

Each car is 9,988 to 10,392 triangles; the whole set is 20,380.

## Not checked

- Some 5500 cars carry a second pantograph for clearing ice from the wire; only one is modelled.
- Which end of the KuMoHa carries its pantograph, and where the toilet is on the KuHa 222-5500 (shown at its inner end).
- The 5500 has longitudinal seats near the car ends; the model has 2+2 rows along the whole car. Underfloor equipment is the kit's standard layout for each car type.

Sources: the user's photo of set A02 on a test run; Wikimedia Commons, photos of KuMoHa 223-5508 (2009) and set F10 (2025); Wikipedia, "223 series" (formation); Japanese Wikipedia, "JR西日本223系電車" (front, seats, pantographs).
