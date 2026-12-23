# 255 series (Boso View Express, 9-car set), low poly

The 9-car JR East 255 series in its Boso View Express livery: white body, Boso blue below a dark grey line, yellow panels round the doors (carried over the roof) with the VIEW mark, a black front with a dark grey hood over the top of the nose, and a blue skirt. Both ends have the rounded cab. The heights, the nose profile, the cab side, the crew door, the passenger door, the yellow panel and the mark were measured off a side-on photo of the car 9 cab end, scaled at 205 px per metre from the 2.1 m bogie wheelbase; the cab front was fitted to a front three-quarter photo.

## Formation

formation.json lists the cars front to rear, car 1 first, with no gaps. The order, types and car lengths follow English Wikipedia (255 series): the end cars are 21.0 m and the others 20.5 m, all 2,946 mm wide.

| Car | File | Type | Notes |
|---|---|---|---|
| 1 | `car01_kuha_254` | KuHa 254 | cab, headlights lit, one door a side |
| 2 | `car02_moha_254` | MoHa 254 | pantograph |
| 3 | `car03_moha_255` | MoHa 255 | |
| 4 | `car04_saro_255` | SaRo 255 | Green car, 2 + 1 seats |
| 5 | `car05_saha_254` | SaHa 254 | |
| 6 | `car06_saha_255` | SaHa 255 | |
| 7 | `car07_moha_254` | MoHa 254 | |
| 8 | `car08_moha_255` | MoHa 255 | pantograph |
| 9 | `car09_kuha_255` | KuHa 255 | cab, tail lamps lit, two doors a side, turned round |

## Livery

The 255 runs in one livery only, so the cars keep their colours; `base_livery.py` is not used on this set.

## Body

- **Section:** 2,946 mm wide, body foot at 0.92 m, roof crown at 3.60 m, with a rounded roof shoulder. The height comes from the photo scale; English Wikipedia gives 3,785 mm, which I could not match on the photo, so I don't know what that figure includes.
- **Livery on the sides:** the dark grey line runs from 1.51 m to 1.62 m, blue below it and white above it, the whole length of every car. The yellow panels cover the door and the mark beside it, from the line up and over the roof as far as the grey walkway strip along the roof top.
- **Doors:** one single-leaf door a side on cars 1 to 8 and two on car 9, each 0.99 m wide with a tall window, painted like the body (yellow, the line, blue). On the cab cars the door sits just behind the crew door; car 9's second door is at its gangway end.
- **Windows:** one long window with rounded ends along each car, from 1.90 m to 2.66 m, dark glass with the seats seen through it.
- **VIEW mark:** the car number next to the door, then VIEW in white with the blue wave under it, on the yellow panel. It reads left to right on both sides, with the number next to the door as on the photos.
- **Roof:** a lozenge (diamond) pantograph on cars 2 and 8, an antenna on each cab roof, and the grey walkway strip.

## Cab

- **Shape:** the nose is upright and slightly raked, 0.15 m further back at the top of the windscreen than at the lamps, then rolls over in a large curve into the roof (the roof is reached about 1.1 m behind the nose tip). The corners turn back by 0.42 m in plan, so the front and the white corners blend into the sides. The profile was taken off the side-on photo and the plan checked against the front three-quarter photo.
- **Face:** a black panel 2.0 m wide from 1.28 m up to the top of the windscreen, with rounded lower corners; one large windscreen; a thin silver line under it; BOSO VIEW EXPRESS and 255 in white with the blue wave; a lamp band at the foot of the panel with three headlights in the middle and a tail lamp in each outer part (headlights lit on car 1, tail lamps lit on car 9). Above the windscreen the dark grey hood runs up over the roll of the nose, with an oval lamp on it.
- **Below the face:** blue, with a ledge standing 0.16 m proud either side of the coupler, a dark coupler recess under it (deeper in the middle) and the blue skirt, which stands ahead of the body and ends on a sloping line on the side.
- **Cab sides:** a small window just round the corner and a double window behind it in black frames, then the crew door with its window and grab handles.
- **Cab inside:** a raised floor, the desk and a seat, seen through the windscreen.

## Doors

Every passenger door opens, with the same node names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the earlier sets, and the root node of each car lists the leaves for each side, the clip names and the timings in `extras.doors`. Each leaf slides 1.02 m towards the solid wall beside its doorway (the side with the VIEW mark). Crew doors and gangway doors stay shut and part of the body. Door check render: `255_doors_check.png` (cars 1, 4 and 9 with every door open).

## Triangle counts

About 5,100 to 5,900 for the middle cars and about 25,800 to 26,200 for the cab cars; about 96,100 for the whole set. The cab cars carry most of it, from the finer mesh on the nose.

## Checks

- `255_overlay_side.png`: car 9 laid over the side-on photo at true scale. The nose profile, roof, cab windows, crew door, passenger door and its window, the yellow panel, the line, the skirt and the bogie wheels line up.
- `255_overlay_front_photo.png`: car 1 rendered from a camera fitted to the front three-quarter photo (13 matched points, about 30 px error on a 5,372 px wide photo), over the photo and beside it. The black panel, windscreen, lamp band and headlights, lettering, ledge, recess and skirt line up.
- `255_cab_corner_qc.png`: close-ups of both corners of both cab ends from six angles, including the skirt top and the top of the nose. A ray check on every open edge of the nose found no see-through points, and the whole-car check (file structure, door nodes, clips, degenerate triangles) passed on every car.

## Files

- Cars: `car01_kuha_254.glb` to `car09_kuha_255.glb` and `formation.json`, in full colour.
- Generator: `generators/detailed/255/jre255_lowpoly.py` (run `python jre255_lowpoly.py OUTDIR`), with `lowpoly_kit.py` and `door_glb.py`; `tools/` has the renderer, the side overlay script, the camera fit for the front photo overlay (with its matched points in `pairs_front_photo.json`), the delivery render script and the gap and whole-car checks.

## Not checked

- Door positions on cars 2 to 8: I had no photos of their sides. Each has its door at one end, placed so that the doors of cars 2 and 3, 4 and 5, 6 and 7, and 8 and 9 face each other across the gangway. The ends, the window lengths and the toilet walls are my guesses.
- Car 1: its one door is placed behind the cab, as on car 9; I couldn't confirm that from a photo.
- Pantographs: on cars 2 and 8 as English Wikipedia lists them, over the bogie at the end away from the door; their exact positions are not checked. The pantograph is a simplified lozenge, not modelled from a drawing.
- No side destination displays: I couldn't see where they are on the photos.
- The underfloor equipment, the seat colours and layout and the cab inside are simplified and not checked against photos.
- The renders come from the same software renderer as the previews, not from the game.

Sources: your six reference photos (two with PIXTA watermarks, used for shape only); English Wikipedia, "255 series" (via wikiwand.com); pixiv encyclopedia, "255系" (car 9 has two doors a side).
