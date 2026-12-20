# JP Trains low poly restyle: E231-500 and E233-3000

Simplified low poly versions of the JR East E231-500 (Yamanote Line, 11 cars) and E233-3000 (Shonan livery, 15 cars) for the Japanese Trains mod for Subway Builder. The look follows legacy Japanese train games (A-Train, Trainz, Train Maker) and the Sketchfab "JR東日本E231系電車" low poly model, at the detail level you picked: Sketchfab level plus a basic lit interior.

This is the third version. It keeps the low poly style and the character details of the real cars, and the E233 cab front matches your reference drawing. The E231-500 is unchanged from the second version.

## Front destination display, the same on every E233 (20 December)

- The E233-3000 now has the same front destination display as every other E233 set, as in your depot line-up photo: 1.34 m by 0.26 m lit, in a black frame 1.42 m by 0.32 m, its top 3.42 m above the rail. The size is the one measured on the E233-7000 photo.
- The tail lamps sit just outboard of the frame, 0.785 m from the centre line.
- No red squares beside the display: on the real trains they show a rapid service.
- Only the cab cars changed.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The stripes are flat greys, only to show where a livery's stripe goes: on the E231-500 the green stripe is dark grey (`livery_stripe`); on the E233-3000 the Shonan green is dark grey (`livery_stripe`) and the Shonan orange is mid grey (`livery_stripe_2`). The colours below describe the full colour cars that the generators build; `generators/detailed/base_livery.py` turns those into these base models.

## Rounded cab corners (20 December, E233-3000 only)

- The cab corners are now one rounded edge all the way round, from the bottom of the white pillars, over the top corners and across the roof edge, as in your photo of the top corner. Before, the corner was two flat bevels patched with many thin triangles, which showed as streaks.
- The face's outer edge is now the body section moved 7 cm inwards down the sides and 4 to 5 cm over the top corners (narrowed there later the same day, so the E233-6000's high headlights still fit in the glazing). Before, the face was wider than the body at the top corners and stuck out past it, which is why the corner folded there. The rounded edge runs 7 cm across the face and 8 cm back along the side, in 6 facets, then the nose side runs straight back to the body.
- The glazed area keeps at least a 10 cm white pillar down the sides (6 cm at the top) round it, so its top corners are a little rounder than before. The front view still lines up with the K.Y. Chung drawing (the overlay is in the shared project folder).
- The white to grey colour change at the top now sits at the same height (3.38 m) on the face and on the corner, so it reads as one line.
- Only the four cab cars changed (cars 1, 10, 11 and 15); each gains about 600 triangles. The middle cars, stickers, doors and their clips and the destination displays are as before.
- Check: `tools/e233_wholecheck.py` and `tools/e233_roundcheck.py` find no see-through points at the cab corners, and every car passes the whole car check in full colour and in grey.

## Cab corner slits closed (20 December)

- The top cab corners of the E233-3000 had thin see-through slits, 13 spots on each cab car, because the corner pieces ran straight past the bends in the cab face. The corner pieces are now split at every height where the face bends or steps back, so they follow it exactly. It is the same fix as on the E231-500 (19 December) and the E233-5000.
- Only the cab cars changed (the four E233-3000 cab cars (1, 10, 11 and 15)); each gains 152 triangles. The middle cars, the car number stickers, the doors and their clips, the destination displays and formation.json are as before.
- Check: `tools/e233_wholecheck.py` (it runs `tools/gapcheck.py` with the E233 cab shape) finds no see-through points on any cab car, and every car passes the whole car check, in full colour and in grey. Close-ups of every cab corner and of the gangway ends were looked over by eye as well.
- The QC tools are in `generators/detailed/e231-500-e233-3000/tools/`: `e233_wholecheck.py GEN_DIR SET_DIR`, and the close-up sheets `corners.py`, `e233_joints.py` and `e233_topcorner_ba.py` (run them under `xvfb-run -a`).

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

- E231-500: every car has four double doors a side (16 leaves). Each pair parts from the middle and the leaves slide into the wall either side.
- E233-3000: the commuter cars have four double doors a side (16 leaves). Each pair parts from the middle and the leaves slide into the wall either side.
- The two Green cars (car 4 and car 5) have two single-leaf doors a side. Each leaf slides towards the middle of the car, where the wall behind it is solid.
- The grey base models in this repo (made with `base_livery.py` as before) have the same doors.

### Not checked

- The doors use only standard glTF nodes and animations, so any engine that reads glTF can use them. I checked them only in the renderer here.
- The door checks are renders from the same software renderer as the previews, not from the game.

## What changed in the third version (E233-3000 only)

- The grey lamp housings round the headlamps are gone. The round headlamps and small tail lamps now sit straight in the black glazed band, as in your photo.
- The cab glazing is near black (it was grey-green, as drawn), and the backing behind it is black, so the whole band from the stripes up to the roof rim reads as dark glass. You can still just see into the cab through the windscreen.
- The headlamp lenses are white when the lamps are off (they were grey).
- Colours sampled from your photo: the Shonan orange and green are brighter (orange 245, 150, 38 and green 22, 168, 90 in RGB), and the bumper below the face stripes is stainless silver, like the body, in place of light grey.
- The small display behind the windscreen is dark, so it no longer shows as a grey patch.
- Stripe layout checked against the photo and left as it was: orange over green below the windows along the sides and across the face, green above the windows along the sides, white pillars at the cab corners, white skirt.
- The cab outline is unchanged, so it still matches your drawing (96.9% on the front view).

## What changed in the second version

- Windows: side windows, door windows and gangway door windows have rounded corners again.
- Wheels: round (16 sides) with a flange, and now on 1,067 mm gauge. The earlier models, detailed and low poly, had the wheels set too far apart.
- E231-500 cab: the notched skirt is back (two notches either side of the coupler), as are the coupler notch under the face, the angular headlight housings with rounded lamps, the windscreen wipers, the coupler cover and air hoses.
- E233-3000 cab, rebuilt from your reference drawing:
  - Face is wider (2.90 m) and taller, with a curved top under a light grey roof cap.
  - White pillars either side of the black glazed area; the glazed area narrows from 2.64 m at the top to 2.34 m at the stripes.
  - Stripes run across the face only. The cab corners are plain white, and the side stripes stop at the body seam, as drawn.
  - Round headlights and small tail lamps in the upper corners (the light grey housings were removed in the third version).
  - Dark lower panel with the small display, and the wipers as drawn.
  - Destination display (17 December): a lit panel 0.90 m wide and 0.15 m tall at the top centre of the black band, between the headlights and level with them, in a black frame, as in your photo. The side destination display above the middle window of each commuter car is now 0.80 m by 0.14 m (it was 0.46 m by 0.06 m); its frame cuts into the bottom of the upper stripe. The Green cars keep the small side display.
  - Light grey bumper with rounded lower corners, black under-front with the rounded coupler cover, coupler with air hoses.
  - Skirt with the sloped front, the centre opening for the coupler, the step cut in its top edge (seen from the side), the chamfered lower corners, and the "=" marks.
  - The earlier 5% narrowing of the cab end is gone, since the drawing shows the face at full width.
- Everything else is as in the first low poly version: flat colour panels, no textures, basic lit interior, blocky bogies and underfloor equipment, simple roof equipment, car lengths, door and window positions, car names and formation.json.

## Triangle counts (per car)

| Car | Detailed | First low poly | This version |
|---|---|---|---|
| E231-500 KuHa E231 / KuHa E230 (cab) | 8,893 | 2,693 | 3,809 |
| E231-500 MoHa E231 (pantograph) | 8,770 | 2,434 | 3,394 |
| E231-500 MoHa E230 | 8,378 | 2,338 | 3,298 |
| E231-500 SaHa E231 | 8,126 | 2,278 | 3,238 |
| E233-3000 cab cars (cars 15, 11, 10, 1) | 8,570 to 9,230 | 3,018 to 3,408 | 4,344 to 4,734 |
| E233-3000 motor and trailer cars | 8,142 to 9,458 | 2,472 to 3,138 | 3,432 to 4,098 |
| E233-3000 Green cars (cars 5, 4) | 8,654 to 8,666 | 2,686 to 2,698 | 4,238 to 4,250 |

Whole sets: E231-500 93,608 (detailed), 26,536 (first low poly), 37,408 (this version); E233-3000 131,878, 43,246 and 60,294 (the lamp housings took 8 triangles a cab). Most of the increase comes from the rounded window corners (on the outside, the window reveals, the glass and the inside lining) and the round wheels.

## Overlay checks

- Against your E233 reference drawing (`refoverlay_e233_cab_front.png`, `refoverlay_e233_cab_side.png`): true scale at 130 px per metre, taken from the 2.95 m body width in the front view. Rail level is set from the coupler centre (0.88 m above the rail). The side view of the drawing is mirrored so the cab faces the same way as the model. Front outline match is 96.9% (the first low poly version was 94.8%). Side match is 89.6%; the rest is the roof horn and antenna, the bogie and the underfloor parts, which the drawing shows differently or only in part. The cab nose profile itself lines up along its whole height. Roof equipment above the drawn roof line is left out of the score, since the drawing shows none in the front view.
- Against the earlier detailed models (`overlay_*.png`, 1 m = 100 px): 98.9% to 99.7% on the E231-500 cars and the E233 side views; 96.2% on the E233 Green car front.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e231-500-e233-3000/` (`python e233_3000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e233-3000` so the script picks the right greys.

## Building

Needs Python 3 with numpy and mapbox_earcut.

```
python e231_500_lowpoly.py OUTDIR
python e233_3000_lowpoly.py OUTDIR
```

Units are metres. Each car runs along +X from 0 to 20 m, Y up in the .glb. formation.json lists each car as `file`, `flip` (car turned round) and `gap` (extra space in front of the car).

The preview tools (`tools/render.py`, `tools/overlay.py`, `tools/refov.py`) need moderngl and Pillow and a display; on a server run them under `xvfb-run`. `tools/refov.py` expects the reference drawing at the path set in `REF` at the top of the file.
