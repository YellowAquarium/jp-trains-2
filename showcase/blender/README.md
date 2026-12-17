# JP Trains 2 showcase scene for Blender

`jp-trains-2_showcase.glb` is the whole showcase depot as one file: all 11 trains in full colour, at the same positions as the showcase renders, plus the tracks, overhead line gantries, track numbers and background blocks.

## Opening it in Blender

1. Open Blender and delete the starting cube.
2. Go to File, Import, glTF 2.0, and pick `jp-trains-2_showcase.glb`.

The Outliner lists one collection per train (for example `e531`), with one object per car inside it, plus a `depot` object for the scenery.

## Notes

- The E531 is the 17 December build, without the JR mark.
- Doors are shut and joined to their car body, so they can't be opened in this file. The single car files in each train's zip keep their doors as separate parts.
- Colours are plain material colours; lighting and sky from the showcase renders are not included.
- `check_aerial.png` is this file drawn with the showcase renderer, to show it matches.
- `export_showcase.py` rebuilds the file: `python export_showcase.py MODELS_DIR showcase/generator OUT.glb`
