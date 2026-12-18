# E233-2000 (Joban Line and Tokyo Metro Chiyoda Line through service), low poly

The 10-car E233-2000 in the emerald green Chiyoda livery. Built on the E233-3000 generator (interior, seats, bogies, roof gear and door system), with a narrower body and a new flat cab front with the emergency door offset to one side. Doors, windows, the cab side and the cab front were measured off a side and front drawing by K.Y. Chung (Nanyue Express) and checked against two front photos and a front drawing with the destination boards. The skirt was checked against a three-quarter photo with a camera fitted to it.

## In this repo: base livery

The cars in this repo are base models for Subway Builder 2, which colours liveries on afterwards. The livery colour is a flat grey, only to show where it goes, with the same grey and material name as the E233-1000: the emerald is dark grey (`livery_stripe`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 10 first, with no gaps. Car 10 is at the Toride end and car 1 at the Yoyogi-Uehara end.

| Car | File | Type | Notes |
|---|---|---|---|
| 10 | `car10_kuha_e233_2000` | KuHa E233-2000 | cab, headlights lit |
| 9 | `car09_moha_e233_2400` | MoHa E233-2400 | pantograph |
| 8 | `car08_moha_e232_2400` | MoHa E232-2400 | |
| 7 | `car07_saha_e233_2200` | SaHa E233-2200 | |
| 6 | `car06_moha_e233_2000` | MoHa E233-2000 | pantograph, plus a spare pantograph folded down at the Toride end |
| 5 | `car05_moha_e232_2000` | MoHa E232-2000 | |
| 4 | `car04_saha_e233_2000` | SaHa E233-2000 | |
| 3 | `car03_moha_e233_2200` | MoHa E233-2200 | pantograph |
| 2 | `car02_moha_e232_2200` | MoHa E232-2200 | |
| 1 | `car01_kuha_e232_2000` | KuHa E232-2000 | cab, tail lamps lit, turned round |

## Body

- **Width:** 2,770 mm, the narrow body the E233-2000 has for the Chiyoda Line, against 2,950 mm on the wide-body E233s. The floor is at 1,130 mm.
- **Doors and windows:** four double doors a side at 4.82 m spacing, with the same door positions on the cab cars as on the intermediate cars, as the drawing shows. Each window between the doors is 1.90 m wide with one divider; the end windows are single. The windows run from 1.95 to 2.89 m.
- **Side destination display:** in the middle of each side, above the windows, between the second and third doors.

## Cab and livery

- **Cab front:** a flat face, raked back only at the top, with a large black panel holding the windscreen and the emergency door. The emergency door is on the left as you face the car, with its own window, and the windscreen fills the rest of the panel to the right. The destination display runs across the top of the panel with a red tail lamp either side, and the train number display sits below the door window. The emerald band crosses the face below the windscreen, with the headlights set in black housings at its outer ends. The pillars either side of the black panel are silver; they run straight up to the roof, so the border between silver and black is one vertical line 1.24 m from the centre line. The black covers the top of the face between the pillars and runs up over the front edge to the grey roof, with no white across the top. The roof curve and the curve round the top of the cab face are smoothed with extra points.
- **Lower front:** a silver bumper and the coupler in a black recess. Below them, the skirt is a 5 cm stainless plate from 0.18 to 0.66 m, leaning forward at the foot, with a V opening in the middle, chamfered lower corners and a recessed grey plate behind the opening. Only its outer edges wrap back along the sides, as the side drawing shows. Car 10 has its headlights lit and car 1 its tail lamps lit.
- **Cab interior:** the desk, seats and back wall from the E233-3000 cab, visible through the windscreen.
- **No JR mark and no E233 logo** on the cab fronts or the sides.
- **Cab car sides:** a crew door just behind the cab, then the first passenger door at the same position as on the intermediate cars.
- **Stripe:** one emerald band from 1.47 to 1.82 m below the windows, on every car and across the door leaves. There is no stripe above the windows, as on the real cars.
- **Colour:** emerald (24, 178, 168), sampled between the two photos.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E233-1000. Crew doors and the cab emergency door stay shut and part of the body.

## Triangle counts

5,188 (car 7) to 5,582 (car 6).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e233-2000/` (`python e233_2000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-2000` so the script picks the right grey. `tools/` holds the renderer, the drawing and photo overlay scripts and the delivery render script.

## Not checked

- The openBVE wiki page on the E233-2000 could not be read (wikiwiki.jp refused the request), so nothing here comes from the BVE model.
- The car numbering follows English Wikipedia, with car 1 at the Yoyogi-Uehara end; a Japanese Wikipedia copy I read was unclear on which end car 1 is.
- The pantograph positions on cars 3 and 9 are read off the drawing for car 9; I assumed car 3 matches it. Car 6's spare pantograph is folded down, as Japanese Wikipedia says it is not used; the drawing shows it raised.
- The real body sides lean in slightly (a trapezoidal section); the model keeps them upright.
- Japanese Wikipedia gives a 4,780 mm door spacing behind the cab; I kept the 4,820 mm spacing on the cab cars too, since that is what the drawing measures.
- Only the drawing of the left side was available, so the right side mirrors it, including which side the window dividers sit on.
- The wheelchair spaces (cars 2 and 9), the Chiyoda Line induction radio antenna on car 7 and a small roof box near one end of car 9 on the drawing are not modelled.
- The skirt's thickness and how far it wraps back are judged from the side drawing and the photos; none of them shows it from below or behind.
- The destination display uses the pack's usual orange glow, not real destination text.
- Interiors (seats, the cab desk) are from the E233-3000 and not checked against photos of the inside.
- How Subway Builder 2 loads trains, and whether it plays the door clips, is not known yet; the checks are renders from a software renderer, not from the game.

Sources: four reference pictures (the K.Y. Chung (Nanyue Express) side and front drawing, a three-quarter and a head-on photo, and a front drawing with the destination boards); Wikipedia, "E233 series"; Wikipedia (Japanese), "JR東日本E233系電車" (read through weblio.jp); the existing E233-3000, E233-1000 and E217 generators.
