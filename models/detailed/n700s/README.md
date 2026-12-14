# N700S, 16-car low poly set for JP Trains

A 16-car JR Central N700S (Tokaido J set) in white with Tokaido blue lines, in the same simplified low poly style as the earlier sets: flat colour panels, see-through windows, a basic lit interior (floor, lit ceiling, seat blocks) and blocky running gear, with the details that make the train recognisable kept in.

Kept details: the 10.7 m Dual Supreme Wing nose with its two side wings and the raised cockpit canopy between them, the sharp edges along both sides of the nose (new on the N700S), the rounded tip, the one-piece canopy windscreen, the larger lens-shaped headlamps that come to a point at the front, each with two lamps inside (lit on car 1, tail lamps on car 16), the thick blue line that carries on past both doors and narrows to a point under the windscreen (the "S" of Supreme), the thin line below it ending at the front passenger door, the grey lower hull that runs the whole length of every car, nose included, flush with the white body above it, the crew door and front passenger door in the tapering part of the nose, the flush plug doors, the 3+2 ordinary and 2+2 Green seating, the pantographs with their roof fairings on cars 5 and 12, and round wheels on 1,435 mm gauge.

## Files

- `n700s_lowpoly_glb.zip`: one .glb per car plus `formation.json`, laid out like the earlier sets.
- `generators.zip`: `n700s_lowpoly.py`, the shared `lowpoly_kit.py`, `n700_layout16.json` (window and door positions taken from the 16-car drawing), and the tools used for the overlays and renders.
- `overlay_*.png`: the model's outline laid over each reference (red is the model, green the reference).
- `cab_vs_references.png`: the FlatPyramid wireframe preview, the Z19 and J1 front photos, the N700S CG and the FlatPyramid three-quarter preview, each next to or above the model, for the cab.
- `lower_hull_vs_kamome.png`: the Kamome side photo above the model rendered at the same scale, for the grey line and the skirt.
- `layout_vs_16car_drawing.png`: each intermediate car's drawing row above a side render of the model car.
- `photo_comparison_1.png` and `photo_comparison_2.png`: two reference photos next to the model rendered with the camera fitted to each photo.
- `set_full.png`, `set_front.png`, `car*.png` and `cab_closeup.png`: renders of the full set, the cab cars, a pantograph car, a Green car and both interiors.

## Formation

The J set as it runs on the Tokaido Shinkansen. Car 1 (Hakata end) leads with its headlamps on. Car 16 (Tokyo end) is turned round (`flip: true`) with its tail lamps on. The intermediate cars are built the way round they appear in the drawing, so none of them is flipped.

| Car | Type | File | Windows a side | Triangles |
|---|---|---|---|---|
| 1 | 743 (Tc), cab | car01_743 | 13 | 3,985 |
| 2 | 747 | car02_747 | 20 | 3,608 |
| 3 | 746-500, toilets | car03_746_500 | 18 | 3,300 |
| 4 | 745 | car04_745 | 20 | 3,608 |
| 5 | 745-300, pantograph, toilets | car05_745_300 | 18 | 3,488 |
| 6 | 746 | car06_746 | 20 | 3,608 |
| 7 | 747-400, wide door, toilets | car07_747_400 | 15 | 3,012 |
| 8 | 735, Green | car08_735 | 18 | 3,276 |
| 9 | 736, Green, toilets | car09_736 | 16 | 3,088 |
| 10 | 737, Green | car10_737 | 18 | 3,276 |
| 11 | 746-700, wide door, toilets | car11_746_700 | 13 | 2,764 |
| 12 | 745-600, pantograph | car12_745_600 | 20 | 3,736 |
| 13 | 745-500, toilets | car13_745_500 | 18 | 3,360 |
| 14 | 746-200 | car14_746_200 | 20 | 3,608 |
| 15 | 747-500, toilets | car15_747_500 | 17 | 3,176 |
| 16 | 744 (T'c), cab | car16_744 | 13 | 4,265 |

Total: 55,158 triangles. Window counts include the small windows at the car ends.

`formation.json` has a `length` field on each car: cab cars are 27.35 m and intermediate cars are 25.00 m, coupler to coupler. If the mod only reads `file`, `flip` and `gap`, the extra field can be ignored.

## Units and axes

Metres, Y up, one mesh with one primitive per material, flat shaded. Cab cars have the tip of the nose at x = 0, with the body running to x = 27.10 and the rear coupler face at 27.35. Intermediate cars run from x = 0 to 25.00, coupler to coupler, with the body from 0.25 to 24.75. Rail top is at height 0.

## Car layouts

The windows, doors and pantograph positions on cars 2 to 15 come from the 16-car side drawing you supplied (K.Y.Chung, CC BY-NC-ND 4.0), measured at 45.76 px per metre. Every intermediate car now has its own layout: the number and spacing of windows, the doors at one or both ends, the wide accessible doors on cars 7 and 11, the extra door on car 11, the single door on each Green car, and the toilet ends where the windows stop. The pantographs sit about 6.7 m from the outer end of cars 5 and 12, under a roof fairing about 6.4 m long. `layout_vs_16car_drawing.png` shows each car under its drawing row; the doors and windows line up on all 14 cars.

The cab cars were checked against the same drawing (crew door 8.11 m, front passenger door 9.07 m, rear door 24.13 m from the nose) and already matched within 0.1 m, so they were left as they were.

The drawing is of the N700. The N700S keeps the same seat count (1,323) and the same door positions, but I could not confirm whether every window of the N700S lines up with the N700 drawing, so small differences car by car are possible.

## How it matches the references

The figure on each overlay is the share of the outline that the reference and the model have in common, in the area right of the yellow line. All overlays use the true size of the model; where a camera was fitted, it was fitted to the outline, with the model left unchanged.

N700S references, which the shape follows:

- Side, over a square-on photo of N700S-8000 car 722-8102 (Kamome, same nose), at 112.4 px per metre: 96.7%
- Front, over a telephoto photo of J1: 96.4%
- Three-quarter, over a platform photo at Kyoto: 96.4%
- Three-quarter, over the N700S CG you supplied, with a camera fitted first to landmarks and then to the outline: 92.2%. The CG is a rendering with a wide lens, so part of the gap is the fitted camera.

N700 and N700A references, used for proportions only:

- Side, over the N700A press photo (nose close-up), at one scale for both directions: 96.6%
- Side, over the N700A press photo (full car, mirrored so the nose is on the right): 94.5%
- Front, over the N700 Z19 photo: 92.0%
- Three-quarter, over the FlatPyramid N700 preview render (mirrored): 92.6%

The gaps on these four are where the N700 nose differs from the N700S: the N700 and N700A nose drops lower in profile between the windscreen and the tip, and from the front its lower half bulges out wider below the headlamps. The N700S photos and the JR Central design sheet show neither, so the model keeps the N700S shape. The N700A press photo also fits best when stretched about 18% across compared with up, which suggests the press image is not to scale; the 96.6% is at one scale for both directions.

## Changes in this version

Cab (from the FlatPyramid N700 previews, mainly the three wireframe renders, which show the surface lines of the nose):

- The cab canopy is a raised pod between the two wings, with steep sides and a rounded top. Seen from above it is a teardrop: the valleys either side curve inwards as they come forward, from about 1.1 to 1.2 m off the centre line beside the windscreen to about 0.6 m at 1.6 m from the tip and 0.4 m at 0.8 m, ending just inside the headlamps, as on the FlatPyramid wireframe.
- The valleys between the pod and the wings are deep, as in the wireframes: about 0.3 m below the wing shoulder at 3 m from the tip and about 0.4 m at 4.6 to 6.2 m. As on the FlatPyramid model, they carry on back along the roof past the windscreen and fade out at about 8.9 m, just behind the crew door.
- The windscreen sits on the front and top of the pod, from 3.6 m to 7.3 m from the tip, as long as on the Kamome side photo, and about 0.7 m either side of the centre line. From the front it has a rounded bottom edge and straight sides.
- The centre line of the canopy and the outer edge of the wings were not moved, so the side and front outlines, and the overlay figures, are the same as before within half a point, apart from the full N700A side, which dropped from 95.1% to 94.5% because the narrower pod near the tip shows less above the wing line.
- `cab_vs_references.png` shows the FlatPyramid wireframe from above the nose next to the model from a similar camera, and the Z19, J1, N700S CG and FlatPyramid views each above the model.
- What the previews leave unclear: they are 488 by 366 pixels at most, with no straight side, front or top view, so the pod width and valley depth are read off perspective views rather than measured. The FlatPyramid model is an N700, so its windscreen and lamps were not copied; the N700S photos were followed for those.

Lower hull:

- The whole undercarriage is grey along every car, the nose included, below a line 0.73 m above the rail (rising to about 0.78 m at the tip), measured on the Kamome N700S-8000 side photo. The white body stops at that line.
- The skirt below it is flush with the body side and runs down to 0.20 m above the rail on every car. It is closed underneath between the bogies and stops 0.32 m above the rail over each bogie, so the wheels show below it.
- The nose skirt now runs on to the end of the nose at 10.7 m and blends into the body skirt there with the same section, instead of stepping up and in at 9.6 m. The bottom of the nose rises smoothly from 0.11 m at 4.6 m to 0.20 m at 10.7 m.
- The lower side of the body is now one straight face from the grey line up to the windows' wall at 1.50 m.

From the JR Central N700S design sheet:

- Sharp edges along both sides of the nose (エッジを立てた形状), from just behind the tip back to 4.9 m, deepest at about 1.6 m.
- Headlamps about 20% larger, lens-shaped and pointed at the front, sitting on the nose edge, with two round lamps inside each one.
- The thick blue line carried on over both doors and narrowed to a point under the windscreen at 3.3 m from the tip, the "S" of Supreme. The thin line now stops at the front passenger door.

From the 16-car drawing: the window and door layout of every intermediate car, the wide doors on cars 7 and 11, and the pantograph positions and fairings.

From the FlatPyramid N700 previews: the overall proportions of the nose, the canopy and the pantograph fairing were compared. Where the previews show N700 features (the smaller oval headlamps, the rounded nose sides without edges and the blue line ending before the doors), the N700S design sheet was followed instead. The FlatPyramid model itself was not bought or downloaded; only the preview images on the listing page were looked at.

## The nose

The nose is built from 21 cross-sections, each a smooth half-section of 13 points, mirrored. Up to 4.6 m it is the low nose, which widens from the rounded tip into the two wings with the canopy rising between them; from 4.9 m the sections blend into the body section, which is reached at 10.7 m. The nose edge is a crease pushed outwards along one line of points on six of the low-nose sections. The windscreen, headlamps, blue lines and door outlines are laid on this surface as thin panels that follow its facets.

Positions along the nose: windscreen 3.6 m to 7.3 m, headlamp lens 0.36 m to 1.16 m, crew door centre 8.00 m, front passenger door centre 9.05 m, first window 10.6 m. Windows 2.05 m to 2.57 m above the rail, doors 1.20 m to 3.15 m, door windows 2.38 m to 2.99 m.

## Sources

- Your references: the six photos and illustrations of the N700, N700A and N700S, the N700S CG, the 16-car N700 side drawing by K.Y.Chung (CC BY-NC-ND 4.0), the JR Central N700S nose design sheet, and the FlatPyramid listing "Shinkansen N700" (preview renders only, including its three wireframe renders).
- JR Central N700S page, railway.jr-central.co.jp/train/shinkansen/n700s/: cab cars 27,350 mm, intermediate cars 25,000 mm, width 3,360 mm, height 3,600 mm, nose 10.7 m, 16 cars, 1,323 seats.
- JR Rolling Stock, jrrollingstock.travel.coocan.jp, and English and Japanese Wikipedia (N700S): the J set formation and car types, bogie centres 17,500 mm, wheelbase 2,500 mm, wheels 860 mm, seat pitch 1,040 mm ordinary and 1,160 mm Green.
- Wikimedia Commons photos: N700S 722-8102 front-side (side overlay), JR Central N700S front at Kyoto, 2018-07-27 (three-quarter overlay), N700S-J1 (front overlay), N700S J0 at Tokyo Station, N700S at Kikugawa (door and window heights), N700S-8000 721-8001 (2022-09-17).

## Assumptions and things left out

- The cab interior is not modelled; the windscreen is opaque dark glass and a dark bulkhead closes the saloon behind the crew area.
- The intermediate car layouts follow the N700 drawing, as above.
- Seat rows are set to fill the saloon between the first and last main windows, so a car may differ by a row from the real one.
- The pantograph fairing is a simple four-sided shield; its length is taken from the drawing.
- The side photo is of the Kamome N700S-8000, which shares the nose with the Tokaido cars but has a different livery; only its outline, windscreen, lamps, doors and windows were used.
- The bogies are simple blocks. The skirt is one flat grey colour; the panel joints, vents and the equipment box seen on the real skirt are not modelled.
- Logos (including the N700S logo), car numbers, destination displays and small stickers are not modelled, as with the earlier sets.
- The reference images are not included in `generators.zip`, so the overlay tools need them supplied under the paths named in each script to run again.

## Gauge correction (13 December)

The wheels were set with their inside faces on the rail gauge line (1,435 mm apart), so the flanges would have sat on top of the rails. They now sit at the standard 1,360 mm back to back and are 125 mm wide (inside faces 0.680 m and outside faces 0.805 m from the centre line), so the treads run on 1,435 mm gauge track. Nothing else changed; triangle counts are the same.

## Nose rework (14 December)

The cab car's nose has been rebuilt against the Series N700 side and plan drawing, wireframe renders of the N700 and N700S, and photos of the N700S. This replaces the nose described in "The nose" above; the intermediate cars are unchanged.

- **Cross sections:** every section along the nose has the same number of points, so the nose is all four-sided faces between stations, with dense stations through the nose.
- **Front profile:** seen from the front the nose is a rounded box, with near-vertical sides, a broad top and modest rounded corners.
- **Cab:** the windscreen sits in a raised pod whose edge wraps round the windscreen and ends in a lip ahead of it. A soft central ridge runs from the pod along the hood to the tip.
- **Cheek and wing flank:** below the roof shoulder is a narrow, steep cheek band. It starts just ahead of the crew door and closes on the shoulder line near the tip. Below it, a full rounded flank holds the lamp.
- **Crew door:** the body side stays flat and vertical through the crew door; the nose shaping starts ahead of it.
- **Lower hull:** the white and grey boundary runs level at 0.73 m above the rail all the way to the tip.
- **Blue stripe:** it ends 5.8 m behind the tip.
- **Tip:** the last 0.55 m rounds smoothly into a narrow rounded end made of four-sided faces, with no single point.
- **Fit to the drawing:** side outline 92.4%, front outline 93.9%. `generators/detailed/n700s/tools/n7_drawing_overlay.py` draws the overlay; the drawing itself is not included.

Sources: the Series N700 side and plan drawing; the Hum3D N700 wireframe and an N700 set wireframe render; photos of the N700S.
