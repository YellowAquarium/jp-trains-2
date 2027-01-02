# Keikyu New 1000 (second generation 1000 series, stainless cars with the red film)

The 8-car New 1000 in its stainless form, with the red film and the white line along the sides. The whole set was rebuilt on 28 December: a smooth red front, the doors and windows at their real places, an arched air conditioner that sits on the roof, open space behind the skirt, and every car now carries a drawn picture.

The livery colours are flat greys in this repo, so that a livery can be coloured on: the red film and the red front are dark grey (`livery_stripe`), the white line and the white front band are mid grey (`livery_stripe_2`). The bare stainless stays as it is.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, door outlines and sill plates, the joints of the red film, pressed lines, ventilation plates, the wheelchair and pushchair signs, roof hatches, air conditioner louvres and fans, underfloor box doors, bogie and wheel faces, and the glazing, emergency door, lamps and skirt lids of the cab front.
- "KEIKYU" on the sides, "1000" on the front and the car numbers are modelled, not only drawn.
- The destination displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car numbers are those of set 1073: 1073 on car 1 to 1080 on car 8. The front carries only "1000", without the small set number.

## Formation

Car 1 leads with its headlamps on. Car 8 is at the rear with its tail lamps on and is turned round (`"flip": true`). formation.json lists the cars front to rear.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_deha_m2uc` | M2uc (DeHa) | cab, Uraga end, headlamps lit, wheelchair space | 12,939 |
| 2 | `car02_deha_m1u` | M1u (DeHa) | two pantographs | 7,360 |
| 3 | `car03_saha_tu` | Tu (SaHa) |  | 7,070 |
| 4 | `car04_deha_m1u2` | M1u' (DeHa) | one pantograph | 7,260 |
| 5 | `car05_deha_m2s` | M2s (DeHa) |  | 7,023 |
| 6 | `car06_saha_ts` | Ts (SaHa) |  | 7,193 |
| 7 | `car07_deha_m1s` | M1s (DeHa) | two pantographs | 7,430 |
| 8 | `car08_deha_m2sc` | M2sc (DeHa) | cab, Shinagawa end, tail lamps lit, wheelchair space | 13,210 |
| | Total | | | 69,485 |

## Cab

- **Shape:** the red runs round the front as one smooth surface, from the sides over the corners and into the roof. The front is upright up to the white band, leans back above it and is gently bowed.
- **Glazing:** one black area with the emergency door at the left as you face the car, the wide windscreen beside it, and the displays above them between the two headlamps.
- **White band:** from 1.54 to 1.94 m with "1000" on the right. It ends in a curve before the corner, so the corner and the sides behind it stay red.
- **Lamps:** a rounded black housing at each side below the band, with the tail lamp and an express lamp in it.
- **Skirt:** silver, with a lid on each side and an open middle. The space behind it is open, with only the coupler, its spring boxes, the bar and the step in it.
- **Roof:** two radio aerials in white frames and two dark posts.
- The shape is good to about 2 cm.

## Body

- Width 2.80 m with straight sides, roof 3.64 m, on 1,435 mm gauge. Cars are 18 m over the couplers.
- Three double doors a side, at 3.615, 9.00 and 14.385 m, 1.20 m wide. The windows between them are 2.475 m wide, those at the car ends 1.525 m.
- Red film below the windows and along the top of the side, bare stainless round the windows and along the lower edge, and a white line from 1.60 to 1.71 m.
- "KEIKYU" stands in black on a slanted panel behind the crew door of the cab cars, on both sides.
- Air conditioner: one unit per car with an arched lid, 3.50 m long, between two low casings along the shoulders of the roof. It was a square box before.
- Pantographs: two each on cars 2 and 7, one on car 4, over the bogies.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the emergency door stay shut and part of the body.

## Known differences

- The gangway bellows are not modelled, only their frame.
- The underfloor boxes are simple, and both sides of each car have the same ones.
- The bogies are the plain ones that the E231 family shares, with the wheels set out for 1,435 mm.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/keikyu-1000/` (`python keikyu_1000_lowpoly.py <dir>`, then `python keikyu_1000_textures.py <dir> <out dir>`, which writes full colour, recolourable and plain cars). It also uses parts from `e231-1000/`, `e233/` and `texkit/`.

Sources: English Wikipedia, "Keikyu N1000 series"; Wikipedia (Japanese), "京急1000形電車 (2代)".
