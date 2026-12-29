# E233-5000 (Keiyo Line)

The 10-car E233-5000, and the four cars that make it a train of 6 + 4 cars. Its cab, sides, doors, roof and air conditioners were rebuilt on 25 December and every car now carries a drawn picture. The body, cab and doors are the ones that the other E233 sets share, all but the E233-2000, which has its own front.

The cars in this repo are base models: liveries are coloured on afterwards, and the stripes are flat dark grey on their own material (`livery_stripe`), only to show where the livery goes, and the picture holds no colour of the line. The generator also writes the full colour cars in Keiyo red (201, 36, 47).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, display frame and lamps of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- The front destination display is the same on every E233: 1.34 m by 0.26 m, with nothing red beside it on a leading cab, because on the real trains that shows a rapid service. The tail lamps are small round lamps 0.785 m from the centre line, dark on the leading cab and lit on the last one.
- Car types and numbers follow set 514; the set number stands in the corner of the windscreen.

## Formation

A 10-car fixed set, like sets 501 to 520. The train of two sets is below. Car 1 leads with its headlamps on, at the Tokyo end, and car 10 is turned round with its tail lamps on, at the Soga end. formation.json lists the cars front to rear, with no extra gaps. Before, it listed car 10 first; the order of the cars is the same.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e232_5000` | KuHa E232-5000 | cab, headlamps lit, wheelchair space | 12,633 |
| 2 | `car02_moha_e232_5200` | MoHa E232-5200 |  | 8,191 |
| 3 | `car03_moha_e233_5200` | MoHa E233-5200 | pantograph | 8,494 |
| 4 | `car04_moha_e232_5000` | MoHa E232-5000 |  | 8,158 |
| 5 | `car05_moha_e233_5000` | MoHa E233-5000 | pantograph, and a spare folded down at the other end | 8,707 |
| 6 | `car06_saha_e233_5500` | SaHa E233-5500 |  | 8,287 |
| 7 | `car07_saha_e233_5000` | SaHa E233-5000 |  | 8,116 |
| 8 | `car08_moha_e232_5400` | MoHa E232-5400 |  | 8,308 |
| 9 | `car09_moha_e233_5400` | MoHa E233-5400 | pantograph | 8,509 |
| 10 | `car10_kuha_e233_5000` | KuHa E233-5000 | cab, tail lamps lit, wheelchair space, turned round | 12,731 |
| | Total | | | 92,134 |

### The train of 6 + 4 cars

Some sets run as 6 and 4 cars, which part on the way. Such a train has cars 1 to 5 and 10 of the table above and four cars of its own, modelled on sets 552 and F52:

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 6 | `car06_kuha_e233_5500` | KuHa E233-5500 | cab, electric coupler, lamps off, turned round | 12,948 |
| 7 | `car07_kuha_e232_5500` | KuHa E232-5500 | cab, electric coupler, lamps off | 12,941 |
| 8 | `car08_moha_e232_5600` | MoHa E232-5600 | | 8,343 |
| 9 | `car09_moha_e233_5600` | MoHa E233-5600 | pantograph, and a spare folded down at the other end | 8,760 |

Cars 1 to 6 couple up with cars 7 to 10, with 0.38 m left free between cars 6 and 7. All middle cars point the same way as in the set of 10. formation.json holds the set of 10 only; the order of the 6 + 4 is in `viewer/formations.json`. The cars that both trains share keep the numbers of set 514.

## Cab

- **Shape:** one smooth surface. The black panel reaches up to the roof and curves back into it under a dark cap. The white pillars widen towards the foot and round softly into the side walls 0.40 m back, in one curve from top to bottom.
- **Lower lip:** a thin edge low on the front, 11 cm ahead of the stripes in the middle, that curves back and fades out before the corners. It has a hollow above it and a panel that slopes back below it, and each lower corner is cut back.
- **Skirt:** a thin plate in two white wings with a grey plate between them and two slots at the viewer's right. The space between skirt and cab is open, with only the coupler and the brackets in it.
- **Sides:** the cab side window, and a crew door with a rail on each side, a step below it and the stripe running across it.
- No JR mark, as on the other sets.
- The shape is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.65 m, lower edge of the sides 0.94 m. The sides curve in towards the foot.
- Four double doors a side: at 2.59, 7.53, 12.47 and 17.41 m on the middle cars, 3.74, 7.28, 12.22 and 17.16 m on the cab cars. The bodies of the middle cars are 19.50 m long.
- Stripes: 1.433 to 1.795 m below the windows and across every door, and 3.045 to 3.21 m along the top, with gaps for the speaker plates and the side display.
- Air conditioner: one unit per car with an arched lid that comes down to the roof on both sides, 4.12 m long, its top 3.95 m above the rail. It was a square box before.
- Cab roof: a slim post and four aerials, three of them on flat oval plates.
- One small ventilator on the roof of each car, near the end away from the pantograph; on car 5 beside the air conditioner.
- Pantographs: one on each MoHa E233, at the end away from car 10, with its knee towards the end of the car, a surge arrester and a cable to the end of the car. Car 5 also carries a spare, folded down.
- Cars 10, 9, 8, 6 and 5 have their own underfloor box layouts; the other cars take the layout of a car of the same type.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors stay shut and part of the body.

## Known differences

- The coupler of the cab cars is a part of its own (node `coupler`), added by `coupler.py` in `generators/detailed/texkit/` as the last step, with its face 0.19 m ahead of the car. Cars 6 and 7 of the 6 + 4 have the electric coupler under it, whose size is that of the other E233 sets, not measured.
- The third aerial on the roof of car 7 of the 6 + 4 stands at an estimated distance from the middle.
- The underfloor boxes are simple; the cooling fans and pipes of the real ones are left out or drawn.
- Both sides of each car have the same underfloor boxes. The four cars of the 6 + 4 have different ones on each side.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generators are in `generators/detailed/e233/` (the family's cab, body and picture) and `generators/detailed/e233-5000/` (`python e233_5000_lowpoly.py <dir>`, then `python e233_5000_textures.py <dir> <out dir>`, which writes full colour, base and plain cars). The four cars of the 6 + 4 come from `e233_5000_split_lowpoly.py` and `e233_5000_split_textures.py`, used in the same way.

Sources: English Wikipedia, "E233 series", for the formation; 4gousya.net for the numbers of sets 514, 552 and F52. The gap of the 6 + 4 is the middle of five measurements, from 0.35 to 0.42 m.
