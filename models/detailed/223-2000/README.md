# JR West 223-2000 (Kyoto, Kobe and Biwako lines)

The 223-2000 as a 12-car Special Rapid: an 8-car W set and a 4-car V set, coupled cab to cab. Its sides, doors, roof, air conditioners, pantographs and interior were rebuilt on 28 December and every car now carries a drawn picture. The shape of the cab is the one it had before.

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the brown round the windows is dark grey (`livery_stripe`), the beige is mid grey (`livery_stripe_2`), the brown line is grey (`livery_stripe_3`), the blue line is a darker grey (`livery_stripe_4`) and the white line is light grey (`livery_stripe_5`). The generator also writes the full colour cars. The set has no entry in the mod yet; it is listed in the model status sheet as JRW 223-2000 (6000).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, posts and opening sashes, door outlines and hoods, push buttons, side lamps, car type and number, roof ribs, the slots and louvres of the air conditioners, underfloor box doors, bogie and wheel faces, the ribbed car ends, and the glazing, door and lamps of the cab front.
- The displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` over the through door and `display_side_destination` on the sides, where a small panel for the type of service stands beside the larger one for the destination.
- Car types and numbers follow set W15 (cars 1 to 8) and set V8 (cars 9 to 12); the set number stands in the window of the through door.

## Formation

Car 1 leads with its headlamps on and car 12 is at the rear with its tail lamps on. Cars 8 and 9 are the coupled cabs in the middle, with their lamps off. formation.json lists the cars front to rear; cars 8, 10, 11 and 12 are turned round (`"flip": true`). The last four cars were numbered the other way round before and are in their real order now.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha222_2000` | KuHa 222-2000 | cab, headlamps lit, toilet, wheelchair space | 15,331 |
| 2 | `car02_moha223_2000` | MoHa 223-2000 | pantograph | 9,855 |
| 3 | `car03_saha223_2000` | SaHa 223-2000 |  | 9,507 |
| 4 | `car04_saha223_2000` | SaHa 223-2000 |  | 9,347 |
| 5 | `car05_moha222_2000` | MoHa 222-2000 | pantograph | 9,923 |
| 6 | `car06_saha223_2000` | SaHa 223-2000 |  | 9,535 |
| 7 | `car07_saha223_2000` | SaHa 223-2000 |  | 9,336 |
| 8 | `car08_kumoha223_2000` | KuMoHa 223-2000 | cab, lamps off, pantograph at its inner end | 16,188 |
| 9 | `car09_kuha222_2000` | KuHa 222-2000 | cab, lamps off, toilet, wheelchair space | 15,493 |
| 10 | `car10_moha222_2000` | MoHa 222-2000 | pantograph | 9,971 |
| 11 | `car11_saha223_2000` | SaHa 223-2000 |  | 9,335 |
| 12 | `car12_kumoha223_2000` | KuMoHa 223-2000 | cab, tail lamps lit, pantograph at its inner end | 16,089 |
| | Total | | | 139,910 |

Car 5 and car 10 are MoHa 222, as in the real W15 and V8.

## Cab

- **Shape:** unchanged. A forward-pointing wedge: the face stands upright from the lamps to 2.35 m and leans back from there to the roof, with large round corners that the windscreens wrap round.
- **Front:** the through door with its window and a handle bar, the display over it, a wiper on each windscreen, and a housing on each side with two headlamps over a tail lamp strip.
- **Anti-fall plates:** at both corners, silver with a dark rubber front edge, fitted to the real trains from 2015.
- **Skirt:** a smooth silver plate either side of the coupler. The space behind it is open.
- **Coupler:** a part of its own (node `coupler`) with a flat face, a tapered pole and a real hole, so the poles of cars 8 and 9 stand in each other's holes and the faces touch. All four cabs have the electric coupler under it. `coupler.py` in the texture kit adds it as the last step (`python coupler.py 223 CAR.glb`).
- No JR mark, as on the other sets.

## Body

- Width 2.95 m, roof 3.62 m, lower edge of the sides 0.95 m, on 1,067 mm gauge. The cars are 20 m over the couplers.
- Three 1.30 m double doors a side: at 3.00, 10.00 and 16.95 m on the cab cars, 3.07, 10.00 and 16.93 m on the middle cars. Between them runs one long band of five panes, with an opening sash at the top of the second and the fourth, and there is one window at each car end.
- Stripes under the windows: white (1.71 to 1.80 m), brown (1.674 to 1.71 m), blue (1.64 to 1.674 m) and beige (1.41 to 1.64 m), across every door. On the front the beige ends just above the lamps, with steel round them.
- Air conditioners: two low units per car, each a steel casing with slots along its foot and an arched lid, between two light caps that round over at the ends. Their top is 3.96 m above the rail.
- Pantographs: diamond shaped with crossed lower arms, on cars 2, 5, 8, 10 and 12, with a surge arrester and a box beside them. These cars also have the bare base for a second one at the other end.
- Cab roof: a horn on the driver's side and an aerial post, which stands in the middle of the roof on the KuMoHa.
- Underfloor boxes: motor cars, trailer cars and the KuHa each have their own layout.
- Toilets in cars 1 and 9, in the right-hand corner of the inner end, clear of the gangway door, with a plain wall outside. There is a wheelchair space opposite.
- Interior: brown seats in rows of 2 + 2.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the through door on the cab front stay shut and part of the body.

## Known differences

- The skirt is simpler and taller than the real one, which is a low plate with open equipment above it.
- The underfloor boxes are simple, and both sides of each car have the same ones.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- One generator builds all six 223 sets: `generators/detailed/jrw223/` (`python jrw223_lowpoly.py <dir>/223-2000`, then `python jrw223_textures.py <dir>/223-2000 <out dir>`, which writes full colour, base and plain cars).

Sources: Wikipedia, "223 series" (dimensions, formations, pantographs); Wikipedia (Japanese), "JR西日本223系電車"; Pixiv Encyclopedia, "223系" (formations); JR Rolling Stock, 223-2500 page (body and doors shared with the 223-2000); 4gousya.net for the numbers of set W15; design-the-sight.com for the seats.
