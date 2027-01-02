# Blueprint generator

This page draws the blueprints of a train from its 3D model. You drop the files of the train on it, and it gives you a sheet for every car, one with the contour lines of its nose, one of the whole set, and one PDF with all of them in this order. Car 1 is on sheet 1, and the whole set is on the last one. It looks the same for every train: the sheets of the [E231-1000](../../blueprints/e231-1000/) show how they come out.

Open it at https://jptrains-viewer.pages.dev/blueprint-generator/, or in the viewer under the question mark, **Blueprint generator**. There is nothing to install. Your models stay on your computer: the page reads them in your browser and never uploads them.

## With a key or without

| | Without a key | With a key |
| --- | --- | --- |
| **You get** | one PDF for each train, every page a flat picture | the .svg sheets and the PDF, also together as a .zip file |
| **On the sheets** | the name "UNOFFICIAL JPT2 BLUEPRINT \| DO NOT DISTRIBUTE", the credit "JPT2 viewer site", and the watermark "UNOFFICIAL \| DO NOT DISTRIBUTE" all over | the name, lines, version, date and credit, which you can change |
| **Official** | no | yes, with a stamp in each file |

Contributors get a key of their own from YellowAquarium. Type or paste yours under **Key** and press **Unlock**. The browser remembers it until you press **Forget the key on this device**; do that on a computer that isn't yours. Don't pass it on: every stamp has your name in it.

**The stamp** covers the whole file. If anything in it changes, even one letter, it is no longer official, so don't open and save a sheet in another program. [The check page](https://jptrains-viewer.pages.dev/blueprint-generator/check.html) tells whether a file is official, whose key it was stamped with, and when. The viewer shows only stamped sheets.

**What the site gets:** without a key, nothing. With one, it gets the key and, for each finished file, its name and its fingerprint (a SHA-256), together with the folder, name, version and date of the train. It keeps the name that goes with the key, when the key was last used and how many files were stamped with it. Against guessing, it also keeps a scrambled form of the internet address that a wrong key came from, which is cleared after an hour or two.

If the site can't be reached, or the key has been cancelled, you get the unofficial version, and the page says why.

## Step by step

You need a computer with an up-to-date Chrome, Edge, Firefox or Safari.

1. **Get the files of the train.** For a train of this project, press the green **Code** button on its [GitHub page](https://github.com/YellowAquarium/jp-trains-2), then **Download ZIP**, and unpack the .zip file with a right-click and **Extract All**. The trains are in `models/detailed/`, one folder each. The page only accepts .glb files, and only trains from this repo, or built by [its guide](../../BUILD-WITH-AN-LLM.md), convert cleanly: it goes by their part names, sizes and textures. For a train that you built for this project, put its files in one folder:
   - a .glb file for each car, with names that start with the number of the car, such as `car01_kuha_e230_8000.glb`
   - `formation.json`, if you have it: it gives the order of the cars and the gaps between them
   - `README.md`, if you have it: its table of cars gives the types and numbers that are printed on the sheets
2. **Open the page,** and the folder with your train beside it.
3. **Drag the folder onto the box** that says "Drop a train here", and let go. Or press **Choose a folder**; the browser may ask whether you want to "upload" the folder, which here only means that the page may read it.
4. **Look at the list of trains.** Under each name it says how many cars were found and whether something is missing. Tick the trains that you want to draw.
5. **Check what will be printed on the sheets:** the name of the train, its lines, the version and the credit. The credit is the name of whoever made the model. The date is today's unless you change it under the list. Without a key these boxes are locked; see [With a key or without](#with-a-key-or-without).
6. **Press Draw.** An E231-1000 runs back and forth while the page is at work, and the track under it fills up. A car takes a few seconds, a train of ten cars about a minute or two. Keep the page open until it is done.
7. **Look at the sheets.** Pick one from the list above the picture. The wheel zooms in, a drag moves the sheet, and a double click goes back to the whole of it.
8. **Read what the check says,** under the sheets. See [What the check finds](#what-the-check-finds).
9. **Save them.** Without a key there is one button, for the PDF. With one, "Save everything" gives a .zip file with all the sheets and the PDF, in the folders that this project uses. The other two buttons save only the PDF, or only the sheet on show.

### What the check finds

After drawing, the page goes over every line of every view, so that you don't have to hunt for faults with the zoom. It closes small gaps, and shortens or lengthens lines that miss the next one by a few centimetres, by itself. Then it lists what is left. "Nothing looks wrong" means that the sheets are ready to send; nobody has to approve them first.

Otherwise it says how many places to look at. Open the list: each place names the car and the view, and shows the spot enlarged with a ring round it. Press one, and the page goes to its sheet, zooms in on the place and marks it with a yellow box. The place that you pressed stays yellow in the list, until you press another one or turn to another sheet. A double click on the sheet goes back to the whole of it, with the box still there, so you can see where on the car it is. The box is never in the files that you save.

| The list says | What it usually is | What to do |
| --- | --- | --- |
| A line has a gap in it | The line in the texture is interrupted or very faint, or the model has two edges that don't meet | Draw the line through in the texture, or join the edges, then draw the car again |
| A line stops just short of another one | A seam or panel edge that ends too early | Lengthen it in the texture or the model |
| A line goes a little past another one | Two parts that overlap by a few centimetres | Move them so that they meet |
| A short bit of a line that belongs to nothing | A leftover of a line that is mostly hidden, or a stray mark in the texture | Remove the mark if it isn't on the real train. If it is, leave it. |
| Lettering too small to trace cleanly | The letters are only a few pixels high | Paint them larger or sharper, or use the raw version in place of the baked one |

These are hints, not errors. If a place looks right to you, for example because the real train has a line that ends there, keep it as it is, and tick **Ignore** under it in the list. The entry turns pale, and the heading counts only what is left. The page remembers it in your browser, so the tick is still there when you draw the same train again, until the check no longer finds the place. Untick it to bring it back. It changes nothing in the files that you save. The check knows clean lines, not trains: whether a door is in the right place is for you to see.

### The nose sheet

It shows the shape of a nose the way a map shows a hill. The nose is cut into slices at even steps, and the edge of each slice is a line. Where the lines are close together the nose is steep, where they are far apart it is flat.

- **Front view:** cuts across the train, one inside the other. The number on a line is its distance from the tip.
- **Side view:** cuts along the train, at even distances from its middle.
- **Top view:** level cuts. The number on a line is its height over the rails.
- **At an angle:** the cuts of all three together.

Every train gets one. The steps fit the nose, and the sheet says what they are:

- **Long noses,** such as the N700S and the E5: 250 mm in every view.
- **Flat cabs:** 10 to 100 mm in the front view, closer together the flatter the front is, and as far back as the front goes. The side and top views are cut every 100 mm. Only the body is drawn, down to its lower edge, without the skirt, the coupler and small parts such as handrails. Window recesses, rain gutters, bumpers and narrow steps are passed over, so that the lines show the shape of the body.

The same cut has the same number in every view, so you can find a line of one view in the others. Some lines are heavier, mostly every fifth. All of it comes from the outer skin alone. When all cabs of a train have the same shape, one sheet is enough, otherwise there is one for each.

### Many trains at once

Drop a folder with many trains in it, for example the whole `models` folder. The page lists them all, and "Tick all" picks them all. They are drawn one after another, and each one can be saved as soon as it is there. Save in between when you draw dozens of trains, as the sheets are lost when the page is closed. Placeholders are left out.

### Trains that have blueprints already

Drop the `blueprints` folder along with the `models` folder: pick both and drag them together, or drag the main folder of the project. Each sheet remembers the file that it was drawn from, so the list can tell:

| The list says | It means | Ticked |
| --- | --- | --- |
| No blueprints yet | there are no sheets of this train in what you dropped | yes |
| The model has changed since its blueprints | at least one car is not the one that its sheet was drawn from, or has no sheet | yes |
| Its blueprints are up to date | every sheet fits its car | no |
| They may or may not be up to date | the sheets were made without this page, or their version of the model was not dropped | no |

You can tick any of them and draw it again. The page suggests the next version number, and you can type another. It never changes the files on your computer: every result is a new download.

### Version numbers

They have three parts, x.y.z. A new train starts at 0.1.0. For a small correction raise the last number, for a bigger change the middle one. The first stays 0 until the whole project is released.

### Raw or baked

Both versions of a train work. When you drop both, the page draws the raw one: its painted lines and lettering are sharper there. From the baked version alone you get the same views and dimensions, but the painted lines may look rougher, and the small lettering is missing. The list says so for each train.

## Adding the blueprints to the project

1. Enter your key, draw the train, press "Save everything" and unpack the .zip file. It holds `blueprints/<set>/`. Put the files in as they are, as a change breaks their stamps. No key yet? Ask YellowAquarium for one in your pull request.
2. Put that folder in the main folder of the project, so that the sheets are in `blueprints/<set>/`, for example `blueprints/e231-1000/`.
3. Run `python viewer/build_list.py`. The Blueprint button of the train in the viewer then shows them, in place of the blank placeholder.
4. Send the sheets in the same pull request as the raw and baked models. For a train that you made, the credit is your name and YellowAquarium's, such as "Your Name and YellowAquarium". [CONTRIBUTING.md](../../CONTRIBUTING.md) has the rest.

Official sheets are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Only draw models that are yours, or whose maker agrees.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| "There are no trains in these files" | The page looks for .glb files. Drop the folder that they are in, or the files themselves. Unpack a .zip file first. |
| "Listed in formation.json but not here" | A car is missing from the folder, or its file has another name than in `formation.json`. |
| "Not listed in formation.json, so left out" | The set has spare cars. To draw them, drop a copy of the folder without `formation.json`. |
| "This key is not right" | Copy the whole key again, from `JPT2-` to its last letter. Small letters, spaces and missing dashes don't matter. |
| "Keys are not switched on here yet" | Official blueprints can't be made for the moment. Try again another day. |
| "The site could not be reached to stamp the sheets" | Draw the train again in a little while. On a copy of the page on your own computer keys never work: use the public one. |
| "This train could not be drawn" | The message names the car. Open it in the viewer, or another program that shows .glb files, to see whether the file is in order. |
| "Your browser still has some of its old files" | The page was updated and your browser kept a part of the old one. Press **Refresh**. |
| The page gets slow or the browser closes it | The computer ran out of memory. Close other tabs and draw fewer trains at once. |
| The cars have odd names | Without a `README.md` they come from the names of the files. Name a car `car02_moha_e230_3500.glb` to get "MoHa E230-3500". |

## What a sheet holds

- **Views of the car:** from the front, the left, the top, the right and the rear, at the same scale, and one at an angle that is not to scale. Lines behind other parts are left out.
- **Nose sheet:** contour lines of the nose from the front, the side, the top and at an angle, see [above](#the-nose-sheet).
- **Scale:** the largest one that fits on A3 for the longest car of the train, such as 1:80 for cars of 20 m and 1:110 for a Shinkansen.
- **Dimensions in millimetres:** length, width, height, bogie centres, wheelbase and the centres of the doors, measured from the model.
- **Painted detail:** seams, grilles, stripes and lettering that are only in the texture are traced from it and drawn as lines.
- **The corner at the bottom right:** the train, the car and its place in the set, lines, scale, version, date, credit, and a link to the viewer.

## For developers

It is a page without a build step. Serve the main folder of the repo with `python -m http.server` and open http://localhost:8000/viewer/blueprint-generator/.

| File | What it does |
| --- | --- |
| `index.html`, `page.css`, `page.js` | The page: taking the files, the list, the progress and the downloads |
| `train.svg` | The train that runs while the page draws: cars 1 and 10 of the E231-1000, after the side view of their models |
| `words.js` | All its words, in English and Japanese |
| `trains.js` | Finds the trains in what was dropped, names their cars, and tells whether their sheets are up to date |
| `key.js` | Checks the key with the site, and gets the stamps |
| `stamp.js`, `stamps.json` | The stamp itself: how it is made, put into a file and checked; and the public key that it is checked with |
| `flat.js` | Turns a sheet into a flat picture with the watermark, for those without a key |
| `check.html`, `check.js` | The page that tells whether a file is official |
| `../../functions/stamps/[do].js` | The part on the server: checks keys and makes stamps |
| `../check_stamps.py` | Checks the stamps before the site is built |
| `../one_version.py` | Gives all files of the page the number of their version when the site is built, so that old and new ones never mix |
| `worker.js` | Draws one car in the background. Up to four run at once. |
| `engine/glb.js` | Reads a .glb file with its doors shut and its pictures |
| `engine/draw.js` | The lines of a view: edges, outlines, and what hides what |
| `engine/trace.js` | Turns the painted lines of a texture into lines on the car |
| `engine/curves.js` | Rounds rows of short lines into clean curves |
| `engine/check.js` | Closes small gaps in the finished drawing, and lists what still looks wrong |
| `spots.js` | The enlarged spots in that list |
| `engine/measure.js` | The dimensions |
| `engine/nose.js` | The contour lines of a nose, and how long it is |
| `engine/sheet.js` | Lays out the sheets of the cars, the whole set and the nose |
| `engine/svg.js`, `engine/pdf.js`, `engine/zip.js` | Write the files |
| `engine/inter/` | The outlines of the letters, from [Inter](https://github.com/rsms/inter) (SIL Open Font License). Every sheet carries the ones that it needs, so it looks the same everywhere. |

The sheet on show uses `../blueprint.js` and `../hold.js` of the viewer, and the names and lines of known trains come from `../trains.json` and `../liveries.json`.
