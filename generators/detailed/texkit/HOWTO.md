# Texture kit: how to use it on a set

The kit takes a set's finished cars (.glb) and gives each car one picture with the fine detail: window rubbers and pane bars, door outlines, buttons, car number, hatches, roof ribs, air conditioner mesh, bogies, underfloor doors. The look is a clean model railway car: crisp drawn lines, no grime. The shape stays as it is, apart from the small repairs listed below.

## Files

- `texkit.py`: the kit. `build(src, {"full": ..., "base": ..., "flat": ...}, spec)` does one car.
- `parts.py`: roof and car end parts for a set's generator, sized by its own numbers: `shoulder_strip` (the raised strip along the roof edge of a stainless JR East car), `ac_unit` (arched air conditioner that follows the roof), `post_aerials` (the thick and the slim post behind a JR East cab), `vent` (round-topped ventilator), `aerial_box`, `gangway_frame`, and `foot` / `roof_curve` for anything else that stands on a roof.
- `double_deck.py`: the body of a JR East double-deck Green car (see its own section below).
- `check.py`: the checks. `render_tex.py`, `render.py`: pictures of textured cars. `gapcheck.py`: see-through points at an E231 type cab corner. `preview.py`: preview pictures with real shadows.
- `e231_1000_textures.py`, in the E231-1000 generator folder: a complete set script. Start from a copy of it.
- `e231_shell.py`, in the E231-1000 generator folder: the cab shell of the E231 family (rim, soft corners, dome, openings for the glass and the lamp band, skirt), for any set with that face. `slab="level"` makes the shell one slab with a straight, upright back edge that runs level into the sides and the roof, as on the E231-0, -500, -1000 and 209-500; the first length of roof then comes from `roof_join`, which meets the slab's smooth edge (`roof_edge(..., join=1.30)` in the E231-1000's generator, `level` in the `Set` of `e231_commuter.py`; keep it ahead of the aerials and of the ribs in the picture, which bend otherwise). `slab=True` makes it stand a little proud of the roof. It needs the body section `HALF` of the E231-1000's `lowpoly_kit.py`.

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

## The space between the skirt and the cab

It is open on the real train: what looks black there is shadow. Never fill it with a block. In the generator:

1. Take out the black boxes behind the skirt (in the E231-1000 they stood in `build_cab`, after the coupler).
2. Close the underside of the cab, or the openings lead up into the car. `e231_shell.shell` does this along the lower edge of the shell, point for point, with the coupler cut-out closed at the back. A set with another cab needs the same: a dark sheet at the height of the cab's lower edge, sharing the edge's points.
3. Give the skirt a back. `e231_shell.plate(M, material, faces, inner)` turns flat pieces that share edges into a closed sheet; `skirt` uses it, 3.5 cm thick. For any other cab, `skirts.py` makes the same from a front outline: `skirts.skirt(M, material, OUTLINE)`, with `skirts.posts` and `skirts.coupler`.
4. Across the gap, model only what is there on the real train: `coupler` (head, drawbar, draft gear) and `brackets` (two slim posts a side, cross stay, hose holders). Every part must run up to the frame or into another part that does. The positions differ from set to set.
5. If the floor sheet under the car is one long piece, split it where the cab starts to narrow (x = 1.43 on the E231), or a slit shows along the bottom of the side.
6. Check the lower edge of the sides. On the real train it runs level from the cab along the whole car, below the doors. The E231-1000's sides ended 12 cm too high, which showed as a step behind the cab; `HALF` in its `lowpoly_kit.py` now starts at (1.37, 0.93), and `ZB`, `YB` give that edge to everything that joins it.
7. Look at it from the front, the side, at an angle, from slightly below and from behind, and check that light passes between skirt and body in the side view.

## Double-deck Green cars

`double_deck.py` builds the outer body from the set's own numbers. An older Green car probably has the same faults as the first E231-1000 one: a hump of roof over the middle with a step at the doors, flat and short upper windows, a lower deck that ends far too high, wide door windows. On the real car:

- the side is one surface from end to end. It runs up past the top stripe and curves over the shoulder; the grey roof starts above that (3.525 m), all along the car. Only the roof is higher over the middle, level with the air conditioners at the ends, with a plain light cover between them;
- the upper windows run up into that curve (2.67 to 3.47 m) and their glass is curved;
- the lower deck reaches down to 0.13 m above the rail, with a dark foot, and is cut out in a curve round the wheels.

How to use it:

1. In the generator: `B = DD.Body(HALF, doors, door_half, bands_end=..., bands_mid=..., windows_end=..., windows_mid=..., plates=...)`, then `B.sides(M)`, `B.under(M)`, `B.roof(M)`, `B.lining(M, floor)`, `B.sill(M, door, half)`, `B.dampers(M)`, `B.end_boxes(M)`. `B.prof` is the outline for `end_wall`, and `B.ends_half()` the roof section for `ac_unit` and `aerial_box`. Add `DD.MATS` to the materials. `build_green` in `e231_1000_lowpoly.py` is a complete example, with the interior.
2. Every position belongs to the set. The two sides differ: windows and plates can be given as `{-1: [...], 1: [...]}`. On the E231-1000 one side has a fifth short window on the lower deck and the other does not, and the destination display is always near the right-hand end as you look at the side.
3. In the set's texture script, for these cars: `tall=3.525` (the side runs on round the shoulder), `type_at=(x, z)` for the lettering at the left end of either side, `plates` as `{-1: (...), 1: (...)}`, and the marks `green_car` (the four-leaf sign with its lettering) and `panel` (the small cover on the lower deck).
4. Check with `insidecheck.py` as well: it looks into the shell from 60 directions.

A Green car built this way has about 8,600 to 8,900 triangles, 530 to 540 KB.

## Displays

Destination and train number displays, front and side, are plain dark panels with no text. Each kind has its own material: `display_front_destination`, `display_front_number`, `display_side_destination`. Their texture coordinates run from 0 to 1 across the panel, upright and the right way round from outside. If a set uses other display materials than `led_o`, `led_w`, `led`, `lcd`, `dest`, `disp`, list them in `displays`. The front one with the largest area is taken as the destination.

## Checking

1. `python check.py SOURCE_DIR OUT_DIR`: door parts, pivots and clips unchanged; nothing stretched; no two surfaces in one plane; every roof part meets the roof along its whole edge and every underfloor part hangs from something; nothing from inside shows through the side; displays present; and nothing flickers from 100 and 300 m away (this part draws the car: put `xvfb-run -a` in front where there is no screen). A stripe laid a few millimetres over a wall fails that last test: leave the wall out behind it, as `uncut` in the E231-1000's `lowpoly_kit.py` does. Every line should end in OK, or have a reason you can name.
2. Read the notes that `build` prints. "Spans more than one panel" means a triangle runs across a doorway line and stays plain: fine for a few, a sign of a wrong `jamb` or `body` if there are many.
3. Render both sides, front, three-quarter and from above, and look: mirrored lettering, seams at the doorways, bars that miss their window, lamps.
4. `xvfb-run -a python insidecheck.py CAR.glb`: finds holes in the shell through which something of the inside shows.
5. Do all of this for special middle cars too, not only for the cab.

## Size

- One picture per car, 256 colours: 40 to 100 KB. With shared corner points a textured car is smaller than the untextured one was before.
- The picture is 2048 x 2048 where the pieces fit and 4096 x 2048 otherwise. Panels that look the same share one piece, so it pays to give equal panels exactly equal window positions in the generator (within 5 mm).
- `density` sets the pixels per metre on the sides (280). The kit lowers it by itself if a car has too many different panels.

## Preview pictures

`preview.py` makes preview pictures with real shadows: the train stands on a clean model railway track under a soft sun. Light and shadow exist in the picture only, never in a model or a texture.

- `pip install bpy` once (Blender as a python module, no screen needed).
- One car: `python preview.py OUT_DIR CAR.glb` gives forward, side, oblique and close. `--views` also takes `rear` and `low` (from just above the rail, for the skirt and the space over it).
- A set: `python preview.py OUT_DIR --set DIR`, where DIR holds the cars and `formation.json`, gives set_side, set_oblique and set_front. Car 1 always leads, whatever the order in the file, because the special cars (such as the Green cars of the JR East commuter sets) are near it. set_oblique fills the picture with the first five cars, and set_side shows five cars to a row, with car 1 at the top left.
- Special cars: `--near 4` adds a close picture of car 4 and the one behind it. Use it for Green cars, pantograph cars and the like.
- Pictures of a single car: take car 1, so that they match the set.
- Before and after, or any other angle: import it, `stage` the cars, `shot` or `view`, then `stack` the pictures. The top of the file shows how.
- About 10 to 25 seconds a picture at 1600 wide on four cores. `--size` and `--samples 24` make quick looks cheaper.

## Flat versions

Keep the `flat` version of every car: same shape, no picture.

## Helpers

- `setkit.py`: `run(spec, sys.argv)` builds a whole set in four processes, and lets signs and window bars differ between the two sides of a car.
- `flush.py`: sets thin layers (stripes, displays, window rubbers, lamps) level with the panel behind them and cuts away the hidden part of the panel, so they do not flicker from far away. `setkit.run` does this by itself; on other cars use `python flush.py CAR.glb`.
- `outward.py`: the last step for a finished set, `python outward.py OUT` (it needs a display, or `xvfb-run -a`). It turns every triangle so that its front faces the side it is seen from. Mirrored parts often come out facing the wrong way; two-sided materials hide that until shadows are cast, and then the part is striped or darker than its other half.
- `inner.py`: the inside of the walls and doors, `python inner.py CAR.glb` (it needs a display, or `xvfb-run -a`), for every car, after `outward.py`. Cab walls and door leaves are single sheets, so their stripes and lettering would show from the inside too. The script finds every painted surface whose back can be seen from the cab or the saloon, doors shut or open, and lays a plain one-sided sheet in the colour of the lining 6 mm behind it. Nothing changes from outside. It takes about half a minute a car and can be run again at any time. A new material that belongs to the interior goes into `PLAIN` at the top of the file, or it is taken for paint.
- `coupler.py`: the tight-lock coupler with its pole and hole, as a part of its own for finished cab cars, `python coupler.py KIND CAR.glb`, after `outward.py`. `KINDS` in the file holds the sizes of each family: where the face stands, the electric coupler and its covers, and which old blocks go. For a new set, copy the nearest one and measure those on it. Two cars with their faces at x = F stand -2F apart in `viewer/couples.json`. A cab car that is built anew loses it, so this step belongs to every build of a train in `viewer/couples.json`; `python viewer/build_site.py --check` finds cars that lack it, and cars that are not the version with the materials for the liveries.
- `gangways.py`: joins the gangways between the cars, `python gangways.py SET_DIR`, for the whole set, after `outward.py`, `inner.py` and `coupler.py`. SET_DIR holds the cars and their `formation.json`. Each frame is drawn out to the plane where the two cars meet, and a slightly thinner tongue runs 12 cm on into the next car, inside the walls of its frame: two cars read as one block on straight track, and the tongues fill the gap that opens on the outside of a curve. It prints for every car end how far the frame was from the plane, or `has it`. An end without a gangway, and the gangway of a cab, stay as they are. Running it twice changes nothing.
- `hood_ends.py`: what stands inside a full-width hood, for Shinkansen sets: end wall, bellows, steel plate and end door, also seen from the vestibule. `python gangways.py --ends n700s SET_DIR` builds them and then joins the hoods; the sizes per set are in `KINDS` at the top of the file. A new Shinkansen set gets an entry of its own there.

## Sets with another body or a soft cab

For sets whose sides or cab differ from the E231-1000's (first used on the E531):
- `body.py`: loads the shared `lowpoly_kit.py` with another body section, floor height or car length. Call it before importing anything else that uses the kit.
- `commuter.py`: side walls, doors, crew door with rails and step, the wall above the doors with its band, side display, roof edge and interior for four-door cars with their own window and band heights.
- `soft_cab.py`: a cab that is one smooth face with rounded corners into the side walls and the roof, from a front outline, a side profile and the body section. Paint, glass, lamps and displays are laid in the face's own surface, so nothing flickers.
- `skirts.py`: `skirt()` takes functions of the height for a plate that leans; `curved_skirt()` is a rounded skirt with a tab on each side of the coupler (first used on the E231-500). List its material in the set's `spec.soft` for smooth shading.
- `commuter.py` with `door_bands=True`: the lower stripes run on across the doors and the crew door, cut into them (first used on the E233).
- `parts.py`: `ac_unit(profile=[...])` for an air conditioner with its own outline, `aerial()` for a tapered aerial with or without its oval plate, `toilet()` for a toilet cubicle with a curved wall that stays clear of the gangway door.
- A body whose sides curve in towards the foot needs more points in HALF; set the kit's `HZ` and `HY` to all points below the windows after `body.load` (see `../e233/e233_lowpoly.py`).
