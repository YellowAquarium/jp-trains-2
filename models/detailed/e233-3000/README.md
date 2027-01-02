# E233-3000 (Tokaido, Utsunomiya and Takasaki lines)

The E233-3000 as a 10-car and a 5-car set coupled together, with two double-deck Green cars. Its cab, sides, doors, roof and air conditioners were rebuilt on 25 December and every car now carries a drawn picture. The body, cab and doors are the ones that the other E233 sets share, all but the E233-2000, which has its own front.

The cars in this repo are base models: liveries are coloured on afterwards. The Shonan green is a flat dark grey (`livery_stripe`) and the orange a mid grey (`livery_stripe_2`), only to show where the livery goes. The generator also writes the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, display frame and lamps of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- The front destination display is the same on every E233: 1.34 m by 0.26 m, with nothing red beside it on a leading cab, because on the real trains that shows a rapid service. The tail lamps are small round lamps 0.785 m from the centre line, dark on the leading cab and lit on the last one.
- Car types and numbers follow sets E-03 (cars 1 to 10) and E-53 (cars 11 to 15); the set number stands in the corner of the windscreen.

## Formation

Car 1 leads with its headlamps on and car 15 is at the rear with its tail lamps on. Cars 10 and 11 are the coupled cabs in the middle, with their lamps off and a gap of 0.5 m between them. formation.json lists the cars front to rear. Before, it listed car 15 first; the order of the cars is the same.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e232_3000` | KuHa E232-3000 | cab, headlamps lit, toilet, wheelchair space | 13,002 |
| 2 | `car02_moha_e232_3400` | MoHa E232-3400 |  | 8,930 |
| 3 | `car03_moha_e233_3000` | MoHa E233-3000 | pantograph, and a spare folded down | 8,840 |
| 4 | `car04_saro_e232_3000` | SaRo E232-3000 | Green car, double deck | 12,574 |
| 5 | `car05_saro_e233_3000` | SaRo E233-3000 | Green car, double deck, toilet | 12,420 |
| 6 | `car06_moha_e232_3800` | MoHa E232-3800 | toilet | 8,380 |
| 7 | `car07_moha_e233_3400` | MoHa E233-3400 | pantograph | 8,498 |
| 8 | `car08_moha_e232_3000` | MoHa E232-3000 |  | 8,519 |
| 9 | `car09_moha_e233_3200` | MoHa E233-3200 | pantograph | 9,224 |
| 10 | `car10_kuha_e233_3000` | KuHa E233-3000 | cab, lamps off, toilet, wheelchair space | 13,220 |
| 11 | `car11_kuha_e232_3500` | KuHa E232-3500 | cab, lamps off, toilet, wheelchair space | 12,773 |
| 12 | `car12_moha_e232_3600` | MoHa E232-3600 |  | 8,420 |
| 13 | `car13_moha_e233_3600` | MoHa E233-3600 | pantograph, and a spare folded down | 8,858 |
| 14 | `car14_saha_e233_3000` | SaHa E233-3000 |  | 8,891 |
| 15 | `car15_kuha_e233_3500` | KuHa E233-3500 | cab, tail lamps lit, wheelchair space | 13,197 |
| | Total | | | 155,746 |

## Cab

- **Shape:** one smooth surface. The black panel reaches up to the roof and curves back into it under a dark cap. The white pillars widen towards the foot and round softly into the side walls 0.40 m back, in one curve from top to bottom.
- **Lower lip:** a thin edge low on the front, 11 cm ahead of the stripes in the middle, that curves back and fades out before the corners. It has a hollow above it and a panel that slopes back below it, and each lower corner is cut back.
- **Skirt:** a thin plate in two white wings with a grey plate between them and two slots at the viewer's right. The space between skirt and cab is open, with only the coupler and the brackets in it. The coupler is a part of its own (node `coupler`) with a flat face, a tapered pole and a real hole, so the poles of cars 10 and 11 stand in each other's holes and the faces touch. Cars 10 and 11 have the electric coupler under it, cars 1 and 15 have none. `coupler.py` in the texture kit adds it as the last step (`python coupler.py e233 CAR.glb`, `e233-plain` without the electric coupler).
- **Sides:** the cab side window, and a crew door with a rail on each side, a step below it and the stripe running across it.
- No JR mark, as on the other sets.
- The shape is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.65 m, lower edge of the sides 0.94 m. The sides curve in towards the foot.
- Four double doors a side: at 2.59, 7.53, 12.47 and 17.41 m on the middle cars, 3.74, 7.28, 12.22 and 17.16 m on the cab cars. The bodies of the middle cars are 19.50 m long.
- Stripes: orange (1.668 to 1.795 m) over green (1.433 to 1.668 m) below the windows, across the front and across every door, and green from 3.045 to 3.21 m along the top. The top stripe has gaps for the speaker plates and the side display.
- Air conditioner: one unit per car with an arched lid that comes down to the roof on both sides, 4.12 m long, its top 3.95 m above the rail. It was a square box before.
- Cab roof: a slim post and two aerials, one of them on a flat oval plate.
- Pantographs: one each on cars 3, 7, 9 and 13, at the car 1 end of each car, with its knee towards the end of the car, a surge arrester and a cable to the end of the car. Cars 3 and 13 also carry a spare, folded down.
- Underfloor boxes: the cab cars, both kinds of motor car and the trailer car each have their own layout.
- Toilets in cars 1, 5, 6, 10 and 11, each clear of the gangway door, with no window on that side. The side the toilet stands on in car 6 is not confirmed.
- Cars 1, 2, 9, 10, 14 and 15 have some seats in bays, the others have long seats only.

## Green cars

Cars 4 and 5 are double-deck Green cars, rebuilt with the same body as those of the E231-1000.

- One single door a side at each end, and the stripes cross these doors too.
- Five windows on the upper deck, which curve in with the side, and four or five on the lower deck.
- Orange (2.345 to 2.545 m) over green (1.95 to 2.345 m) between the decks. The green along the top of the ends runs from 2.995 to 3.16 m, 5 cm lower than on the other cars.
- The side is flatter between the doors than at the ends, with a darker foot below 0.83 m.
- Car 5 has the toilet and the washroom at the car 1 end, on either side of the aisle. Car 4 has the conductor's room and a staff room at the car 15 end, behind the small windows. An equipment room takes one seat place on the lower deck.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors stay shut and part of the body.

## Known differences

- The sizes of the coupler are those of the E231-1000. That only cars 10 and 11 have the electric one is from what enthusiasts write, not from a drawing.
- The underfloor boxes are simple; the cooling fans and pipes of the real ones are left out or drawn.
- Both sides of each car have the same underfloor boxes.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generators are in `generators/detailed/e233/` (the family's cab, body and picture) and `generators/detailed/e233-3000/` (`python e233_3000_lowpoly.py <dir>`, then `python e233_3000_textures.py <dir> <out dir>`, which writes full colour, base and plain cars).

Sources: English Wikipedia, "E233 series"; Wikipedia (Japanese), "JR東日本E233系電車"; 4gousya.net for the numbers of sets E-03 and E-53.
