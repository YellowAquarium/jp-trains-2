# JR West 223-1000 (Kyoto, Kobe and Biwako lines)

The 223-1000 as an 8-car W set for the Special Rapid. The sides, doors, roof, air conditioners, pantographs and interior were rebuilt on 28 December and every car now carries a drawn picture. The shape of the cab is the one it had before.

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the brown between the windows is dark grey (`livery_stripe`), the beige is mid grey (`livery_stripe_2`), the brown line is grey (`livery_stripe_3`), the blue line is a darker grey (`livery_stripe_4`) and the white line is light grey (`livery_stripe_5`). The generator also writes the full colour cars. The set has no entry in the mod yet; it is listed in the model status sheet as JRW 223-1000.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, posts and opening sashes, door outlines and hoods, push buttons, side lamps, car type and number, roof ribs, the slots and louvres of the air conditioners, underfloor box doors, bogie and wheel faces, the ribbed car ends, and the glazing, door and lamps of the cab front.
- The displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` over the through door and `display_side_destination` on the sides, where a small panel for the type of service stands beside the larger one for the destination.
- Car types and numbers follow set W3, whose number stands in the window of the through door.

## Formation

Car 1 leads with its headlamps on and car 8 is at the rear with its tail lamps on. formation.json lists the cars front to rear; cars 2 and 8 are turned round (`"flip": true`).

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha222_1000` | KuHa 222-1000 | cab, headlamps lit, toilet, wheelchair space | 16,865 |
| 2 | `car02_moha223_1000` | MoHa 223-1000 | pantograph, at the end next to car 1 | 9,734 |
| 3 | `car03_saha223_1000` | SaHa 223-1000 |  | 9,386 |
| 4 | `car04_saha223_1000` | SaHa 223-1000 |  | 9,226 |
| 5 | `car05_moha223_1000` | MoHa 223-1000 | pantograph | 9,802 |
| 6 | `car06_saha223_1000` | SaHa 223-1000 |  | 9,414 |
| 7 | `car07_saha223_1000` | SaHa 223-1000 |  | 9,186 |
| 8 | `car08_kumoha223_1000` | KuMoHa 223-1000 | cab, tail lamps lit, pantograph at its inner end | 17,743 |
| | Total | | | 91,356 |

## Cab

- **Shape:** unchanged. The face stands upright from the ledge to the top of the windscreens and then rolls over into the roof, with large round corners that the windscreens wrap round.
- **Front:** the through door with its window and a handle bar, the display over it, a wiper on each windscreen, a dark band on each side with two separate headlamps, and the tail lamps in slots in the ledge.
- **Anti-fall plates:** at both corners, silver with a dark rubber front edge, fitted to the real trains later.
- **Skirt:** a smooth silver plate either side of the coupler. The space behind it is open.
- **Coupler:** a part of its own (node `coupler`) on both cabs, with a flat face, a tapered pole and a real hole, and the electric coupler under it. `coupler.py` in the texture kit adds it (`python coupler.py 223 CAR.glb`).
- No JR mark, as on the other sets.

## Body

- Width 2.95 m, roof 3.62 m, lower edge of the sides 0.95 m, on 1,067 mm gauge. The cars are 20 m over the couplers.
- Three 1.30 m double doors a side: at 3.00, 10.00 and 16.95 m on the cab cars, 3.07, 10.00 and 16.93 m on the middle cars. Between them runs one long band of five panes, with an opening sash at the top of the second and the fourth, and there are two small windows at each car end.
- Stripes: on the sides white (1.71 to 1.80 m), brown (1.674 to 1.71 m), blue (1.64 to 1.674 m) and beige (1.41 to 1.64 m), across every door. On the front they run a little lower, with a thinner white line and a narrower beige band that ends above the lamps, and they rise to the side's heights round the corners. The brown between the windows stands in blocks.
- Pressed lines run along the sides above and below the windows.
- Air conditioners: two short, low units per car, each a steel casing with slots along its foot and an arched lid, between two light caps that round over at the ends. Their top is 3.96 m above the rail.
- Pantographs: diamond shaped with crossed lower arms, on cars 2, 5 and 8, with a surge arrester and a box beside them. These cars also have the bare base for a second one at the other end.
- Cab roof: a horn on the driver's side and an aerial post.
- Underfloor boxes: motor cars, trailer cars and the KuHa each have their own layout.
- Toilet in car 1, in the right-hand corner of the inner end, clear of the gangway door, with a plain wall outside. There is a wheelchair space opposite.
- Interior: brown seats in rows of 2 + 2.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the through door on the cab front stay shut and part of the body.

## Known differences

- The skirt is simpler and taller than the real one, which is a low plate with open equipment above it.
- The lamps' distance from the centre is good to about 5 cm.
- The underfloor boxes are simple, and both sides of each car have the same ones.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- One generator builds all six 223 sets: `generators/detailed/jrw223/` (`python jrw223_lowpoly.py <dir>/223-1000`, then `python jrw223_textures.py <dir>/223-1000 <out dir>`, which writes full colour, base and plain cars).

Sources: Wikipedia, "223 series" (formations); Wikipedia (Japanese), "JR西日本223系電車" (front and variants).
