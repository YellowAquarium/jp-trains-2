# E233-8500 (Nambu Line, set N36), low poly

The only 6-car E233-8500, set N36, converted in 2017 from E233-0 set Ao670 of the Ome and Itsukaichi lines. Its cab, sides, doors, roof and air conditioners were rebuilt on 25 December and every car now carries a drawn picture. The body, cab and doors are the ones that the other E233 sets share, all but the E233-2000, which has its own front.

The cars in this repo are base models: liveries are coloured on afterwards, and the stripes are flat greys on their own materials, only to show where the livery goes: the yellow is dark grey (`livery_stripe`), the orange mid grey (`livery_stripe_2`) and the thin brown one nearly black (`livery_stripe_3`). The rings of the emblem use the same materials, and its green ring has its own (`livery_emblem`). The generator also writes the full colour cars in the line's yellow (252, 204, 40), orange (228, 104, 32) and brown (80, 34, 22).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, display frame and lamps of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- The front destination display is the same on every E233: 1.34 m by 0.26 m, with nothing red beside it on a leading cab, because on the real trains that shows a rapid service. The tail lamps are small round lamps 0.785 m from the centre line, dark on the leading cab and lit on the last one.
- Car types and numbers are those of set N36; the set number stands in the corner of the windscreen.

## Formation

Car 1 leads with its headlamps on, at the Kawasaki end, and car 6 is turned round with its tail lamps on, at the Tachikawa end. formation.json lists the cars front to rear, with no extra gaps. Before, it listed car 6 first; the order of the cars is the same.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e233_8570` | KuHa E233-8570 | cab, headlamps lit, wheelchair space | 9,719 |
| 2 | `car02_moha_e233_8570` | MoHa E233-8570 | pantograph, and a spare folded down at the Kawasaki end | 6,840 |
| 3 | `car03_moha_e232_8570` | MoHa E232-8570 |  | 6,514 |
| 4 | `car04_moha_e233_8770` | MoHa E233-8770 | pantograph | 6,638 |
| 5 | `car05_moha_e232_8770` | MoHa E232-8770 |  | 6,502 |
| 6 | `car06_kuha_e232_8528` | KuHa E232-8528 | cab, tail lamps lit, electric coupler, turned round | 9,799 |
| | Total | | | 46,012 |

## Cab

- **Shape:** one smooth surface. The black panel reaches up to the roof and curves back into it under a dark cap. The white pillars widen towards the foot and round softly into the side walls 0.40 m back, in one curve from top to bottom.
- **Lower lip:** a thin edge low on the front, 11 cm ahead of the stripes in the middle, that curves back and fades out before the corners. It has a hollow above it and a panel that slopes back below it, and each lower corner is cut back.
- **Skirt:** a thin plate in two white wings with a grey plate between them and two slots at the viewer's right. The space between skirt and cab is open, with only the coupler and the brackets in it.
- **Sides:** the cab side window, and a crew door with a rail on each side, a step below it and the stripe running across it.
- What it kept from its first life: the train number is part of the display over the windscreen instead of a screen of its own, and car 6 has an electric coupler, a box under the coupler.
- No JR mark, as on the other sets.
- The shape is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.65 m, lower edge of the sides 0.94 m. The sides curve in towards the foot.
- Four double doors a side: at 2.59, 7.53, 12.47 and 17.41 m on the middle cars, 3.74, 7.28, 12.22 and 17.16 m on the cab cars. The bodies of the middle cars are 19.50 m long.
- Stripes: brown from 1.433 to 1.475 m, orange up to 1.585 m and yellow up to 1.795 m, below the windows, across every door and on the front, and yellow from 3.045 to 3.21 m along the top, with gaps for the speaker plates and the side display.
- Air conditioner: one unit per car with an arched lid that comes down to the roof on both sides, 4.12 m long, its top 3.95 m above the rail. It was a square box before.
- Cab roof: a slim post and two aerials, one of them on a flat oval plate.
- Pantographs: one each on cars 2 and 4, at the end away from car 1, with its knee towards the end of the car, a surge arrester and a cable to the end of the car. Car 2 also carries a spare, folded down.
- Underfloor boxes: every type of car has its own layout.
- Cab cars: the Nambu Line emblem behind the crew door, a half disc of coloured rings with a skyline across its foot, and a skyline with the line's name along the stripes between the second and third doors. Both are simplified drawings.
- Seats: red-brown cushions with mustard backs.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors stay shut and part of the body.

## Known differences

- The coupler is the plain one that the E231 family shares.
- The underfloor boxes are simple; the cooling fans and pipes of the real ones are left out or drawn.
- Both sides of each car have the same underfloor boxes.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generators are in `generators/detailed/e233/` (the family's cab, body and picture) and `generators/detailed/e233-8500/` (`python e233_8500_lowpoly.py <dir>`, then `python e233_8500_textures.py <dir> <out dir>`, which writes full colour, base and plain cars).

Sources: Wikipedia (Japanese), "JR東日本E233系電車"; Enpedia.
