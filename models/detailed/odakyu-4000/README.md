# Odakyu 4000 series (second generation)

The 10-car Odakyu 4000 of the Odawara, Enoshima and Tama lines, which also runs through to the Chiyoda Line and the Joban Line. The whole set was rebuilt on 28 December: its own front with a slim blue cap, the narrow body for the subway, the doors in their bare steel frames, the roof and the air conditioners, and every car now carries a drawn picture.

The set runs in one livery only, so it keeps its colours in the repo.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and pane bars, door outlines and sill plates, pressed lines, ventilation plates, side lamps, hatches, car numbers, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, emergency door, lamps and skirt seams of the cab front.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` and `display_side_destination`. The front has no train number display.
- Car numbers are those of the third set, 4053: 4553 on car 1 to 4053 on car 10, small and blue on the sides and white on the front.

## Formation

Car 1 leads with its headlamps on and is turned round (`"flip": true`), and car 10 is at the rear with its tail lamps on. formation.json lists the cars front to rear. Before, it listed car 10 first; the order of the cars is the same.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_4550` | KuHa 4550 (Tc2) | cab, headlamps lit, wheelchair space, turned round | 10,623 |
| 2 | `car02_deha_4500` | DeHa 4500 (M6) |  | 7,242 |
| 3 | `car03_deha_4400` | DeHa 4400 (M5) | pantograph | 7,517 |
| 4 | `car04_saha_4450` | SaHa 4450 (T2) |  | 7,121 |
| 5 | `car05_saha_4350` | SaHa 4350 (T1) |  | 7,217 |
| 6 | `car06_deha_4300` | DeHa 4300 (M4) |  | 7,334 |
| 7 | `car07_deha_4200` | DeHa 4200 (M3) | pantograph | 7,367 |
| 8 | `car08_deha_4100` | DeHa 4100 (M2) |  | 7,343 |
| 9 | `car09_deha_4000` | DeHa 4000 (M1) | pantograph | 7,532 |
| 10 | `car10_kuha_4050` | KuHa 4050 (Tc1) | cab, tail lamps lit, wheelchair space | 10,721 |
| | Total | | | 80,017 |

## Cab

- **Shape:** a black and blue front, 2.50 m wide and gently bowed, that leans back 0.26 m towards the top. A rounded silver post on each side runs up from the foot to the roof in one curve.
- **Cap:** the blue above the windscreen is a slim band that follows the arch of the roof and rounds over into it.
- **Emergency door:** at the left as you face the car, with its own window and wiper. Its outline runs down through the blue and the silver chin.
- **Band and lamps:** blue from 1.29 to 1.79 m, with a rounded black housing at each end that holds a headlamp on the outside and a tail lamp on the inside.
- **Chin:** silver, folding back under the blue, with an opening for the coupler.
- **Skirt:** tall and grey, with a wing folded back at each side, two seams and the lid of a locker at the viewer's right. The space behind it is open, with only the coupler, its bar and the brackets in it.
- **Roof:** a cranked aerial, a round one beside it and two posts on flat plates.
- No Odakyu mark, as with the operators' marks on the other sets.
- The shape is good to about 3 cm.

## Body

- Width 2.77 m with straight sides, roof 3.65 m, lower edge of the sides 0.945 m, floor 1.13 m, on 1,067 mm gauge.
- Four double doors a side, 4.82 m apart: at 2.77, 7.59, 12.41 and 17.23 m on the middle cars, 2.76, 7.54, 12.36 and 17.18 m on the cab cars. The bodies of the middle cars are 19.50 m long.
- Windows from 1.935 to 2.86 m with one pane bar each, and a single window at each car end.
- Stripe: blue from 1.49 to 1.787 m, across the door leaves and the crew door but not across the bare frames round them.
- Air conditioner: one unit per car with an arched lid, 4.11 m long, its top 4.01 m above the rail, between two low casings along the shoulders of the roof. It was a square box before.
- One small ventilator on every roof.
- Pantographs: one each on cars 3, 7 and 9, at the car 1 end of each car. They stood at the other end before.
- Underfloor boxes: the cab cars, both kinds of motor car and both kinds of trailer car each have their own layout.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the emergency door stay shut and part of the body.

## Known differences

- The gangway bellows are not modelled, only their frame.
- The underfloor boxes are simple, and both sides of each car have the same ones.
- The bogies are the plain ones that the E231 family shares.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/odakyu-4000/` (`python odakyu_4000_lowpoly.py <dir>`, then `python odakyu_4000_textures.py <dir> <out dir>`, which writes full colour, recolourable and plain cars). It also uses parts from `e231-1000/`, `e233/` and `texkit/`.

Sources: English Wikipedia, "Odakyu 4000 series"; Wikipedia (Japanese), "小田急4000形電車 (2代)"; 4gousya.net for the numbers of set 4053.
