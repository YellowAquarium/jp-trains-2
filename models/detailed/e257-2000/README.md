# E257-2000 (Odoriko, 9-car NA set), low poly

The 9-car E257-2000 in the Odoriko livery: white body, a black window band with blue above and below it, and the blue swoosh that sweeps up the end cars from the cab. Car 1 has the streamlined cab and car 9 the cab with the gangway door. Doors, windows, side displays, roof gear, the swoosh and both cab fronts were measured off a side and front drawing by K.Y. Chung (Nanyue Express), at 45.9 px per metre (the body comes out 2.94 m wide against the real 2,946 mm), and the cab fronts were then checked against photos of sets NA-13 and NA-05.

## In this repo: base livery

The cars in this repo are base models for Subway Builder 2, which colours liveries on afterwards. The blue, on the body and on the blue door leaves, is a flat dark grey (`livery_stripe`), only to show where it goes, so the swoosh and the black window band are close in tone. Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 1 first, with no gaps. Car 1 is at the Izukyu-Shimoda end.

| Car | File | Type | Notes |
|---|---|---|---|
| 1 | `car01_kuha_e256_2000` | KuHa E256-2000 | streamlined cab, headlights lit |
| 2 | `car02_moha_e256_2100` | MoHa E256-2100 | |
| 3 | `car03_moha_e257_2100` | MoHa E257-2100 | pantograph |
| 4 | `car04_saro_e257_2000` | SaRo E257-2000 | Green car |
| 5 | `car05_saha_e257_2000` | SaHa E257-2000 | |
| 6 | `car06_moha_e257_3000` | MoHa E257-3000 | pantograph |
| 7 | `car07_moha_e256_2000` | MoHa E256-2000 | |
| 8 | `car08_moha_e257_2000` | MoHa E257-2000 | pantograph |
| 9 | `car09_kuha_e257_2100` | KuHa E257-2100 | gangway cab, tail lamps lit, turned round |

## Body

- **Section:** 2,946 mm wide, floor at 1.13 m, a rounded roof shoulder on 16 points per half section so the roof curve stays smooth.
- **Doors:** one single-leaf door a side on each car, two on car 9, at the positions the drawing shows for each car type.
- **Windows:** large single windows on the ordinary cars; on the Green car, seven narrow windows and one small one at one end and three large ones at the other, as the drawing shows. Each window has a reveal and see-through glass.
- **Side destination display:** above the window band near the door on every car.
- **Roof:** antennas and pantographs where the drawing shows them, plus the raised cab top on the cab cars, rising from the body roof to the top of the cab on a smooth curve.

## Cab and livery

- **Livery heights:** white up to 1.46 m, blue to 1.76 m, the black window band to 2.72 m, blue to 3.22 m, then white over the shoulder and a light grey roof.
- **Swoosh:** on cars 1 and 9 the blue below the window band starts as a straight edge rising from the foot of the body behind the cab and curves into the band; above the band, the blue curves down to meet it, as on the drawing. Car 9 is the mirror image of car 1. Every colour border is cut along the curve before it is painted, so the edges are clean lines rather than steps.
- **Streamlined cab (car 1):** a black face from the bottom of the windscreen up over the front of the cab top, with a white strip about 0.11 m wide left round its outline. A blue stripe crosses the face under the windscreen and stops at the white. Below it the black/white border is one S-curve: it runs down the cab corner, then sweeps in to the inner top of each headlight and runs straight down below it to a white sill. The destination display is a plain dark panel in a frame on the lower face, with no lettering. Below the sill are the blue band, the coupler and the skirt.
- **Headlights:** a dark slanted housing either side, with a lighter rim and its pointed inner end on the border, as in the NA-13 photo. Each holds a row of four white LEDs (lit on car 1) and a row of four red tail lights below (lit on car 9).
- **Nose shape:** seen from above, the face is flat across the middle and turns back at the corners in a rounded curve that meets the side square on, as in the photos.
- **Cab side window:** the dark window behind each cab corner sits on the flat side of the cab only, with a straight front edge and the sloping lower edge from the drawing. On car 1 its front edge is about 0.1 m further back than on the drawing, so it clears the corner.
- **Gangway cab (car 9):** the same face colours, with two windscreens and the gangway door in a raised dark frame in the middle of the face. The door has its own window and, lower down, a dark destination display panel, as on the drawing. The border and headlights follow car 1, set about 0.08 m lower.
- **Skirt:** black, with white plates at the outer corners, a white lip at the foot and a 3 by 2 grille on the plate on the viewer's right. The plates and lip are cut along straight lines, so their edges are clean rather than stepped.
- **No JR mark and no SERIES E257 logo** on the cab fronts or the sides.
- **Cab interior:** a desk under the windscreen and a back wall behind the crew doors, visible through the glass.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the earlier sets. Crew doors and the gangway door on car 9 stay shut and part of the body.

## Triangle counts

6,387 (car 5) to 32,972 (car 9); about 113,200 for the whole set. The cab cars carry most of it, from the finer mesh on the nose.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- The generator is in `generators/detailed/e257-2000/` (`python e257_2000_lowpoly.py <out dir>`); it builds the full colour cars, and `python generators/detailed/base_livery.py <out dir>` then turns them into the base models in this folder. Name the out dir `e257-2000` so the script picks the right grey. `tools/` holds the renderer, the drawing and photo overlay scripts, the photo camera fit and the delivery render script.

## Not checked

- The drawing shows cars 1 to 5 and car 9. Cars 6, 7 and 8 reuse the layouts of the cars of the same type on the drawing (car 6 and car 8 as car 3, car 7 as car 2), and their pantographs are placed as on car 3. I don't know if the real cars differ.
- Which end the doors and pantographs face on cars 6 to 8 is assumed to be the same as on cars 2 and 3.
- Only the drawing of one side was available, so the other side mirrors it.
- The seat colours, the Green car interior and the cab desk are not checked against photos of the inside.
- The number and layout of the LEDs inside each headlight housing are read off the NA-13 photo; I don't know the real arrangement, or whether the lower row is the tail light.
- Car 9's door display is placed from the drawing; the NA-05 photo shows it a little larger.
- The skirt's shape is judged from the drawing and the two photos; none of them shows it from below or the side.
- I don't know how Subway Builder 2 loads trains or whether it plays the door clips; the renders come from the same software renderer as the previews, not from the game.

Sources: six reference pictures (the K.Y. Chung (Nanyue Express) side and front drawing, photos of NA-10, NA-13 and NA-05, and a photo of a Kato model); Wikipedia (Japanese), "JR東日本E257系電車"; the existing E259, E233-2000 and E217 generators.
