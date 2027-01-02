# Raw to baked: the train converter

This tool makes a second version of every finished train. You start it with a double-click, and it does the rest: it finds the trains, converts them, checks its own work and writes a short report.

- **Raw** is the train as it was built, in `models/detailed/`. Its fine lines are in a texture, and its doors move as on the real train: plug doors step in before they slide, some noses open, some gangways unfold. The [viewer](https://jptrains-viewer.pages.dev) shows the raw version.
- **Baked** is the version that this tool makes, in `models/baked/`. It has no texture and only sliding doors, so it works in more programs.

The raw files are never changed. Nobody edits a baked file by hand: change the raw train and bake it again.

## What stays and what changes

| | Raw | Baked |
| --- | --- | --- |
| Shape, size, interior | | the same |
| Window rubbers, door outlines, panel joints, roof ribs, stripes, signs | lines in the texture | part of the shape, cut level into the panel, each with a plain colour |
| Lettering, such as the car's type and number on the side | in the texture | left out, it is too small to cut out |
| Grilles and other patterns of small holes | in the texture | one plain area in the colour they have from a distance |
| Wheels and bogies | drawn details in the texture | the same shape in one plain colour |
| Passenger doors | sliding or plug doors | all slide straight along the car, the same way and as far |
| Noses, gangways, bellows | move on some trains | stand still, closed |
| Destination displays | blank and dark | blank and dark, still a material of their own |
| Names of the parts and of the materials | | the same, with a few new materials such as `rubber` and `trim_babec3` for the lines |

A baked car has up to three times as many triangles as its raw car.

## On Windows, step by step

You need Windows 10 or 11, an internet connection for the first start, and about 2 GB of free space.

1. **Get the project.** On its GitHub page press the green **Code** button, then **Download ZIP**. If you already have the project's folder through git or GitHub Desktop, skip to step 3.
2. **Unpack it.** Right-click the .zip file, choose **Extract All**, and pick a folder of your own, such as Documents. Don't start anything from inside the .zip file.
3. **Open the folder** `tools`, then `bake`.
4. **Double-click `Bake the trains.bat`.** Windows may say "Windows protected your PC", because the file comes from the internet: press **More info**, then **Run anyway**.
5. **A black window opens.** The first time it fetches Python and three packages, about 70 MB, into the folder `python` beside the file. Nothing is installed on the computer itself, and a Python that you already have is not touched. Later starts skip this.
6. **Let it work.** There is a line for each car, such as `12 of 340   e231-1000   car04_saro_e230_1000   OK`. A car takes about half a minute, one with a long nose up to two minutes, and several are made at once. Every train together can take hours. You can close the window at any time: the next start carries on where it stopped.
7. **At the end the report opens** by itself. If it says that everything is in order, you are done. The baked trains are in `models/baked/`.

The next time, it only makes the cars that are new or have changed.

### One train, or one car

Drag the train's folder, for example `models/detailed/e259`, onto `Bake the trains.bat` and let go. For a single car, drag its .glb file. This also works with a train outside the project: its results then go into a folder called `baked` beside the train's folder.

## On a Mac or on Linux

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer.
2. Open a terminal in the project's folder and install the three packages: `python3 -m pip install numpy pillow scipy`
3. Start it with one of these:

```
python3 tools/bake/bake.py                              every train
python3 tools/bake/bake.py e259 e231-1000               only these trains
python3 tools/bake/bake.py path/to/my-train             a folder of cars anywhere
python3 tools/bake/bake.py path/to/my-train/car01.glb   one car
```

The same commands work on Windows with your own Python. `--again` also makes cars that haven't changed, `--out FOLDER` puts the results somewhere else, and `--jobs 2` makes only two cars at once, for a computer with little memory.

## What your own train needs

A train built by [BUILD-WITH-AN-LLM.md](../../BUILD-WITH-AN-LLM.md) bakes as it is; the example train in that guide does. The tool reads everything from the .glb file, so there is no list of windows or doors to write. It relies on these things, all of them in the guide:

- **The texture** is inside the .glb file. Lines have clear edges and an even colour. A soft shadow or a colour gradient comes out as steps.
- **Lines are at least 2 pixels wide,** at about 200 pixels to the metre. Thinner or fainter ones may be left out.
- **Door leaves** are parts of their own with `extras.door`: `side` and `openOffset`. A folding step with an `openTurn` stays folded in the baked version.
- **Material names:** `glass` and `cabgl` for windows, `wheel` and `bogie` for the running gear, names that start with `display_` for destination displays.
- **`formation.json`** lists the cars. If a car has no `length`, the tool works it out from the car.

## The report

`models/baked/_check/` holds three things:

- `report.txt`: what needs a look comes first, then a line for every car
- `overview_<train>.jpg`: every car, raw above and baked below, from the side and the front
- `state.json` and `cars/`: what the tool remembers between two starts

A line looks like this: car, triangles before and after, how much of the car looks different, and notes.

```
car01_743    29854  49075   0.0 %  OK  coarser outlines; 4 doors set 8 mm in
```

**Notes are not faults:**

| Note | Meaning |
| --- | --- |
| coarser outlines | The car has a lot of detail, so round corners got fewer points to keep the file small. |
| 4 doors set 8 mm in | These doors stood level with the wall, as plug doors do. They sit 8 mm further in now, so that they can slide behind it. |
| 2 doors show in front of the wall when open | The wall curves in where the door slides to, so the open door shows. Shut, it looks right. |

**What needs a look:**

| The report says | What to do |
| --- | --- |
| looks: 3.1 percent of the car looks different | Open the overview picture and compare the two. Often a panel lost its colour, because its texture is blurred or its lines are too thin. Fix the texture of the raw car. |
| size: differs by ... mm | Part of the shape was lost. Look for a part with broken triangles in the raw car. |
| surface: ... has lost ... square metres | The same: the name tells you which part. |
| doors: none found | The door leaves have no `extras.door`. See section 3 of the guide. |
| door ...: opens only ... cm along the car | The door's `openOffset` hardly moves it along the car. Correct it in the raw car. |
| movement: ... is missing or incomplete | A door has no `side`, or not `left` or `right`. |
| displays: ... went missing | The display has no surface in the raw car. |
| could not be made: not a .glb file, or the file is incomplete | The download or copy went wrong. Get the raw file again. |
| could not be made: the computer probably ran out of memory | Close other programs and start again. |
| Anything else | Most likely a fault in the tool: send me the report and the .glb file. |
| formation.json names ..., which isn't there | A car's file is missing or has another name. |
| formation.json is missing, or can't be read | Every train needs one. Section 3 of the guide shows it. |

After a fix, double-click again: only the changed cars are made.

## If it doesn't start

| What you see | What to do |
| --- | --- |
| This file has to stay in its folder | You started it from inside the .zip file, or moved it. Extract the whole .zip file and start it from `tools/bake`. |
| Python could not be fetched, or the download didn't work | Check the internet connection and start again. A company network or a virus scanner may block python.org or pythonhosted.org. |
| ... arrived damaged | Start again. |
| Windows doesn't let this tool write here | Move the project to a folder of your own, such as Documents. |
| There isn't enough room on the disk | Free some space, or move the project to another disk. |
| A window asks for a folder | The tool isn't inside the project. Choose the project's folder, the one that holds `models`. It remembers your answer. |
| No trains were found in that folder | Start again and choose the folder that holds `models`. |
| Anything else that keeps coming back | Delete the folder `python` in `tools/bake` and start again. It is fetched fresh. |

To remove the tool's own files, delete the folder `python` in `tools/bake`.

## In a contribution

Send the raw train and its baked version together, as [CONTRIBUTING.md](../../CONTRIBUTING.md) says:

1. Finish the raw train in `models/detailed/<set>/`.
2. Drag that folder onto `Bake the trains.bat`, so that only your train is made.
3. Read the report. If something needs a look, correct the raw train and bake it again until everything is in order.
4. Add both folders to the pull request: `models/detailed/<set>/` and `models/baked/<set>/`. The folder `models/baked/_check/` stays on your computer; git leaves it out by itself.
5. If you change the raw train later, bake it again and send both.
