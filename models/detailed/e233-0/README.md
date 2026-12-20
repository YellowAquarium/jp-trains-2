# E233-0 (Chuo Line Rapid), low poly

The 12-car E233-0 in Chuo Line orange vermilion, with the two Green cars added in 2024 and 2025. Built on the same generator as the E233-1000 and E233-3000: the same wide body, doors, windows, cab shell, interior and door system, with the Chuo Line formation, pantographs, underfloor equipment, Green cars and livery. The sides, pantographs, underfloor equipment and Green cars were checked against the K.Y. Chung (Nanyue Express) side drawing of cars 1 to 7 at true scale, and the cab front against a head-on photo of set T35.

## Front destination display, the same on every E233 (20 December)

- The E233-0 now has the same front destination display as every other E233 set, as in your depot line-up photo: 1.34 m by 0.26 m lit, in a black frame 1.42 m by 0.32 m, its top 3.42 m above the rail. The size is the one measured on the E233-7000 photo.
- The tail lamps sit just outboard of the frame, 0.785 m from the centre line (on the E233-0 they stay outboard of the headlights, as before).
- No red squares beside the display: on the real trains they show a rapid service.
- Only the cab cars changed.

## Rounded cab corners (20 December)

- The cab corners of the E233-0 are now one rounded edge all the way round, from the bottom of the white pillars, over the top corners and across the roof edge, as on the E233-3000. Before, the corner was two flat bevels patched with many thin triangles, which showed as streaks, and at the top corners the face was wider than the body and stuck out past it.
- The face's outer edge is the body section moved 7 cm inwards down the sides and 4 to 5 cm over the top corners, so the glazing still holds the headlights high in its corners. The rounded edge then runs 8 cm back along the side in 6 facets; the rest of the nose side is straight.
- The glazed area keeps at least a 10 cm white pillar down the sides and 6 cm at the top, so its top corners are a little rounder than before. Lamps, displays and stripes are where they were.
- Only the cab cars changed (cars 1 and 12); the middle cars, stickers, doors and their clips are as before.
- Check: `e233_wholecheck.py` and `e233_roundcheck.py` in the generator's `tools/` find no see-through points at the cab corners, and every car passes the whole car check in full colour and in grey.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The orange is a flat dark grey (`livery_stripe`), only to show where it goes, with the same grey and material name as the E233-1000. Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

This is a 12-car T set, as formed since the Green cars were added (cars 4 and 5). The sets that run as 8 + 4 cars are not modelled.

formation.json lists the cars front to rear, car 12 first, with no gaps. Car 12 is at the Takao end and car 1 at the Tokyo end.

| Car | File | Type | Notes |
|---|---|---|---|
| 12 | `car12_kuha_e232_0` | KuHa E232-0 | cab, headlights lit |
| 11 | `car11_moha_e232_400` | MoHa E232-400 | |
| 10 | `car10_moha_e233_400` | MoHa E233-400 | pantograph |
| 9 | `car09_saha_e233_0` | SaHa E233-0 | |
| 8 | `car08_moha_e232_200` | MoHa E232-200 | |
| 7 | `car07_moha_e233_200` | MoHa E233-200 | pantograph |
| 6 | `car06_saha_e233_500` | SaHa E233-500 | toilet |
| 5 | `car05_saro_e232_0` | SaRo E232-0 | Green car, bilevel |
| 4 | `car04_saro_e233_0` | SaRo E233-0 | Green car, bilevel, toilet |
| 3 | `car03_moha_e232_0` | MoHa E232-0 | |
| 2 | `car02_moha_e233_0` | MoHa E233-0 | pantograph, plus a spare folded down at the Tokyo end |
| 1 | `car01_kuha_e233_0` | KuHa E233-0 | cab, tail lamps lit, turned round |

## Body, pantographs and underfloor

- **Body:** 2,950 mm wide, four double doors a side, with the same door and window positions as the E233-1000 and E233-3000. Every door, window, band and bogie lines up with the side drawing.
- **Pantographs:** read off the drawing, centred 2.75 m from the Takao end of the car (cars 2, 7 and 10), with car 2's spare 2.75 m from the Tokyo end. The spare is folded down, because it is not normally used; the drawing shows it raised.
- **Underfloor:** the equipment boxes between the bogies were read off the drawing for cars 1, 2, 3, 6 and 7. The cars the drawing does not show take the layout of a drawn car of the same type: car 12 like car 1, cars 8 and 11 like car 3, car 10 like car 7 and car 9 like car 6.

## Green cars

The Chuo Line Green cars differ from the E233-3000 ones, so they were laid out from the drawing and the photo of SaRo E233-47:

- double doors near each end, at 3.60 m and 16.40 m;
- a flat side up to 3.62 m, with five large windows on the upper deck, and four large and one short on the lower deck;
- one wide orange band between the decks (1.98 to 2.58 m), the usual bands on the single deck end sections, and a dark grey skirt along the lowered floor;
- the side destination display in the top band of the end section at the Tokyo end;
- car 4 has no windows at its Takao end, where the toilet is; car 5 has two windows at each end.

The drawing shows the Green cars about 2% longer than the other cars. Here their lengths are scaled to the same 19.7 m body as the rest, so the set keeps its 20 m car spacing.

## Cab and livery

- **Cab front:** the E233-1000 cab, with the Chuo Line front: the orange is only on the corner pillars, carried round the corner from the side band, and the face between them is silver, with no band across the black panel. The destination display is wide, filling the space between the headlights (train type and destination in one display), and there is no train number display on the lower panel. Car 12 has its headlights lit and car 1 its tail lamps lit.
- **No JR mark and no E233 logo** on the cab fronts or the sides.
- **Stripes:** an orange band from 1.44 to 1.78 m below the windows and a thinner one from 3.07 to 3.24 m above them, on every car and across the door leaves.
- **Colour:** orange vermilion (240, 110, 40), from the photos.

## Cab corners and lower body

- The cab corners have extra points at every height where the face changes shape, as on the E233-5000, so no slit opens near the top of the cab. The gap check finds no see-through points on either cab car.
- Where the side bands start at the cab seam, their 5 mm step is closed, so no light line shows there.
- The seat bases, seat end screens and toilet rooms step in below 1.30 m, so they no longer show through the curved lower body as a light strip.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E233-1000. The Green cars have two double doors a side (8 leaves). Crew doors stay shut and part of the body.

## Triangle counts

5,622 (car 11) to 6,196 (car 5).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e233-0/` (`python e233_0_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-0` so the script picks the right greys.
- `tools/` holds the checks and overlays: `e233_wholecheck.py` (whole-car and cab gap checks with the E233 cab outline), `corners.py`, `e233_0_green_qc.py`, `views.py`, `e233_0_renders_extra.py`, the side drawing and head-on photo overlays, and the script that reads the underfloor boxes off the drawing.

## Not checked

- The formation comes from the English and Japanese Wikipedia articles on the E233 series. Which Green car has the toilet (car 4 here) and the toilet in car 6 are not confirmed there.
- The underfloor layouts of cars 8 to 12 are copied from other cars, since the drawing does not show them, and the drawing shows only one side of each car.
- The tail lamps sit just outside the headlights; the photos did not show where they are.

Sources: the side drawing by K.Y. Chung (Nanyue Express, CC BY-NC-ND 4.0, used as a reference only); the photos "Chuo Rapid E233-0 set T35.jpg" (特快青梅, CC BY-SA 4.0), "Series E233-0 green cars (E233-47) on Shinjuku Station.jpg" (Potato747, CC BY 4.0) and "JR E233-0 中央快速線, 阿佐ヶ谷駅 (20250401b).jpg" (Takeshi Aida, CC BY-SA 4.0) on Wikimedia Commons; the English and Japanese Wikipedia articles on the E233 series; the existing E233-1000, E233-3000 and E233-5000 generators.
