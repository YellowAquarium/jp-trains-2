# JNR 381 series (Yakumo), low poly

6 cars in JNR express colours, cream and red, 127.3 m long, with a spare cab car that has a gangway door. The nose, body, roof and running gear are the set's own, in `generators/detailed/jnr-381/`.

The set keeps its colours, because the 381 is modelled in one livery here.

## Picture and displays

- Every car carries one picture inside its .glb, drawn in code in the style of a model railway car: window frames, door rubbers and door glass, the red panel with its louvre, joints, covers, rivets on the plates at the car ends, car numbers, roof joints, skirt panels, equipment boxes with their latches, cooling units and wheel faces. No photo or drawing is copied into it.
- The displays are plain dark panels for the game to fill, with their own materials: `display_front_destination` on the cab cars and `display_side_destination` on both sides of every car. The spare car has the frame for a headboard in place of the front display.
- The car type and number stand on the side near the middle of each car. No JNR mark, as before.

## Formation

A 6-car Yakumo set. Car 6 leads with its headlamps on. Car 1 is turned round (`flip: true`) with its tail lamps on. The intermediate cars are flipped as well.

| Car | Type | Number | File | Windows a side | Triangles |
|---|---|---|---|---|---|
| 6 | KuMoHa 381 (Mc) | 381-507 | `car6_kumoha_381` | 8 | 15,846 |
| 5 | MoHa 380 (M'), two pantographs | 380-66 | `car5_moha_380` | 9 | 9,916 |
| 4 | SaHa 381 (T) | 381-231 | `car4_saha_381` | 6 wide, 2 small | 8,224 |
| 3 | MoHa 381 (M) | 381-71 | `car3_moha_381` | 9 and a small one | 8,750 |
| 2 | MoHa 380 (M'), two pantographs | 380-71 | `car2_moha_380` | 9 | 9,882 |
| 1 | KuHa 381 (Tc) | 381-138 | `car1_kuha_381` | 8 | 16,122 |
| | Total | | | | 68,740 |

Spare, not in `formation.json`: `spare_kuha_381_0_gangway` (17,522 triangles), a KuHa 381-0 with a gangway door set back in the same nose, headlamps on. It can replace car 1 or car 6.

`formation.json` has a `length` field on each car: cab cars are 21.05 m (body 20.80 m plus the rear coupler), intermediate cars 21.30 m.

## Nose

- One smooth surface. Seen from above it runs in a single curve from the middle of the face round the corner and into the side, 0.9 m behind the front; there is no flat face with rounded corners any more. At the top it rolls back to the foot of the windscreen, and at the bottom it draws in with the sides. The shading directions come from that surface itself, so no edges show between its faces.
- **Windscreen:** two flat panes that meet in a point on the middle line, in a slim steel frame, with three slanted windows on each side, a cream pillar behind them and two wipers a pane.
- **Cab roof:** dark grey, its front edge following the windscreen and rounding over to 3.88 m; behind it a sloped fairing with louvres.
- **Red panel:** its outline, three cream lines and slanted rear edge are cut into the surface, so nothing floats above it or flickers. Lamps sit in steel rings, a little sunk; the round covers above them are cream and nearly flush.
- **Emblem:** folded about its middle, gold above and silver below, standing 7 cm proud.
- **Coupler:** set back in its notch, with the two jumper drums under it.
- **Skirt:** a thin plate with open space behind it. Car 6 and the spare car have the closed kind seen on KuMoHa 381-507, car 1 the kind with open boxes for the jumper cables and a black plough, as in the drawing and on the Mahoroba photo.

## Body

- The side curves in towards the foot much more than before: 2.90 m wide from the window sill up, 2.33 m at the foot, 0.78 m above the rail.
- Red gutter along the top of the side, with the grey roof starting right above it.
- Doors, windows and side displays stand where photos of the real cars have them. The KuHa has its passenger door at the rear end, the KuMoHa just behind the crew door, the MoHa 380 and the SaHa about 3 m from one end.
- Two PS16 diamond pantographs on each MoHa 380, on insulators that stand on the roof, with a cable between them. No air conditioner on the roof: the cooling units are under the floor.
- Wheels at 1,000 mm back to back for 1,067 mm gauge.

## Doors

Every passenger door opens, and a script can open and close the doors on either side. Crew doors are left shut and stay part of the body.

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

- One single-leaf door a side on every car, 0.70 m wide. It slides into the wall: forwards on the KuMoHa, towards the rear on the KuHa, towards the middle of the car on the others.
- The door names and clips are the same as before the rebuild; the doors themselves have moved to their real places.

### Not checked

- The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them. I checked them only in the renderer here.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/jnr-381/`: `jnr_381_nose.py` is the nose surface, `jnr_381_lowpoly.py` the cars. `python jnr_381_lowpoly.py CARS` builds the shapes, then `python jnr_381_textures.py CARS OUT` writes `OUT/full`, `OUT/base` (the same here, as the set keeps its colours) and `OUT/flat` (the same shape without a picture). Shared code is in `generators/detailed/texkit/`.
- Metres, Y up, the car along X, the rail top at height 0. Cab cars have the foremost point of the face at x = 0 and the body to x = 20.80; intermediate cars run from x = 0 to 21.30, coupler to coupler.

## Checked

- `generators/detailed/texkit/check.py` on all seven cars: no surfaces sharing a plane, displays present, no flicker from 100 m or 300 m, no broken shading on the nose or the sides.
- Every car looked at from several directions with the glass closed: no visible slit or hole.
- The cars laid over six photos through a camera fitted to each: two cabs from the front and from above, KuMoHa 381-507 from the side front, and one intermediate car of each kind.

## Simplified or not known

- On the photo of KuMoHa 381-507 the cream lines and the red panel sit up to about 4 cm lower along the side than on the model; on the two front photos they match. That car has the frame of a gangway door in its face, which this model leaves out on car 6.
- I found no photo of car 1's own number from the side. Its door and windows follow another KuHa 381-100.
- The real revival set has a Green car as car 1. Here it is a plain KuHa 381, as before.
- Bogies, underfloor boxes and the interior are simple blocks. The roof equipment follows photos from the platform and one from above.

## Sources

- The reference pictures supplied for the set: the drawing of three cab ends, the photo of a model of KuMoHa 381-507, three photos of Yakumo and Mahoroba trains and one of a model set.
- Wikimedia Commons photos by Rsa (CC BY-SA 3.0): KuMoHa 381-507, MoHa 380-66, SaHa 381-231 and MoHa 381-71, 20 March 2022; and a Yakumo from above by 川口リサーチ商会 (CC BY-SA 4.0). Used for measuring only.
- Japanese Wikipedia, 国鉄381系電車, and JR Rolling Stock, jrrollingstock.travel.coocan.jp: car 21,300 mm over couplers, body 20,800 mm, width 2,900 mm, roof 3,385 mm, cab roof 3,880 mm, bogie wheelbase 2,300 mm, wheels 860 mm, seats at 910 mm pitch.
- Car numbers: ne.jp/asahi/naga-ten/marron/newpage277 and railway-catalog.com.
