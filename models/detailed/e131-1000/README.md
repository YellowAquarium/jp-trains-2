# E131-1000 (Tsurumi line)

The 3-car E131-1000 of the Tsurumi line, on a narrower body than the other E131 sets and with upright sides. The whole set was rebuilt on 28 December: a smooth cab front, an arched air conditioner that sits on the roof, open space behind the skirt, and every car now carries a drawn picture. Doors, windows, roof and underfloor boxes stand where they are on the real cars. Its generator is the one of the other E131 sets, with sizes and a cab of its own.

The livery colours are flat greys in this repo, so that a livery can be coloured on: the yellow band is dark grey (`livery_stripe`) and the sky blue band is mid grey (`livery_stripe_2`). On the front, below each windscreen, the dots are light grey and grey: yellow (`livery_dot`), with four red brown ones at the outer foot of each group (`livery_dot_2`). The bare stainless stays as it is; the frame round the front and the two blocks below it are in the sky blue too.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, door outlines and sill plates, pressed lines, the wheelchair and pushchair signs, the car number signs, door buttons, the ribbed mats and gutters of the roof, air conditioner louvres and fans, underfloor box doors, bogie and wheel faces, and the glazing, middle door, lamps and vents of the cab front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`.
- Car numbers are those of set T1: クモハE131-1001, モハE131-1001 and クハE130-1001, with "T1" behind the windscreen. A small sign beside the doors gives the number of the car in the set.

## Formation

Car 1 leads with its headlamps on, at the Ogimachi end. Car 3 is at the rear with its tail lamps on and is turned round (`"flip": true`). formation.json lists the cars front to rear.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kumoha_e131_1000` | KuMoHa E131-1000 | cab, headlamps lit, single arm pantograph at its inner end, slim aerial in front of the air conditioner | 13,580 |
| 2 | `car02_moha_e131_1000` | MoHa E131-1000 | middle car, single arm pantograph at the car 3 end | 7,794 |
| 3 | `car03_kuha_e130_1000` | KuHa E130-1000 | cab, tail lamps lit, flat round aerial at its inner end | 13,544 |
| | Total | | | 34,918 |

## Cab

- **Shape:** one smooth surface. The sky blue frame rounds over from the front into the sides and the roof, and the black panel in it is gently bowed, upright at the bottom and leaning back towards the top.
- **Glazing:** two windscreens up to the top of the panel, each in a dark frame, with a round headlamp and three small tail lamps behind the top.
- **Door in the middle:** only there for the looks, black like the panel, in a shallow recess. It has a window and two bright foot plates and no steel frame. The destination display stands above it.
- **Lower blocks:** two sky blue blocks below the panel stand about 9 cm proud of it and fade into the corners, with their inner ends cut at an angle.
- **Skirt:** one dark grey piece with raised sides and widely rounded corners, leaning back towards its foot. No electric coupler. The space behind it is open.
- **Roof:** a thick dark radio aerial.
- The front is good to about 2 cm.

## Body

- Width 2.778 m with upright sides from the sill to the roof edge, roof 3.60 m, 3.99 m over the air conditioner, on 1,067 mm gauge.
- Four double doors a side, 1.30 m wide: at 3.72, 7.38, 12.20 and 17.01 m from the front on the cab cars, and at 2.78, 7.59, 12.41 and 17.22 m on the middle car. The cab side window and the crew door stand in front of the first one.
- A sky blue line over the yellow band under the windows, broken at the doors, and a yellow line over a sky blue one along the top of the side, broken at the cameras, the small plates and the display.
- Air conditioner: one unit per car with an arched lid, 4.09 m long. It was a square box before.
- Pantographs: one each on cars 1 and 2, raised.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the door on the front stay shut and part of the body.

## Known differences

- The seats are plain long benches.
- The gangway bellows are not modelled, only their frame.
- The underfloor boxes are simple, and both sides of each car have the same ones.
- The bogies are the ones that the E231 family shares.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e131/` (`python e131_1000_lowpoly.py <dir>`, then `python e131_1000_textures.py <dir> <out dir>`, which writes full colour, recolourable and plain cars). It also uses parts from `e231-1000/`, `e233/` and `texkit/`.

Sources: itreni.net and Hobidas (formation, pantographs, meaning of the colours); Wikipedia, "E131 series" (size of the body).
