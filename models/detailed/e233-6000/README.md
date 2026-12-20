# E233-6000 (Yokohama Line), low poly

The 8-car E233-6000 in the Yokohama Line livery. Built on the same generator as the E233-1000 and E233-3000: the same wide body, doors, windows, cab, interior and door system, with the Yokohama Line formation, pantographs, livery and cab front details. The side, stripes and pantographs were checked against a flat side view of car 4 (E233-6013) at true scale, and the cab front against a head-on photo of set H013 and a three-quarter photo of set H028 with a camera fitted to it.

## Front destination display, the same on every E233 (20 December)

- The E233-6000 now has the same front destination display as every other E233 set, as in your depot line-up photo: 1.34 m by 0.26 m lit, in a black frame 1.42 m by 0.32 m, its top 3.42 m above the rail. The size is the one measured on the E233-7000 photo.
- The tail lamps sit just outboard of the frame, 0.785 m from the centre line; the grey panel and the square red lamps beside the display are gone, and its round headlights stay where they were.
- No red squares beside the display: on the real trains they show a rapid service.
- Only the cab cars changed.

## Rounded cab corners (20 December)

- The cab corners of the E233-6000 are now one rounded edge all the way round, from the bottom of the white pillars, over the top corners and across the roof edge, as on the E233-3000. Before, the corner was two flat bevels patched with many thin triangles, which showed as streaks, and at the top corners the face was wider than the body and stuck out past it.
- The face's outer edge is the body section moved 7 cm inwards down the sides and 4 to 5 cm over the top corners, so the glazing still holds the headlights high in its corners. The rounded edge then runs 8 cm back along the side in 6 facets; the rest of the nose side is straight.
- The glazed area keeps at least a 10 cm white pillar down the sides and 6 cm at the top, so its top corners are a little rounder than before. Lamps, displays and stripes are where they were.
- Only the cab cars changed (cars 1 and 8); the middle cars, stickers, doors and their clips are as before.
- Check: `e233_wholecheck.py` and `e233_roundcheck.py` in the generator's `tools/` find no see-through points at the cab corners, and every car passes the whole car check in full colour and in grey.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where they go, with the same greys and material names as the E233-3000: the deep green is dark grey (`livery_stripe`) and the yellow-green is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 8 first, with no gaps. Car 8 is at the Hachioji end and car 1 at the Higashi-Kanagawa end (English Wikipedia, formation as of September 2014). All 28 sets (H001 to H028) have this formation.

| Car | File | Type | Notes |
|---|---|---|---|
| 8 | `car08_kuha_e233_6000` | KuHa E233-6000 | cab, headlights lit |
| 7 | `car07_moha_e233_6400` | MoHa E233-6400 | pantograph |
| 6 | `car06_moha_e232_6400` | MoHa E232-6400 | |
| 5 | `car05_saha_e233_6000` | SaHa E233-6000 | |
| 4 | `car04_moha_e233_6000` | MoHa E233-6000 | pantograph, plus a spare pantograph folded down |
| 3 | `car03_moha_e232_6000` | MoHa E232-6000 | |
| 2 | `car02_saha_e233_6200` | SaHa E233-6200 | |
| 1 | `car01_kuha_e232_6000` | KuHa E232-6000 | cab, tail lamps lit, turned round, two small roof antennas |

## Body and pantographs

- **Body:** 2,950 mm wide, four double doors a side, with the same door and window positions as the E233-1000. The doors, windows, bands and bogies line up with the side view of car 4.
- **Pantographs:** frames centred 2.70 m from the car ends, measured on the side view of car 4. The main one stands at the Hachioji end of cars 4 and 7; car 4's spare at the other end is folded down, as English Wikipedia lists one of the two as a spare. Each has its knee towards the nearer car end.
- **Roof antennas:** two short antennas on the roof of car 1 near its gangway end, as on the photo of the model set.

## Cab and livery

- **Cab front:** the E233-1000 cab, with the Yokohama Line details: a two-tone band across the face (deep green from 1.44 to 1.58 m, yellow-green from 1.58 to 1.83 m), a plain black strip above it, a wide grey panel at the top of the black area with the destination display in its middle, a square red tail lamp either side of the display and a round headlight near each upper corner. Car 8 has its headlights lit and car 1 its tail lamps lit.
- **No line name, JR mark or company name** on the cab fronts or the sides.
- **Stripes:** deep green from 1.49 to 1.60 m and yellow-green from 1.60 to 1.81 m below the windows, and a yellow-green band from 3.05 to 3.19 m above them, on every car and across the door leaves.
- **Colours:** yellow-green (150, 205, 80) and deep green (0, 136, 96), sampled from the photos.

## Cab corners

The cab corners are built with extra points at every height where the face changes shape, as on the E233-5000, so no slit opens where the face meets the corner near the top of the cab. The gap check finds no see-through points on either cab car.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E233-1000. Crew doors stay shut and part of the body.

## Triangle counts

5,302 (car 2) to 5,593 (car 8).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e233-6000/` (`python e233_6000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-6000`.
- `tools/` holds the checks and overlays: `e233_wholecheck.py`, `corners.py`, `views.py`, the side view and front photo overlays, the photo camera fit and oblique overlay, and the delivery render script.

## Not checked

- Which end of cars 4 and 7 carries the main pantograph, and which way the knees point: the side view shows both of car 4's pantographs but not which end is Hachioji.
- The underfloor equipment is the E233-1000 layout; I didn't have an underfloor reference for the E233-6000.
- The cab front details were measured on photos, not on a drawing.
- The destination display uses the pack's usual orange glow, not real destination text.
- The renders come from the same software renderer as the previews, not from the game.

Sources: your five pictures (a head-on photo of H006, model shots of the cab, the front and the whole set, and the side view of car 4); Wikimedia Commons photos of H006, H013, H017 and H028; Wikipedia, "E233 series".
