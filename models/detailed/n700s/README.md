# N700S, 16-car low poly set for JP Trains

A 16-car JR Central N700S (Tokaido J set) in white with Tokaido blue lines, in the same simplified low poly style as the earlier sets: flat colour panels, see-through windows, a basic lit interior (floor, lit ceiling, seat blocks) and blocky running gear, with the details that make the train recognisable kept in.

Kept details: the 10.7 m Dual Supreme Wing nose with its two side wings and the raised cockpit canopy between them, the sharp edges along both sides of the nose (new on the N700S), the rounded tip, the one-piece canopy windscreen, the larger lens-shaped headlamps that come to a point at the front, each with two lamps inside (lit on car 1, tail lamps on car 16), the thick blue line that carries on past both doors and narrows to a point under the windscreen (the "S" of Supreme), the thin line below it ending at the front passenger door, the grey lower hull that runs the whole length of every car, nose included, flush with the white body above it, the crew door and front passenger door in the tapering part of the nose, the flush plug doors, the 3+2 ordinary and 2+2 Green seating, the pantographs with their roof fairings on cars 5 and 12, and round wheels on 1,435 mm gauge.

## Doors (15 December)

Every passenger door now opens, and a script can open and close the doors on either side. Crew doors in the cabs are left shut and stay part of the body. Shut, every car looks exactly as it did before: the same surfaces in the same places and colours.

### How the doors are built

- Each door leaf is its own node, a child of the car's root node, with its own mesh. The node's translation is the leaf's pivot, at the centre of the leaf when shut. Move the node and the whole leaf moves.
- Names: `door_L1a`, `door_L1b`, `door_R2` and so on. L or R is the side, the number counts the doorways along that side from the x = 0 end of the car, and a and b are the two leaves of a double door (a is the one nearer x = 0). A single leaf has no letter.
- Sides: left and right are as seen looking towards the x = 0 end of the car. In the glTF file that makes +Z the left side and -Z the right side (Y is up and the car runs along +X). In formation.json a car with `"flip": true` is turned round in the train, so on that car the train's left is the car's right.
- Each leaf node carries `extras.door`: `side` ("left" or "right"), `number`, `leaf` ("a", "b" or empty) and `openOffset`, the move from shut to fully open in metres along the glTF axes.
- The car's root node carries `extras.doors`: the leaf names for each doorway on each side, the clip names and the timings.

### Clips

Every car has six animation clips that move only the door leaves:

| Clip | What it does |
|---|---|
| `doors_open_left`, `doors_open_right`, `doors_open_both` | open the doors on that side, 2.0 seconds |
| `doors_close_left`, `doors_close_right`, `doors_close_both` | shut them again, 2.5 seconds |

Each clip is a translation track per leaf with eased keys (slow start, slow finish), so it plays as it is with linear interpolation. Play an open clip and hold its last frame to keep the doors open, then play the matching close clip. The close clips start from fully open.

### Scripting

- With the clips: in three.js, for example, `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "doors_open_left"))` with `clampWhenFinished = true` and `setLoop(THREE.LoopOnce)`; other glTF engines load the clips under the same names.
- Without the clips: set each leaf node's position to its shut position plus `openOffset` times a value from 0 (shut) to 1 (open). The shut position is the node's translation in the file.
- To open the doors on the platform side of a train, pick left or right for each car from the platform side and swap it on cars with `"flip": true`.

### This set

- The N700S has plug doors. Each leaf first steps 0.06 m into the car (the first quarter of the clip), then slides 0.76 m along the inside of the wall (1.0 m for the wide doors by the wheelchair spaces on car 7 and car 11). This is a simplified version of the real door's movement. `openOffset` holds only the end position, so a script that moves the node straight there skips the step in; the clips have the full path.
- Doors a side: one on the cab cars (car 1 and car 16, at the end away from the nose), one on each Green car (cars 8 to 10), three on car 7 and car 11, two on the other cars. Each leaf slides the way that keeps it clear of the windows and the car end.
- Behind each pair of doors there is now a plain vestibule (floor, flat ceiling and end panels) and the door opening has reveals, a header and a step, so you see an inside through an open door. These are hidden while the doors are shut.
- The doors are cut out of the side wall, so the wall is now split into pieces between the doors. It looks the same shut.

### Not checked

- I don't know how Subway Builder 2 loads trains or whether it plays glTF animation clips. The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them, but I haven't tried them in the game.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/n700s/` (`python n700s_lowpoly.py <out dir>`).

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
- Logos (including the N700S logo), car numbers and destination displays are not modelled, as with the earlier sets.
- The reference images are not included in this repo, so the overlay tools need them supplied under the paths named in each script to run again.

## Gauge correction (13 December)

The wheels were set with their inside faces on the rail gauge line (1,435 mm apart), so the flanges would have sat on top of the rails. They now sit at the standard 1,360 mm back to back and are 125 mm wide (inside faces 0.680 m and outside faces 0.805 m from the centre line), so the treads run on 1,435 mm gauge track. Nothing else changed; triangle counts are the same.

## Nose reshape (14 December)

The cab canopy now stands out from the nose as its own raised pod, as on the real N700S, instead of blending smoothly into the wings. Only the two cab cars (car 1 and car 16) changed; the other 14 cars are rebuilt but identical.

- The canopy points of the nose sections were redrawn from 0.8 m to 8.9 m, and new sections were added at 2.2 m, 3.4 m, 4.2 m, 5.4 m and 7.0 m so the pod's front has enough detail to read.
- The top line was refitted to the Kamome side photo overlay: it is now 0.04 m to 0.07 m lower than before from the tip to about 3.7 m, then climbs more steeply from 3.8 m to 4.2 m and sits up to about 0.09 m higher between 4.0 m and 6.0 m. That steeper step is the front of the canopy.
- The valleys between the canopy and the wing edges are deeper and run further back, so the pod is clearly separated from the wings in the front and three-quarter views.
- The windscreen, headlamps, blue lines and door outlines are unchanged in position and follow the new surface.
- Triangle count: 55,430 for the full set (was 55,158).

Building note: this build was made without `mapbox_earcut` installed, using a small local ear-clipping stand-in with hole bridging. The intermediate cars came out identical to the 13 December files; the cab's white body differs by 20 triangles from a build with the real library. A rebuild with `mapbox_earcut` installed, as the kit expects, will give the library's own triangulation.

Sources for this change: your five N700S reference pictures (14 December), weighted towards the JR Central N700A and N700S comparison sheet and the real photos; and the overlays already in this folder from the Wikimedia Commons photos (N700S-8000 side at Kamome, N700S front at Kyoto, N700S-J1 front).

## Sharper nose (14 December, second change)

The low nose now narrows towards the tip in plan view, instead of staying close to body width almost to the end, and its side edges are crisper. The raised cab pod from the first 14 December change is kept.

- Plan width: 1.34 m at 0.25 m behind the tip (was 1.92 m), 2.06 m at 0.8 m (was 2.58 m) and 2.62 m at 1.6 m (was 2.94 m). From 3.4 m back it is unchanged. The rounded tip cap is narrower too.
- The wing side between its widest point and the wing edge is now a near-flat face, so there is a clear edge line along each side from behind the headlamps to the tip. The wing edge crease was also raised a little.
- Heights and the side outline are unchanged, so the side photo fit still holds.
- Triangle count: 55,438 for the full set.

Sources for this change: your request for a horizontally sharper nose, checked against the three-quarter photo at Kyoto (Wikimedia Commons) in `overlay_three_quarter_kyoto.png`.

## Feature lines from the head-on photo (14 December, third change)

The nose now follows the lines drawn on your head-on photo of an N700S at the platform. Seen from the front, every line on the low nose runs down and inwards towards the lower centre:

- Centre line: the top of the nose is a shallow ridge from the tip back to the windscreen.
- Cab pod edges: the valleys either side of the pod are shallower ahead of the windscreen, so the pod's sides read as crease lines running down towards the centre. The raised pod around the windscreen is unchanged.
- Upper wing edges: the crease from the roof shoulder is drawn in towards the centre ahead of 3.4 m, so it sweeps down to meet the other lines near the tip.
- Lower wing edges: a second crease below it, from the body side down to the tip, with the face below it turned more to the side.
- Headlamps: moved down onto the face below the lower wing edge, as on the photo, and kept as a long narrow lens.

The narrower tip and the heights from the earlier changes are kept, so the side outline is the same.

Sources for this change: your two head-on photos of an N700S at the platform (one marked with the feature lines), 14 December.

## Refit to the N700 references (14 December, fourth change)

The nose and cab were checked against the N700-7000 front and side drawing by overlaying the model's outline on it at the same scale (83.5 px per metre, rail top and nose tip lined up). Fit is the share of the outline area the model and drawing have in common.

| | Side (first 9.3 m) | Front |
|---|---|---|
| Before (photo feature lines) | 85.5% | 93.7% |
| After | 87.1% | 93.7% |

What changed:

- Top line follows the drawing from the tip back to 9.2 m, with no step at the front of the cab canopy.
- Windscreen now runs 3.9 to 6.0 m from the tip, about 2.4 to 3.0 m high, as in the drawing. Before it ran 3.6 to 7.3 m and reached the roof.
- The canopy dips on either side of the windscreen are deeper (strongest beside the glass), to match the top-down view and the 3dexport previews.
- Lamps sit 0.7 to 1.5 m from the tip at about 1.3 m height, near the outer edge of the front, as in the drawing.
- The narrower tip and the creases from the head-on photo were taken out. None of the N700 references show them: the nose is broad and smooth.

Where the N700 references differ from the N700S:

- Lamps: the N700 has a long thin slot; the N700S has a larger lens with two round lamps. The model keeps the N700S lens and lamps, placed and sized to the drawing's slot.
- The drawing is the N700-7000 (Kyushu). Earlier fits used the N700S-8000 Kamome photo, so small differences in nose detail between the two are not settled here.

Sources: the N700-7000 front and side drawing, the Hum3D wireframe, the full-set wireframe render, the white N700 render and the top-down nose view (all supplied by the user); the 3dexport "Shinkansen N700" previews (BehrBros, 2011); the FlatPyramid N700 previews.

## V creases on the nose (14 December, fifth change)

Reshaped from the user's red lines on the reference comparison, the Series N700 side and plan drawing and the wireframe render of a full N700 set.

- The two nose creases now start wide on the cab shoulders (about 1.5 m out from the centre line at 8.7 m) and close in a V towards the tip, ending just inside the lamps (about 0.2 m out at the tip). Before, they ran almost parallel the full length of the nose.
- From the side and at three-quarter view they fall in an S: level along the cab shoulder, steeply down beside the windscreen, then flattening towards the low nose.
- Inside the V is a raised spine, which becomes the canopy pod with its dips behind 3.4 m. Outside it the wing face drops away to the lower side line, which runs back below the shoulder crease.
- The crease is set as a ridge with a real edge in the flat shading, instead of blending into one rounded surface.
- The lamp lenses are now placed by height on the nose, so they keep the drawing's position (0.7 to 1.5 m behind the tip, 1.23 to 1.43 m high) on the reshaped faces.
- The top line, windscreen and outline are unchanged: fit on the N700-7000 drawing is still 87.1% side and 93.7% front.

Sources: the user's red lines on refs_vs_model.png, the Series N700 side and plan drawing and the N700 wireframe render (supplied by the user), with the earlier N700 references.

## Cab stands proud again, shorter stripe (14 December, sixth change)

- The cab had started to look sunk into the nose: the faces outside the V creases stood as high as the canopy, with a deep trough between them. The creases beside the cab are now set well below the canopy (up to 0.5 m below the centre line at 6 m), the trough is a shallow valley just inside each crease, and the faces outside fall away below the cab, as on the references. The V and S crease paths, the windscreen, the lamps and the top line are unchanged.
- The thick blue line now narrows to a point 5.8 m behind the tip, under the back of the windscreen, as on the Series N700 side drawing. Before, it ran on to 3.3 m. The thin line still stops at the front passenger door.
- Fit on the N700-7000 drawing is unchanged: 87.1% side, 93.7% front.

Sources: the user's close-up of the cab, the Series N700 side and plan drawing, with the earlier N700 references.

## Upper side and wing (14 December, seventh change)

Reshaped from the user's hatched regions on the three-quarter N700 render. The nose side is now two surfaces instead of one.

- Upper side: the roof shoulder stays at full height along the body and the back of the cab car. Its top edge falls in an S beside the cab, from the roof shoulder at about 9 m to stripe height at about 6.5 m. Its lower edge is the stripe line.
- Wing: a separate long convex surface below it. Its top crease leaves the side wall at stripe height (about 1.94 m) behind the cab, runs forward over the lamps (about 1.47 m high, 1.0 m behind the tip) and wraps round the tip. It sits below and in front of the upper surfaces, so the cab still stands proud.
- The thick blue line runs just under the wing crease and still ends 5.8 m behind the tip. Behind 8.6 m the lines are drawn straight on the side wall, which removes small kinks where the nose blends into the body.
- The windscreen, lamps, top line and raised cab are unchanged. Fit on the N700-7000 drawing: 91.5% side (87.1% before), 93.7% front.

Sources: the user's hatched regions on the 3dexport three-quarter render, with the earlier N700 references.

## Nose shell and wine glass (14 December, eighth change)

The nose is now built as two parts, following the breakdown drawn on the top-down reference:

- **Lower shell:** one arched U, full width at the tip and rising up both sides to about cab level. In plan it reads as a single teardrop, narrow beside the cab and widening to full width at the tip.
- **Wine glass:** a cup round the cab and canopy (full roof width at the back) that narrows to a stem down the centre line to the tip. Its edge runs from 1.48 m off the centre line at the cab to 0.25 m at the tip, and it stands 0.04 m to 0.17 m proud of the shell.
- **Cross sections:** the shell between the grey line and the glass edge is a curved arc, so the side is curved both ways instead of flat panels.
- **Notch removed:** the separate upper side surface and its S top edge from the seventh change are gone, and with them the dent beside the cab.

Kept from earlier: the measured windscreen, lamps, top line, the raised cab and the blue stripe ending 5.8 m behind the tip.

Fit against the Series N700 drawing: side 91.4% (was 91.5%), front 93.7% (unchanged).

Sources: the user's marked images and nose breakdown (14 December); the 3dexport Shinkansen N700 render; the N700 top-down reference; the Series N700 side and plan drawing.

## Wireframe refit (14 December, ninth change)

Reworked against the two wireframe references (the Hum3D low front view and the three-quarter set wireframe):

- **Tip:** a wide, flat, rounded bill sitting lower (centre 0.86 m above the rail, 0.84 m wide at the very front), and the glass grows smoothly out of the tip, so the crumpled faces at the end are gone.
- **Lower bulge:** a fat rounded shoulder at lamp height. Its crest runs back from the lamps, rising gently to just above the blue line, and merges into the side wall behind the cab.
- **Skirt:** the grey on the nose is now a thin dark band about 0.10 m above the bottom edge, rising to the body's grey line by 7 m.
- **Glass edge:** a soft rounded lip instead of a step, which had read as a dark groove.
- **Taper:** the glass fades into the body over the whole stretch from 8.7 m to the end of the nose, so the upper body narrows from the front door instead of pinching in near the cab. The door outlines follow the taper.
- **Surface:** sections are joined with smooth curves, stations are every 0.2 m along most of the nose, and each cell is split across the section, so the faces are finer and more even.

Nose length and windscreen: the drawing's windscreen (3.9 to 6.0 m) already starts about halfway between the tip and the crew door, which matches both wireframes, so it is unchanged. The lamp position and the 5.8 m stripe end are also unchanged.

Fit against the Series N700 drawing: side 92.5% (was 91.4%), front 93.7% (unchanged).

Sources: the user's Hum3D wireframe and N700 set wireframe images (14 December); the Series N700 side and plan drawing; the N700 top-down reference; the 3dexport Shinkansen N700 render.

## Smooth feature lines and level hull (14 December, tenth change)

- **Roof shoulder edge:** one smooth curve. It runs level from the cab door and falls in a single S down the side of the nose, keeping the canopy standing above it.
- **Wing crease:** starts at the door at the height of the body's own line, so there is no step there, arches over the lamp and runs down to the tip below and outside the shoulder edge. The two lines stay apart as a band.
- **Tip:** a rounded end in both plan and side view. The front is filled with strips across it, with no fan of faces from one point, and the corners of the last metre of sections are smoothed.
- **White/grey line:** level at 0.73 m all the way to the tip, with the hull below it straight until it lifts just under the tip.
- **Method from the Gemini spec:** one cross section function along the nose, the same 13 points on every station so every face between stations is a quad, dense stations through the nose and a quad cap at the tip. Its measurements were not used, because they disagree with the drawing (its windscreen sits about 6.2 to 8.4 m from the tip, against 3.9 to 6.0 m measured) and give no source.
- **Kept:** the measured windscreen, lamps, top line height and the 5.8 m stripe end.
- **Fit to the Series N700 drawing:** side 92.4%, front 93.7%.

Images: `hum3d_vs_model_wireframe.png`, `set_vs_model_wireframe.png`, `photo_angle_vs_model.png`, `overlay_n700_drawing.png`, `cab_closeup_v10.png`, and the views in `showcase/`.

Sources: your marked Hum3D and set wireframe comparisons and N700S photo; the Hum3D N700 wireframe; the N700 set wireframe render; the Series N700 side and plan drawing; the top-down reference; the 3dexport N700 render; the Gemini geometry spec you pasted (method only).

## Creases round the cab (14 December, eleventh change)

- **Roof shoulder line:** level along the roof, then a steep drop just behind the cab, then a long gentle line forward along the nose to the tip.
- **Cheek face:** below that drop, beside and behind the cab, the side is a vertical face, so the roof edge is a sharp crease and the cab stands on a raised pod.
- **Wing band:** from where the drop ends, the shoulder line and the outer wing edge run forward to the tip with a band between them that is hollow across its width. The outer wing edge runs at stripe height along the side and passes under the lamp at the front, as in the close-up wireframe, so the lamp now sits inside the band.
- **Kept:** the level grey hull at 0.73 m, the rounded tip, the measured windscreen, lamps, top line and the 5.8 m stripe end.
- **Fit to the Series N700 drawing:** side 92.4%, front 93.7%.

Images: `cab_creases_vs_reference.png`, `set_vs_model_wireframe.png`, `hum3d_vs_model_wireframe.png`, `photo_angle_vs_model.png`, `overlay_n700_drawing.png`, and the views in `showcase/`.

Sources: your marked cab close-up, set wireframe and close-up wireframe; the Hum3D N700 wireframe; the N700 set wireframe render; the Series N700 side and plan drawing; the N700S photo.

## Softer cab, flat crew door side and a boxier nose (14 December, twelfth change)

- **Softer creases:** the roof edge and the corner of the nose are rounded off, so they read as changes of surface rather than sharp edges. The cab still stands on its pod.
- **Crew door:** the side is a flat, vertical wall through the crew door (8.0 m from the tip) up to about 2.9 m, just above the top of the door. The drop beside the cab now starts ahead of the door, between about 7.6 m and 5.8 m.
- **Boxier nose:** each section along the nose is a rounded box: a vertical side up to the corner, a rounded corner where the lamps sit, and a broad, gently crowned top across the hood and wings. The tip keeps that shape and ends as a wide rounded rectangle, still with no single point.
- **Kept:** the level grey hull at 0.73 m, the measured windscreen, lamps, top line and the 5.8 m stripe end.
- **Fit to the Series N700 drawing:** side 92.3%, front 93.9%.

Images: `photo_angle_vs_model.png`, `cab_softened_and_front.png`, `set_vs_model_wireframe.png`, `hum3d_vs_model_wireframe.png`, `overlay_n700_drawing.png`, and the views in `showcase/`.

Sources: your three-quarter N700S photo; your marked set wireframe and Hum3D comparison; the Series N700 side and plan drawing.

## Final touches from the close-up wireframe (14 December, thirteenth change)

- **Cheek:** the face below the roof shoulder is now a narrow, steep band. Its lower edge starts just ahead of the crew door at about mid-height, runs forward almost level and closes on the shoulder line near the tip.
- **Wing flank:** below the cheek the flank is fuller and rounded, curving out and down to the lower line under the lamp, so the lamp sits within the flank.
- **Windscreen pod and hood:** the groove round the pod is a little deeper, so the pod edge stands out more, and the hood ahead of it has a soft central ridge running to the tip.
- **Tip:** the end is a slightly smaller rounded oval, still wide and with no single point.
- **Kept:** grey hull level at 0.73 m, the rectangular front profile, soft edges, the flat crew-door side, the windscreen, lamps and the 5.8 m stripe end.
- **Fit to the drawing:** side 92.4%, front 93.9% (was 92.3% and 93.9%).
- **Comparison:** final_touches_vs_reference.png shows the marked and clean reference beside the model at a matched camera, shaded and as a wireframe.

Sources: the user's marked and clean close-up set wireframe; the three-quarter N700S photo; the Series N700 side and plan drawing.

## Rounder, slightly sharper tip (14 December, fourteenth change)

- **Tip:** the small flat oval at the very end is gone. Over the last 0.55 m the nose now rounds smoothly into a narrower end, following the drawing outline in side and plan view. It still ends in a small rounded end made of four-sided faces, not a single point.
- **Nothing else changed.**
- **Fit to the drawing:** side 92.4%, front 93.9% (unchanged as a percentage; the tip outline now sits on the drawing line).
- **Comparison:** tip_vs_reference.png.
- **Showcase:** the E233-3000 and E235-1000 sets are now turned end for end, so their Green cars are 4th and 5th from the front (they were 11th and 12th).

Sources: the Series N700 side and plan drawing; the user's close-up set wireframe.
