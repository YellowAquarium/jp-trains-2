# Texture kit: how to use it on a set

The kit takes a set's finished cars (.glb) and gives each car one picture with the fine detail: window rubbers and pane bars, door outlines, buttons, car number, hatches, roof ribs, air conditioner mesh, bogies, underfloor doors. The look is a clean model railway car: crisp drawn lines, no grime, no photo pixels. The shape stays as it is, apart from the small repairs listed below.

## Files

- `texkit.py`: the kit. `build(src, {"full": ..., "base": ..., "flat": ...}, spec)` does one car.
- `parts.py`: roof and car end parts for a set's generator, sized by its own numbers: `shoulder_strip` (the raised strip along the roof edge of a stainless JR East car), `ac_unit` (arched air conditioner that follows the roof), `post_aerials` (the thick and the slim post behind a JR East cab), `vent` (round-topped ventilator), `aerial_box`, `gangway_frame`, and `foot` / `roof_curve` for anything else that stands on a roof.
- `check.py`: the checks. `render_tex.py`, `render.py`: pictures of textured cars. `overlay_fit.py`: fits a camera to a photo and lays the photo over the model. `gapcheck.py`: see-through points at an E231 type cab corner.
- `e231_1000_textures.py`, in the E231-1000 generator folder: a complete set script. Start from a copy of it.
- `e231_shell.py`, in the E231-1000 generator folder: the cab shell of the E231 family (rim, soft corners, dome, openings for the glass and the lamp band, skirt), for any set with that face. It needs the body section `HALF` of the E231-1000's `lowpoly_kit.py`.

Needs python with numpy, scipy, pillow, moderngl, opencv-python-headless, and the Inter and IPAGothic fonts.

## What a set's script must supply

A `Spec` (all settings are explained in its description in `texkit.py`):

1. `livery`: every material the player should be able to recolour, with its name and grey in the base version (`GREY1`, `GREY2`). The picture never holds a livery colour. For a set that keeps its colours in the repo, still list them, and publish `full`.
2. `body`, `leaves`, `nose`: the side, door leaf and cab shell materials, if they are not `stain`, `leaf`, `white`. A painted side goes in both `body` and `livery`.
3. `cars`: for each file name: `number` (car number plate), `type_no` (the real number, such as `E231-8048`; the kit writes キセ in front of it on every car), `plates` (x of the speaker plates in the band above the windows), `hatches`, `marks` (number plate, wheelchair, pushchair, green car signs), `buttons` (side of the doorway the door button is on: 1, -1, "outer" or 0), `ac` (where the mesh and fans are), `density` (pixels per metre for this car only), `ribs_from` (metres of smooth roof before the ribs start behind a cab), `edge_strip` (False when the strip along the roof edge is modelled with `shoulder_strip`).
   For the whole set, `shoulder_from` is the height from which the curve above the side wall takes the roof colour.
4. `face`: a function that draws the cab front, seen from the front. Without it the front keeps its plain colours. `face_box` and `taper` (how the cab narrows) go with it.
5. `bars`: pane bars of the side windows.

Doors, windows, stripes, roof, air conditioners and underfloor boxes are read from the model. Then run it on the generator's own cars (after the last generator step, before anything else): never on a car that already has a picture.

## What the kit repairs by itself

- Roof parts with a flat base on the curved roof (air conditioner, insulators, aerials, vents) are let down until their whole lower edge is inside the roof. It reports what it moved and how far. If the unit should look different too, use `parts.ac_unit` in the generator.
- Seat bases, floor and yellow door marks that stuck out through the sloping lower wall are kept inside it.
- Tanks and boxes under the floor that touched nothing get two flat straps.
- Raised pane bars and air conditioner grilles are left out, because the picture draws them.
- Curved surfaces are shaded smoothly. No triangles are added for that.
- A front display modelled behind the windscreen glass is brought to the front of it.

To carry the roof fix into a set's own `lowpoly_kit.py`: in `roof_gear`, replace the base height `z` in the first four corner points `b` with `foot(HALF, 1.02)` from `parts.py`, and the 3.62 of the insulators in `panto` with `foot(HALF, 0.63)`.

## Displays

Destination and train number displays, front and side, are plain dark panels with no text, because the game changes them. Each kind has its own material: `display_front_destination`, `display_front_number`, `display_side_destination`. Their texture coordinates run from 0 to 1 across the panel, upright and the right way round from outside. If a set uses other display materials than `led_o`, `led_w`, `led`, `lcd`, `dest`, `disp`, list them in `displays`. The front one with the largest area is taken as the destination.

## Checking

1. `python check.py SOURCE_DIR OUT_DIR`: door parts, pivots and clips unchanged; nothing stretched; no two surfaces in one plane; every roof part meets the roof along its whole edge and every underfloor part hangs from something; nothing from inside shows through the side; displays present; and nothing flickers from 100 and 300 m away (this part draws the car: put `xvfb-run -a` in front where there is no screen). A stripe laid a few millimetres over a wall fails that last test: leave the wall out behind it, as `uncut` in the E231-1000's `lowpoly_kit.py` does. Every line should end in OK, or have a reason you can name.
2. Read the notes that `build` prints. "Spans more than one panel" means a triangle runs across a doorway line and stays plain: fine for a few, a sign of a wrong `jamb` or `body` if there are many.
3. Render both sides, front, three-quarter and from above, and look: mirrored lettering, seams at the doorways, bars that miss their window, lamps.
4. Fit the camera to each reference (`overlay_fit.fit`, then `shot`) and lay it over the render.

## Size

- One picture per car, 256 colours: 40 to 100 KB. With shared corner points a textured car is smaller than the untextured one was before.
- The picture is 2048 x 2048 where the pieces fit and 4096 x 2048 otherwise. Panels that look the same share one piece, so it pays to give equal panels exactly equal window positions in the generator (within 5 mm).
- `density` sets the pixels per metre on the sides (280). The kit lowers it by itself if a car has too many different panels.

## Flat versions

Keep the `flat` version of every car: same shape, no picture.

## Two helpers

- `setkit.py`: `run(spec, sys.argv)` builds a whole set in four processes, and lets signs and window bars differ between the two sides of a car.
- `flush.py`: sets thin layers (stripes, displays, window rubbers, lamps) level with the panel behind them and cuts away the hidden part of the panel, so they do not flicker from far away. `setkit.run` does this by itself; on other cars use `python flush.py CAR.glb`.
