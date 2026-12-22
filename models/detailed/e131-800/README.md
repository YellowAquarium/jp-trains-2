# E131-800 (Senseki Line), low poly

4 cars (set N1), built with the shared low poly kit like the 209 and E233 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The E131-800 is the Senseki Line version of the E131 (Sendai area, in service since December 2025, replacing the 205-3100). It has the wide E131 body and its own cab front with no gangway door.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the sky blue is dark grey (`livery_stripe`), the blue line is mid grey (`livery_stripe_2`), and the light blue and darker blue dots on the cab front are light grey (`livery_dot`) and grey (`livery_dot_2`), as on the other E131 sets. Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

Car 1 leads; car 4 is turned round (`"flip": true`). Order and car types follow the N1 set list: car 1 at the Aoba-dori end, car 4 at the Ishinomaki end.

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa E130-800 | cab, ATACS aerial on the roof |
| 2 | MoHa E130-800 | single arm pantograph at the car 3 end |
| 3 | SaHa E131-800 | |
| 4 | KuMoHa E131-800 | cab, single arm pantograph at the car 3 end, toilet |

## Body

- Width 2.95 m (the wide E131 body), height to the roof 3.625 m, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge (1,000 mm back to back, as the other sets).
- The lower body curves in down to the sill at 0.89 m; the sides are straight from 1.55 m to 3.10 m, and the roof shoulder is fuller than on the E233, as on the front view of the E131-0 drawing and the head-on view of the model set.
- Cab cars: cab side window, crew door at 1.68 m, then four double doors at 3.74, 7.41, 12.43 and 17.43 m; a small window between the first two doors, wide windows split by an upright about a third of the way along, and a small window at the far end. Read off the E131-0 drawing, which has the same layout as the E131-800 model set.
- Middle cars: four double doors at 2.50, 7.50, 12.50 and 17.50 m, wide windows between them and a small window at each end.
- Door windows with well rounded corners, which the E131-800 has and the other E131 sets do not.
- Toilet: in the KuMoHa E131, between its first two doors, on the side that is on the left looking towards Ishinomaki; that panel has no window on that side.
- Roof: one air conditioning unit; a train radio aerial on both cab cars; the pantograph on the KuMoHa E131 sits 17.35 m from the cab, as on the drawing.
- A destination display on each side, in the top band above the middle wide window.

## Cab front

- A white frame round a black panel, set back 3 cm, with wide rounded corners at the top. The cab corners are one rounded edge all the way round, from the sill over the top corners and across the roof, as on the E233 sets.
- No gangway door: a three part windscreen with two pillars and a slightly wider centre pane, the destination display at the top of the centre pane, a headlight and a tail lamp in the top outer corner of each side pane, the train number display at the bottom of the left pane and the ATACS ID display at the bottom of the right pane, and two wipers.
- The Senseki dot pattern on the lower black panel: four rows of light blue and darker blue dots, rising at each side and running across the middle, read off the head-on photo.
- A white band below the panel, then the dark under-front with the coupler, and a dark grey skirt (snowplough) with chamfered lower corners.
- No JR mark, as on the other sets.
- Heights and widths read off the model set's head-on view and the head-on photo, with the outline checked against the E131-0 drawing's front view; see the overlays in the delivery.

## Livery

- Sides, all cars: a blue line (1.63 to 1.75 m) over sky blue (1.39 to 1.63 m) under the windows, broken at the doors and the crew door; sky blue (3.08 to 3.18 m) over a blue line (3.00 to 3.08 m) along the top of the side, the length of the car and over the doors.
- Seats: long benches with dark blue cushions and sky blue backs.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- Cab face join on both cab cars: no see-through points (`tools/e131_800_wholecheck.py`, which runs `tools/gapcheck.py` with this cab's shape).
- Whole-car check on all 4 cars, full colour and base: all pass.
- Close-ups of both cab corners on both cab cars, the doors fully open and the joint between cars 1 and 2 from both sides were looked over (`tools/corners.py`, `tools/e131_800_doors_joint.py`, `tools/e131_800_cabviews.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e131-800/` (`python e131_800_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e131-800` so the script picks the right greys.
- `tools/e131_800_ovl.py` draws the front and side overlays against the references.

## Not checked

- The MoHa E130's pantograph end is assumed (the car 3 end); the sources say only that the MoHa E130 and the KuMoHa E131 each have one pantograph.
- The middle cars' door and window positions are not drawn anywhere I could find; they follow the even layout of the E131 wide body.
- The position of the ATACS aerial on the KuHa E130 roof, and the exact toilet room size, are estimates.
- Underfloor equipment is the kit's standard layout for each car type, not the real E131-800 layout.
- Wheelchair spaces are not modelled.

Sources: the user's references (a model set box photo, two photos of the train, a model set head-on and side view of KuHa E130-801, a model cab close-up, a JR East press photo and a head-on photo); the E131-0 side and front drawing (for the body layout and the outline); JR East Sendai press release of 23 December 2024 (4-car sets, 2.95 m body, seat colours); Wikipedia, "E131 series" (body sizes); 4gousya.net and jreastseries600.hatenablog.com (formation N1 and car order); e233-3000tokaidoline.blogspot.com and jreastseries600.hatenablog.com (toilet in the KuMoHa E131); modelernahibi.blog.jp (which side the toilet is on); 4gousya.net forum and a model review on ameblo.jp (pantographs on the MoHa E130 and the KuMoHa E131).
