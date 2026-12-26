# E235-0 (Yamanote Line), low poly

The E235-0 as the 11-car set of the Yamanote Line. The whole set was rebuilt on 25 December, cab, sides, doors, roof and underfloor, and every car now carries a drawn picture. It had 10 cars before, some of them facing the wrong way. The body, cab and doors are shared with the E235-1000.

The cars in this repo are base models: liveries are coloured on afterwards. The green of the frame, the dots, the doors and the fields over them is a flat dark grey (`livery_stripe`), only to show where the livery goes. The generator also writes the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames and rubbers, pane bars, door outlines, hatches, car type and number, roof seams and walkways, air conditioner grilles, underfloor box doors, bogie and wheel faces, and the glazing and lamps of the cab front.
- The destination and train number displays are plain dark panels, left blank, each kind with its own material: `display_front_destination`, `display_front_number` and `display_side_destination`.
- Car types and numbers follow set 31 as it ran on the Yamanote Line with 11 cars; the set number stands in the corner of the windscreen.

## Formation

Car 1 leads with its headlamps on and car 11 is at the rear with its tail lamps on, turned round (`flip: true`). formation.json lists the cars front to rear.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha_e234` | KuHa E234 | cab, headlamps lit | 13,813 |
| 2 | `car02_moha_e234` | MoHa E234 | two aerials | 7,368 |
| 3 | `car03_moha_e235` | MoHa E235 | pantograph | 7,202 |
| 4 | `car04_saha_e235` | SaHa E235 |  | 6,896 |
| 5 | `car05_moha_e234` | MoHa E234 |  | 7,070 |
| 6 | `car06_moha_e235` | MoHa E235 | pantograph, and a spare folded down | 7,428 |
| 7 | `car07_saha_e234` | SaHa E234 |  | 6,916 |
| 8 | `car08_moha_e234` | MoHa E234 |  | 7,066 |
| 9 | `car09_moha_e235` | MoHa E235 | pantograph | 7,280 |
| 10 | `car10_saha_e235_4600` | SaHa E235-4600 | came from an E231-500 set: last door 0.67 m further forward, two windows behind it | 7,058 |
| 11 | `car11_kuha_e235` | KuHa E235 | cab, tail lamps lit | 13,668 |
| | Total | | | 91,765 |

Set 31 has since moved to the Chuo-Sobu Line in yellow, with 10 cars. For that set leave out car 10 and run the cars the other way round, car 11 first.

## Cab

- **Frame:** one rounded rim round the whole front, 8 cm wide, with true curves at all four corners. Its top is flat and stands 7 cm over the roof, its back edge is one straight upright line 0.38 m behind the front, and its foot slopes back under the car.
- **Front panel:** black and flat, 4.5 cm behind the rim, with a pale bar between the destination display and the windscreen. The lamps are square units, headlamp above and tail lamp below.
- **Dots:** 16 rows of squares that grow until they meet like a chess board and then turn into gaps that shrink. They are cut into the panel, so no layer lies on another and they take the livery's colour.
- **Below:** a hollow between the panel and the rim, an opening for the coupler, and a skirt made as one bent plate with a notch. The space behind the skirt is open.
- **Sides:** the cab side window, and a crew door with a curved handrail on each side.
- No JR mark, as on the other sets.
- The shape is good to about 2 cm.

## Body

- Width 2.95 m, roof 3.62 m, lower edge of the sides 0.95 m. The sides curve in towards the foot.
- Four double doors a side: at 2.59, 7.53, 12.47 and 17.41 m on the middle cars, 3.75, 7.28, 12.22 and 17.16 m on the cab cars. Over each door a field of the livery's colour, 1.25 m wide.
- Windows with round corners and one pane bar in the wide ones.
- Air conditioner: one unit per car, an arched lid on a low casing, 4.09 m long, its top 4.03 m above the rail. It was a square box before, and two flat plates on the roof that the real train does not have are gone.
- Pantographs on cars 3, 6 and 9, at the car 1 end of each car.
- Underfloor boxes: the cab cars, both kinds of motor car and the three kinds of trailer each have their own layout.
- Long seats throughout. The signs by the last door mark the space for wheelchairs and pushchairs that every car has.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors stay shut and part of the body.

## Files

- One .glb per car and `formation.json`, which lists each car's file, whether it is turned round, the gap in front of it and its length.
- The generators are `generators/detailed/e235-0/e235_0_lowpoly.py` (shape) and `e235_0_textures.py` (pictures, and the base and full colour versions). The parts shared with the E235-1000 are in `generators/detailed/e235/`.
- Metres, Y up, rail top at 0. The wheels are on 1,067 mm gauge, 0.86 m across, 1,000 mm back to back.

## Not certain

- Which underfloor box is which is simplified to blocks and louvres; their places and lengths follow the real cars.
- The seat colour is approximate.

## Sources

- Formation and car types: E235 series, English and Japanese Wikipedia, https://en.wikipedia.org/wiki/E235_series and https://ja.wikipedia.org/wiki/JR東日本E235系電車
