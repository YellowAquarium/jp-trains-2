# E131-600 (Utsunomiya and Nikko lines)

The 3-car E131-600 of the Utsunomiya and Nikko lines, with a second pantograph over the front cab that scrapes the ice off the wire in winter. The whole set was rebuilt on 28 December: a smooth cab front, an arched air conditioner that sits on the roof, open space behind the skirt, and every car now carries a drawn picture. The E131-0, E131-200, E131-500 and E131-600 share one body and cab.

The livery colours are flat greys in this repo, so that a livery can be coloured on: the brown band is dark grey (`livery_stripe`) and the yellow band is mid grey (`livery_stripe_2`). On the front, below each windscreen, the dots are light grey and grey: yellow along the top row and down the edge towards the door (`livery_dot`), red brown inside (`livery_dot_2`). The bare stainless stays as it is. The white frame round the front stays white.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, door outlines and sill plates, pressed lines, the wheelchair and pushchair signs, door buttons, the ribbed mats and gutters of the roof, air conditioner louvres and fans, underfloor box doors, bogie and wheel faces, and the glazing, gangway door, lamps and vents of the cab front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`.
- Car numbers are those of set TN5: クモハE131-605, モハE131-605 and クハE130-605, with "TN5" behind the windscreen.

## Formation

Car 1 leads with its headlamps on. Car 3 is at the rear with its tail lamps on and is turned round (`"flip": true`). formation.json lists the cars front to rear.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kumoha_e131_600` | KuMoHa E131-600 | cab, headlamps lit, two single arm pantographs: the main one at its inner end (raised) and the frost pantograph over the cab (lowered) | 13,497 |
| 2 | `car02_moha_e131_600` | MoHa E131-600 | middle car, single arm pantograph at the car 3 end, brake resistors on the roof at the car 1 end | 7,892 |
| 3 | `car03_kuha_e130_600` | KuHa E130-600 | cab, tail lamps lit, toilet at its inner end (no window there), two rows of brake resistors on the roof | 13,080 |
| | Total | | | 34,469 |

## Cab

- **Shape:** one smooth surface. The white frame rounds over from the front into the sides and the roof, and the black panel in it is gently bowed, upright at the bottom and leaning back towards the top.
- **Glazing:** two windscreens up to the top of the panel, with a darker strip along the top and a round headlamp and three small tail lamps behind it on each side.
- **Gangway door:** a black door with its window in a silver frame that stands a little proud of the panel, and the destination display above it.
- **Lower blocks:** the two white blocks below the panel stand 8 cm proud of it and fade into the corners, with a step cut into the inner end of each.
- **Skirt:** two black plates that lean back towards the bottom and bend round into short wings, with the electric coupler between them. The space behind it is open.
- **Roof:** a radio aerial, the horn cover and a dark post with a collar.
- The front is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.60 m, 3.99 m over the air conditioner, on 1,067 mm gauge. The side curves in towards the foot, as on the E233.
- Four double doors a side, 1.30 m wide: at 3.73, 7.32, 12.26 and 17.20 m from the front on the cab cars, and at 2.59, 7.53, 12.47 and 17.41 m on the middle cars. The cab side window and the crew door stand in front of the first one. The cab car with the toilet has a plain wall in place of the last window on that side.
- A yellow line over the brown band under the windows, broken at the doors, and a brown line over a yellow one along the top of the side.
- Air conditioner: one unit per car with an arched lid, 4.12 m long. It was a square box before.
- Pantographs: the main ones on cars 1 and 2 are raised. The frost pantograph over the cab of car 1 lies flat on white insulators, and a black cable pipe runs from it along the edge of the roof to the other one.
- Brake resistors: arched housings with louvres along both sides, one on car 2 and two on car 3.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the gangway door stay shut and part of the body.

## Known differences

- The seats are plain long benches.
- The gangway bellows are not modelled, only their frame.
- The underfloor boxes are simple, and both sides of each car have the same ones.
- The bogies are the ones that the E231 family shares.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e131/` (`python e131_600_lowpoly.py <dir>`, then `python e131_600_textures.py <dir> <out dir>`, which writes full colour, recolourable and plain cars). It also uses parts from `e231-1000/`, `e233/` and `texkit/`.

Source: Wikipedia, "E131 series".
