# 209-2100 (Boso area), low poly

6 cars (set C6xx), built with the shared low poly kit like the E231 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 209-2100 cars are former Keihin-Tohoku 209-0 cars converted for the lines round Chiba (Uchibo, Sotobo, Narita, Sobu and Kashima lines), so the set uses the narrow straight-sided body of the E231-800 with the 209-0 front as converted for the Boso area.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the Boso yellow is dark grey (`livery_stripe`) and the Boso blue is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

Car 1 leads; car 6 is turned round (`"flip": true`). Order and car types follow Wikipedia for the 6-car sets: car 1 at the Chiba end, car 6 at the Awa-Kamogawa and Choshi end.

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa 208-2100 | cab |
| 2 | MoHa 208-2100 | |
| 3 | MoHa 209-2100 | lozenge pantograph |
| 4 | MoHa 208-2100 | |
| 5 | MoHa 209-2100 | lozenge pantograph |
| 6 | KuHa 209-2100 | cab |

The 4-car sets (C4xx) are KuHa 208, MoHa 208, MoHa 209 and KuHa 209, so cars 1, 2, 3 and 6 of this set make one. Each pantograph is at the car 1 end of its car, as on the 6-car model set.

## Body

- Width 2.80 m with straight sides, as on the E231-800; Wikipedia gives 2.87 m over everything. Height to the roof 3.64 m, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge.
- The roof is one smooth curve from the top of the straight side to the crest, with the side going straight up to the top band as on the end view of the MoHa drawing.
- Four double doors a side, 1.30 m wide, at 2.66, 7.55, 12.45 and 17.34 m on every car, read off the MoHa 209-2100 drawing. The cab cars have a crew door at 1.00 m and a plain panel before the first doorway.
- Windows: a large window between each pair of doors and a small fixed window at each car end. One large window on each side is a single fixed pane; the other two have a fixed third and an opening part with a bar across it, as on the converted cars. Which windows are which follows the drawing on the MoHa cars and the model side view on the KuHa cars.
- Roof: one air conditioning unit and no roof vents. On the MoHa 209-2100 the unit sits where the drawing has it (8.8 to 12.1 m) and the pantograph is a lozenge type at 3.5 m with a small equipment box beside it and a small vent at the far end; on the other cars the unit is centred. Two small aerials on the front of the cab roof.
- A destination display on each side, in the top band above the middle window.

## Cab front

- White frame round a black panel set back 3.5 cm, with rounded corners (0.26 m at the top, 0.13 m at the bottom). The cab corners are one rounded edge all the way round, from the bottom of the frame, over the top corners and across the roof, as on the E233 sets, and the white carries on round the corner onto the side. Behind it a black band runs down each side, as on the converted cars.
- Upper part of the black panel: the windscreen (2.22 to 3.39 m) with the train number display (left), destination display (middle) and a dark display (right) behind its top, and two wipers parked across its bottom.
- Lower part: a yellow over blue band (1.65 to 1.91 m) and a framed lamp box at each end, tail lamp outside and headlight inside.
- A white ledge under the face, its top light grey and its corners rounded to follow the cab, then the dark under-front with the coupler and its housing, and a full width white skirt with a deep opening cut down from its top and the lower part sloping back.
- No JR mark, as on the other sets.
- Heights and widths read off the 1:80 kit's front render at true scale and checked against its three-quarter render, the photo of the Uchibo train and the model close-up; see the overlays in the delivery.

## Livery

- Sides, all cars: yellow (1.66 to 1.80 m) over blue (1.55 to 1.66 m) under the windows, broken at the doors; a blue line (3.26 to 3.30 m) over a yellow band (3.15 to 3.26 m) along the top of the side, the length of the car and over the doors. The crew door is bare stainless.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/e209_2100_wholecheck.py`, which runs `tools/gapcheck.py` with this cab's shape).
- Whole-car check on all 6 cars, full colour and base: all pass.
- Close-ups of both cab corners, the narrow panels either side of the crew door, the doors fully open and the joint between cars 1 and 2 from both sides were looked over (`tools/corners.py`, `tools/e209_2100_doors_joint.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/209-2100/` (`python e209_2100_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `209-2100` so the script picks the right greys.
- `tools/q2100.py` draws the front and side overlays against the references.

## Not checked

- Body width: the drawing's end view and the E231-800 give 2.80 m; Wikipedia's 2.87 m may include the handrails and mirrors.
- The bogies are at the kit's usual 3.1 and 16.9 m (13.8 m apart); the drawing puts them a little closer together.
- The cab cars are 20 m long like the other sets; the real KuHa cars are a little longer, so their cab and crew door are slightly shorter than on the real car.
- The pattern of fixed and split windows is the same on both sides of each car; the references show one side only.
- The toilet in car 2 is not modelled, and the transverse seat bays in the end cars are not modelled; seats are plain long benches.
- Underfloor equipment is the kit's standard layout for each car type, not the real 209-2100 layout.

Sources: the user's references (a MoHa 209-2100 drawing with side, roof and end views; front and three-quarter renders of a 1:80 kit; a photo of an Uchibo Line train; model photos of a KuHa side, a MoHa side, a 6-car set, a two-cab close-up and a 10-car 209-0 set); Wikipedia, "209 series" (formations, car order, pantograph cars, toilet, seating).
