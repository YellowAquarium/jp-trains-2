# JR West 223-5000 (Marine Liner), low poly

2 cars, a P set, built with the shared low poly kit and the 223 generator, at the same detail level as the other 223 sets: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. On the Marine Liner it runs coupled to a JR Shikoku 5000 series set, which is not part of this model. It has no entry in the mod yet; it is listed in the model status sheet as JRW 223-5000.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery is the Kobe livery of the 223-2000 on the same materials, so the greys are the same: the brown round the windows is dark grey (`livery_stripe`), the beige is mid grey (`livery_stripe_2`), the brown line is grey (`livery_stripe_3`), the blue line is a darker grey (`livery_stripe_4`) and the white line is light grey (`livery_stripe_5`).

## Formation

From Wikipedia. Car 2 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuMoHa 223-5000 | cab, pantograph at its inner end |
| 2 | KuHa 222-5000 | cab, toilet at its inner end |

## What differs from the 223-2000

- Cab front: the face stands upright from the ledge to the windscreen top, then rolls over into the roof, because the through door is a real gangway for coupling to other sets (Japanese Wikipedia).
- Gangway: a raised stainless frame round the through door, 0.96 m wide over the frame, for the bellows, and a raised stainless plate on the lower part of the door (top at 1.45 m).
- Lamps: one dark housing a side, low on the face (0.57 to 1.09 m out from the centre line, 1.215 to 1.50 m up), with two round headlamps over a red tail lamp strip.
- Destination display 3.15 to 3.37 m up.
- Skirt: the bottom edge is one smooth curve, about 0.17 m above the rail in the middle and rising to about 0.32 m at the ends (photos of 5508 and 5007).
- No anti-fall plates (photo of car 5002 in 2021).
- The Kobe side livery carried straight across the front and round the corners, as on the 223-1000.
- Side windows: each long band of windows split into four separate windows (photos of 5007, 5002 and P5).

## Checked against

True overlays: a camera fitted to the picture on points from both the face and the side, and the picture laid at half strength over the render (`223-5000_overlay_5007.png` in the delivery).

- Photo of KuMoHa 223-5007 at Takamatsu (Wikimedia Commons), three-quarter front: 4.1 px mean error at the fitted points. The first camera, fitted mostly on the face, left the right half of the face out of line; with the side in the fit it showed what was really geometry: the gangway frame was 0.06 m too wide each side, the lamp housings sat about 0.05 m too far out and 0.04 m too high, and the display sat 0.06 m too low. All four are fixed. The skirt bottom in the middle still hangs about 10 px below this photo, while the 5508 and F10 photos fit it; I left it to those two.
- Head-on photo of set P5 and three-quarter photo of car 5002 (Wikimedia Commons): checked by eye, including the lamp height against the blue line and the windscreen bottom.
- The user's picture of the Tomix Marine Liner set mostly shows the JR Shikoku 5000 series double-deck cab car, so it was used only to confirm the coupled formation.

## QC check

- Cab face, corner and the start of the side on both cab cars: no see-through points (`tools/w223_wholecheck.py`).
- Whole-car check on both cars, full colour and base: all pass.
- Close-ups of both corners of both cab cars, the doors fully open and the joint between the two cars were looked over (`tools/corners.py`, `tools/joint223.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- `python generators/detailed/jrw223/jrw223_lowpoly.py <out dir> 5000` builds the full colour cars; `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder (name the out dir `223-5000`).

## Size

Each car is 9,616 to 10,020 triangles; the whole set is 19,636.

## Not checked

- Which end of the KuMoHa carries its pantograph, and where the toilet is on the KuHa 222-5000 (shown at its inner end).
- The bellows themselves are not modelled, only the frame they fit to.
- The seats are 2+2 rows along the whole car; underfloor equipment is the kit's standard layout for each car type.

Sources: the user's picture of the Tomix Marine Liner set; Wikimedia Commons, photos of KuMoHa 223-5007 at Takamatsu, car 5002 (2021) and set P5; Wikipedia, "223 series" (formation); Japanese Wikipedia, "JR西日本223系電車" (front).
