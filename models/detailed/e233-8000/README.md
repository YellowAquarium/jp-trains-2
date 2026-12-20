# E233-8000 (Nambu Line), low poly

The 6-car E233-8000 of the Nambu Line (Kawasaki to Tachikawa). Built on the E233-3000 generator, so the wide 2,950 mm body, doors, windows, cab, interior, bogies, roof gear and door system are the same as on the E233-1000 and E233-3000 sets. What changes is the configuration: the formation, the pantographs, the underfloor equipment and the Nambu Line livery, all read off the side and front drawing of the E233-8000 by K.Y. Chung (Nanyue Express) and checked against photos.

## Front destination display, the same on every E233 (20 December)

- The E233-8000 now has the same front destination display as every other E233 set, as in your depot line-up photo: 1.34 m by 0.26 m lit, in a black frame 1.42 m by 0.32 m, its top 3.42 m above the rail. The size is the one measured on the E233-7000 photo.
- The tail lamps sit just outboard of the frame, 0.785 m from the centre line.
- No red squares beside the display: on the real trains they show a rapid service.
- Only the cab cars changed.

## Rounded cab corners (20 December)

- The cab corners of the E233-8000 are now one rounded edge all the way round, from the bottom of the white pillars, over the top corners and across the roof edge, as on the E233-3000. Before, the corner was two flat bevels patched with many thin triangles, which showed as streaks, and at the top corners the face was wider than the body and stuck out past it.
- The face's outer edge is the body section moved 7 cm inwards down the sides and 4 to 5 cm over the top corners, so the glazing still holds the headlights high in its corners. The rounded edge then runs 8 cm back along the side in 6 facets; the rest of the nose side is straight.
- The glazed area keeps at least a 10 cm white pillar down the sides and 6 cm at the top, so its top corners are a little rounder than before. Lamps, displays and stripes are where they were.
- Only the cab cars changed (cars 1 and 6); the middle cars, stickers, doors and their clips are as before.
- Check: `e233_wholecheck.py` and `e233_roundcheck.py` in the generator's `tools/` find no see-through points at the cab corners, and every car passes the whole car check in full colour and in grey.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the yellow is dark grey (`livery_stripe`), the orange mid grey (`livery_stripe_2`) and the thin brown band grey (`livery_stripe_3`); the rings and sun of the cab side emblem are light grey (`livery_emblem`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 6 first, with no gaps. Car 6 is at the Tachikawa end and car 1 at the Kawasaki end.

| Car | File | Type | Notes |
|---|---|---|---|
| 6 | `car06_kuha_e232_8000` | KuHa E232-8000 | cab, headlights lit |
| 5 | `car05_moha_e232_8200` | MoHa E232-8200 | |
| 4 | `car04_moha_e233_8200` | MoHa E233-8200 | pantograph at the Tachikawa end |
| 3 | `car03_moha_e232_8000` | MoHa E232-8000 | |
| 2 | `car02_moha_e233_8000` | MoHa E233-8000 | pantograph at the Tachikawa end, spare pantograph folded down at the Kawasaki end |
| 1 | `car01_kuha_e233_8000` | KuHa E233-8000 | cab, tail lamps lit, turned round |

## Livery

- **Below the windows:** a yellow band (0.21 m), an orange band (0.11 m) and a thin brown band (0.04 m), top to bottom, from 1.47 to 1.83 m above the rail, across the door leaves too.
- **Above the windows:** a yellow band from 3.05 to 3.21 m.
- **Cab front:** the same three bands across the black panel, between the white corner pillars, with the black panel above them.
- **Cab sides:** the Nambu Line emblem (a half disc of orange, yellow-green and yellow rings round the sun, over a brown skyline), 0.66 m wide, between the crew door and the first passenger door; and a brown skyline across the yellow band between the second and third passenger doors.
- **No JR mark** on the cab fronts or the sides.
- **Seats:** red-brown cushions with mustard backs.

## Pantographs and underfloor

- Pantographs sit 2.5 m from the car ends, as on the drawing. Car 2 has one at each end; the one at the Kawasaki end is a spare and is folded down (the drawing shows both up).
- The underfloor boxes on each car are placed and sized from the drawing. Car 6 is not on the drawing, so it copies car 1.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E233-1000. Crew doors stay shut and part of the body.

## Cab corners

The cab corner rings are split at every height where the face changes, the fix made on the E233-5000 on 20 December, so there are no see-through slits where the cab face meets the sides.

## Triangle counts

5,452 (car 5) to 5,904 (car 6).

## Not checked

- The car numbering and the pantograph and underfloor details come from English and Japanese Wikipedia and the drawing; car 6's underfloor is not drawn and copies car 1.
- The band heights sit between the drawing and the photos, which differ by a few centimetres on this model's body.
- The emblem and the skyline are simplified shapes; the lettering under them is plain white or left out.
- The real side destination display sits a little higher, inside the top band; the set keeps the E233-3000 display.
- Wheelchair spaces, the mildly air-conditioned car markings and the car number plates are not modelled.

Sources: the K.Y. Chung (Nanyue Express) drawing of the E233-8000; photos of the E233-8000 on Wikimedia Commons; Wikipedia, "E233 series"; Wikipedia (Japanese), "JR東日本E233系電車"; the existing E233-3000 and E233-5000 generators.
