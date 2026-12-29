# E131-800 (Senseki line)

The 4-car E131-800 of the Senseki line round Sendai, in service since December 2025. It is the E131 without a door in its front. The whole set was rebuilt on 28 December: a smooth cab front, an arched air conditioner that sits on the roof, open space behind the skirt, and every car now carries a drawn picture. The E131-0, E131-200, E131-500, E131-600 and E131-800 share one body, and all but the E131-800 one cab.

The livery colours are flat greys in this repo, so that a livery can be coloured on: the sky blue band is dark grey (`livery_stripe`) and the violet band is mid grey (`livery_stripe_2`). On the front, the dots are light grey and grey: sky blue inside and along the middle (`livery_dot`), violet along the upper edge of the pattern and in its lowest row in the middle (`livery_dot_2`). The bare stainless stays as it is. The white frame round the front stays white.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, door outlines and sill plates, pressed lines, the wheelchair and pushchair signs, door buttons, the ribbed mats and gutters of the roof, air conditioner louvres and fans, underfloor box doors, bogie and wheel faces, and the glazing, lamps and vents of the cab front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`.
- Car numbers are those of set N1: クハE130-801, モハE130-801, サハE131-801 and クモハE131-801, with "N1" behind the windscreen and the plate "ID-151" of the train control system on the other side.

## Formation

Car 1 leads with its headlamps on, at the Aoba-dori end. Car 4 is at the rear with its tail lamps on and is turned round (`"flip": true`). formation.json lists the cars front to rear.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e130_800` | KuHa E130-800 | cab, headlamps lit, a second radio aerial at its inner end | 15,661 |
| 2 | `car02_moha_e130_800` | MoHa E130-800 | middle car, single arm pantograph at the car 3 end | 8,792 |
| 3 | `car03_saha_e131_800` | SaHa E131-800 | middle car, no motors | 8,602 |
| 4 | `car04_kumoha_e131_800` | KuMoHa E131-800 | cab, tail lamps lit, single arm pantograph and toilet at its inner end (no window there) | 15,606 |
| | Total | | | 48,661 |

## Cab

- **Shape:** one smooth surface. The white frame rounds over from the front into the sides and the roof, and the black panel in it is gently bowed, upright at the bottom and leaning back towards the top.
- **Windscreen:** three panes in a black border, with no gangway door. The middle one is flat and the two outer ones turn back towards the corners. The destination display stands at the top of the middle pane, and a round headlamp and three small tail lamps at the top of each outer one.
- **Dots:** 55 of them in one pattern right across the front, high at both sides and two rows deep in the middle.
- **White band:** one piece below the panel, cut out for the coupler, with a small slot over it. It stands about 6 cm proud of the panel and fades into the corners.
- **Skirt:** one black piece with raised sides and widely rounded corners, leaning back towards its foot. No electric coupler. The space behind it is open.
- **Roof:** a thick dark radio aerial and the horn cover.
- The front is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.60 m, 3.99 m over the air conditioner, on 1,067 mm gauge. The side curves in towards the foot, as on the E233.
- The door windows have rounder corners than on the other E131 sets.
- Four double doors a side, 1.30 m wide: at 3.73, 7.32, 12.26 and 17.20 m from the front on the cab cars, and at 2.59, 7.53, 12.47 and 17.41 m on the middle cars. The cab side window and the crew door stand in front of the first one. The cab car with the toilet has a plain wall in place of the last window on that side.
- A violet line over the sky blue band under the windows, broken at the doors, and a sky blue line over a violet one along the top of the side.
- Air conditioner: one unit per car with an arched lid, 4.12 m long. It was a square box before.
- Pantographs: one each on cars 2 and 4, raised.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors stay shut and part of the body.

## Known differences

- The seats are plain long benches.
- The positions of the doors and windows of the middle cars, and the boxes under the floor, are those of the other E131 sets.
- The gangway bellows are not modelled, only their frame.
- The underfloor boxes are simple, and both sides of each car have the same ones.
- The bogies are the ones that the E231 family shares.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e131/` (`python e131_800_lowpoly.py <dir>`, then `python e131_800_textures.py <dir> <out dir>`, which writes full colour, recolourable and plain cars). It also uses parts from `e231-1000/`, `e233/` and `texkit/`.

Sources: JR East, press release of 23 December 2024 and its article on the Senseki line of April 2026; Wikipedia, "E131 series"; 4gousya.net (set list); nukezo.sakura.ne.jp (toilet and wheelchair spaces); modelernahibi.blog.jp (aerials, side of the toilet).
