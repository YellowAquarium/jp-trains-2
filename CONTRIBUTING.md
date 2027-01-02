# Contributing models

Thank you for helping. This page covers how to claim a train, what a model needs, who owns it and what to put in its README.

**Building with an LLM:** paste [BUILD-WITH-AN-LLM.md](BUILD-WITH-AN-LLM.md) into the LLM you use. It covers every step from the first photo to the pull request, with code and checks.

## 1. Claim a train first

1. Open the [model status sheet](https://docs.google.com/spreadsheets/d/1URaLPjy6TpjeZTuXcceuxzoQgTTagWy5_R_2yymwy4w/edit) and find a train whose status is "Not started" and that has no name beside it.
2. Put your username under "Working on it (username)" and set the status to "In progress", before you start the model.
3. If you stop, clear your name and set the status back, so that someone else can take the train.

## 2. What a model needs

**Files**

- One folder per set, `models/detailed/<set>/`, in lower case, for example `e231-1000`. It holds one .glb per car, `formation.json` and a `README.md`.
- If the cars come from a script, put it in `generators/detailed/<set>/`.
- Add a row for the set to the "Detailed sets" table in the main `README.md`. Under "Mod entry", name the placeholder that your set takes the place of, with its id from `models/trains.csv`, or write "none yet".
- Remove that placeholder: run `python viewer/build_list.py --check`, and it says what to change until no train is there twice.
- Then run `python viewer/build_list.py`, so that the viewer lists your set.

**Size and position**

- Units are metres, at the real train's size.
- Y is up, and the rail top is at Y = 0.
- Each car lies along +X, centred across the track: the front coupler face is at X = 0 and the rear one at X = car length.
- The wheels fit the train's real track gauge: 1,000 mm back to back on 1,067 mm gauge, 1,297 mm on 1,372 mm and 1,360 mm on 1,435 mm.

**`formation.json`**

A list of the cars from front to rear. Each car has:

- `file`: the name of its .glb, without the ending
- `flip`: `true` if the car is turned round
- `gap`: extra space in front of the car, in metres, normally 0
- `length`: the car's length, in metres, for every car

**Doors**

- Every passenger door leaf is its own node (`door_L1a`, `door_R2` and so on), with `extras.door` giving its side and its `openOffset`. A part that swings, such as the folding steps of the [E6](models/detailed/e6/README.md), has its pivot at the hinge and an `openTurn` as well, in degrees about the length of the car.
- Every car has six animation clips: `doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right` and `doors_close_both`.
- Crew doors stay shut. The [E235-1000 README](models/detailed/e235-1000/README.md) has the full description.

**Colours**

- **The train has more than one livery:** send a greyscale base livery. Paint each livery colour as a flat grey on its own material: `livery_stripe` (dark grey) for the main colour, then `livery_stripe_2` (mid grey) and so on. Keep livery colours out of any texture. Everything else keeps its real colour.
- **The train has only ever had one livery:** keep its real colours.
- **Every material** has a colour of its own that looks right without the texture. Use the material names listed in [BUILD-WITH-AN-LLM.md](BUILD-WITH-AN-LLM.md).
- **Destination and train number displays:** leave them as blank dark panels, each kind on its own material.

**Textures**

- Every car needs one: a single picture inside its .glb, with the fine lines and lettering, such as window rubbers, door frames, hatches, roof ribs, equipment box doors and the car's real number.
- Draw it yourself, or adapt one from a set in this repo (see section 3), clean and crisp like the printing on a model train. No dirt and no pieces of photos.

**The baked version**

- The sets in `models/detailed/` are the raw version. A tool makes a second, baked version from each of them, with plain colours and sliding doors only, for programs that can't use the raw one. Bake your train once it is finished: [tools/bake](tools/bake/README.md) takes a double-click on Windows and shows in a report whether something in your model needs a look.
- Send both versions in the same pull request: the raw set in `models/detailed/<set>/` and the baked one in `models/baked/<set>/`. Never edit a baked file by hand: change the raw car and bake it again, so that the two always match.

**The blueprints**

- A finished train also comes with its blueprints, in `blueprints/<set>/`: one .svg sheet per car, the nose in contour lines, the sheet of the whole set, and one .pdf with all of them. The [E231-1000's](blueprints/e231-1000/) show how they look.
- The [blueprint generator](https://jptrains-viewer.pages.dev/blueprint-generator/) draws them for you. It is a web page: there is nothing to install, and your models stay on your computer. For official blueprints you need a key of your own. Ask YellowAquarium for one in your pull request; you can add the blueprints to it afterwards.
  1. Finish the raw set and bake it first, as the blueprints have to fit the final model.
  2. Open the page, enter your key under **Key**, and drag the folder `models/detailed/<set>/` onto it.
  3. Check the name and the lines, leave the version of a new train at 0.1.0, and check the credit: your name and YellowAquarium's, such as "Your Name and YellowAquarium".
  4. Press **Draw**, look through the sheets, and press **Save everything**.
  5. Unpack the .zip file in the main folder of the repo, so that the sheets are in `blueprints/<set>/`, and run `python viewer/build_list.py`. Don't open and save them in another program: every file has a stamp that breaks at any change, and only stamped sheets are accepted.
- Send the blueprints in the same pull request as the raw and baked versions. If you change the raw set afterwards, draw them again. [The guide](viewer/blueprint-generator/README.md) goes through every step, and says what to do when something goes wrong.

The main README has more under [Conventions](README.md#conventions) and [Liveries](README.md#liveries).

## 3. Ownership, licence and trademarks

- **Your work stays yours.** You keep the copyright to the models and textures you make. By opening a pull request you let YellowAquarium host, display, modify and distribute them with the Japanese Trains mod and the web viewer, under [ASSETS-LICENSE.md](ASSETS-LICENSE.md). You also let anyone reuse parts of them in models contributed to this repo, with a disclaimer and credit.
- **Submit only your own work,** or work that you have written permission to submit. Tracing from any source is fine, but don't convert or copy the files of models outside this repo, or parts of them.
- **You may reuse parts of any model in this repo,** whoever made it, with a disclaimer and credit. Its shapes, textures and scripts can go into a model that you contribute here, and nowhere else. Fill in the "Reused parts" line of the template below: which parts, from which set, who made them, and whether you changed them.
- **Credit yourself.** The README of your set must have the Author / Copyright line from the template below. A set without that line is YellowAquarium's own.
- **Changing an existing set:** keep the credit that is already there, and add yours for the part you made.
- **Trademarks:** railway names, logos and liveries belong to their railway operators. They are shown here strictly for accuracy in a non-commercial fan project, and submitting a model gives nobody any rights to them.
- **Blueprints:** Schematic sheets are generated from every finished train in the range and published in the viewer under CC BY-NC 4.0 to give modellers and hobbyists free references. By opening a pull request you agree to blueprints being drawn from your model and published there, credited to both you and YellowAquarium.

## 4. README template for a new set

Copy this into `models/detailed/<set>/README.md`, fill it in and leave out what doesn't apply. Keep the title in this form and the headings of the car table as they are, because the viewer reads the names from them.

```markdown
# E000-0 (Example Line)

Author / Copyright: Copyright (c) 2026 [Contributor Name/Handle]. All Rights Reserved.

Reused parts: [the bogies and the air conditioners] come from [E231-1000](../e231-1000/README.md) by [YellowAquarium], [unchanged / changed: say what]. They are not my work and stay Copyright (c) 2026 [YellowAquarium], All Rights Reserved. They are reused here under ASSETS-LICENSE.md, for the Japanese Trains mod only.
(Leave this line out if you made everything yourself.)

10 cars in the Example Line livery. Say in a sentence or two what the set shows.

## In this repo: base livery

The livery colours are flat greys: the green is dark grey (`livery_stripe`) and the cream is mid grey (`livery_stripe_2`).
(For a train with one livery, write "The train runs in one livery only, so the cars keep their colours.")

## Formation

Car 1 leads; car 10 is turned round.

| Car | File | Type | Notes |
|---|---|---|---|
| 1 | `car01_kuha_e000_0` | KuHa E000-0 | cab |
| 2 | `car02_moha_e000_0` | MoHa E000-0 | pantograph |

## Body

- Width, height, car length and track gauge.
- Doors, windows, roof and underfloor equipment.

## Cab front

- Shape, windscreen, lamps, displays and skirt.

## Doors

Every passenger door opens, with the usual nodes, `extras` and six clips. Crew doors stay shut.

## Files

- One .glb per car and `formation.json` (cars front to rear).
- How the cars were made: the program used, or the script and how to run it.

## Not checked

- Anything you guessed, simplified or couldn't confirm.

## Sources

- The articles and data the formation, car numbers and sizes come from, with links.

Railway names, logos and liveries are trademarks of their owners, shown only for accuracy in a non-commercial fan project.
```

## 5. Open a pull request

Look at your set in the viewer first ([how to run it on your own computer](viewer/README.md#trying-it-on-your-own-computer)). Then open the pull request and go through the checklist that appears in it.
