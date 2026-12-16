# JR East E259 series "Narita Express" (N'EX), low poly, 12 cars (6+6)

A simplified low poly E259 in the current N'EX livery (white body, black window band, red roof shoulders, grey roof, black nose panel and dark cab top), built as two 6-car units coupled cab to cab, as the 12-car Narita Express runs. Same style as the other JP Trains low poly sets: flat colour panels, see-through windows, a basic interior with seats, blocky bogies and underfloor equipment. Every passenger door leaf is its own node and can be opened by script; crew doors are painted on and stay shut.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e259/` (`python e259_lowpoly.py <out dir>`).

## Formation

Car 12 leads towards Narita Airport. Unit cars from the Tokyo end are 1 KuHa E258, 2 MoHa E258, 3 MoHa E259, 4 MoHa E258-500, 5 MoHa E259-500, 6 KuRo E259; the second unit is the same, numbered 7 to 12.

| Car | Type | Length | Flip | Doors (leaves) | Triangles |
|---|---|---|---|---|---|
| 12 | KuRo E259, Green car, cab leading, headlamps on | 21.25 m | no | 1 a side (2) | 18,637 |
| 11 | MoHa E259-500, two pantographs (rear one lowered) | 20.5 m | no | 2 a side (4) | 5,300 |
| 10 | MoHa E258-500 | 20.5 m | no | 4 | 5,194 |
| 9 | MoHa E259, one pantograph | 20.5 m | no | 4 | 5,332 |
| 8 | MoHa E258 | 20.5 m | no | 4 | 5,214 |
| 7 | KuHa E258, cab coupled to car 6, lamps off | 21.25 m | yes | 4 | 18,970 |
| 6 | KuRo E259, cab coupled to car 7, lamps off (0.5 m gap before it) | 21.25 m | no | 2 | 18,667 |
| 5 to 2 | as cars 11 to 8 | 20.5 m | no | 4 each | as above |
| 1 | KuHa E258, tail lamps on | 21.25 m | yes | 4 | 18,971 |

Whole set: about 117,200 triangles. The cab cars carry most of it, from the finer mesh on the nose and the branding and headlights laid on it.

## Units and axes

Metres, glTF Y up. Each car runs along +X. Cab cars have the cab face at x = 0 (coupler head 0.25 m ahead of it) and end at 21.25 m; intermediate cars run 0 to 20.5 m coupler to coupler. A car marked flip is turned round (x becomes length minus x, and the sides swap). Gauge 1,067 mm, rail at y = 0.

## Doors

Each passenger door leaf is a child node of the car's root node, with its own small mesh, pivot at the centre of the leaf. The scheme matches the one now used on the other JP Trains sets:

- Names `door_L1`, `door_R1`, `door_L2` and so on (single-leaf doors, so no a/b), numbered from the car's x = 0 end. Left is glTF +Z, looking towards x = 0; swap left and right on flipped cars.
- `extras.door` on each leaf: `side` (left or right), `number`, `leaf` (single) and `openOffset` (the move from shut to open, in the car's own axes; the leaves slide 0.965 m along the car into the wall pocket).
- Clips per car: `doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`. Opening takes 2.0 s, closing 2.5 s, eased.
- Cab cars: 1 door a side on the KuRo (behind the crew door), 2 a side on the KuHa; intermediates 2 a side, one at each end. The crew doors next to the cab are painted only.

## How it matches the references

Overlays at true scale on the K.Y.Chung drawing you sent (side elevation of all six cars and the enlarged cab), counting shared area over combined area of the silhouettes:

| View | Body outline | Everything | Dark window areas |
|---|---|---|---|
| KuRo E259 side | 97.4% | 90.4% | 94.2% |
| MoHa E259-500 side | 96.0% | 90.9% | 93.8% |
| KuHa E258 side (turned) | 97.1% | 90.3% | 94.7% |
| Cab side, enlarged | 98.5% | 93.3% | 81.1% |
| Cab front | 98.6% | 98.3% | |

## Cab and nose remodel (15 December)

The cab and nose were remodelled against your three-quarter photo of the black-nose N'EX. I matched the render camera to the photo (fitted on seven points such as the lamps, the panel corners and the door, about 5 pixels out on average) and corrected the model until it lined up:

- The nose corners now turn back much further in plan, so the lamps sit just behind the edge of the black panel as in the photo.
- The windscreen corner pillars are dark, not white, and the dark cab top runs back over the crew door to the end of the cab.
- The cab side windows are longer and their lower edge rises towards the back.
- The skirt has white wings with a dark lower lip and a dark centre round the coupler.

## Smoothing the cab and nose (15 December)

The first remodel looked jagged. Opening the cab car GLB showed why:

- Every triangle had its own flat normal, so each facet of the curved nose shaded as a separate flat panel.
- The curves the nose is lofted from (face set-back, cab width, cab top) were joined with straight lines between measured points, which put a kink at every point.
- At the foot of the windscreen the columns of the mesh switched from one layout to another between two rows, twisting those faces; 44 edges on the nose folded by 30 to 60 degrees.
- Paint edges that ran across the mesh, such as the lower edge of the side windows on the curved corner, the back of the dark cab top and the edge of the dark skirt centre, were painted face by face and came out as staircases.

What changed:

- The body of each car now has smooth normals: points shared by faces that meet at less than 35 degrees get an averaged normal, so curved surfaces shade smoothly while box corners and real edges stay sharp. The door leaves keep flat shading.
- The curves now use monotone cubic interpolation through the same measured points, so they pass through every point with no kinks.
- The nose has more, evenly spaced rows (about every 3 cm on the cab top) and more columns (none wider than 5% of the half width), and the columns slide gradually from the face layout to the windscreen layout over four rows.
- The paint edges now run along rows or columns of the mesh: the side window lower edge is level round the corner and rises along the straight side, the dark cab top behind the windows ends along the row at the window tops, and the skirt has a column on the edge of its dark centre.

## The line along the cab side (15 December)

In your photo the line where the dark cab top and side windows meet the white side is one even curve, sweeping from the foot of the windscreen pillar up and back towards the roof. In the smoothed model it ran level, dropped sharply where the windows ended, then turned and ran flat into the front panel. Two things caused that: the line was made of three separate pieces (a level edge at the window tops behind the windows, a sloping window edge, and a level edge round the curved corner), and the painted dark area ended at a fixed point behind the windows.

Still simpler than the photo: the headlamps are rectangles rather than the rounded housings, the windscreen has no separate frame, and the coupler and its surroundings are blocks.

## Final build (15 December)

## N'EX branding and headlights (15 December)

Added to the final cab shape above, from your three-quarter photo and the enlarged cab drawing. The cab shape, the doors and the outline match are unchanged.

- **Aircraft:** a grey jet seen from above on the other half of the panel, nose towards the lettering, with a thin grey trail running back to the X.
- **JR mark:** small grey JR lower on the same half of the panel as the aircraft.
- **Cab side logo:** "Narita Express N'EX SERIES E259" in red on both cab sides, between the door tops and the dark cab top. Each side reads left to right, as on the train.
- **Headlights:** each is now a rounded dark housing, narrowing towards the bottom, with two round headlamp units in bright rings at the top and a slim tail lamp strip below them. The headlamps light on car 12, and the tail strips glow red on car 1.
- All of this is plain coloured geometry laid a few millimetres above the body, following its curves, so it needs no textures.
- Building the models now needs matplotlib, for the text outlines (decals.py). The GLB files themselves need nothing extra.

## Assumptions and things not checked

- The orange "AIRLINK" scheme in your hand drawing was left out, as asked; the nose is the current black N'EX panel.
- Which way each door leaf slides is not shown in any source I found. I slid each leaf away from the nearer car end (the door window sits towards the closing edge in the drawing, which fits this), but it is a guess.
- The raised and lowered pantographs on the MoHa E259-500 (front raised, rear lowered as the spare) are my assumption; the drawing shows both partly raised.
- Seat colours, the interior layout (2+2 ordinary at 1,020 mm pitch, 2+1 Green at 1,160 mm), the toilet and multipurpose areas and the underfloor equipment are simplified or approximate.
- Lengths along the car come from the drawing (scaled to the 20,500 mm and 21,430 mm car lengths), heights from the drawing and the published height and width figures.
- I have left this set out of the showcase and have not pushed it anywhere.

## Sources

- K.Y.Chung (Nanyue Express), E259 series "Narita Express" side elevation and front view, CC BY-NC-ND 4.0 (sent by the user). Used as a reference only; it is not included in the model.
- Photos of the E259 sent by the user (the current black nose, including the three-quarter view used for the cab remodel, and the earlier grey nose).
- Wikipedia, "E259 series": https://en.wikipedia.org/wiki/E259_series
- Wikipedia (Japanese), "JR東日本E259系電車": https://ja.wikipedia.org/wiki/JR東日本E259系電車
- JR East press release with the E259 outline, 1 February 2008 (attachment): https://www.jreast.co.jp/
