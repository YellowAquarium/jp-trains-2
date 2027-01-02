# JR West 223-0 (Hanwa and Osaka Loop lines)

The 223-0 as a 4-car HE set, with the front it was built with. It runs the Kansai Airport Rapid and the Kishuji Rapid. The sides, doors, roof, air conditioners, pantographs and interior were rebuilt on 28 December and every car now carries a drawn picture. The shape of the cab is the one it had before.

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the deep blue of the band under the windows is dark grey (`livery_stripe`) and the light blue above it is mid grey (`livery_stripe_2`). Behind the crew door, where the band starts, its steps are lighter greys (`livery_stripe_3` to `livery_stripe_5`). The generator also writes the full colour cars. It stands for the mod's JRW 223 Kansai entry (`osa-jr-223-kansai`).

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb, drawn in code in the style of a model railway car: window frames, posts and opening sashes, door outlines and hoods, push buttons, side lamps, car type and number, roof ribs, the slots and louvres of the air conditioners, underfloor box doors, bogie and wheel faces, the ribbed car ends, and the glazing, door and lamps of the cab front.
- The displays are plain dark panels, left blank, each kind with its own material: `display_front_destination` over the through door and `display_side_destination` on the sides, where a small panel for the type of service stands beside the larger one for the destination.
- Car types and numbers are those of the first set, 222-1 to 223-1.

## Formation

Car 1 leads with its headlamps on and car 4 is at the rear with its tail lamps on. formation.json lists the cars front to rear; cars 2, 3 and 4 are turned round (`"flip": true`). The cars were numbered the other way round before and are in their real order now.

| Car | File | Type | Notes | Triangles |
|---|---|---|---|---|
| 1 | `car01_kuha222_0` | KuHa 222-0 | cab, headlamps lit, toilet, wheelchair space | 14,188 |
| 2 | `car02_moha223_0` | MoHa 223-0 | pantograph | 9,985 |
| 3 | `car03_saha223_100` | SaHa 223-100 |  | 9,637 |
| 4 | `car04_kumoha223_0` | KuMoHa 223-0 | cab, tail lamps lit, pantograph at its inner end | 14,851 |
| | Total | | | 48,661 |

## Cab

- **Shape:** unchanged. A forward-pointing wedge: the face stands upright from the lamps to 2.35 m and leans back from there to the roof, with large round corners that the windscreens wrap round.
- **Front:** one large round headlamp low on each side with the tail lamps on the bumper ledge under them, the through door with its window and a handle bar, the display over it and a wiper on each windscreen. No anti-fall plates, which came later.
- **Skirt:** a low silver plate either side of the coupler, on two brackets a side, with open space above it.
- **Coupler:** a part of its own (node `coupler`) on both cabs, with a flat face, a tapered pole and a real hole, and the electric coupler under it. The set can stand coupled to the 223-2500: the poles stand in each other's holes and the faces touch. `coupler.py` in the texture kit adds it (`python coupler.py 223 CAR.glb`).
- No JR mark, as on the other sets.

## Body

- Width 2.95 m, roof 3.62 m, lower edge of the sides 0.95 m, on 1,067 mm gauge. The cars are 20 m over the couplers.
- Three 1.30 m double doors a side: at 3.00, 10.00 and 17.07 m on the cab cars, 3.10, 10.00 and 16.90 m on the middle cars. Between them stands a band of four panes with a small window on either side, and there are two small windows at the car ends.
- The band under the windows is deep blue from 1.34 to 1.48 m and thins out in rows of dots up to 1.82 m, across every door. On the cab cars it starts on a slant behind the crew door.
- Air conditioners: two low units per car, each a steel casing with slots along its foot and an arched lid, between two light caps that round over at the ends. Their top is 3.96 m above the rail.
- Pantographs: diamond shaped with crossed lower arms, on cars 2 and 4, with a surge arrester and a box beside them. These cars also have the bare base for a second one at the other end.
- Cab roof: a horn on the driver's side and an aerial post.
- Underfloor boxes: motor cars, trailer cars and the KuHa each have their own layout.
- Toilet in car 1, in the right-hand corner of the inner end, clear of the gangway door, with a plain wall outside. There is a wheelchair space opposite.
- Interior: dark blue seats in rows of 2 + 1.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as on the other sets; the Doors section in the E235-1000 README has the full description. Crew doors and the through door on the cab front stay shut and part of the body.

## Known differences

- The seats are 2 + 1 along the whole car; the real cars have rows of 2 + 2 at the ends.
- The underfloor boxes are simple, and both sides of each car have the same ones.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- One generator builds all six 223 sets: `generators/detailed/jrw223/` (`python jrw223_lowpoly.py <dir>/223-0`, then `python jrw223_textures.py <dir>/223-0 <out dir>`, which writes full colour, base and plain cars).

Sources: Wikipedia, "223 series" (dimensions, formations, pantographs); Wikipedia (Japanese), "JR西日本223系電車"; JR Rolling Stock, 223-0 page (formation, windows, doors, toilets).
