# E257-500 (Boso express, 5-car set), low poly

The 5-car E257-500 in the Boso livery: white body, yellow cab ends and yellow doors, a dark window band with Boso blue below it along the window run, and the yellow squares on the sides. Both ends have the cab with the gangway door. Doors, windows, the window band and blue, side displays, the yellow squares, roof gear and the yellow on the cab sides were measured off a side drawing by K.Y. Chung (Nanyue Express), at 45.9 px per metre (the same scale as the E257-2000 drawing), and the cab face off the front view on the same drawing.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The blue is a flat dark grey (`livery_stripe`) and the yellow, on the cab ends, the door leaves and the squares on the sides, is a flat mid grey (`livery_stripe_2`), only to show where each colour goes, so the blue and the dark window band are close in tone. Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 1 first, with no gaps. The order and types follow English Wikipedia (E257 series); car 1 is the top car on the drawing.

| Car | File | Type | Notes |
|---|---|---|---|
| 1 | `car01_kuha_e256_500` | KuHa E256-500 | gangway cab, headlights lit |
| 2 | `car02_moha_e257_1500` | MoHa E257-1500 | pantograph |
| 3 | `car03_moha_e256_500` | MoHa E256-500 | |
| 4 | `car04_moha_e257_500` | MoHa E257-500 | pantograph |
| 5 | `car05_kuha_e257_500` | KuHa E257-500 | gangway cab, tail lamps lit, turned round |

## Body

- **Section:** the same as the E257-2000: 2,946 mm wide, floor at 1.13 m, a rounded roof shoulder.
- **Doors:** one single-leaf yellow door a side on cars 1 to 4 and two on car 5, at the positions the drawing shows for each car. Each door has a tall window.
- **Windows:** large single windows along the window run, plus a narrow one by the door on cars 2 and 5, as the drawing shows. On car 2 the space after the narrow window is a blank dark panel, as drawn. Each window has a reveal and see-through glass.
- **Livery on the sides:** the dark window band (1.76 m to 2.72 m) and the blue below it (down to the foot of the body) run only along the window run; the rest of the side is white. The yellow squares sit where the drawing has them: a large one on the window band height on every car and a smaller one beside the door next to each cab. Each has the plain white mark; the lettering under it is left off.
- **Side destination display:** above the window band near the door on every car.
- **Roof:** antennas and pantographs where the drawing shows them (pantographs on cars 2 and 4, antennas on cars 1, 2, 4 and 5), and the raised cab top on the cab cars.

## Cab

- **Shape:** the E257 gangway cab of the E257-2000 set, which the drawing's side view matches to within one or two drawing pixels. The cab top was narrowed to the outline of the drawing's front view, so its upper corners are rounder than on the E257-2000.
- **Cab sides:** yellow from the face back to a vertical line 0.57 m behind it, then white. The cab side window has a straight top and a lower edge that rises towards the back, as drawn.
- **Face:** yellow round the outside and over the top. Two windscreens in a dark frame; the gangway door between them, in a dark frame that stands about 0.08 m proud of the face, with a light grey door panel holding a window and, lower down, a dark destination display. Light grey panels below the windscreens, each with a white light bar, a headlight cover in the outer lower corner (the headlight lit on car 1) and a round tail lamp (lit on car 5). A dark oval with two small lamps sits on the yellow above the gangway door.
- **Below the face:** a yellow band, then the skirt: a black band, yellow blocks at the sides with a black middle and a grey coupler cover, and yellow across the bottom above a dark lip, as on the drawing's front view. On the side, the yellow skirt ends on a sloping line, as drawn.
- **No JR mark** on the cab fronts or the sides.
- **Cab interior:** a desk under the windscreens and a back wall behind the crew doors, visible through the glass.

## Doors

Every passenger door opens, with the same node names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the earlier sets. Each leaf slides 0.93 m towards the solid wall next to its doorway. The root node of each car now also lists the leaves for each side, the clip names and the timings in `extras.doors`, as on the E231 and E233 sets. Crew doors and the gangway doors stay shut and part of the body. 

## Signature

The signature is on the lower body side at one end of every car, both sides, as on the earlier sets.

## Triangle counts

About 6,500 to 6,900 for the middle cars and about 27,800 to 27,900 for the cab cars; about 75,900 for the whole set. The cab cars carry most of it, from the finer mesh on the nose.

## Checks

All five cars were laid over their rows of the side drawing at true scale, and both cab ends over the drawing's front view; the nose, cab top, doors, windows, livery, side displays, roof gear and bogies line up, while the underfloor equipment is simplified and does not follow the drawing box by box. Both cab ends were checked in close-ups from four angles per corner, a ray check on every open edge of the cab ends found no see-through points, and the whole-car check (file structure, door nodes, clips, degenerate triangles) passed on every car.

## Files

- Cars: `car01_kuha_e256_500.glb` to `car05_kuha_e257_500.glb` and `formation.json`, in the base livery.
- Generator: `generators/detailed/e257-500/e257_500_lowpoly.py` (run `python e257_500_lowpoly.py OUTDIR`), with `lowpoly_kit.py` and `door_glb.py`; `tools/` has the renderer, the side and front overlay scripts, the delivery render scripts and the gap and whole-car checks.

## Not checked

- No photos of the E257-500 could be opened while building it, so the cab face, lamps and skirt follow the drawing only. The light bar is drawn as plain white; what it is on the real cars is not known.
- Which KuHa is at which end is taken from the order on English Wikipedia and the drawing; it is not known whether the drawing's top car is car 1.
- Only one side was drawn, so the other side mirrors it.
- The seat colours and layout and the cab desk are not checked against photos of the inside.

Sources: the K.Y. Chung (Nanyue Express) E257-500 drawing; English Wikipedia, "E257 series" (via wikiwand.com); the existing E257-2000 generator.
