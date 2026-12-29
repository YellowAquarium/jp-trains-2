# E233-0 (Chuo Line Rapid)

The 12-car E233-0 with its two double-deck Green cars, and the six cars that make it a train of 8 + 4 cars. Its cab, sides, doors, roof and air conditioners were rebuilt on 25 December and every car now carries a drawn picture. The body, cab and doors are the ones that the other E233 sets share, all but the E233-2000, which has its own front.

The cars in this repo are base models: liveries are coloured on afterwards, and the orange is a flat dark grey on its own material (`livery_stripe`), only to show where the livery goes. The generator also writes the full colour cars in the line's orange vermilion (240, 110, 40).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, display frame and lamps of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- The front display is this set's own: a glazed panel 1.55 m wide with the train number at the viewer's left, the destination beside it and a tail lamp at each end, 0.70 m from the centre line, dark on the leading cab and lit on the last one.
- Car types and numbers follow set T23; the set number stands in the corner of the windscreen.

## Formation

Car 1 leads with its headlamps on, at the Tokyo end, and car 12 is turned round with its tail lamps on, at the Takao end. This is a 12-car T set. The train of two sets is below. formation.json lists the cars front to rear, with no extra gaps. Before, it listed car 12 first; the order of the cars is the same.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e233_0` | KuHa E233-0 | cab, headlamps lit, wheelchair space | 12,543 |
| 2 | `car02_moha_e233_0` | MoHa E233-0 | pantograph, and a spare folded down at the car 1 end | 8,551 |
| 3 | `car03_moha_e232_0` | MoHa E232-0 |  | 8,287 |
| 4 | `car04_saro_e233_0` | SaRo E233-0 | Green car, double deck, toilet | 12,353 |
| 5 | `car05_saro_e232_0` | SaRo E232-0 | Green car, double deck | 12,835 |
| 6 | `car06_saha_e233_500` | SaHa E233-500 | toilet, wheelchair space | 8,163 |
| 7 | `car07_moha_e233_200` | MoHa E233-200 | pantograph | 8,320 |
| 8 | `car08_moha_e232_200` | MoHa E232-200 |  | 8,317 |
| 9 | `car09_saha_e233_0` | SaHa E233-0 |  | 8,245 |
| 10 | `car10_moha_e233_400` | MoHa E233-400 | pantograph | 8,470 |
| 11 | `car11_moha_e232_400` | MoHa E232-400 |  | 8,158 |
| 12 | `car12_kuha_e232_0` | KuHa E232-0 | cab, tail lamps lit, wheelchair space, turned round | 12,595 |
| | Total | | | 116,837 |

### The train of 8 + 4 cars

The H sets run as 8 and 4 cars, which can part. Such a train has cars 1 to 5 and 12 of the table above and six cars of its own, modelled on set H57:

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 6 | `car06_moha_e233_800` | MoHa E233-800 | pantograph, toilet, wheelchair space | 8,310 |
| 7 | `car07_moha_e232_200` | MoHa E232-200 | | 8,043 |
| 8 | `car08_kuha_e232_500` | KuHa E232-500 | cab, electric coupler, lamps off, turned round | 12,850 |
| 9 | `car09_kuha_e233_500` | KuHa E233-500 | cab, electric coupler, lamps off | 12,852 |
| 10 | `car10_moha_e233_600` | MoHa E233-600 | pantograph, and a spare folded down at the car 9 end | 8,564 |
| 11 | `car11_moha_e232_600` | MoHa E232-600 | | 8,064 |

Cars 1 to 8 couple up with cars 9 to 12, with 0.5 m left free between cars 8 and 9. formation.json holds the 12-car set only; the order of the 8 + 4 is in `viewer/formations.json`. The cars that both trains share keep the numbers of set T23.

## Cab

- **Shape:** one smooth surface. The black panel reaches up to the roof and curves back into it under a dark cap. The white pillars widen towards the foot and round softly into the side walls 0.40 m back, in one curve from top to bottom.
- **Lower lip:** a thin edge low on the front, 11 cm ahead of the stripes in the middle, that curves back and fades out before the corners. It has a hollow above it and a panel that slopes back below it, and each lower corner is cut back.
- **Skirt:** a thin plate in two white wings with a grey plate between them and two slots at the viewer's right. The space between skirt and cab is open, with only the coupler and the brackets in it.
- **Sides:** the cab side window, and a crew door with a rail on each side, a step below it and the stripe running across it.
- **Displays:** the train number is part of the display over the windscreen, so there is no screen of its own low in the windscreen.
- No JR mark, as on the other sets.
- The shape is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.65 m, lower edge of the sides 0.94 m. The sides curve in towards the foot.
- Four double doors a side: at 2.59, 7.53, 12.47 and 17.41 m on the middle cars, 3.74, 7.28, 12.22 and 17.16 m on the cab cars. The bodies of the middle cars are 19.50 m long.
- Stripes: orange from 1.433 to 1.795 m below the windows and across every door, and from 3.045 to 3.21 m along the top. On the front the orange is only on the corner posts, with a white band between them. The orange has gaps for the speaker plates and the side display.
- Air conditioner: one unit per car with an arched lid that comes down to the roof on both sides, 4.12 m long, its top 3.95 m above the rail. It was a square box before.
- Roof: a slim post and two aerials over the cab, one of them on a flat oval plate, and a small ventilator on every ordinary car.
- Pantographs: one each on cars 2, 7 and 10, at the end away from car 1, with its knee towards the end of the car, a surge arrester and a cable to the end of the car. Car 2 also carries a spare, folded down.
- Underfloor boxes: cars 1, 2, 3, 6 and 7 have their own layouts; the other cars take the layout of a car of the same type.
- Car 6 has a toilet in the corner at the end away from car 1, on the side without a window there, and a wheelchair space opposite.

## Green cars

Cars 4 and 5 are the double-deck Green cars that joined the set in 2023 and 2024. They were rebuilt from the rails up.

- 20.5 m long over the couplers, half a metre longer than the other cars, with the bogies 14.8 m apart. formation.json gives each car its length.
- Double doors a side at 3.73 and 16.75 m from the car 1 end, plain, with a step below them. The orange does not cross these doors.
- Five windows on the upper deck, which curve in with the side, and five on the lower deck, the first of them a short one on one side. The lower side is flatter between the doors than at the ends of the car.
- One wide orange band between the decks, from 1.98 to 2.59 m, and the usual stripes at the ends.
- A dark foot under the lower deck, cut out at the bogies, a raised ribbed roof over the middle, and an arched air conditioner on the low roof at each end.
- Car 4 has the toilet and the conductor's room on one side of the aisle at the end away from car 1, with one narrow window for the conductor, and the staff room and washroom on the other side, with no window. Car 5 has two windows a side at both ends.
- Ten rows of seats upstairs. Downstairs there are ten rows on one side and nine on the other, where an equipment room stands beside the short window. Each car end without a toilet has two more rows.
- The four-leaf Green car sign and the car number beside each door, and grey seats on both decks.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors stay shut and part of the body.

## Known differences

- The coupler of the cab cars is a part of its own (node `coupler`), added by `coupler.py` in `generators/detailed/texkit/` as the last step: kind `e233-plain` for cars 1 and 12, `e233-500` for cars 8 and 9 of the 8 + 4, which have the electric coupler under it and only a low bar between the wings of the skirt.
- The H sets have a newer air conditioner with other fan covers; here they have the one of the other cars.
- The underfloor boxes are simple; the cooling fans and pipes of the real ones are left out or drawn.
- Both sides of each car have the same underfloor boxes.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generators are in `generators/detailed/e233/` (the family's cab, body and picture) and `generators/detailed/e233-0/` (`python e233_0_lowpoly.py <dir>`, then `python e233_0_textures.py <dir> <out dir>`, which writes full colour, base and plain cars). The six cars of the 8 + 4 come from `e233_0_split_lowpoly.py` and `e233_0_split_textures.py`, used in the same way.

Sources: Wikipedia (Japanese), "JR東日本E233系電車"; English Wikipedia, "E233 series"; 4gousya.net for the numbers of set T23; railfile.jp and itreni.net for set H57 and its cars.
