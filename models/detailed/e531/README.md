# JR East E531, low poly set for JP Trains (Joban Line, 10 + 5 cars)

A 15-car JR East E531 in Joban Line blue (10-car base set plus 5-car add-on set), in the same simplified low poly style as the E231, E233 and E235 sets: flat colour panels, see-through windows, a basic lit interior and blocky running gear, with the details that make the car recognisable kept in.

Kept details: the E531 face, gently curved with rounded corners, with its white frame, the black panel with the large windscreen, round headlamps either side of the destination display with square tail lamps at its ends, the JR mark, the white band with blue corner triangles, the stainless bumper band, the black coupler housing and side boxes, and the white skirt; on the sides, the blue lower band and the blue band on the shoulder (with its small gaps and the side destination display), bare stainless doors, the crew door and cab side window, semi cross seats in the cars that have them, toilets where the real cars have them, the two bilevel Green cars with the wide blue band between the decks, the rounded roof air conditioner, single arm pantographs, cab roof antennas, light grey running gear and round wheels on 1,067 mm gauge.

## Cab rework (16 December)

The cab front now has the subtle curve from your 16 December photo. The face was flat before; now:

- Curved in plan: the face curves back towards the corners, which sit 5 cm behind the middle.
- Rounded corners: the white corner wraps round to the side over 0.44 m instead of 0.22 m, as in your side drawing and the KuHa E531-5 line scan, so the white pillar beside the windscreen is wider and rounded, as in the photo.
- The top of the face leans back slightly from 2.9 m up (5 cm at the top of the black panel), from the line scan.
- Matching it to the photo: I fitted a camera to the photo from 16 points on the side of the car and the far corner of the face (2.5 px average error), then compared the cab at that view.
- I kept the curve to 5 cm because a deeper curve would show the black panel ahead of the white frame in a straight side view, which the line scan doesn't show.
- The round decoration on the front of your side and front drawing is left out, as you asked.
- Doors and the interior are the same as before; only the cab front changed.
- Each cab car has about 1,500 more triangles than before (5,265 to 5,821 now).

## Doors

Every passenger door opens, and a script can open and close the doors on either side. The doors are built with the shared kit, so they work exactly as on the other JP Trains sets (see the Doors section in the E235-1000 README for the full description):

- Each door leaf is its own node, a child of the car's root node, named `door_L1a`, `door_L1b`, `door_R2a` and so on. L or R is the side, the number counts the doorways along that side from the x = 0 end, and a and b are the two leaves of a double door (a is nearer x = 0). A single leaf has no letter.
- Left and right are as seen looking towards the x = 0 end of the car: glTF +Z is left, -Z is right. On a car with `"flip": true` in formation.json, the train's left is the car's right.
- Each leaf node carries `extras.door` (`side`, `number`, `leaf`, `openOffset`); the root node carries `extras.doors` with the leaf names, clip names and timings.
- Six clips per car: `doors_open_left`, `doors_open_right`, `doors_open_both` (2.0 s) and `doors_close_left`, `doors_close_right`, `doors_close_both` (2.5 s), eased.

This set:

- Commuter cars have four double doors a side (16 leaves); the leaves part from the middle and slide into the wall.
- The Green cars (cars 4 and 5) have two single-leaf doors a side, sliding towards the middle of the car.
- The crew doors on the cab cars stay shut and are part of the body.
- I don't know whether Subway Builder 2 plays glTF animation clips; the doors use only standard glTF nodes and animations, and I checked them in the renderer here, not in the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e531/` (`python e531_lowpoly.py <out dir>`).

## Formation

Car 1 is at the Ueno end. Cars 1 to 10 are the base set, cars 11 to 15 the add-on set at the Takahagi end. Car 1 leads with its headlamps on, cars 10 and 11 meet cab to cab with their lamps off (0.4 m apart), and car 15 is turned round with its tail lamps on. Whole train 299.7 m.

| Car | Type | File | Triangles |
|---|---|---|---|
| 1 | KuHa E530-0, cab, toilet, semi cross seats | car01_kuha_e530_0 | 5,625 |
| 2 | MoHa E530-0, semi cross seats | car02_moha_e530_0 | 3,856 |
| 3 | MoHa E531-1000, pantograph | car03_moha_e531_1000 | 3,402 |
| 4 | SaRo E530-0, bilevel Green car | car04_saro_e530_0 | 4,118 |
| 5 | SaRo E531-0, bilevel Green car, toilet | car05_saro_e531_0 | 4,130 |
| 6 | SaHa E530-2000 | car06_saha_e530_2000 | 3,256 |
| 7 | MoHa E530-2000 | car07_moha_e530_2000 | 3,316 |
| 8 | MoHa E531-2000, pantograph | car08_moha_e531_2000 | 3,402 |
| 9 | SaHa E531-0, semi cross seats | car09_saha_e531_0 | 3,796 |
| 10 | KuHa E531-0, cab, toilet, semi cross seats | car10_kuha_e531_0 | 5,625 |
| 11 | KuHa E530-2000, cab, toilet | car11_kuha_e530_2000 | 5,265 |
| 12 | MoHa E530-1000 | car12_moha_e530_1000 | 3,316 |
| 13 | MoHa E531-0, pantograph, semi cross seats | car13_moha_e531_0 | 3,942 |
| 14 | SaHa E531-0, semi cross seats | car14_saha_e531_0 | 3,796 |
| 15 | KuHa E531-1000, cab, semi cross seats | car15_kuha_e531_1000 | 5,821 |
| | Total | | 62,666 |

## Units and axes

Metres, Y up, flat shaded, one primitive per material; the body is one mesh and each door leaf has its own. Cab cars have the face at x = 0 and are 19.82 m long (19.57 m body plus the rear coupler); other cars are 20.0 m with the body from 0.25 to 19.75 m. The rail top is at height 0. Wheels as on the other sets (1,067 mm gauge).

Estimated sizes: body width 2.95 m, roof 3.62 m above the rail (Wikipedia), floor 1.13 m (Wikipedia), air conditioner top about 4.05 m. Door pitch on intermediate cars 4.92 m, doorways 1.30 m wide. Bogie centres 2.84 and 16.69 m from the face on cab cars (line scan), 3.1 and 16.9 m on the other cars. Side windows 1.99 to 2.97 m above the rail, lower blue band 1.45 to 1.83 m, shoulder band 3.17 to 3.30 m (line scan).

## How it matches the references

| Overlay | Body outline | Everything | Glazing |
|---|---|---|---|
| Front, your front drawing (basic set cab) | 97.4% | 97.6% | 98.7% |
| Side, line scan of KuHa E531-5 (cab car with toilet) | 96.1% | 82.5% | 92.4% |
| Side, your side drawing (cab car and next car) | 96.0% | 84.4% | not measured |

- Front drawing: 239 px per metre across and 245 up; the grey dome above the face in the drawing is the air conditioner seen head on, so the model's air conditioner has the same rounded shape.
- Line scan: 58.5 px per metre along (face to rear end = 19.57 m), 55.8 px per metre up. Trees and wires behind the roof spoil the photo's roof line, so the outline figure stops at 3.5 m; the glazing figure counts the side windows only, because the photo's door windows show the bright inside.
- Side drawing: about 31 px per metre. Door positions match it; the drawing puts the windows and bands about 0.3 m higher than the line scan, and the air conditioner about 0.7 m further forward, and the model follows the photo in both.
- "Everything" includes the running gear and roof equipment, which are simplified.

## What is assumed or simplified

- Pantograph position: on cars 3, 8 and 13 at the higher-numbered end of the car, from your 15-car illustration and the Kato box art. The K425 photo doesn't settle it, so it is unchecked.
- Car 13 having the pantograph (MoHa E531-0) is from the formation list; I didn't see a photo of it.
- Toilet cars: on the real cars the sides differ (toilet on one side, wheelchair space on the other). The model uses the line scan's side layout on both sides.
- Intermediate cars: door and window positions come from your side drawing only, not from a photo.
- Car 15 (no toilet): the last door and window come from your side drawing.
- Green cars: built on the E231/E233 bilevel Green car layout (same body family), with the E531 bands; their window count and door positions were not checked against an E531 photo.
- Semi cross seats: one facing bay of four seats per side between each pair of doors, simplified.
- Underfloor equipment: from the line scan on the cab cars; blocks by car type on the others.
- Running gear is light grey, from the Kato box art.
- Roof antennas: a thin rod and one stout antenna, from the front drawing and the line scan.
- No car numbers, logos other than the JR mark, or line names; the destination displays are plain glowing panels.
- Only the basic set's face (left in your front drawing) is modelled; the add-on set cabs use the same face.

## Sources

- Your uploads: the 16 December three-quarter photo of an E531 on the Joban Line (for the cab curve), the front drawing of the two cabs, the K425 photo, the Kato K403 box art, the 15-car side illustration, the side drawing, the general dimension diagram and the line scan photo of KuHa E531-5.
- Formation, car types, body sizes, floor height, toilet cars and seating: JR東日本E531系電車, Japanese Wikipedia, https://ja.wikipedia.org/wiki/JR東日本E531系電車
- The shared `lowpoly_kit.py` and the E233-3000 generator (Green car layout) from this project.
- The models are built from scratch; no reference image is part of them.
