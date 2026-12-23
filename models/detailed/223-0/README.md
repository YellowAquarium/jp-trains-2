# JR West 223-0 (Hanwa line), low poly

4 cars, built with the shared low poly kit like the other sets, at the same detail level: see-through windows, a basic lit interior, opening passenger doors, blocky bogies and roof gear. The 223-0 runs the Kansai Airport and Kishuji rapids on the Hanwa and Osaka Loop lines. It stands for the mod's JRW 223 Kansai entry (`osa-jr-223-kansai`).

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes: the deep blue of the band under the windows is dark grey (`livery_stripe`) and the lighter blue above it is mid grey (`livery_stripe_2`). Near the cab the steps of the fade are lighter greys, darkest to lightest (`livery_stripe_3`, `livery_stripe_4`, `livery_stripe_5`); the step next to the full band keeps the band's own grey. The colours below describe the full colour cars that the generator builds.

## Formation

Set HE401 to HE409 (Tomix drawings): car 1 leads; car 4 is turned round (`"flip": true`).

| Car | Type | Notes |
|---|---|---|
| 1 | KuMoHa 223-0 | cab, pantograph at its inner end |
| 2 | SaHa 223-100 | |
| 3 | MoHa 223-0 | pantograph at its inner end |
| 4 | KuHa 222-0 | cab, toilet at its inner end (no window there) |

## Side layout

Read off the user's Tomix side drawings of the 223-0 cars at true scale (24.7 px to the metre on the cab car, 25.2 on the middle cars; `223-0_overlay_side_kumoha.png` and `223-0_overlay_side_saha.png` in the delivery):

- Cab cars: crew door at 1.32 m, then double doors at 3.00, 10.00 and 17.07 m. Between the doors a band of four windows with a small window either side; two small windows at the inner end of the KuMoHa.
- Middle cars: double doors at 3.10, 10.00 and 16.90 m, the same window pattern between them, and two small windows at each end.
- Pantographs at 16.9 m on the KuMoHa and MoHa, with the arrester and the box beside each.

## Livery

- Silver body with the strato blue band under the windows, shown as two blues for the gradation: deep blue from 1.34 to 1.56 m, lighter blue from 1.56 to 1.74 m, carried across the door leaves.
- On the cab cars the blue band starts behind the crew door as a stepped diagonal rising towards the back, and the crew door itself has no band, as in the user's photo. The real band fades out in dots towards the cab; here that fade is four steps of lighter blue, from the straight slanted start across the first double door to just past it.
- Cab front: silver below the windscreens, no stripes.

## Body

- Width 2.95 m over the body (JR West, Wikipedia), roof crest 3.62 m, on 1,067 mm gauge. The cars are 20 m over the couplers, like the other sets.
- The stainless body tucks in below the floor line to a sill at 0.95 m, with one smooth roof curve from the top of the side to the crest.
- Three 1.30 m double doors a side on every car. Side windows are 0.95 m high, from 1.88 to 2.83 m.
- Roof: two low, rounded air conditioning shrouds on every car (about 5.0 to 8.2 m and 11.8 to 15.0 m from the x = 0 end, as in the Tomix drawings), a side destination display above the windows, and on the cab cars the radio aerial and horn cover on the front of the roof.
- Seats are transverse rows either side of the aisle.

## Cab front

One cab shape for all three 223 sets, checked against the head-on photo of set W15 at true scale (`223-2000_overlay_front_W15.png` in the delivery; the outline, windscreens, door, lamps and skirt line up):

- Seen side-on the cab is a forward-pointing wedge. The face stands upright 0.28 m behind the coupler face from just above the lamps (1.58 m) up to 2.35 m; from there the windscreen rakes back as one straight line to 0.385 m at its top (3.40 m), then the face rolls over into the roof through a large rounded edge. At 1.58 m there is a crease right across the face, and below it the lower face leans back past the lamps to the bumper ledge, then curves back under to 0.50 m at the bottom of the body (crease and its height from the user's marked-up 223-0 photo) (user's sketch and photo of cars 2020 and 3001; windscreen line read off the Tomix side photo). In plan it curves across its width and turns back into the side through a large rounded corner, which widens round the windscreens so the glass wraps well round onto the side and the top corners stay round (Tomix three-quarter drawing of the 223-0 cab, laid over a render from a camera fitted to the drawing; `223-0_overlay_cab_tomix.png` in the delivery). The lower edge of each side windscreen runs level, then turns up in one large rounded corner (0.40 m radius) into the glass's outer edge, with no dip or point (user's 223-0 photo, laid over a render from a camera fitted to it). Seen side-on, the lower nose curves under in silver and the skirt angles back (user's photos of 223-2000 cars 2020 and 3001 and of the Tomix model cab).
- A through door in the middle with its window and a silver frame, the destination display above it, and a wiper parked across each windscreen.
- Behind the windscreens the cab interior is dark, with the back wall and its door shut, so the glass reads as one even dark surface.
- The original front, as built and as in the user's photo of a Kansai Airport and Kishuji Rapid set: one large round headlamp low in each corner of the face, about 1.42 m up and 1.0 m out from the centre, with the tail lamps on the bumper ledge below (lined up on the photo from a camera fitted to its side doors; `223-0_overlay_user_photo.png` in the delivery).
- No anti-fall plates, as in the user's photo and the Tomix drawings (the 223-0 is shown as built; the 223-2500 and 223-2000 have the plates).
- A silver bumper ledge under the face, with the coupler, the electric coupler and the gear left open below it, and a low silver skirt plate either side of the coupler, angled back, above the lip across the bottom (user's photo).
- Also checked against the public preview renders of a third-party 223-2000 model (CGTrader listing 6696613, a 4-car set in the Kobe livery; previews only, nothing taken from the model). From a camera fitted to its oblique preview the cab lines up within a few pixels (`223-2000_overlay_cgtrader_oblique.png` in the delivery). In its head-on preview, scaled by body width, the lamps, windscreen bottom, ledge and skirt line up, but its windscreen top and roof sit about 0.15 to 0.19 m higher; scaled by height instead, its body comes out about 5% narrower than 2.95 m (`223-2000_overlay_cgtrader_front.png`). The W15 photo and the Tomix drawing both agree with the model there, so I left the heights as they are.

## Later fixes

- Face details (lamp housings, door and window frames, the frame over the through door) follow the curve of the face across their width, so the face no longer shows through them as a sliver or a gap in the middle.

## Doors

Every passenger door opens, and a script can open and close the doors on either side, the same way as on the other sets (see the E231-0 README for the node names, `extras` and the six clips `doors_open_left`, `doors_open_right`, `doors_open_both` and `doors_close_*`). Every car has three double doors a side (12 leaves). Crew doors and the through door on the cab front stay shut.

## QC check

- Cab face, corner and the start of the side on every cab car: no see-through points (`tools/w223_wholecheck.py`, which runs `tools/gapcheck.py` over the whole 223 face and corner).
- Whole-car check on every car, full colour and base: all pass.
- Close-ups of both corners of every cab car, the doors fully open and the joint between the first two cars from both sides were looked over (`tools/corners.py`, `tools/joint223.py`).

## Files

- One .glb per car and `formation.json` (cars front to rear).
- One generator builds all six 223 sets: `generators/detailed/jrw223/` (`python jrw223_lowpoly.py <out dir> 0|2500|2000|1000|5000|5500`). It builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir after the set (`223-0`, `223-2500`, `223-2000` and so on) so the script picks the right greys.
- `tools/overlay223.py` draws a model view over a reference picture at true scale.

## Size

Each car is 6,092 to 9,382 triangles; the whole set is 30,671.

## Not checked

- The cab front is the original one, as built: no anti-fall plates, round headlamps and the low skirt (user's photo, Tomix drawings). The renewed sets (photo of HE413) have the plates, small paired lamps and a deeper skirt.
- With the camera fitted to the cab in the Tomix three-quarter drawing, the cab lines up but the rest of the car runs about 6% long against the drawing; fitted to the whole side instead, the cab front comes out about 13% wider than the drawing. The model keeps the real 20 m by 2.95 m body, which the W15 head-on photo also matches, so the drawing itself seems a little out of proportion between front and side.
- The gradation of the blue band is shown as two flat blues. Its heights come from a photo, not a drawing.
- The pattern of windows is the same on both sides of each car; the drawings show one side.
- The toilet is shown on both sides as plain wall.
- The seats are 2+1 rows along the whole car; the real cars have 2+2 bays at the ends.
- Underfloor equipment is the kit's standard layout for each car type, not the real 223 layout.
- The face shape behind the head-on view (how far the windscreen leans back, the corner radius) is read off the Tomix three-quarter drawing and side photos, not a scale drawing.

Sources: the user's references (Tomix side drawings of the 223-0 and 223-2500 cars, a Tomix picture of the KuMoHa 223-0, photos of 223-2000 sets W15, V8 and 2022); a photo of the renewed set HE413 on Wikimedia Commons; Wikipedia, "223 series" (dimensions, formations, pantographs); JR Rolling Stock, 223-0 page (formation, windows, doors, toilets).
