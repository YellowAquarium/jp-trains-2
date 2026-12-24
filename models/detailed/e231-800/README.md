# E231-800 (Chuo-Sobu Line and Tokyo Metro Tozai Line through service), low poly

10 cars, built with the shared low poly kit like the other E231 sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. Each car has one picture with drawn detail in the style of a model railway car. The E231-800 is the narrow subway version of the E231, so its body, cab front and livery are its own.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the other sets: the sky blue is dark grey (`livery_stripe`) and the thin blue line is mid grey (`livery_stripe_2`). The picture holds no livery colour, only light shading along the edges of the stripes, so both materials can be recoloured freely. The colours below describe the full colour cars.

## Picture and displays

- Every car carries one 4096 x 2048 picture inside its .glb (256 colours). It draws the window frames and rubbers, pane bars, door outlines, crew door details, service hatches, speaker plates, car number and signs, car type and number, roof ribs, air conditioner mesh and fans, underfloor box doors, bogie and wheel faces, and the glazing of the cab front.
- Everything is drawn in code. No photo or drawing is copied into it.
- The destination and train number displays are plain dark panels for the game to fill. Each kind has its own material: `display_front_destination`, `display_front_number` and `display_side_destination`. Their texture coordinates run from 0 to 1 across the panel, upright and the right way round from outside.
- Car types and numbers follow set K1.

## Formation

Car 1 leads; car 10 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuHa E231-800 | cab, Nishi-Funabashi and Tsudanuma end |
| 2 | MoHa E231-800 | pantograph |
| 3 | MoHa E230-800 | |
| 4 | SaHa E231-800 | |
| 5 | MoHa E231-800 | pantograph |
| 6 | MoHa E230-800 | |
| 7 | SaHa E231-800 | |
| 8 | MoHa E231-800 | pantograph |
| 9 | MoHa E230-800 | |
| 10 | KuHa E230-800 | cab, Nakano and Mitaka end |

## Body

- Width 2.80 m with straight sides; the other E231 sets are 2.95 m wide with a lower tumblehome. Height to the roof 3.655 m, lower edge of the body 0.90 m, floor 1.165 m, cars 20 m over the couplers, on 1,067 mm gauge (1,000 mm back to back, as the other sets).
- Four double doors a side, 1.30 m wide. Middle cars: doors at 2.50, 7.50, 12.50 and 17.50 m from the car end. Cab cars: a crew door at 1.12 m, then doorways at 2.92, 7.45, 12.50 and 17.50 m. Positions measured off a side view of a model set.
- Windows: a two pane window between each pair of doors (one pane on the cab car's first panel), and a small window at each car end.
- Roof: one arched air conditioning unit that follows the roof, 4.17 m long and off the middle of the car as on the real cars; no roof vents; a single arm pantograph on each MoHa E231-800, at the far end from car 1. Cab cars have two post aerials behind the cab and the flat induction radio aerial further back.
- Car ends: a raised frame round the gangway door.
- A small destination display on each side above the middle window.

## Cab front

- Flat front in the 209-1000 style, leaning back slightly above the band, with an emergency gangway door on the co-driver's side (the left as you face the front).
- The shell is one smooth, even rim round the black glass, a little fuller at the shoulders than the roof behind it.
- Black upper panel (1.74 to 3.53 m), its top edge arched with the roof, with the gangway door window, the wide windscreen in front of the driver, the train number display over the door window and the destination display over the windscreen.
- Tozai band below the black panel, from pillar to pillar: a thin blue line (1.50 to 1.57 m) over sky blue (1.22 to 1.50 m), with a black lamp housing at each end, tail lamp outside and headlight inside.
- Silver lower lip, a step proud of the panel above it, with the coupler opening, the coupler, and a skirt whose top edge dips in the middle. The skirt is a thin plate with wings along the sides, and the space between it and the cab is open, with only the coupler and the skirt posts in it.
- No JR mark, as on the other sets.
- Heights and widths read off the front photo and fitted to a front drawing (its shape only); see the overlays in the delivery.

## Livery

- Sides, all cars: a thin blue line (1.62 to 1.70 m) over a sky blue band (1.38 to 1.62 m) below the windows, broken at the doors; a sky blue band above the windows (3.02 to 3.18 m) running the length of the car. The crew door is sky blue from the lower edge of the band to its top. The upper band is broken at the speaker plates.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has four double doors a side (16 leaves). Crew doors stay shut.

## QC check

- `generators/detailed/texkit/check.py` on all 10 cars: door parts, pivots and clips unchanged; nothing stretched; no surfaces sharing a plane; every roof part meets the roof along its whole edge; every underfloor part hangs from something; displays present.
- Seen from 100 m and 300 m: the stripes, lamps and displays keep their shape and do not flicker. They are set level with the panel behind them, and the hidden part of the panel is cut away.
- Cab and car ends looked at from 33 directions with the glass closed: no visible slit or hole.
- Khronos glTF validator: no errors and no warnings.
- Laid over a front photo, two three-quarter photos and a side view of a model set, with the camera fitted to each.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e231-800/`. `python e231_800_lowpoly.py CARS` builds the shapes, then `python e231_800_textures.py CARS OUT` writes `OUT/full` (full colour), `OUT/base` (the cars in this folder) and `OUT/flat` (the same shape without a picture). The shared drawing code is in `generators/detailed/texkit/`.

## Not checked

- The end of the car where the pantograph sits follows the model set and one photo of a real car.
- The window heights are the other E231 sets' heights; the stripe heights on the sides are scaled from the model set, not from a drawing of the real cars.
- Underfloor equipment is the kit's standard layout for each car type, not the real E231-800 layout.
- Seats are plain long benches; no wheelchair spaces are modelled.

Sources: the user's references (a front drawing of a 209-style cab, used for its shape only; a photo of an E231-800 at an angle; a photo of an E231-800 front; a roof view and a side view of a model set); Wikipedia, "E231 series" (formation, width); JR Rolling Stock, "E231 series 800" page (pantographs on the MoHa E231-800, door width, no roof vents, emergency gangway on the co-driver's side); itreni.net, E231-800 page (car photos, wheelchair spaces, roof unit); 4gousya.net (car numbers); JR East E231 series article on ja.wikid.org (stripe colours, 6M4T).
