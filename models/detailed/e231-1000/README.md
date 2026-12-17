# E231-1000 (Tokaido, Utsunomiya and Takasaki lines), low poly

15 cars in the Shonan livery: a 10-car basic set (cars 1 to 10, with the two double-deck Green cars as cars 4 and 5) and a 5-car add-on set (cars 11 to 15). Built from the E231-500 and E231-0 generators (same wide body, doors, windows and detail level) and the E233-3000 generator (double-deck Green cars and semi cross seating), with the layout read off K.Y. Chung's side drawing.

## In this repo: base livery

The cars in this repo are base models for Subway Builder 2, which colours liveries on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the E233-3000: the Shonan green is dark grey (`livery_stripe`) and the Shonan orange is mid grey (`livery_stripe_2`). Nothing else changed. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

## Formation

formation.json lists the cars front to rear, car 15 first, with a 0.4 m gap where the two sets meet (between cars 11 and 10).

| Car | File | Type | Notes |
|---|---|---|---|
| 15 | `car15_kuha_e231_8000` | KuHa E231-8000 | cab, headlights lit, semi cross seats |
| 14 | `car14_saha_e231_3000` | SaHa E231-3000 | semi cross seats |
| 13 | `car13_moha_e231_1000` | MoHa E231-1000 | pantograph |
| 12 | `car12_moha_e230_1000` | MoHa E230-1000 | |
| 11 | `car11_kuha_e230_6000` | KuHa E230-6000 | cab (coupled end, lamps off), toilet, turned round |
| 10 | `car10_kuha_e231_8500` | KuHa E231-8500 | cab (coupled end, lamps off), toilet, semi cross seats |
| 9 | `car09_moha_e231_3500` | MoHa E231-3500 | pantograph, semi cross seats |
| 8 | `car08_moha_e230_1500` | MoHa E230-1500 | |
| 7 | `car07_saha_e231_1000` | SaHa E231-1000 | |
| 6 | `car06_saha_e231_1000` | SaHa E231-1000 | |
| 5 | `car05_saro_e231_1000` | SaRo E231-1000 | double-deck Green car, toilet |
| 4 | `car04_saro_e230_1000` | SaRo E230-1000 | double-deck Green car, conductor's window |
| 3 | `car03_moha_e231_1500` | MoHa E231-1500 | pantograph |
| 2 | `car02_moha_e230_3500` | MoHa E230-3500 | semi cross seats |
| 1 | `car01_kuha_e230_8000` | KuHa E230-8000 | cab, tail lamps lit, toilet, semi cross seats, turned round |

## Cab and livery

- **Cab front:** the E231-0 suburban face shell. The two HID headlights sit in the top corners of the glazed area, with the destination display between them and the train number display lower down on one side. Below the green and orange stripes, the black lamp band holds only the tail lamps. Car 15 has its headlights lit and car 1 its tail lamps lit; the cab ends at the joint have both off.
- **No JR mark** on the cab fronts or the sides, as on the E531 after 17 December and on the E231-0.
- **Cab car sides:** the cab is longer than the E231-0 one, so the door and window layout follows the E233-3000 cab car, which matches the drawing: crew door, then the first doorway further back, with a short panel and one small window between them. The crew door leaf is green all over, as in the drawing.
- **Stripes, all cars:** green 1.40 to 1.60 m with orange 1.60 to 1.73 m above it, below the windows, and a green band 2.99 to 3.18 m above the windows. On the Green cars the stripes run along the double-deck section between the decks (green 1.98 to 2.38 m, orange 2.38 to 2.55 m). Heights read off the side drawing. The bands run round the cab corner at the same heights as on the face and the side.
- **Toilets:** at the rear end of cars 1, 10 and 11 on the side the drawing shows without a window, and at one end of car 5, beside the aisle to the gangway.

## Car number sticker

Every car has the car number sticker inside on each end wall that leads to a gangway, as on the other sets: 0.40 m by 0.155 m, centred 1.65 m above the floor, to the left of the gangway door as you face it, with キセ E231 on every car. Cab ends have none. It sits in a child node called `car_sticker` and adds 818 to 878 triangles a sticker.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E231-0. Crew doors stay shut and part of the body. The ordinary cars have four double doors a side; the Green cars have one door a side near each end.

## Triangle counts

Without stickers: 3,354 (cars 6 and 7) to 4,620 (car 15). With stickers: 4,988 (car 7) to 5,924 (car 4).

## Files

- `models/detailed/e231-1000/`: one .glb per car (base livery) and `formation.json`.
- `generators/detailed/e231-1000/`: `e231_1000_lowpoly.py` (run `python e231_1000_lowpoly.py OUTDIR`, or add car file names after OUTDIR to build only those), which loads `e231_0_lowpoly.py`, `e231_500_lowpoly.py` and `lowpoly_kit.py`; `tools/` holds the renderer and the check and render scripts. Then `python generators/detailed/base_livery.py OUTDIR` turns the full colour cars into base models (name the folder `e231-1000`). The car number stickers come from the sticker kit, which is not in this repo.

## Not checked

- The car type order, pantograph cars and semi cross seat cars are from the Wikipedia formation tables; I did not check which way round JR East numbers the set on the line.
- The face shell (rake and corner curves) is the E231-0 one, and the coupler and skirt are the E231-0 ones; only the lamp layout and displays are new.
- The Green car bodies come from the E233-3000 generator, adjusted to the drawing's windows, doors and stripes; I don't know how far the real E231 Green cars differ in shape beyond what the drawing shows.
- Interiors (seat layouts, toilet sizes) are simplified and not checked against photos of the inside.
- I don't know how Subway Builder 2 loads trains or whether it plays the door clips; the renders come from the same software renderer as the previews, not from the game.

Sources: K.Y. Chung (Nanyue Express), E231-1000 side drawing and front drawing; four photos of the cab front; Wikipedia (Japanese), "JR東日本E231系電車"; Wikipedia, "E231 series"; JR Rolling Stock (jrrollingstock.travel.coocan.jp), E231-1000 page; the existing E231-0, E231-500 and E233-3000 generators.
