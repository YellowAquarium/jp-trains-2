# E131-200 (Chuo, Shinonoi and Shinetsu lines)

The 3-car E131-200 of the Chuo, Shinonoi and Shinetsu lines round Nagano, with a tall grey skirt that has a snowplough edge. The whole set was rebuilt on 28 December: a smooth cab front, an arched air conditioner that sits on the roof, open space behind the skirt, and every car now carries a drawn picture. The E131-0, E131-200, E131-500 and E131-600 share one body and cab.

The livery colours are flat greys in this repo, so that a livery can be coloured on: the turquoise band is dark grey (`livery_stripe`) and the blue band is mid grey (`livery_stripe_2`). On the front, below each windscreen, the dots are light grey and grey: a mountain ridge, white dots on the peaks (`livery_dot`) and turquoise ones below them (`livery_dot_2`). The bare stainless stays as it is. The white frame round the front stays white.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, door outlines and sill plates, pressed lines, the wheelchair and pushchair signs, door buttons, the ribbed mats and gutters of the roof, air conditioner louvres and fans, underfloor box doors, bogie and wheel faces, and the glazing, gangway door, lamps and vents of the cab front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`.
- Car numbers are those of set N1: クモハE131-201, モハE131-201 and クハE130-201, with "N1" behind the windscreen.

## Formation

Car 1 leads with its headlamps on. Car 3 is at the rear with its tail lamps on and is turned round (`"flip": true`). formation.json lists the cars front to rear.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kumoha_e131_200` | KuMoHa E131-200 | cab, headlamps lit, single arm pantograph at its inner end | 15,311 |
| 2 | `car02_moha_e131_200` | MoHa E131-200 | middle car, brake resistors on the roof at the car 1 end, no pantograph | 8,912 |
| 3 | `car03_kuha_e130_200` | KuHa E130-200 | cab, tail lamps lit, toilet at its inner end (no window there), two rows of brake resistors on the roof | 15,533 |
| | Total | | | 39,756 |

## Cab

- **Shape:** one smooth surface. The white frame rounds over from the front into the sides and the roof, and the black panel in it is gently bowed, upright at the bottom and leaning back towards the top.
- **Glazing:** two windscreens up to the top of the panel, with a darker strip along the top and a round headlamp and three small tail lamps behind it on each side.
- **Gangway door:** a black door with its window in a silver frame that stands a little proud of the panel, and the destination display above it.
- **Lower blocks:** the two white blocks below the panel stand 8 cm proud of it and fade into the corners, with a step cut into the inner end of each.
- **Skirt:** grey, up to the cab, in two blocks with the electric coupler between them and a snowplough edge right across the bottom. The space behind it is open.
- **Roof:** a radio aerial and the horn cover.
- The front is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.60 m, 3.99 m over the air conditioner, on 1,067 mm gauge. The side curves in towards the foot, as on the E233.
- Four double doors a side, 1.30 m wide: at 3.73, 7.32, 12.26 and 17.20 m from the front on the cab cars, and at 2.59, 7.53, 12.47 and 17.41 m on the middle cars. The cab side window and the crew door stand in front of the first one. The cab car with the toilet has a plain wall in place of the last window on that side.
- A blue line over the turquoise band under the windows, broken at the doors, and a turquoise line over a blue one along the top of the side.
- Air conditioner: one unit per car with an arched lid, 4.12 m long. It was a square box before.
- Pantograph: one on car 1, raised.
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
- The generator is in `generators/detailed/e131/` (`python e131_200_lowpoly.py <dir>`, then `python e131_200_textures.py <dir> <out dir>`, which writes full colour, recolourable and plain cars). It also uses parts from `e231-1000/`, `e233/` and `texkit/`.

Source: Wikipedia, "E131 series".
