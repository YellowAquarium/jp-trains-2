# Showcase

Renders of all seven detailed sets lined up in a depot, nearest to furthest: N700S, JNR 381 (Yakumo), E233-3000, E235-1000, E235-0, E231-500 and Odakyu 4000. Each set is shown at full length and true scale on its own track, 4.6 m apart, under overhead line portals numbered 21 to 27.

| File | What it shows |
|---|---|
| `showcase_main.png` | Low view from beside the N700S, looking along the line of fronts. |
| `showcase_aerial.png` | Raised view over the whole depot. |
| `showcase_head_on.png` | All seven fronts from straight ahead. |
| `showcase_dual_gauge_closeup.png` | Close-up from the head-on view of the dual gauge track under the N700S. |

Notes:

- The N700S stands on dual gauge track, 1,435 mm and 1,067 mm: the far rail is shared and a third rail lies inside on the near side. The other sets stand on 1,067 mm track.
- The E233-3000 and E235-1000 sets are turned end for end, so their Green cars are 4th and 5th from the front.
- The renders use the full-colour versions of the sets. The E231-500, E233-3000 and E235 sets in this repository have their liveries in grey, so rendering from this repository gives grey liveries on those sets.

## Generator

`generator/` holds the software renderer used for these images: `raster.py` (rasteriser), `scene.py` (loads the sets from `models/detailed/`, builds the depot and renders) and `main.py` (lays out the sets). It needs Python 3 with `numpy`, `numba` and `Pillow`. The settings used for the three views:

```
python3 showcase/generator/main.py '{"stagger":2,"noseadj":{"n700s":3},"dual":true,"reverse":["e233-3000","e235-1000"],"views":[{"out":"showcase_main.png","eye":[-28,1.3,-6.5],"tgt":[8,2.0,12],"fov":26,"box":[[-60,-1,-15],[160,10,40]],"W":1920,"H":1080,"ss":3},{"out":"showcase_aerial.png","eye":[-30,12,38],"tgt":[22,0,14],"fov":38,"box":[[-60,-1,-15],[460,10,40]],"W":1920,"H":1080,"ss":3},{"out":"showcase_head_on.png","eye":[-95,2.6,11.5],"tgt":[0,2.1,13.8],"fov":13,"box":[[-130,-1,-15],[160,10,40]],"W":1920,"H":1080,"ss":3}]}'
```
