# E217 (Yokosuka and Sobu Rapid lines), low poly

15 cars in the Yokosuka blue and cream livery, as the sets ran after their renewal: an 11-car basic set (cars 1 to 11, with the two double-deck Green cars as cars 4 and 5) and a 4-car add-on set (cars 増1 to 増4). Built on the E231-1000 generator, since the E217 is the E231's predecessor with the same 2,950 mm wide stainless body, four double doors a side and 20 m cars. The cab is the curved, almost pill-shaped FRP nose of the real cars, read off six cab photos and a description of the nose; the stripes and the cab car side were read off photos of the cars and of Tomix models.

## In this repo: base livery

The cars in this repo are base models for Subway Builder 2, which colours liveries on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the E231-1000: the Yokosuka blue is dark grey (`livery_stripe`) and the cream is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 増4 first, with a 0.4 m gap where the two sets meet (between cars 増1 and 11). Car 1 is at the Kurihama end.

| Car | File | Type | Notes |
|---|---|---|---|
| 増4 | `car_p4_kuha_e217_2000` | KuHa E217-2000 | cab, headlights lit |
| 増3 | `car_p3_moha_e217_2000` | MoHa E217-2000 | pantograph |
| 増2 | `car_p2_moha_e216_2000` | MoHa E216-2000 | |
| 増1 | `car_p1_kuha_e216_2000` | KuHa E216-2000 | cab (coupled end, lamps off), toilet, turned round |
| 11 | `car11_kuha_e217_0` | KuHa E217 | cab (coupled end, lamps off), toilet, semi cross seats |
| 10 | `car10_saha_e217_0` | SaHa E217 | semi cross seats |
| 9 | `car09_moha_e217_0` | MoHa E217 | pantograph, semi cross seats |
| 8 | `car08_moha_e216_1000` | MoHa E216-1000 | |
| 7 | `car07_saha_e217_2000` | SaHa E217-2000 | |
| 6 | `car06_saha_e217_2000` | SaHa E217-2000 | |
| 5 | `car05_saro_e217_0` | SaRo E217 | double-deck Green car, toilet |
| 4 | `car04_saro_e216_0` | SaRo E216 | double-deck Green car |
| 3 | `car03_moha_e217_2000` | MoHa E217-2000 | pantograph |
| 2 | `car02_moha_e216_2000` | MoHa E216-2000 | |
| 1 | `car01_kuha_e216_2000` | KuHa E216-2000 | cab, tail lamps lit, toilet, turned round |

## Cab and livery

- **Nose shape:** one curved silver cap. Seen from above it is nearly flat across the middle third (the gangway door), then sweeps back on a smooth curve at both sides until it runs into the flat side walls, 0.48 m behind the front. Seen from the side it leans back a little at the foot, is upright from just above the footstep to the windscreens, rakes back across them and then rolls over a big curve into the roof. The outline was measured off the side photo of set Y-47. The cap's joints are drawn on: down each side below the cab window, 0.78 m from the front, and across the roof at 1.59 m, with the cap silver back to that joint and the roof grey behind it. The cantrail stripes start at the side joint, as on the photo.
- **Cab front:** a silver face with a large black panel (rounded lower corners) holding the two windscreens and the gangway door with its window. The three headlights sit in one unit above the door, at the top of the black panel. The destination display is behind the windscreen on one side and the train number display on the other. The black panel is set 2 cm into the silver with a sharp step. The face stripes run either side of the door, stopping 0.50 m from the middle, and follow the curve round the corners. Below them is the footstep along the foot of the face, then a silver bumper round a black recess with the coupler and the tail lamps in its top corners; the skirt below the recess stands forward, as on the side photo. The headlights and tail lamps follow the renewed cars; the nose description puts lamp clusters near the outer edges of the lower face, which is the layout before the renewal. Car 増4 has its headlights lit and car 1 its tail lamps lit; the cab ends at the joint have both off.
- **Cab corner stripes:** the blue and cream are laid on the curved corner and meet the side stripes at the same heights, so they run from the face round the corner onto the side with no step.
- **No JR mark and no E217 logo** on the cab fronts or the sides, as on the E531 and the E231 sets.
- **Cab car sides:** the cab side window with rounded corners starts just behind the curve, then the crew door and the doorways at the same spacing as the E231-1000 cab car. Matched to side photos of the cab car (a Tomix model and set Y-47). The crew door leaf is plain stainless, and the stripes stop either side of it.
- **Stripes, all cars:** blue 1.38 to 1.50 m, cream 1.50 to 1.69 m and a thin blue line 1.69 to 1.76 m below the windows; cream 3.03 to 3.09 m with blue 3.09 to 3.18 m above them. On the Green cars the stripes run along the double-deck section between the decks (blue 1.98 to 2.12 m, cream 2.12 to 2.40 m, blue 2.40 to 2.47 m). Heights read off the Tomix side photo, scaled on the E231 window heights.
- **Colours:** Yokosuka blue (16, 72, 196) and cream (240, 228, 196), the same as on the E235-1000.
- **Pantographs:** single arm, as on photos of the renewed set.
- **Toilets:** at the rear end of cars 1, 11 and 増1, and at one end of car 5.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E231-1000. Crew doors stay shut and part of the body. The ordinary cars have four double doors a side; the Green cars have one door a side near each end.

## Triangle counts

4,964 (car 7) to 6,790 (car 11). The curved nose adds about 1,350 triangles to each cab car.

## Checked against photos

Three photos were laid over the model at true scale. On the side photo of set Y-47, scaled on the passenger door window, the nose outline, the cab side window, the crew door, the side joint and where the cantrail stripes start line up. A Tomix side photo was checked the same way. On set R-37 head-on, the black panel, windscreens, door, headlights, stripes, footstep, bumper recess and tail lamps line up to within a few centimetres. `tools/e217_overlay.py` makes the overlays; the photos are not in this repo.

## Files

- `models/detailed/e217/`: one .glb per car (base livery) and `formation.json`.
- `generators/detailed/e217/`: `e217_lowpoly.py` (run `python e217_lowpoly.py OUTDIR`, or add car file names after OUTDIR to build only those), which loads `e231_1000_lowpoly.py`, `e231_0_lowpoly.py`, `e231_500_lowpoly.py` and `lowpoly_kit.py`; `tools/` holds the renderer and the overlay, corner, nose, render and showcase scripts. Then `python generators/detailed/base_livery.py OUTDIR` turns the full colour cars into base models (name the folder `e217`).

## Not checked

- The car type order, pantograph cars, semi cross seat cars and toilet cars are from the Wikipedia formation tables; I did not check which way round each toilet sits in the real cars, or which end of car 増1 has its toilet.
- Car 4's toilet and washroom are not modelled; I found no layout for them.
- The nose shape is measured from the photos, not from a drawing. The side outline comes from the Y-47 photo; how far back the corners curve in plan view is judged from the platform, depot and model photos, since none of them looks straight down.
- The nose description has no source, so I used it for the shape and checked its figures against the photos rather than taking them as given. Its roof height (3,670 mm) agrees with the model to about 1.5 cm.
- The Y-47 photo shows the body side reaching lower below the doors than this model, which keeps the E231's body section. Scaled on the door window, the stripes in that photo sit 1 to 3 cm lower than on the model; I kept the heights that match the Tomix and R-37 photos.
- The Green car bodies come from the E231-1000 generator with the E217 stripes; I don't know how far the real E217 Green cars differ in shape.
- Interiors (seat layouts, toilet sizes, the cab desk) are simplified and not checked against photos of the inside.
- I don't know how Subway Builder 2 loads trains or whether it plays the door clips; the renders come from the same software renderer as the previews, not from the game.

Sources: photos of Tomix models of the 4-car and 7-car sets (the cab car side and the two cab fronts); photos of set R-37 head-on, a depot line-up, set Y-33 on a platform and set Y-47 from the side; a description of the nose mask; Wikipedia (Japanese), "JR東日本E217系電車"; Wikipedia, "E217 series"; Niconico Pedia, "E217系"; Norimono News (trafficnews.jp), article on the E217's last runs; the existing E231-1000 and E235-1000 generators.
