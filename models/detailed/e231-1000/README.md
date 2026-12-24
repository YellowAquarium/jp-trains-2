# E231-1000 (Tokaido, Utsunomiya and Takasaki lines), low poly, textured

15 cars in the Shonan livery: a 10-car basic set (cars 1 to 10, with the two double-deck Green cars as cars 4 and 5) and a 5-car add-on set (cars 11 to 15). Built from the E231-500 and E231-0 generators (same wide body, doors, windows and detail level) and the E233-3000 generator (semi cross seating), with the layout read off K.Y. Chung's side drawing.

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the E233-3000: the Shonan green is dark grey (`livery_stripe`) and the Shonan orange is mid grey (`livery_stripe_2`). Nothing else changed. The texture picture holds no livery colour, so a repaint only needs new values for those two materials. The colours below describe the full colour cars that the generator builds; `generators/detailed/base_livery.py` turns those into these base models.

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

## Texture

- Each car has one picture inside its .glb (2048 x 2048 or 4096 x 2048 pixels, 59 to 86 KB) with the fine detail: window rubbers and pane bars, door outlines, buttons, car number, type number, hatches, roof ribs, air conditioner mesh, bogies and underfloor doors.
- The look is a clean model railway car: crisp drawn lines and lettering, no grime, no photo pixels.
- **Displays:** the destination and train number displays, front and side, are plain dark panels, because the game changes them. Each kind has its own material: `display_front_destination`, `display_front_number` and `display_side_destination`, with texture coordinates from 0 to 1 across the panel.
- **Lettering:** キセ and the car's number on both sides, for example キセE231-8048 on car 15. The numbers are those of sets S-20 (cars 11 to 15) and K-21 (cars 1 to 10).

## Cab and livery

- **Cab front:** `e231_shell.py`, made from photos of the real train and of model trains: a thin silver rim of even width round the black glass, soft top corners and a smooth dome that runs into the roof. The grey of the roof ends on the same line as the front end of the green band. Only the skirt is white. The two headlights sit in the top corners of the glazed area, with the destination display between them and the train number display lower down on one side. Below the green and orange stripes, the black lamp band holds only the tail lamps. Car 15 has its headlights lit and car 1 its tail lamps lit; the cab ends at the joint have both off.
- **No JR mark** on the cab fronts or the sides, as on the E531 after 17 December and on the E231-0.
- **Roof:** 8 cm lower than in the first version, checked on four photos, with the ribs, the raised strip along the roof edge, the two aerials behind the cab, and an arched air conditioner whose lower edge follows the roof. The Green cars have their own roof, see below.
- **Green cars (4 and 5):** a double-deck body of their own, built with `double_deck.py` from the side drawing, a large station photo and model railway photos.
  - One continuous side from end to end, which curves over the shoulder; the grey roof starts above that curve along the whole car. Over the middle the roof is higher, level with the air conditioners at the ends, with a light cover between them.
  - Tall upper windows (2.67 to 3.47 m) whose glass follows the curve; the lower deck reaches down to 0.13 m above the rail, with a dark foot and a curved cut-out round the wheels.
  - Narrow door windows with round ends, a step under each door, yaw dampers on the bogies, ribs and small vents on the end walls, and the four-leaf Green car sign with its lettering.
  - The two sides differ, as on the real cars: one side has a fifth, short window on the lower deck, and the destination display is always near the right-hand end as you look at the side.
- **Skirt and coupler:** the space between the skirt and the cab is open, as on the real train. Only the coupler with its drawbar, the round box under it, two brackets a side and a few small parts cross it, and each one is attached to the frame. The skirt is a closed plate with a back, 3.5 cm thick.
- **Lower edge of the sides:** level with the foot of the cab along the whole car, 12 cm lower than before, checked on a side photo, the drawing and two model railway photos.
- **Under the floor:** equipment boxes and air tanks placed from the drawing for each car type; everything hangs from the frame.
- **Cab car sides:** doors, windows and the small panels between them are measured from the drawing. The crew door leaf is green all over, as in the drawing.
- **Stripes, all cars:** part of the wall's own surface, not a layer on top, so they don't flicker when the train is far away: green 1.40 to 1.60 m with orange 1.60 to 1.73 m above it, below the windows, and a green band 2.99 to 3.18 m above the windows. On the Green cars the stripes run along the double-deck section between the decks (green 1.95 to 2.38 m, orange 2.38 to 2.55 m). Heights read off the side drawing. The bands run round the cab corner at the same heights as on the face and the side.
- **Toilets:** at the rear end of cars 1, 10 and 11 on the side the drawing shows without a window, and at one end of car 5, beside the aisle to the gangway.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E231-0. Crew doors stay shut and part of the body. The ordinary cars have four double doors a side; the Green cars have one door a side near each end.

## Triangle counts

The ordinary cars have 5,178 (car 7) to 6,196 (car 15) triangles in files of 375 to 471 KB. The Green cars have 8,844 (car 4) and 8,616 (car 5) in files of about 540 and 530 KB, because of their curved windows.

## Files

- `models/detailed/e231-1000/`: one .glb per car (base livery) and `formation.json`.
- `generators/detailed/e231-1000/`: `e231_1000_lowpoly.py` builds the shapes (`python e231_1000_lowpoly.py OUTDIR`), using `e231_shell.py` (cab), `e231_500_lowpoly.py` and `lowpoly_kit.py`, and `double_deck.py` from the texture kit (Green cars). `e231_1000_textures.py` then adds the pictures (`python e231_1000_textures.py OUTDIR TEXTURED`) and writes three versions: `full` (full colour), `base` (the one in this folder) and `flat` (same shape, no picture). `tools/` holds the older check and render scripts.
- `generators/detailed/texkit/`: the texture kit, shared by all sets, with its own HOWTO.md and checks, among them a test for flicker at 100 and 300 m and one for holes in the shell, and `preview.py`, which makes preview pictures with real shadows.

## Not checked

- The car type order, pantograph cars and semi cross seat cars are from the Wikipedia formation tables; I did not check which way round JR East numbers the set on the line.
- Set U523 and one of the model railway photos have a shallower skirt notch; the model has the deep one of set S-20, whose number it carries, as in the front photo of that set and another model railway photo.
- The positions of the door buttons and signs on the far side are assumed from the near side and the ordinary cars.
- Green cars: the curve of the shoulder is measured from one photo, to within about 2 cm. The five mesh panels on the drawing's roof units are drawn as three. In the station photo the green stripe at the car ends reaches a few centimetres lower than in the drawing; the model follows the drawing, like the other cars. The small depot lettering near the car end is left out.
- Interiors (seat layouts, toilet sizes) are simplified and not checked against photos of the inside.
- The renders come from the same software renderer as the previews, not from the game.

Sources: K.Y. Chung (Nanyue Express), E231-1000 side drawing and front drawing; photos of the cab front, of set U523, of the S-19 model, and of the Green cars (a station photo of SaRo E231-1047, line-side photos and model railway photos); mid-9.com (Tomix 98515); 4gousya.net (car numbers); side photo of KuHa E231-8063 (Train Side View by TKM, shown on 4gousya.net); Wikipedia (Japanese), "JR東日本E231系電車"; Wikipedia, "E231 series"; JR Rolling Stock (jrrollingstock.travel.coocan.jp), E231-1000 page; the existing E231-0, E231-500 and E233-3000 generators.
