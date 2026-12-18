# Odakyu 4000 series (second generation), low poly set for JP Trains

A 10-car Odakyu 4000 set in the same simplified low poly style as the E233-3000 and E231-500 sets: flat colour panels, see-through windows, a basic lit interior (floor, lit ceiling, long bench seats) and blocky running gear, with the details that make the car recognisable kept in.

## Cab top (18 December)

- The roof curve and the curve round the top of the cab face are smoothed with extra points on a curve through the old ones.
- The silver pillars at the cab corners run straight up to the roof, and the blue cap covers only the top between them.
- The colours on the cab face meet at right angles: the black glazed band is a plain rectangle up to 3.40 m, so the lower edge of the blue cap is level across the face, and the blue meets the silver pillars on a vertical line.

## Doors (15 December)

Every passenger door now opens, and a script can open and close the doors on either side. Crew doors in the cabs are left shut and stay part of the body. Shut, every car looks exactly as it did before: the same surfaces in the same places and colours.

### How the doors are built

- Each door leaf is its own node, a child of the car's root node, with its own mesh. The node's translation is the leaf's pivot, at the centre of the leaf when shut. Move the node and the whole leaf moves.
- Names: `door_L1a`, `door_L1b`, `door_R2` and so on. L or R is the side, the number counts the doorways along that side from the x = 0 end of the car, and a and b are the two leaves of a double door (a is the one nearer x = 0). A single leaf has no letter.
- Sides: left and right are as seen looking towards the x = 0 end of the car. In the glTF file that makes +Z the left side and -Z the right side (Y is up and the car runs along +X). In formation.json a car with `"flip": true` is turned round in the train, so on that car the train's left is the car's right.
- Each leaf node carries `extras.door`: `side` ("left" or "right"), `number`, `leaf` ("a", "b" or empty) and `openOffset`, the move from shut to fully open in metres along the glTF axes.
- The car's root node carries `extras.doors`: the leaf names for each doorway on each side, the clip names and the timings.

### Clips

Every car has six animation clips that move only the door leaves:

| Clip | What it does |
|---|---|
| `doors_open_left`, `doors_open_right`, `doors_open_both` | open the doors on that side, 2.0 seconds |
| `doors_close_left`, `doors_close_right`, `doors_close_both` | shut them again, 2.5 seconds |

Each clip is a translation track per leaf with eased keys (slow start, slow finish), so it plays as it is with linear interpolation. Play an open clip and hold its last frame to keep the doors open, then play the matching close clip. The close clips start from fully open.

### Scripting

- With the clips: in three.js, for example, `mixer.clipAction(THREE.AnimationClip.findByName(gltf.animations, "doors_open_left"))` with `clampWhenFinished = true` and `setLoop(THREE.LoopOnce)`; other glTF engines load the clips under the same names.
- Without the clips: set each leaf node's position to its shut position plus `openOffset` times a value from 0 (shut) to 1 (open). The shut position is the node's translation in the file.
- To open the doors on the platform side of a train, pick left or right for each car from the platform side and swap it on cars with `"flip": true`.

### This set

- Every car has four double doors a side (16 leaves). Each pair parts from the middle and the leaves slide into the wall either side.

### Not checked

- I don't know how Subway Builder 2 loads trains or whether it plays glTF animation clips. The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them, but I haven't tried them in the game.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/odakyu-4000/` (`python odakyu_4000_lowpoly.py <out dir>`).

## Formation

Car 10 leads with its headlamps on. Car 1 is turned round (`flip: true`) with its tail lamps on.

| Car | Type | File | Triangles |
|---|---|---|---|
| 10 | KuHa 4050 (Tc1) | car10_kuha_4050 | 3,978 |
| 9 | DeHa 4000 (M1), pantograph | car09_deha_4000 | 3,354 |
| 8 | DeHa 4100 (M2) | car08_deha_4100 | 3,258 |
| 7 | DeHa 4200 (M3), pantograph | car07_deha_4200 | 3,354 |
| 6 | DeHa 4300 (M4) | car06_deha_4300 | 3,218 |
| 5 | SaHa 4350 (T1) | car05_saha_4350 | 3,158 |
| 4 | SaHa 4450 (T2) | car04_saha_4450 | 3,158 |
| 3 | DeHa 4400 (M5), pantograph | car03_deha_4400 | 3,354 |
| 2 | DeHa 4500 (M6) | car02_deha_4500 | 3,258 |
| 1 | KuHa 4550 (Tc2) | car01_kuha_4550 | 3,978 |

Total: 34,068 triangles (doors included, car number stickers not).

`formation.json` has a `length` field on each car, because the cars are not all the same length: cab cars are 19.95 m (body 19.70 m plus the rear coupler) and intermediate cars are 20.0 m. If the mod only reads `file`, `flip` and `gap`, the extra field can be ignored, and the cab cars then need a `gap` of 0.05 m instead.

## Units and axes

Metres, Y up, one mesh with one primitive per material, flat shaded. Cab cars have the foremost point of the face at x = 0 with the body running to x = 19.70 and the coupler head just ahead of the nose. Intermediate cars run from x = 0 to 20.0, coupler to coupler, with the body from 0.25 to 19.75.

## How it matches the references

Every view was laid over the drawing at true scale (45.8 px per metre) and corrected until it lined up. The match figure is the share of the outline that the drawing and the model have in common:

- Cab front: 94.4%
- Cab end, side: 93.3%
- Whole cab car, side: 93.4%
- Intermediate car (car 9), side: 94.2%

These are for the body up to the roof line. The rest of the difference is mostly the detailed bogies and underfloor boxes in the drawing, which are kept as simple blocks here, and the glow drawn round the headlamps.

What was checked against the photos: the black glazed band with the emergency door window on the left and the windscreen on the right, the imperial blue band with the swept black headlamp housings and lamps, the silver lower face and corner pillars, the blue roof cap, the light grey skirt with its coupler recess and silver bar, the wipers, the crew door with its grab rails, and the blue band running along the side across the doors.

## Sources and measurements

- Body width 2,770 mm, straight sided (built to run on the Chiyoda Line).
- Cab car body 19,700 mm, intermediate car body 19,500 mm.
- Door centres 4,820 mm apart, or 4,780 mm for the door nearest the cab.
- Windows between the doors are 1,890 mm wide, split into a drop window and a fixed pane. End windows are 700 mm.
- Bogie centres 13.8 m apart, wheelbase 2.1 m, 1,067 mm gauge.
- The cross-section, the cab profile, the roof equipment and the underfloor boxes were traced from the drawing.

## Assumptions and things left out

- The photos show the pantograph on car 9 at the end next to car 10. The pantographs on cars 3 and 7 are assumed to sit the same way round. I could not confirm this from the references.
- The blue is between the drawing and the photos, because the photos disagree with each other depending on the light.
- Logos, car numbers and the destination text are not modelled, as with the E233 and E231 sets.
- The underfloor boxes of car 6 and the trailer cars are simplified from the drawing, and car 8 and car 2 share one layout.
