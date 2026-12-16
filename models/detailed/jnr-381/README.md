# JNR 381 series, low poly set for JP Trains

A 6-car JNR 381 series in JNR express colours (cream and red), in the same simplified low poly style as the E233-3000, E231-500 and Odakyu 4000 sets: flat colour panels, see-through windows, a basic lit interior (floor, lit ceiling, 2+2 seat blocks) and blocky running gear, with the details that make the car recognisable kept in.

Kept details: the rounded nose, whose face bows forward in plan and turns into the sides through wide rounded corners, with the grey lower panel and black skirt rounded to match; the high-deck cab, a V in plan with its point on the centre line and the windscreen glass along both legs, its rear edge leaning forward, with its dark grey roof cap and sloped roof fairing behind it, the winged emblem, the red lamp panels with three cream lines, the round upper lamps, the headlamps and tail lamps set straight into the body, the black destination display, the slanted front ends of the red window band and of the three front stripes, the grey and black skirt with its coupler opening and lamp boxes, the wipers, the crew door with its grab rails, the side destination indicators, the low flat roof with no roof air conditioner, the PS16 diamond pantographs with lightning arresters, the tilting bogies with their wide bolsters, and round wheels on 1,067 mm gauge.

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

- Every car has one single-leaf door a side, near one end. The leaf slides into the wall on the side away from the windows: on the cab cars that is behind the crew door, on the other cars towards the middle of the car.

### Not checked

- I don't know how Subway Builder 2 loads trains or whether it plays glTF animation clips. The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them, but I haven't tried them in the game.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/jnr-381/` (`python jnr_381_lowpoly.py <out dir>`).
- `spare_kuha_381_0_gangway.glb`: a spare cab car with a gangway door, not in the formation.

## Formation

A 6-car Yakumo set. Car 6 leads with its headlamps on. Car 1 is turned round (`flip: true`) with its tail lamps on. The intermediate cars are flipped as well, which puts their doors and toilets the same way round in every car.

| Car | Type | File | Triangles |
|---|---|---|---|
| 6 | KuMoHa 381 (Mc), 100-type cab | car6_kumoha_381 | 5,615 |
| 5 | MoHa 380 (M'), two pantographs | car5_moha_380 | 4,468 |
| 4 | SaHa 381 (T) | car4_saha_381 | 4,068 |
| 3 | MoHa 381 (M) | car3_moha_381 | 4,140 |
| 2 | MoHa 380 (M'), two pantographs | car2_moha_380 | 4,468 |
| 1 | KuHa 381 (Tc), 100-type cab | car1_kuha_381 | 5,567 |

Total: 28,326 triangles.

Spare, not in `formation.json`: `spare_kuha_381_0_gangway` (5,629 triangles), a KuHa 381-0 with the through-gangway cab from the left-hand drawing, headlamps on. It can replace car 1 or car 6 if you want the older cab style.

`formation.json` has a `length` field on each car: cab cars are 21.05 m (body 20.80 m plus the rear coupler) and intermediate cars are 21.30 m. If the mod only reads `file`, `flip` and `gap`, the extra field can be ignored.

## Units and axes

Metres, Y up, one mesh with one primitive per material, flat shaded. Cab cars have the foremost point of the face at x = 0 with the body running to x = 20.80 and the coupler head just ahead of the nose. Intermediate cars run from x = 0 to 21.30, coupler to coupler, with the body from 0.25 to 21.05.

## How it matches the references

Every view was laid over your references at true scale and corrected until it lined up. The match figure is the share of the outline that the reference and the model have in common, first for the body only, then for everything including the running gear:

- Cab front (100-type cab) over the middle drawing: 98.6%, 97.5%
- Through-gangway cab front over the left drawing: 98.5%, 97.3%
- Whole KuMoHa 381 side over the photo of the model: 95.0%, 91.2%
- Cab end, side, over the same photo: 94.0%, 89.8%

The front drawing was measured at 203.1 px per metre. The side photo was measured at 55.7 px per metre in height and 54.87 px per metre along the car, because it is a perspective shot that makes the ends come out a little short.

The side figures are lower for three reasons. The photo is of a scale model whose cab top stands about 0.1 m higher than the published 3,880 mm, and I kept the real figure. The bogies and underfloor boxes in the photo are detailed, and here they are simple blocks. And the track was cut off the photo just above the rail, so the lower part of the wheels shows as a difference.

What was checked against your two photos: the cab shape and roof cap, the windscreen pillars, the winged emblem, the lamp panels and their cream lines, the upper round lamps, the side stripes and their slanted ends, the red window band, the door positions and the pantograph cars in the set.

## The nose

The face is not flat: seen from above it bows forward, with its outer edges 0.10 m behind the centre line, and below the windscreen it turns into the sides through rounded corners 0.30 m wide. The grey lower panel and the black skirt follow the same curve, with corners 0.28 m wide.

The raised cab is a V. Seen from above, its point is on the centre line, where the windscreen meets the nose's centre line profile, and its two legs run straight back to the cab sides, which they meet 1.00 m behind the front of the nose. There is no flat front pane and there are no corner panes: each leg carries one windscreen pane, with a pillar on the centre line, and from the side that leg is the slanted first cab window. The cream bonnet top fills the space between the curved front of the nose and the V. The roof cap above the windscreen keeps the same V. The spare through-gangway cab has the same V: its gangway door stops 2.91 m above the rail, below the bonnet, so the two do not meet. The rear edge of the cab block leans forward by 0.14 m from the roof line to the cab top, as on the side photo.

The centre line of the nose, its height and its width are unchanged, so the front and side overlays still match the drawing and the photo as before. The shape was judged from the three-quarter photo, the lineup photo and the two renders of the 1:150 model you sent, which have no scale, so the amount of bow and the depth of the V are my estimates. The V reaches the cab sides where the slanted first cab window ends on the side photo.

## Sources and measurements

- Car 21,300 mm over couplers, body 20,800 mm, width 2,900 mm (Japanese Wikipedia, 国鉄381系電車, and JR Rolling Stock, jrrollingstock.travel.coocan.jp).
- Roof 3,385 mm, cab top 3,880 mm, floor about 1,100 mm.
- Bogie wheelbase 2,300 mm, wheels 860 mm. The bogie centres (14.4 m on the cab cars, 14.2 m on the intermediate cars) were placed from the side photo, not from a published figure.
- One 700 mm single-leaf door on each side of each car, seats at 910 mm pitch.
- Air conditioning under the floor, so the roof is low and flat. Two PS16 diamond pantographs on each MoHa 380.
- The 1986 Yakumo 6-car formation: KuHa 381, MoHa 380, MoHa 381, SaRo 381, MoHa 380, KuMoHa 381.
- The cab front, cross-section, lamp layout and skirt were traced from your drawing of the three cab ends. The side layout, door and window positions, the slanted band and stripe ends and the underfloor boxes were traced from your photo of KuMoHa 381-507.

## Assumptions and things left out

- The Green car (SaRo 381 or KuRo 381) is not modelled. Car 4 is a SaHa 381 and car 1 is a plain KuHa 381 with the 100-type cab, so every car has standard 2+2 seating.
- The intermediate cars are built from the published figures, not from a reference image of their own: ten windows per side, a door at one end, and on the MoHa 380 a toilet and washroom at the far end with a small frosted window. I could not confirm the window counts or the toilet positions for every car type.
- The cream and red are set between the drawing and the photos, because the photos differ with the light.
- Logos, the JNR lettering on the side, car numbers and the Yakumo destination graphic are not modelled, as with the earlier sets. The front destination display is plain black.
- The lower front panel follows your drawing (grey with a black skirt below). In your two photos the area under the coupler looks darker, which may be the light or later JR changes.
