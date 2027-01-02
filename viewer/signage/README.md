# Signs and icons

Every sign and icon of the [model viewer](https://jptrains-viewer.pages.dev/) as an .svg file, sharp at any size, and as a .png file in the folder `png/` beside it, 1024 or 2048 pixels on the longer side. They are free to use, change and share, also in your own projects, under the [MIT License](../../LICENSE), besides the few that come from others, listed below.

| Files | What they are |
|---|---|
| `pictograms/` | The framed signs on the buttons and cars: single car, consist, meeting point, doors, two coupled trains, settings, show, hide, play, stop, play again, route map, information, loudspeaker, horn, track bed, lockers, Green Car, toilet, wheelchair space, and the member of station staff |
| `departure-board/` | The station sign, with the E231-1000 as an example, and every letter of its lights |
| `platform-clock.svg` | The clock beside the station sign, at eight minutes past ten |
| `platform-clock-numbers.svg` | Its other version, with numbers on a yellow-green face, like the ones on real platforms |
| `route-map.svg` | The wide sign on the button of the route map |
| `end-of-line.svg` | The black and white sign on the buffer stops |
| `scroll-bars/` | The E231-1000 trains of the scroll bars, from the side and from above, with a brighter one of each for while the bar is held |
| `buttons/` | The sun and the moon of the light and dark mode button |
| `site-icon.svg` | The icon in the browser's tab |

- **Letters:** the Japanese ones in `letters.svg` come from the font [DotGothic16](https://github.com/fontworks-fonts/DotGothic16) and stay under its own licence, the [SIL Open Font License](../lib/dotgothic16/OFL.txt). It is free to use as well. The capitals, digits and signs are drawn here.
- **Clock with numbers:** the numbers are drawn from the font [Besley](https://github.com/indestructible-type/Besley), which is under the SIL Open Font License too.
- **Station sign:** the words on the grey strip of the .svg file are ordinary text, so they take on a font of your own computer.
- **Station staff:** `pictograms/station-staff.svg`, and the train beside the member of staff that `pictograms/single-car.svg` has too, follow the pictogram "Station office / Station staff" (駅事務室 / 駅係員) of the Foundation for Promoting Personal Mobility and Ecological Transportation in Japan, so the MIT License does not cover them. The foundation lets everyone [use its pictograms freely](https://www.ecomo.or.jp/barrierfree/pictogram/picto_about2021.html). It asks that they are not registered as a trademark or design, and recommends leaving the shape as it is.
- **Models:** the trains of the 3D models are not part of this. They are under [ASSETS-LICENSE.md](../../ASSETS-LICENSE.md).

`node viewer/make_signage.mjs` writes the drawings from the code of the page, and `node viewer/make_signage_png.mjs` the .png files from them.
