# E233-2000 (Joban Line local trains, through to the Chiyoda and Odakyu lines), low poly

The 10-car E233-2000 in the emerald green of the Joban Line local trains. The whole set was rebuilt on 25 December: the narrow body for the subway, the E233-2000's own front, the roof and the air conditioners, and every car now carries a drawn picture. The skirt, pantographs and doors are the ones that the other E233 sets use.

The cars in this repo are base models: liveries are coloured on afterwards. The emerald is a flat dark grey on its own material (`livery_stripe`), only to show where the livery goes, and the picture holds no emerald. The generator also writes the full colour cars in emerald (20, 176, 142).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, emergency door, display frames and lamps of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- The front destination display is 0.97 m by 0.20 m, in a wider panel that also holds the two tail lamps. These are dark on the leading cab and lit on the last one. The train number display is on the emergency door.
- Car types and numbers follow set 1 of Matsudo; the set number stands on a card in the windscreen and in small figures on the emergency door.

## Formation

Car 1 leads with its headlamps on, at the Yoyogi-Uehara end, and car 10 is turned round with its tail lamps on, at the Toride end. formation.json lists the cars front to rear, with no extra gaps. Before, it listed car 10 first; the order of the cars is the same.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e232_2000` | KuHa E232-2000 | cab, headlamps lit | 7,979 |
| 2 | `car02_moha_e232_2200` | MoHa E232-2200 | wheelchair space | 5,606 |
| 3 | `car03_moha_e233_2200` | MoHa E233-2200 | pantograph | 5,844 |
| 4 | `car04_saha_e233_2000` | SaHa E233-2000 |  | 5,536 |
| 5 | `car05_moha_e232_2000` | MoHa E232-2000 |  | 5,640 |
| 6 | `car06_moha_e233_2000` | MoHa E233-2000 | pantograph, and a spare folded down at the other end | 6,050 |
| 7 | `car07_saha_e233_2200` | SaHa E233-2200 |  | 5,516 |
| 8 | `car08_moha_e232_2400` | MoHa E232-2400 |  | 5,684 |
| 9 | `car09_moha_e233_2400` | MoHa E233-2400 | pantograph, wheelchair space | 5,854 |
| 10 | `car10_kuha_e233_2000` | KuHa E233-2000 | cab, tail lamps lit, turned round | 8,028 |
| | Total | | | 61,737 |

## Cab

- **Shape:** a flat black front, 2.50 m wide, that stands upright up to the windscreen and then leans back 0.20 m towards the top, where a dark cap rounds over into the roof. An upright white post on each side rounds softly into the side wall, in one curve from the band up to the roof.
- **Emergency door:** at the left as you face the car, with its own window. Its outline runs down through the band and the silver panel.
- **Band and lamps:** emerald from 1.433 to 1.778 m, with a black housing at each end that leaves a thin line of green above and below it. The headlamps are 0.90 m from the centre line.
- **Foot:** a silver panel, and below it a pale beam that stands 4 cm proud of the front, with rounded ends and an opening for the coupler.
- **Skirt:** two white wings with a grey plate between them, two slots and a notch at the viewer's right. The space behind it is open, with only the coupler and the brackets in it.
- **Roof:** a slim post, two aerials on flat plates and a pair of thin rods on one foot.
- No JR mark, as on the other sets.
- The shape is good to about 3 cm.

## Body

- Width 2.77 m with straight sides, roof 3.65 m, lower edge of the sides 0.93 m, floor 1.13 m.
- Four double doors a side, 4.79 m apart: at 2.82, 7.61, 12.39 and 17.18 m on the middle cars, 2.76, 7.55, 12.34 and 17.13 m on the cab cars. The bodies of the middle cars are 19.50 m long.
- Windows from 1.93 to 2.86 m with one pane bar each, and a single window at each car end.
- Stripe: emerald from 1.448 to 1.796 m below the windows, across every door and the crew door. There is none above the windows.
- Air conditioner: one unit per car with an arched lid that comes down to the roof on both sides, 4.11 m long, its top 4.06 m above the rail. It was a square box before.
- One small ventilator on every roof.
- Pantographs: one each on cars 3, 6 and 9, at the car 1 end of each car. Car 6 also carries a spare, folded down.
- Underfloor boxes: the cab cars, both kinds of motor car and the trailer cars each have their own layout.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the emergency door stay shut and part of the body.

## Known differences

- The real sides lean in very slightly; here they are upright.
- The Chiyoda Line radio aerial on car 7 is left out.
- The coupler is the plain one that the E231 family shares.
- The underfloor boxes are simple, and both sides of each car have the same ones.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generators are in `generators/detailed/e233/` (skirt, pantographs and other shared parts) and `generators/detailed/e233-2000/` (`python e233_2000_lowpoly.py <dir>`, then `python e233_2000_textures.py <dir> <out dir>`, which writes full colour, base and plain cars).

Sources: English Wikipedia, "E233 series"; Wikipedia (Japanese), "JR東日本E233系電車"; 4gousya.net for the numbers of set 1.
