# Showcase

Renders of the detailed sets lined up in a depot, each at full length and true scale on its own track, 4.6 m apart, under overhead line portals numbered 21 to 31. The sets run from nearest to furthest in four groups:

1. Shinkansen: N700S (track 21).
2. JR suburban and limited express: E259 Narita Express, JNR 381 (Yakumo), E531, E233-3000, E235-1000 and E231-0 (tracks 22 to 27).
3. JR urban: E233-1000, E235-0 and E231-500 (tracks 28 to 30).
4. Metro: Odakyu 4000 (track 31). It is not a subway car itself, but it runs through onto the Tokyo Metro Chiyoda Line, so it stands in for the metro group.

| File | What it shows |
|---|---|
| `showcase_main.png` | Low view from beside the N700S, looking along the line of fronts. |
| `showcase_aerial.png` | Raised view over the whole depot. |
| `showcase_head_on.png` | The fronts of the sets from straight ahead. |
| `showcase_dual_gauge_closeup.png` | Close-up of the dual gauge track under the N700S. |

Notes:

- The N700S stands on dual gauge track, 1,435 mm and 1,067 mm: the far rail is shared and a third rail lies inside on the near side. The other sets stand on 1,067 mm track.
- The E233-3000 and E235-1000 sets are turned end for end, so their Green cars are 4th and 5th from the front.
- The renders use the full-colour versions of the sets. The E231, E233 and E235 sets in this repository have their liveries in grey, so rendering from this repository gives grey liveries on those sets.
- The doors are shown shut.

## Generator

`generator/` holds the software renderer used for these images: `raster.py` (rasteriser), `scene.py` (loads the sets, builds the depot and renders) and `main.py` (lays out the sets in the order above). It needs Python 3 with `numpy`, `numba` and `Pillow`. `scene.py` reads the sets from `models/detailed/`, or from the folder named in the `JPT_MODELS` environment variable if it is set. The settings used for the four views:

```
python3 showcase/generator/main.py '{"stagger":2,"noseadj":{"n700s":3},"dual":true,"reverse":["e233-3000","e235-1000"],"views":[{"out":"showcase_main.png","eye":[-30,1.3,-7],"tgt":[8,2.0,14],"fov":28,"box":[[-60,-1,-15],[160,10,52]],"W":1920,"H":1080,"ss":3},{"out":"showcase_aerial.png","eye":[-30,13,54],"tgt":[22,0,22],"fov":42,"box":[[-60,-1,-15],[460,10,52]],"W":1920,"H":1080,"ss":3},{"out":"showcase_head_on.png","eye":[-100,2.6,23],"tgt":[0,2.1,23],"fov":18,"box":[[-130,-1,-15],[160,10,52]],"W":1920,"H":1080,"ss":3},{"out":"showcase_dual_gauge_closeup.png","eye":[-14,1.5,-2.5],"tgt":[0,0.3,2.0],"fov":24,"box":[[-60,-1,-15],[160,10,52]],"W":1200,"H":680,"ss":3}]}'
```

The order can be changed with an `"order"` list of set folder names in the settings.

## Limited expresses

Two renders of the conventional line limited expresses side by side on tracks 21 to 23, nearest first: E257-2000 (Odoriko), E259 Narita Express and JNR 381 (Yakumo). The N700S is left out, as it is a Shinkansen. The renders use the full-colour versions of the sets, with the doors shut.

| File | What it shows |
|---|---|
| `limited_expresses_main.png` | Low view from beside the E257-2000, looking along the line of fronts. |
| `limited_expresses_head_on.png` | The three fronts from straight ahead. |

```
python3 showcase/generator/limited_expresses.py showcase e257-2000 e259 jnr-381
```

## E233 line-up

`e233_lineup.png`: six E233 cab cars nose out on berths 26 to 31, recreating a depot photo: E233-8000 (Nambu), E233-7000 (Saikyo), E233-6000 (Yokohama), E233-5000 (Keiyo), E233-3000 (Tokaido) and E233-0 (Chuo), nearest first. The camera was fitted to the photo; the photo itself is not in this repository. The render uses the full-colour sets, with the rounded cab corners and the standard front display of 20 December.

The generator is in `generator/e233_lineup/` (`lineup.py` with its own copies of `scene.py` and `raster.py`; it needs Python 3 with `numpy`, `numba` and `Pillow`):

```
python3 lineup.py MODELS_DIR e233_lineup.png 1920 1280 3 "$(cat camera.json)"
```

`MODELS_DIR` holds one folder per set (`e233-8000`, `e233-7000`, `e233-6000`, `e233-5000`, `e233-3000`, `e233-0`), each with the set's `formation.json` and car files. The berth numbers use Archivo Narrow Medium (SIL Open Font License), which is not included: put `archivo-narrow-latin-500-normal.woff` next to `lineup.py` before running it.
