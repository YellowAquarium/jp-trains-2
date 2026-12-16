# JR East E235-1000, low poly set for JP Trains (Yokosuka Line colours)

A 15-car JR East E235-1000 in Yokosuka Line blue and cream (11-car base set plus 4-car add-on set), in the same simplified low poly style as the E231-500, E233-3000, Odakyu 4000, JNR 381 and N700S sets: flat colour panels, see-through windows, a basic lit interior and blocky running gear, with the details that make the car recognisable kept in.

Kept details: the E235 face with its blue frame, whose top is a flat lip standing proud of the roof and running 0.44 m back from the face, the recessed black panel with the windscreen, the destination display between square headlamps, the cream lower panel with blue dots growing into solid blue, the black under-front, coupler box and skirt; on the sides, the large windows with no mullion, blue over cream below the windows and cream over blue on the shoulder, bare stainless doors, the two bilevel Green cars with their blue, cream and blue stripes between the decks, purple seats and carpet, toilets where the real cars have them, the roof air conditioner, single arm pantographs, antennas on the cab cars, and round wheels on 1,067 mm gauge.

## Base train colours

In this repo the set is the plain base train for Subway Builder 2, so the livery can be coloured on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the E231-500 and E233-3000: the Yokosuka blue (face frame, dots and the blue bands) is dark grey (`livery_stripe`) and the cream (lower face panel and the cream bands) is mid grey (`livery_stripe_2`). Nothing else changed: stainless body, black face panel, glass, roof, running gear and interior keep their colours. The full colour models and preview renders stay outside this repo.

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

- The commuter cars have four double doors a side (16 leaves). Each pair parts from the middle and the leaves slide into the wall either side.
- The two Green cars (car 4 and car 5) have two single-leaf doors a side, sliding towards the middle of the car.
- The grey base models (in the base zip) have the same doors.

### Not checked

- I don't know how Subway Builder 2 loads trains or whether it plays glTF animation clips. The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them, but I haven't tried them in the game.
- The door checks are renders from the same software renderer as the previews, not from the game.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e235/` (`python e235_lowpoly.py 1000 <out dir> mono`); leave out `mono` for full colour.

## Formation

Built as an 11-car F set with a 4-car J set coupled on. The add-on set leads at the Tokyo end, so car +4 leads with its headlamps on, cars +1 and 11 meet cab to cab with their lamps off, and car 1 at the Kurihama end is turned round with its tail lamps on. The add-on set coupling at the Tokyo end is my inference (it is the part dropped at Zushi), not something a source states.

| Car | Type | File | Triangles |
|---|---|---|---|
| +4 | KuHa E235-1100, cab, headlamps on | car_p4_kuha_e235_1100 | 4,504 |
| +3 | MoHa E235-1100, two pantographs | car_p3_moha_e235_1100 | 3,544 |
| +2 | MoHa E234-1100 | car_p2_moha_e234_1100 | 3,324 |
| +1 | KuHa E234-1100, cab, turned round, toilet, lamps off | car_p1_kuha_e234_1100 | 4,474 |
| 11 | KuHa E235-1000, cab, lamps off (0.4 m gap in front, cab to cab) | car11_kuha_e235_1000 | 4,504 |
| 10 | MoHa E235-1000, one pantograph | car10_moha_e235_1000 | 3,420 |
| 9 | MoHa E234-1000 | car09_moha_e234_1000 | 3,324 |
| 8 | SaHa E235-1000 | car08_saha_e235_1000 | 3,264 |
| 7 | MoHa E235-1200, one pantograph | car07_moha_e235_1200 | 3,420 |
| 6 | MoHa E234-1200, toilet | car06_moha_e234_1200 | 3,294 |
| 5 | SaRo E235-1000, bilevel Green car, toilet | car05_saro_e235_1000 | 4,266 |
| 4 | SaRo E234-1000, bilevel Green car | car04_saro_e234_1000 | 4,254 |
| 3 | MoHa E235-1300, two pantographs | car03_moha_e235_1300 | 3,544 |
| 2 | MoHa E234-1300 | car02_moha_e234_1300 | 3,324 |
| 1 | KuHa E234-1000, cab, turned round, toilet, tail lamps on | car01_kuha_e234_1000 | 4,474 |

Total: 56,934 triangles, 3,264 to 4,504 a car.

`formation.json` lists the cars front to rear as `file`, `flip` (car turned round), `gap` (extra space in front of the car) and `length`. Cab cars are 19.82 m (body 19.57 m from the face plus the rear coupler), intermediate cars 20.0 m (body 0.25 to 19.75) and the Green cars 20.5 m (body 0.25 to 20.25).

## Units and axes

Metres, Y up, one mesh with one primitive per material, flat shaded. Cab cars have the face at x = 0. The rail top is at height 0. The wheels are on 1,067 mm gauge: the treads run 0.50 to 0.62 m out from the centre line (1,000 mm back to back, 120 mm wide), the same as the E231-500, E233-3000, Odakyu 4000 and JNR 381 sets, which the repo counts as within 5 mm a side of the standard 990 mm. Wheels are 0.86 m across.

## How it matches the references

The body is the same on both E235 sets, so these figures hold for both. The side views use a line scan of a Yamanote E235 at true scale (42.8 px per metre up, 43.5 px per metre along, from the door pitch of 4.94 m); the front view uses a photo of set J-10 at 286 px per metre.

| Overlay | Body outline | Everything | Windows and doors |
|---|---|---|---|
| Side, whole cab car | 95.8% | 84.1% | 72.0% |
| Side, cab end | 96.7% | 85.3% | 57.5% |
| Side, intermediate car | 94.0% | 84.0% | 76.6% |
| Front (J-10) | 92.4% | 90.4% | not measured |

"Everything" includes the running gear and roof equipment. The windows and doors figure is lower than the outline because picking out the door leaves from the photo's colours is not exact; the front figure is lowered by trees in the photo's background. The face frame stands about 0.1 m above the roof in the line scan but less in the J-10 photo, so the model splits the difference at 3.70 m. The top of the frame is a flat lip with a vertical step down to the roof 0.44 m back from the face, as in the line scan.

## What is assumed or simplified

- The add-on set's position at the Tokyo end is inferred, as above.
- Green car window count and door positions are approximated from a photo.
- Pantograph positions on each car are assumed.
- Underfloor equipment is simplified to blocks laid out by car type, not copied from photos.
- Tail lamp placement on the face is assumed.
- No logos, car numbers or line names are modelled; the destination displays are plain glowing panels.

## Sources

- Formations and car types: E235 series, English and Japanese Wikipedia, https://en.wikipedia.org/wiki/E235_series and https://ja.wikipedia.org/wiki/JR東日本E235系電車
- Side line scan of a Yamanote E235 (MoHa E234-27 and others) by Dllu, Wikimedia Commons, CC BY-SA 4.0
- Front and three-quarter photos of E235-1000 set J-10 by MaedaAkihiko, Wikimedia Commons, CC BY-SA 4.0
- "E235-1000 series Green car Saro E234-1001" by minto choco, Wikimedia Commons, CC BY 3.0 (viewed only)
- The Sketchfab model "JR East E235-0 series" has no licence and no download, so none of its geometry was used; only its thumbnail was looked at.
- The models are built from scratch; no reference image is part of them.
