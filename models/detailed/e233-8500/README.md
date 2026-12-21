# E233-8500 (Nambu Line, set N36), low poly

The only E233-8500 set, N36 of the Nambu Line (Kawasaki to Tachikawa). It was converted in 2017 from the 6-car E233-0 set Ao670 of the Ome and Itsukaichi lines. The model is built from the E233-8000 generator, so the body, cab with its rounded corners, front destination display, Nambu Line livery, emblem, skyline, pantographs, underfloor equipment, doors and seats are the same as on the E233-8000. Only what the conversion from an E233-0 kept is different.

## What differs from the E233-8000

- **Train number:** on the E233-0, and so on N36, the train number shows in the front destination display. The separate train number screen low down in the E233-8000 windscreen is left out. The destination display is the one every E233 set shares, with no red squares beside it.
- **Electric coupler:** car 6 (KuHa E232-8528) keeps the electric coupler from its time in a 6-car Ao set, a grey box with a dark contact face under the coupler head. Car 1 has none.
- **Car numbers:** the files carry N36's own numbers.

## Formation

formation.json lists the cars front to rear, car 6 first, with no gaps. Car 6 is at the Tachikawa end and car 1 at the Kawasaki end.

| Car | File | Type | Notes |
|---|---|---|---|
| 6 | `car06_kuha_e232_8528` | KuHa E232-8528 | cab, headlights lit, electric coupler |
| 5 | `car05_moha_e232_8770` | MoHa E232-8770 | |
| 4 | `car04_moha_e233_8770` | MoHa E233-8770 | pantograph at the Tachikawa end |
| 3 | `car03_moha_e232_8570` | MoHa E232-8570 | |
| 2 | `car02_moha_e233_8570` | MoHa E233-8570 | pantograph at the Tachikawa end, spare pantograph folded down at the Kawasaki end |
| 1 | `car01_kuha_e233_8570` | KuHa E233-8570 | cab, tail lamps lit, turned round |

## Livery

The Nambu Line livery of the E233-8000: below the windows a yellow, an orange and a thin brown band, across the door leaves too; a yellow band above the windows; the same three bands across the cab front between the white pillars; the Nambu Line emblem on the cab sides and the brown skyline on the cab cars' yellow band. No JR mark.

## Doors

Every passenger door opens, with the same nodes, names, extras and six clips (`doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`) as the E233-8000.

## Checks

- `e233_wholecheck.py` passes every car in full colour and in grey, with no see-through points where the cab face meets the sides.
- The cab close-ups show no gaps, slits, holes, z-fighting or stray faces at the corners, bands, bumper, skirt or coupler.
- `e233_roundcheck.py` flags 9 points low on the cab side, 0.5 m behind the nose, just under the bands. They come from the bumper's back corner, which stands about 1 cm proud of the body side; the close-ups show solid faces there. The E233-8000 has the same points.
- The cars line up with the K.Y. Chung (Nanyue Express) side drawing of the E233-8000 and with a head-on photo of set N1; no drawing or photo of N36 itself was used.

## Triangle counts

5,452 (car 5) to 6,542 (car 6).

## In this repo: base livery

The cars in this repo are base models: liveries are coloured on afterwards. The livery colours are flat greys, exactly as on the E233-8000: the yellow is dark grey (`livery_stripe`), the orange mid grey (`livery_stripe_2`) and the thin brown band grey (`livery_stripe_3`); the rings and sun of the cab side emblem are light grey (`livery_emblem`). `generators/detailed/base_livery.py` turns the full colour cars from the generator into these base models.

## Not checked

- I couldn't get a photo of N36 itself, so the front is checked only against E233-0 and E233-8000 photos and the written sources.
- The car numbers are from Japanese Wikipedia; English Wikipedia gives different ones.
- The seats: Japanese Wikipedia says they were re-covered in the Nambu Line colours in 2018, another source says they are still the E233-0 orange. The model keeps the E233-8000 seats.
- The underfloor equipment copies the E233-8000; the WiMAX antenna and the side destination display position of the E233-0 are not modelled.
- N36 has not run on the Nambu Line since March 2025 and is reported to be moving to the Chiba area; no repaint has been recorded, so the model keeps the Nambu Line livery.

Sources: Japanese Wikipedia, "JR東日本E233系電車"; English Wikipedia, "E233 series"; Enpedia, "JR東日本E233系電車8500番台ナハN36編成"; the galakenya blog on N36 (March 2025); note.com, "E233系・E131系 千葉地区車両動向"; the E233-8000 generator and its references.
