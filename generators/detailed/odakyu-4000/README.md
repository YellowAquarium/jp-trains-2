# Odakyu 4000 series (second generation), low poly set for JP Trains

A 10-car Odakyu 4000 set in the same simplified low poly style as the E233-3000 and E231-500 sets: flat colour panels, see-through windows, a basic lit interior (floor, lit ceiling, long bench seats) and blocky running gear, with the details that make the car recognisable kept in.

## Files

- `odakyu-4000_lowpoly_glb.zip`: one .glb per car plus `formation.json`, laid out like the E233-3000 set.
- `generators.zip`: `odakyu_4000_lowpoly.py`, the shared `lowpoly_kit.py`, and the tools used for the overlays and renders.
- `overlay_*.png`: the model laid over the reference drawing at true scale.
- `photo_comparison.png`: the photo of 4053 next to the model from a similar viewpoint.
- `car*.png` and `set_full.png`: renders of the cab cars, an intermediate car, the interior and the full set.

## Formation

Car 10 leads with its headlamps on. Car 1 is turned round (`flip: true`) with its tail lamps on.

| Car | Type | File | Triangles |
|---|---|---|---|
| 10 | KuHa 4050 (Tc1) | car10_kuha_4050 | 3,704 |
| 9 | DeHa 4000 (M1), pantograph | car09_deha_4000 | 3,194 |
| 8 | DeHa 4100 (M2) | car08_deha_4100 | 3,098 |
| 7 | DeHa 4200 (M3), pantograph | car07_deha_4200 | 3,194 |
| 6 | DeHa 4300 (M4) | car06_deha_4300 | 3,058 |
| 5 | SaHa 4350 (T1) | car05_saha_4350 | 2,998 |
| 4 | SaHa 4450 (T2) | car04_saha_4450 | 2,998 |
| 3 | DeHa 4400 (M5), pantograph | car03_deha_4400 | 3,194 |
| 2 | DeHa 4500 (M6) | car02_deha_4500 | 3,098 |
| 1 | KuHa 4550 (Tc2) | car01_kuha_4550 | 3,704 |

Total: 32,240 triangles.

`formation.json` has a `length` field on each car, because the cars are not all the same length: cab cars are 19.95 m (body 19.70 m plus the rear coupler) and intermediate cars are 20.0 m. If the mod only reads `file`, `flip` and `gap`, the extra field can be ignored, and the cab cars then need a `gap` of 0.05 m instead.

## Units and axes

Metres, Y up, one mesh with one primitive per material, flat shaded. Cab cars have the foremost point of the face at x = 0 with the body running to x = 19.70 and the coupler head just ahead of the nose. Intermediate cars run from x = 0 to 20.0, coupler to coupler, with the body from 0.25 to 19.75.

## How it matches the references

Every view was laid over the drawing at true scale (45.8 px per metre) and corrected until it lined up. The match figure is the share of the outline that the drawing and the model have in common:

- Cab front: 94.4%
- Cab end, side: 93.3%
- Whole cab car, side: 93.4%
- Intermediate car (car 9), side: 94.2%

These are for the body up to the roof line. The rest of the difference is mostly the detailed bogies and underfloor boxes in the drawing, which are kept as simple blocks here, and the glow drawn round the headlamps.

What was checked against the photos: the black glazed band with the emergency door window on the left and the windscreen on the right, the imperial blue band with the swept black headlamp housings and lamps, the silver lower face and corner pillars, the blue roof cap, the light grey skirt with its coupler recess and silver bar, the wipers, the crew door with its grab rails, and the blue band running along the side across the doors.

## Sources and measurements

- Body width 2,770 mm, straight sided (built to run on the Chiyoda Line).
- Cab car body 19,700 mm, intermediate car body 19,500 mm.
- Door centres 4,820 mm apart, or 4,780 mm for the door nearest the cab.
- Windows between the doors are 1,890 mm wide, split into a drop window and a fixed pane. End windows are 700 mm.
- Bogie centres 13.8 m apart, wheelbase 2.1 m, 1,067 mm gauge.
- The cross-section, the cab profile, the roof equipment and the underfloor boxes were traced from the drawing.

## Assumptions and things left out

- The photos show the pantograph on car 9 at the end next to car 10. The pantographs on cars 3 and 7 are assumed to sit the same way round. I could not confirm this from the references.
- The blue is between the drawing and the photos, because the photos disagree with each other depending on the light.
- Logos, car numbers, the destination text and small stickers are not modelled, as with the E233 and E231 sets.
- The underfloor boxes of car 6 and the trailer cars are simplified from the drawing, and car 8 and car 2 share one layout.
