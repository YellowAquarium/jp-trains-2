# E233-7000 (Saikyo, Kawagoe, Rinkai and Sotetsu lines), low poly

The 10-car E233-7000. Its cab, sides, doors, roof and air conditioners were rebuilt on 25 December and every car now carries a drawn picture. The body, cab and doors are the ones that the other E233 sets share, all but the E233-2000, which has its own front.

The cars in this repo are base models: liveries are coloured on afterwards: the stripes are flat dark grey on their own material (`livery_stripe`), only to show where the livery goes, and the picture holds no green. The generator also writes the full colour cars in Saikyo green (14, 152, 113).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing, display frame and lamps of the cab front. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- The front destination display is the same on every E233: 1.34 m by 0.26 m, with nothing red beside it on a leading cab, because on the real trains that shows a rapid service. The tail lamps are small round lamps 0.785 m from the centre line, dark on the leading cab and lit on the last one.
- Car types and numbers follow set 138; the set number stands in the corner of the windscreen.

## Formation

Car 1 leads with its headlamps on, at the Omiya and Kawagoe end, and car 10 is turned round with its tail lamps on, at the Shin-Kiba and Ebina end. formation.json lists the cars front to rear, with no extra gaps. Before, it listed car 10 first; the order of the cars is the same.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e232_7000` | KuHa E232-7000 | cab, headlamps lit, wheelchair space | 9,113 |
| 2 | `car02_moha_e232_7200` | MoHa E232-7200 |  | 6,012 |
| 3 | `car03_moha_e233_7200` | MoHa E233-7200 | pantograph | 6,262 |
| 4 | `car04_moha_e232_7000` | MoHa E232-7000 |  | 5,990 |
| 5 | `car05_moha_e233_7000` | MoHa E233-7000 | pantograph, and a spare folded down at the other end | 6,430 |
| 6 | `car06_saha_e233_7000` | SaHa E233-7000 |  | 6,084 |
| 7 | `car07_saha_e233_7200` | SaHa E233-7200 |  | 5,970 |
| 8 | `car08_moha_e232_7400` | MoHa E232-7400 |  | 6,090 |
| 9 | `car09_moha_e233_7400` | MoHa E233-7400 | pantograph | 6,272 |
| 10 | `car10_kuha_e233_7000` | KuHa E233-7000 | cab, tail lamps lit, wheelchair space, turned round | 9,162 |
| | Total | | | 67,385 |

## Cab

- **Shape:** one smooth surface. The black panel reaches up to the roof and curves back into it under a dark cap. The white pillars widen towards the foot and round softly into the side walls 0.40 m back, in one curve from top to bottom.
- **Lower lip:** a thin edge low on the front, 11 cm ahead of the stripes in the middle, that curves back and fades out before the corners. It has a hollow above it and a panel that slopes back below it, and each lower corner is cut back.
- **Skirt:** a thin plate in two white wings with a grey plate between them and two slots at the viewer's right. The space between skirt and cab is open, with only the coupler and the brackets in it.
- **Sides:** the cab side window, and a crew door with a rail on each side, a step below it and the stripe running across it.
- No JR mark, as on the other sets.
- The shape was measured with one camera fit over the fronts of five sets on two photos, good to about 2 cm.

## Body

- Width 2.95 m, roof 3.65 m, lower edge of the sides 0.94 m. The sides curve in towards the foot; the curve was read off the end of car 5 on a photo.
- Four double doors a side: at 2.59, 7.53, 12.47 and 17.41 m on the middle cars, 3.74, 7.28, 12.22 and 17.16 m on the cab cars. The bodies of the middle cars are 19.50 m long. Doors and windows moved by up to 27 cm to match photos of cars 5 and 10.
- Stripes: 1.433 to 1.795 m below the windows and across every door, and 3.045 to 3.21 m along the top, with gaps for the speaker plates and the side display.
- Air conditioner: one unit per car with an arched lid that comes down to the roof on both sides, 4.12 m long, its top 3.95 m above the rail. It was a square box before.
- Cab roof: a slim post and four aerials, three of them on flat oval plates, from a photo of car 10.
- Pantographs: one on each MoHa E233, at the end away from car 10, with its knee towards the end of the car, a surge arrester and a cable to the end of the car. Car 5 also carries a spare, folded down.
- Underfloor boxes from the side drawing for cars 10, 9, 8, 7 and 5; the other cars take the layout of a drawn car of the same type.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors stay shut and part of the body.

## Known differences

- The coupler is the plain one that the E231 family shares.
- The underfloor boxes are simple; the cooling fans and pipes of the real ones are left out or drawn.
- The drawing shows only one side of each car, so both sides have the same boxes.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generators are in `generators/detailed/e233/` (the family's cab, body and picture) and `generators/detailed/e233-7000/` (`python e233_7000_lowpoly.py <dir>`, then `python e233_7000_textures.py <dir> <out dir>`, which writes full colour, base and plain cars).

Sources: the side drawing by K.Y. Chung (Nanyue Express, CC BY-NC-ND 4.0, used as a reference only); the photos "Series-E233-7000 10car Kuha-E233-7028.jpg", "Series-E233-7000 9car Moha-E233-7428.jpg", "Series-E233-7000 5car Moha-E233-7028.jpg", "Series-E233-7000 3car Moha-E233-7228.jpg" and "JR East E233-7000 Series No.138 20200107.jpg" on Wikimedia Commons; photos of a KATO model of set 109; English Wikipedia, "E233 series", for the formation; 4gousya.net for the numbers of set 138.
