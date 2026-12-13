# JP Trains low poly restyle: E231-500 and E233-3000

Simplified low poly versions of the JR East E231-500 (Yamanote Line, 11 cars) and E233-3000 (Shonan livery, 15 cars) for the Japanese Trains mod in Subway Builder 2. The look follows legacy Japanese train games (A-Train, Trainz, Train Maker) and the Sketchfab "JR東日本E231系電車" low poly model, at the detail level you picked: Sketchfab level plus a basic lit interior.

This is the third version. It keeps the low poly style and the character details of the real cars, and the E233 cab front matches your reference drawing. The E231-500 is unchanged from the second version.

## In this repo: base livery

The cars in this repo are base models for Subway Builder 2, which colours liveries on afterwards. The stripes are flat greys, only to show where a livery's stripe goes: on the E231-500 the green stripe is dark grey (`livery_stripe`); on the E233-3000 the Shonan green is dark grey (`livery_stripe`) and the Shonan orange is mid grey (`livery_stripe_2`). The colours below describe the full colour cars that the generators build; `generators/detailed/base_livery.py` turns those into these base models.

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

- `e231-500_lowpoly_glb.zip`: 5 car types and formation.json (11 cars, front to rear).
- `e233-3000_lowpoly_glb.zip`: 15 cars and formation.json (front to rear, 0.72 m gap where cars 11 and 10 meet cab to cab).
- `generators.zip`: `lowpoly_kit.py` (shared parts and the .glb writer), `e231_500_lowpoly.py`, `e233_3000_lowpoly.py`, and the preview tools in `tools/`.
- `previews.zip`: comparison renders (detailed, first low poly, this version), a side by side with your photo (`photo_compare_e233_cab.png`), set views, tail cars, interiors and all overlay checks.

## Building

Needs Python 3 with numpy and mapbox_earcut.

```
python e231_500_lowpoly.py OUTDIR
python e233_3000_lowpoly.py OUTDIR
```

Units are metres. Each car runs along +X from 0 to 20 m, Y up in the .glb. formation.json lists each car as `file`, `flip` (car turned round) and `gap` (extra space in front of the car).

The preview tools (`tools/render.py`, `tools/overlay.py`, `tools/refov.py`) need moderngl and Pillow and a display; on a server run them under `xvfb-run`. `tools/refov.py` expects the reference drawing at the path set in `REF` at the top of the file.
