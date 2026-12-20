# E233-5000 (Keiyo Line), low poly

The 10-car E233-5000 in Keiyo red. Built on the same generator as the E233-1000 and E233-3000: the same wide body, doors, windows, cab, interior and door system, with the Keiyo Line formation, pantographs, underfloor equipment and livery. The side, the pantographs, the underfloor equipment and the cab front were checked against a side and front drawing by K.Y. Chung (Nanyue Express) at true scale, and the cab front against a three-quarter photo with a camera fitted to it.

## Front destination display, the same on every E233 (20 December)

- The E233-5000 now has the same front destination display as every other E233 set, as in your depot line-up photo: 1.34 m by 0.26 m lit, in a black frame 1.42 m by 0.32 m, its top 3.42 m above the rail. The size is the one measured on the E233-7000 photo.
- The tail lamps sit just outboard of the frame, 0.785 m from the centre line.
- No red squares beside the display: on the real trains they show a rapid service.
- Only the cab cars changed.

## Rounded cab corners (20 December)

- The cab corners of the E233-5000 are now one rounded edge all the way round, from the bottom of the white pillars, over the top corners and across the roof edge, as on the E233-3000. Before, the corner was two flat bevels patched with many thin triangles, which showed as streaks, and at the top corners the face was wider than the body and stuck out past it.
- The face's outer edge is the body section moved 7 cm inwards down the sides and 4 to 5 cm over the top corners, so the glazing still holds the headlights high in its corners. The rounded edge then runs 8 cm back along the side in 6 facets; the rest of the nose side is straight.
- The glazed area keeps at least a 10 cm white pillar down the sides and 6 cm at the top, so its top corners are a little rounder than before. Lamps, displays and stripes are where they were.
- Only the cab cars changed (cars 1 and 10); the middle cars, stickers, doors and their clips are as before.
- Check: `e233_wholecheck.py` and `e233_roundcheck.py` in the generator's `tools/` find no see-through points at the cab corners, and every car passes the whole car check in full colour and in grey.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colour is a flat grey, only to show where it goes, with the same grey and material name as the E233-1000: the Keiyo red is dark grey (`livery_stripe`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

This is a 10-car fixed set (sets 501 to 520). The four sets that split into 6 + 4 cars (551 to 554) are not modelled.

formation.json lists the cars front to rear, car 10 first, with no gaps. Car 10 is at the Soga end and car 1 at the Tokyo end.

| Car | File | Type | Notes |
|---|---|---|---|
| 10 | `car10_kuha_e233_5000` | KuHa E233-5000 | cab, headlights lit |
| 9 | `car09_moha_e233_5400` | MoHa E233-5400 | pantograph |
| 8 | `car08_moha_e232_5400` | MoHa E232-5400 | |
| 7 | `car07_saha_e233_5000` | SaHa E233-5000 | |
| 6 | `car06_saha_e233_5500` | SaHa E233-5500 | |
| 5 | `car05_moha_e233_5000` | MoHa E233-5000 | pantograph, plus a spare pantograph folded down at the Soga end |
| 4 | `car04_moha_e232_5000` | MoHa E232-5000 | |
| 3 | `car03_moha_e233_5200` | MoHa E233-5200 | pantograph |
| 2 | `car02_moha_e232_5200` | MoHa E232-5200 | |
| 1 | `car01_kuha_e232_5000` | KuHa E232-5000 | cab, tail lamps lit, turned round |

## Body, pantographs and underfloor

- **Body:** 2,950 mm wide, four double doors a side, with the same door and window positions as the E233-1000. Every door, window, band and bogie lines up with the side drawing.
- **Pantographs:** one on each MoHa E233, its frame centred 2.65 m from the Tokyo end of the car, with the knee towards that end, as on the drawing. Car 5 also carries a spare 2.65 m from the Soga end, turned the other way. The spare is folded down, because it is not normally used; the drawing shows it raised.
- **Underfloor:** the equipment boxes between the bogies were read off the side drawing for cars 10, 9, 8, 6 and 5. The cars the drawing does not show take the layout of a drawn car of the same type: car 3 like car 9, cars 2 and 4 like car 8, car 7 like car 6 and car 1 like car 10.

## Cab and livery

- **Cab front:** the E233-1000 cab: a black glazed panel between white pillars, with the destination display at the top between the headlights, and the Keiyo red band across the face below the windscreen. Car 10 has its headlights lit and car 1 its tail lamps lit.
- **No JR mark and no E233 logo** on the cab fronts or the sides.
- **Stripes:** a Keiyo red band from 1.44 to 1.78 m below the windows and a thinner one from 3.07 to 3.24 m above them, on every car and across the door leaves.
- **Colour:** Keiyo red (201, 36, 47), as on the drawing; the two photos read slightly darker.

## Cab corners

The cab corners on this set are built with extra points at every height where the face changes shape, so that no slit opens where the face meets the corner near the top of the cab. The gap check now finds no see-through points on either cab car; before this, it found 13 on each, near the top corners.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E233-1000. Crew doors stay shut and part of the body.

## Triangle counts

5,280 (car 7) to 5,676 (car 5).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e233-5000/` (`python e233_5000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-5000` so the script picks the right greys.
- `tools/` holds the checks and overlays: `e233_wholecheck.py` (whole-car and cab gap checks with the E233 cab outline), `corners.py`, `views.py`, the drawing overlay, the photo camera fit and overlay, and the script that reads the underfloor boxes off the drawing.

## Not checked

- The formation and the spare pantograph come from Japanese Wikipedia, as at October 2022.
- The underfloor layouts of cars 1, 2, 3, 4 and 7 are copied from other cars, since the drawing does not show them, and the drawing shows only one side of each car.

Sources: the side and front drawing by K.Y. Chung (Nanyue Express, CC BY-NC-ND 4.0, used as a reference only); the photos "JRE E233-5000.jpg" (Cassiopeia sweet, public domain) and "E233 keiyou color.JPG" (Toshinori baba, CC BY-SA 3.0) on Wikimedia Commons; the Japanese Wikipedia article on the JR East E233 series; the existing E233-1000 and E233-3000 generators.
