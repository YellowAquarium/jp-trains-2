# E233-7000 (Saikyo, Kawagoe and Rinkai lines), low poly

The 10-car E233-7000 in Saikyo green. Built on the same generator as the E233-1000 and E233-3000: the same wide body, doors, windows, cab, interior and door system, with the Saikyo Line formation, pantographs, underfloor equipment, cab roof antennas and livery. The sides, pantographs and underfloor were checked against the side drawing by K.Y. Chung (Nanyue Express) at true scale, the cab front against a head-on photo of set 138, and the sides of cars 10, 9 and 5 against photos of set 128.

## Rounded cab corners (20 December)

- The cab corners of the E233-7000 are now one rounded edge all the way round, from the bottom of the white pillars, over the top corners and across the roof edge, as on the E233-3000. Before, the corner was two flat bevels patched with many thin triangles, which showed as streaks, and at the top corners the face was wider than the body and stuck out past it.
- The face's outer edge is the body section moved 7 cm inwards down the sides and 4 to 5 cm over the top corners, so the glazing still holds the headlights high in its corners. The rounded edge then runs 8 cm back along the side in 6 facets; the rest of the nose side is straight.
- The glazed area keeps at least a 10 cm white pillar down the sides and 6 cm at the top, so its top corners are a little rounder than before. Lamps, displays and stripes are where they were.
- Only the cab cars changed (cars 1 and 10); the middle cars, stickers, doors and their clips are as before.
- Check: `e233_wholecheck.py` and `e233_roundcheck.py` in the generator's `tools/` find no see-through points at the cab corners, and every car passes the whole car check in full colour and in grey.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colour is a flat grey, only to show where it goes, with the same grey and material name as the E233-1000: the Saikyo green is dark grey (`livery_stripe`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 10 first, with no gaps. Car 10 is at the Shin-Kiba and Ebina end, car 1 at the Omiya and Kawagoe end.

| Car | File | Type | Notes |
|---|---|---|---|
| 10 | `car10_kuha_e233_7000` | KuHa E233-7000 | cab, headlights lit |
| 9 | `car09_moha_e233_7400` | MoHa E233-7400 | pantograph |
| 8 | `car08_moha_e232_7400` | MoHa E232-7400 | |
| 7 | `car07_saha_e233_7200` | SaHa E233-7200 | |
| 6 | `car06_saha_e233_7000` | SaHa E233-7000 | |
| 5 | `car05_moha_e233_7000` | MoHa E233-7000 | pantograph, plus a spare pantograph folded down at the car 10 end |
| 4 | `car04_moha_e232_7000` | MoHa E232-7000 | |
| 3 | `car03_moha_e233_7200` | MoHa E233-7200 | pantograph |
| 2 | `car02_moha_e232_7200` | MoHa E232-7200 | |
| 1 | `car01_kuha_e232_7000` | KuHa E232-7000 | cab, tail lamps lit, turned round |

## Body, pantographs and underfloor

- **Body:** 2,950 mm wide, four double doors a side, with the same door and window positions as the E233-1000. Every door, window, band, bogie and the air conditioner line up with the side drawing; the cab side window and crew door are within 5 cm of it.
- **Pantographs:** one on each MoHa E233, at the end away from car 10, as on the drawing and on photos of set 128. Car 5 also carries a spare at the car 10 end. The spare is folded down, because it is not normally used and a photo of set 128 shows it down; the drawing shows it raised.
- **Underfloor:** the equipment boxes between the bogies were read off the side drawing for cars 10, 9, 8, 7 and 5. The cars the drawing does not show take the layout of a drawn car of the same type: car 3 like car 9, cars 2 and 4 like car 8, car 6 like car 7 and car 1 like car 10.
- **Cab roof:** two dark antennas, 1.22 m and 4.28 m back from the cab front, either side of the centre line, and two small white posts at 0.80 m and 16.36 m, as on the drawing and the head-on photo.

## Cab and livery

- **Cab front:** the E233-1000 cab: a black glazed panel between white pillars, and the Saikyo green band across the face below the windscreen. Car 10 has its headlights lit and car 1 its tail lamps lit.
- **Destination display:** 1.34 m wide and 0.26 m tall, reaching almost to the headlights, as measured on the head-on photo of set 138. It is wider than on the E233-1000 and E233-3000. The tail lamps sit between it and the headlights.
- **No JR mark and no E233 logo** on the cab fronts or the sides.
- **Stripes:** a Saikyo green band from 1.44 to 1.78 m below the windows and a thinner one from 3.07 to 3.24 m above them, on every car and across the door leaves.
- **Colour:** Saikyo green (14, 152, 113), sampled from photos of set 128 in sunlight.

## Cab corners

The cab corners are built with extra points at every height where the face changes shape, as on the E233-5000, so no slit opens where the face meets the corner near the top of the cab. The gap check finds no see-through points on either cab car; on the E233-1000 cab geometry it finds 13 on each.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E233-1000. Crew doors stay shut and part of the body.

## Triangle counts

5,312 (car 4) to 5,647 (car 10).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e233-7000/` (`python e233_7000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-7000` so the script picks the right greys.
- `tools/` holds the checks and overlays: `e233_wholecheck.py` (whole-car and cab gap checks with the E233 cab outline), `corners.py`, `views.py`, the drawing overlay, the photo overlays, and the script that reads the underfloor boxes off the drawing.

## Not checked

- The formation is from English Wikipedia; the pantograph ends are from the drawing and the photos.
- The underfloor layouts of cars 1, 2, 3, 4 and 6 are copied from other cars, since the drawing does not show them, and the drawing shows only one side of each car.
- Which roof antenna sits on which side of the centre line is a guess; the drawing shows only one side and the photo shows them head-on.
- The roof equipment added for ATACS and Sotetsu through running is not modelled beyond the antennas on the drawing.

Sources: the side drawing by K.Y. Chung (Nanyue Express, CC BY-NC-ND 4.0, used as a reference only); the photos "Series-E233-7000 10car Kuha-E233-7028.jpg", "Series-E233-7000 9car Moha-E233-7428.jpg", "Series-E233-7000 5car Moha-E233-7028.jpg", "Series-E233-7000 3car Moha-E233-7228.jpg" and "JR East E233-7000 Series No.138 20200107.jpg" on Wikimedia Commons; English Wikipedia, "E233 series"; the existing E233-1000, E233-3000 and E233-5000 generators.
