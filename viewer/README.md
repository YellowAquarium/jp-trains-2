# Model viewer

A web page that shows every model in this repo in 3D: one car at a time, or coupled up as a full consist. Once GitHub Pages is on for the repo, it is at https://yellowaquarium.github.io/jp-trains-2/

- **Trains:** the list on the left has every detailed set and every placeholder, with a search box. It finds names, lines, cities and the mod's own names and ids. Placeholders are marked as placeholders.
- **Single car or consist:** the switch at the top. A consist opens with car 1 at the front, whichever way round `formation.json` lists it.
- **Cars:** the row at the bottom. In a consist, a car's button moves the view along to it; in the single car view, it shows that car.
- **Mouse:** everything follows the cursor directly, with no smoothing.
  - Left button and drag: move. The spot you take hold of stays under the cursor.
  - Right button and drag: turn round the train.
  - Wheel: zoom towards the cursor. With Shift held it is three times as fast.
  - Middle button: back to the opening view, like the Reset view button.
- **Touch:** one finger turns, two fingers move and zoom.
- **Light and dark:** the button beside Reset view switches between light and dark mode, for the page and the scene round the train. The page opens in dark mode, in the colours of the game (near black, dark grey, white and orange), and remembers the choice on that device.
- **Links:** the address in the browser names what is on show, so it can be copied, for example `viewer/#e231-1000` or `viewer/#e231-1000/car04_saro_e230_1000`.

## After a change to the models

| Change | What to do |
|---|---|
| New .glb files or a new `formation.json` in a set that is already listed | Nothing. The page reads them straight from `models/`. |
| A set or placeholder added, renamed or taken away, or a README's car table changed | Run `python viewer/build_list.py` and commit `viewer/trains.json`. |
| `style.css` or a `.js` file of the viewer changed | Run `python viewer/stamp.py` and commit `viewer/index.html`. |

`build_list.py` needs only Python 3. It takes the names from the tables in the READMEs and from `models/trains.csv`, and prints a note about anything it could not find there.

## Trying it on your own computer

The page has to come from a web server, because browsers do not let a page opened as a file read other files. From the repo's main folder:

```
python -m http.server
```

Then open http://localhost:8000/viewer/

## Turning on GitHub Pages

In the repo's Settings, under Pages: set Source to "Deploy from a branch", Branch to `main` and the folder to `/ (root)`, then Save. The empty `.nojekyll` file in the main folder tells GitHub to serve the files as they are, and `index.html` there leads to this folder.

## Files

| File | What it does |
|---|---|
| `index.html`, `style.css`, `app.js` | The page: list, search, switches and the row of cars |
| `stage.js` | The 3D part: train, track, light, shadows and camera |
| `controls.js` | Moving, turning and zooming with the mouse or the fingers |
| `formation.js` | Couples the cars up from `formation.json`: order, direction, gaps and lengths |
| `trains.json` | The list of trains, written by `build_list.py` |
| `stamp.py` | Gives changed page files a new address, so that browsers fetch them at once |
| `lib/three/` | A copy of the parts of [three.js](https://threejs.org) 0.188.0 that the page uses, unchanged, with its MIT licence, so the page needs no other site |

The track under each train has the train's own gauge. The rubber-tyred, monorail and maglev placeholders stand on a plain guideway. Track, light and shadows belong to the page only, in both modes; the models are shown as they are in their files.
