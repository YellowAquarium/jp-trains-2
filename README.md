# Japanese Trains 2

Your dream model train set, scaled up to the whole world.

Japanese Trains 2 brings real Japanese trains to Subway Builder as detailed 3D models, with a look inspired by Tomix and Kato. It covers every train in the Japanese Trains mod (version 5.7.3, 284 trains): each one has a fully detailed set, or a true-to-size placeholder until its turn comes, with its wheels on the right track gauge.

![The detailed sets in the depot, nearest first: N700S, then the JR suburban and limited express sets, then the JR urban sets, then the Odakyu 4000](showcase/showcase_main.png)

## Model viewer

Explore each train in 3D in your browser, car by car or as a full consist: https://jptrains-viewer.pages.dev/

## Model status

See what's done and who's building what on the [model status sheet](https://docs.google.com/spreadsheets/d/1URaLPjy6TpjeZTuXcceuxzoQgTTagWy5_R_2yymwy4w/edit). Community contributors can use it to see which models are free and to claim one by adding their name.

## Want to build a train? Start here

**For anyone who would like to contribute a model, 3D experience or not.** [BUILD-WITH-AN-LLM.md](BUILD-WITH-AN-LLM.md) is a complete guide that you give to your own LLM, which then takes you through the whole job: measuring from photos and drawings, building and checking the cars, and opening the pull request.

1. Claim a train in the [model status sheet](https://docs.google.com/spreadsheets/d/1URaLPjy6TpjeZTuXcceuxzoQgTTagWy5_R_2yymwy4w/edit).
2. Open [the guide](BUILD-WITH-AN-LLM.md) and press the **Copy raw file** button at its top right.
3. Paste it into your LLM and say which train you want to build.

Prefer to work without an LLM? [CONTRIBUTING.md](CONTRIBUTING.md) has everything that a model needs.

## Contents

| Folder | What it holds |
|---|---|
| `models/detailed/` | The detailed sets, one folder per set. Each folder has the car .glb files, `formation.json` and the set's own README. |
| `models/placeholders/<city>/<train id>/` | One placeholder for each train that has no detailed set yet: `<train id>.glb` and `formation.json`. The city folders match the mod's `src/data/trains/cities/` files. |
| `models/trains.csv` | Every train in the mod: which model it uses, its track gauge and where the gauge came from, car length, width and height, car counts and the wheel layout used. |
| `generators/detailed/` | The Python generators for the detailed sets (with the shared `lowpoly_kit.py`), and `texkit/`, the texture kit, which draws the picture on the sets that have one. |
| `generators/placeholders/` | `placeholder_builder.py`, which builds every placeholder from the mod's train data, and `quickview.py`, a small side and front view renderer used for checking. |
| `blueprints/` | Drawings of the detailed sets, free to share: every car from the front, the side, the top and at an angle, as .svg files and one .pdf for each set. So far for the E231-1000. |
| `showcase/` | Renders of the detailed sets lined up in a depot, and the renderer that made them. |
| `viewer/` | The web page that shows the models in 3D, `build_list.py`, which writes its list of trains, and `build_site.py`, which packs the public site. |
| `functions/` | The visit counter of the public site. |

### Detailed sets and the mod entries they stand for

| Set | Mod entry | Gauge |
|---|---|---|
| E231-0 (Joban Line, 10 + 5 cars, livery in grey) | JRE E231 Suburban (`tyo-e231-commuter`) | 1,067 mm |
| E231-1000 (Tokaido, Utsunomiya and Takasaki lines, 10 + 5 cars, textured, livery in grey) | none yet (JPT2 name JRE E231-1000) | 1,067 mm |
| E231-800 (Chuo-Sobu and Tozai lines, 10 cars, livery in grey) | JRE E231-800 Tozai (`tyo-e231-800`) | 1,067 mm |
| 209-500 (Keiyo Line, 10 cars, livery in grey) | JRE 209 Suburban (`tyo-209-suburban`) | 1,067 mm |
| 209-1000 (Chuo Line rapid, 10 cars, livery in grey) | none yet (JPT2 name JRE 209-1000) | 1,067 mm |
| 209-2100 (Boso area, 6 cars, livery in grey) | JRE 209 Chiba (`tyo-209-chiba`) | 1,067 mm |
| 209-3000 (Hachiko and Kawagoe lines, 4 cars, livery in grey) | none yet (JPT2 name JRE 209-3000) | 1,067 mm |
| E217 (Yokosuka and Sobu Rapid lines, 11 + 4 cars, livery in grey) | JRE E217 Commuter (`tyo-e217-commuter`) | 1,067 mm |
| E131-0 (Boso area, 2 cars, livery in grey) | none yet (JPT2 name E131-0) | 1,067 mm |
| E131-500 (Sagami line, 4 cars, livery in grey) | JRE E131-500 Sagami (`jre-e131-500-sagami`) | 1,067 mm |
| E131-600 (Utsunomiya and Nikko lines, 3 cars, livery in grey) | none yet (JPT2 name E131-600) | 1,067 mm |
| E131-200 (Chuo, Shinonoi and Shinetsu lines round Nagano, 3 cars, livery in grey) | none yet (JPT2 name E131-200) | 1,067 mm |
| E131-800 (Senseki Line, 4 cars, livery in grey) | none yet (JPT2 name E131-800) | 1,067 mm |
| E131-1000 (Tsurumi line, 3 cars, livery in grey) | JRE E131-1000 Tsurumi (`jre-e131-1000-tsurumi`) | 1,067 mm |
| JR West 223-0 (Hanwa line, 4 cars, livery in grey) | JRW 223 Kansai (`osa-jr-223-kansai`) | 1,067 mm |
| JR West 223-2500 (Hanwa line, 4 cars, livery in grey) | none yet (JPT2 name JRW 223-2500) | 1,067 mm |
| JR West 223-2000 (Kyoto, Kobe and Biwako lines, 8 + 4 cars, livery in grey) | none yet (JPT2 name JRW 223-2000) | 1,067 mm |
| JR West 223-1000 (Kobe and Kyoto lines, 8 cars, livery in grey) | none yet (JPT2 name JRW 223-1000) | 1,067 mm |
| JR West 223-5000 (Marine Liner, 2 cars, livery in grey) | none yet (JPT2 name JRW 223-5000) | 1,067 mm |
| JR West 223-5500 (Fukuchiyama area, 2 cars, livery in grey) | none yet (JPT2 name JRW 223-5500) | 1,067 mm |
| E231-500 (11 cars, stripe in grey) | JRE E231 Urban (`tyo-e231-urban`), JRE E231-500 6 Door (`tyo-e231-500-6-door`) | 1,067 mm |
| E233-0 (Chuo Line Rapid, 12 cars, livery in grey) | none yet (JPT2 name JRE E233-0) | 1,067 mm |
| E233-1000 (Keihin-Tohoku and Negishi lines, 10 cars, livery in grey) | JRE E233 Urban (`tyo-e233-urban`) | 1,067 mm |
| E233-2000 (Joban Line local trains, through to the Chiyoda and Odakyu lines, 10 cars, livery in grey) | JRE E233-2000 Joban (`tyo-e233-2000`) | 1,067 mm |
| E233-3000 (15 cars, stripes in grey) | JRE E233 Commuter (`tyo-e233-commuter`) | 1,067 mm |
| E233-5000 (Keiyo Line, 10 cars, livery in grey) | none yet (JPT2 name JRE E233-5000) | 1,067 mm |
| E233-6000 (Yokohama Line, 8 cars, livery in grey) | none yet (JPT2 name JRE E233-6000) | 1,067 mm |
| E233-7000 (Saikyo, Kawagoe, Rinkai and Sotetsu lines, 10 cars, livery in grey) | none yet (JPT2 name JRE E233-7000) | 1,067 mm |
| E233-8000 (Nambu Line, 6 cars, livery in grey) | none yet (JPT2 name JRE E233-8000) | 1,067 mm |
| E233-8500 (Nambu Line, set N36, 6 cars, livery in grey) | none yet (JPT2 name JRE E233-8500) | 1,067 mm |
| E235-0 (Yamanote Line, 11 cars, livery in grey) | JRE E235-0 (`tyo-e235-yamanote`) | 1,067 mm |
| E235-1000 (Yokosuka Line, 11 + 4 cars, livery in grey) | JRE E235-1000 (`tyo-e235-1000`) | 1,067 mm |
| E531 (Joban Line, 10 + 5 cars) | JRE E531 Commuter (`tyo-e531-commuter`) | 1,067 mm |
| E257-500 (Boso express, 5 cars, livery in grey) | none yet (JPT2 name JRE E257-500 (2500, 5500)) | 1,067 mm |
| E257-2000 (Odoriko, 9 cars, livery in grey) | JRE E257 Limited Express (`tyo-e257-limited-express`) | 1,067 mm |
| E259 (Narita Express, 6 + 6 cars) | JRE E259 Narita Express (`tyo-e259-narita-express`) | 1,067 mm |
| 255 (Boso View Express, 9 cars) | JRE 255 Limited Express (`tyo-255-limited-express`) | 1,067 mm |
| Odakyu 4000 (10 cars) | ODQ 4000 EMU (`odq-4000-emu`) | 1,067 mm |
| Keikyu New 1000 (stainless cars with the red film, 8 cars, livery in grey) | KQ New 1000 EMU (`kq-new-1000-emu`) | 1,435 mm |
| JNR 381 (Yakumo, 6 cars) | JNR 381 Limited Express (`jp-jnr-381-limited-express`) | 1,067 mm |
| E5 (Tohoku and Hokkaido Shinkansen, 10 cars) | JP E5 Shinkansen (`jp-e5-shinkansen`) | 1,435 mm |
| E6 (Akita Shinkansen, 7 cars) | JP E6 Komachi (`jp-e6-komachi`) | 1,435 mm |
| N700S (J set, 16 cars) | JP N700S Shinkansen (`jp-n700s-shinkansen`) | 1,435 mm |

The E231-500 set has the standard four door cars. It stands for the mod's E231 Urban entry, and for the E231-500 6 Door entry too, because the mod has no other E231-500.

The E235-0 set has the 11 cars of the Yamanote Line. The Chuo-Sobu Line runs it with 10 cars, without car 10 and the other way round.

The E233-1000 set has the 10 cars of the Keihin-Tohoku Line; the mod's E233 Urban entry allows up to 12 cars. It is mapped to that entry because the mod has no separate Keihin-Tohoku E233.

The mod's E257 Limited Express entry allows 2 to 14 cars and is mapped to the 9-car E257-2000.

The Keikyu New 1000 set is an 8-car stainless set in the red film livery; the mod's KQ New 1000 entry allows 4 to 12 cars.

The 209-1000 set has no entry in the mod yet; it is listed in the model status sheet as JRE 209-1000.

The 209-2100 set is the 6-car Boso set; the mod's JRE 209 Chiba entry allows 4 to 10 cars (4-car and 6-car sets run alone or coupled).

The 209-3000 set has no entry in the mod yet; it is listed in the model status sheet as JRE 209-3000.

Five E131 sets share one body and one generator (`generators/detailed/e131/`); the E131-0, E131-500, E131-600 and E131-200 have the same cab too, and only the formation, pantographs, roof gear, skirt, livery and front dots differ. The E131-800 has a cab front of its own, with a windscreen in three panes and no gangway door. The E131-0, E131-600, E131-200 and E131-800 have no entry in the mod yet; they are listed in the model status sheet under those names. The mod's E131-500 Sagami entry has a placeholder too, which is left as it is.

The E131-1000 set is the 3-car Tsurumi line set, on a narrower body with upright sides and with a cab front of its own; it comes from the same generator as the other E131 sets. The mod's E131-1000 Tsurumi entry has a placeholder too, which is left as it is.

The six JR West 223 sets share one generator (`generators/detailed/jrw223/`). The 223-0, 223-2500 and 223-2000 share the raked cab; the 223-0 has its own window pattern (a band of four windows with a small window either side), the 223-2500 and 223-2000 have the long window bands of the later body, and the liveries differ. The 223-1000, 223-5000 and 223-5500 have an upright front and the same long window bands of five panes: the 1000 with its lamps in a row under the blue line, the 5000 and 5500 with a gangway frame round the through door and the lamps over the tail lamps in one housing a side. The 223-0 set stands for the mod's JRW 223 Kansai entry, which also has a placeholder, left as it is. The 223-2000 set is an 8-car W set and a 4-car V set coupled cab to cab, as on the Special Rapid.

## Conventions

Same as the detailed sets:

- Units are metres. In the .glb files X runs along the car, Y is up and Z runs across the track. Each car lies along +X, centred across Z: the front coupler face is at X = 0 and the rear one at X = car length.
- The rail top (or running surface) is at Y = 0.
- `formation.json` lists the cars front to rear as `file`, `flip` (car turned round), `gap` (extra space in front of the car) and `length`.
- Every passenger door leaf is its own node (`door_L1a`, `door_R2` and so on), with `extras.door` giving its side and `openOffset`. Every car has six clips: `doors_open_left`, `doors_open_right`, `doors_open_both` and the matching `doors_close_*`. Crew doors stay shut. Each set's README explains the details.

## Placeholders

Each placeholder is a white box standing on octagonal wheels, with no other detail. The box is the car's real size:

- Length and width are the mod's own `carLength` and `trainWidth` for that train.
- Height is the roof line above the rail, without pantographs or roof equipment. The mod data has no heights, so these are estimates by type and are not checked against sources (see below). Each .glb also carries its dimensions in the node's `extras`.
- The formation has the train's `maxCars` cars, except the JRF locomotives, which are one locomotive each.

Heights used (in metres):

| Type | Height |
|---|---|
| Standard JR, private railway and through-running subway cars, DMUs, limited expresses | 3.65 |
| Full size Shinkansen | 3.65 (500 series 3.69, E2 3.70, 0, 100 and 200 series 4.00, E1 and E4 4.485) |
| Mini Shinkansen | E3 and 400 series 4.08, E6 and E8 3.65 |
| Small profile third rail subways (Ginza, Marunouchi, Nagoya Higashiyama and Meijo, Kyoto Tozai and Keihan 800) | 3.50 |
| Linear motor subways | 3.10 |
| Trams | 3.60 |
| Rubber tyred AGT | 3.30 |
| Sapporo rubber tyred subway | 3.60 |
| Straddle monorails (above the beam top) | 3.90 |
| Suspended monorails (car body only) | 2.90 |
| L0 maglev / Linimo | 3.10 / 3.45 |
| EF210 and EF510 / DF200 | 3.98 / 4.08 |

### Gauge

Wheels on every rail train sit at the train's track gauge: 1,360 mm back to back on 1,435 mm gauge, and the same 75 mm allowance on the other gauges (992 mm on 1,067 mm and 1,297 mm on 1,372 mm), 125 mm wide. That puts the middle of each tread over the rail.

- The gauge comes from the train's own track codes in the mod (for example 1067JP, 1372KT, 1435HD). The shared dual gauge entries (1067JP/1435TK and 1067JP/1435JP) are left out, since they only let a train run there.
- 12 trains have no gauge in the mod data, so their gauge is the real line's: Ginza, Oedo, Nanakuma, Kaigan, Sendai Tozai, Nagoya Higashiyama, Meijo, Hankai and the Nishitetsu 1000 tram on 1,435 mm; Sakura-dori, Eizan and Enoden on 1,067 mm. The Nishitetsu 1000 entry does not say which line it is from, so its 1,435 mm is a guess.
- Totals: 166 trains on 1,067 mm, 90 on 1,435 mm, 8 on 1,372 mm (Keio and Toei Shinjuku Line, Toden Arakawa), 20 with no rail gauge.

The 20 trains with no rail gauge (AGT, monorails, Sapporo subway and the two maglevs) have octagonal tyres placed as follows. These spacings are my estimates, not published figures:

- AGT: two axles per car, tyres 0.75 m across, 1.70 m apart centre to centre.
- Straddle monorails: two pairs of running tyres per car on the beam top, 1.0 m across, 0.40 m apart. The Tokyo and Okinawa beams are 0.80 m wide and the Osaka beam 0.85 m.
- Suspended monorails: two pairs of tyres per car running 0.9 m above the roof, inside where the girder would be, 0.60 m apart.
- Sapporo subway: tyres 0.90 m across, 1.90 m apart.
- L0 and Linimo: small support wheels 0.60 m across, 1.70 m apart. Linimo has no wheels on the real cars; they are there only to keep every placeholder alike.

### Wheel layout

| Type | Wheel size | Layout |
|---|---|---|
| Standard rail cars | 0.86 m | Two bogies, 2.1 m wheelbase, centres 69% of the car length apart |
| Shinkansen | 0.86 m | Two bogies, 2.5 m wheelbase, centres 70% of the car length apart |
| Small profile subways | 0.82 m | Two bogies, 2.0 m wheelbase |
| Linear motor subways | 0.68 m | Two bogies, 1.9 m wheelbase |
| Trams | 0.66 m | Two bogies, 1.8 m wheelbase; three on the 30 m Green Mover cars |
| Locomotives | 1.12 m | Three two axle bogies |

## Liveries

The models here are base models: liveries are coloured on afterwards, so a train with more than one livery carries no line colours.

- E231-500, E231-0 and E233-3000: the stripes are flat greys, only to show where a livery's stripe goes. On the E231-500 the green stripe is dark grey (`livery_stripe`). On the E231-0 the Joban teal is dark grey (`livery_stripe`) and the yellow-green line is mid grey (`livery_stripe_2`). On the E233-3000 the Shonan green is dark grey (`livery_stripe`) and the Shonan orange is mid grey (`livery_stripe_2`). Nothing else on these cars changed.
- E231-800: the sky blue is dark grey (`livery_stripe`) and the thin blue line is mid grey (`livery_stripe_2`). This set carries one drawn picture per car, made by its own `e231_800_textures.py` with the shared `generators/detailed/texkit/`; the picture holds no livery colour, and the destination and train number displays are blank panels on their own materials.
- E231-0 and E231-500: carry one drawn picture per car, made by their own `e231_0_textures.py` and `e231_500_textures.py` with `generators/detailed/texkit/`, and their displays are blank panels on their own materials.
- E233-1000, E233-5000, E233-6000 and E233-7000: the line's stripe is dark grey (`livery_stripe`); on the E233-6000 that is the deep green, and the yellow-green is mid grey (`livery_stripe_2`). Every car carries one drawn picture, made by its set's own `e233_..._textures.py` with `generators/detailed/e233/` and `generators/detailed/texkit/`, and the displays are blank panels on their own materials.
- E217: the Yokosuka blue is dark grey (`livery_stripe`) and the cream is mid grey (`livery_stripe_2`). Every car carries one drawn picture, made by its own `e217_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- 209-500: the Keiyo red is dark grey (`livery_stripe`); the Musashino and Sobu-Chuo liveries go on the same places. This set carries one drawn picture per car, made by its own `e209_500_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- 209-1000: the Chuo Line orange is dark grey (`livery_stripe`); the Joban Line emerald goes on the same places. This set carries one drawn picture per car, made by its own `jre209_1000_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- 209-2100: the Boso yellow is dark grey (`livery_stripe`) and the Boso blue is mid grey (`livery_stripe_2`). This set carries one drawn picture per car, made by its own `e209_2100_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- 209-3000: the yellow-green is dark grey (`livery_stripe`) and the orange is mid grey (`livery_stripe_2`). This set carries one drawn picture per car, made by its own `e209_3000_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- E131-0, E131-500, E131-600, E131-200 and E131-800: the deeper band under the windows (with the line along the top of the side) is dark grey (`livery_stripe`), the thin band over it (with the band along the top of the side) is mid grey (`livery_stripe_2`), and the two dot colours on the cab front are light grey (`livery_dot`) and grey (`livery_dot_2`). On the E131-500 the frame round the front is dark grey too. Every car carries one drawn picture, made by its set's own `e131_..._textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- E131-1000: the yellow is dark grey (`livery_stripe`), the sky blue (the bands, the frame round the cab front and the two blocks below it) is mid grey (`livery_stripe_2`), and the yellow and red brown dots on the cab front are light grey (`livery_dot`) and grey (`livery_dot_2`). Every car carries one drawn picture, made by `e131_1000_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- JR West 223-0 and 223-2500: the deep blue of the band under the windows is dark grey (`livery_stripe`) and the light blue above it, which thins out in dots, is mid grey (`livery_stripe_2`); on the 223-0 the first steps of the band behind the crew door are lighter greys. Every car carries one drawn picture, made by `jrw223_textures.py`, and the displays are blank panels on their own materials.
- JR West 223-2000: the brown round the windows is dark grey (`livery_stripe`), the beige is mid grey (`livery_stripe_2`), the brown line is grey (`livery_stripe_3`), the blue line is a darker grey (`livery_stripe_4`) and the white line is light grey (`livery_stripe_5`). Every car carries one drawn picture, made by `jrw223_textures.py` with `generators/detailed/texkit/`, and the displays are blank panels on their own materials.
- JR West 223-1000, 223-5000 and 223-5500: the same greys, drawn pictures and blank displays as the 223-2000; on the 223-5500 the two orange lines on the through door and crew doors are grey (`livery_stripe_6`).
- Keikyu New 1000: the red film is dark grey (`livery_stripe`) and the white line and the white front band are mid grey (`livery_stripe_2`); the bare stainless stays as it is. Every car carries one drawn picture, made by its own `keikyu_1000_textures.py` with `generators/detailed/texkit/`, and the displays are blank panels on their own materials.
- E235-0: the green of the face frame, the dots, the door leaves and the field over each door is dark grey (`livery_stripe`). Made by `generators/detailed/e235-0/` with the parts in `generators/detailed/e235/`, which writes the base models and the full colour cars together, each with one drawn picture per car.
- E235-1000: the Yokosuka blue is dark grey (`livery_stripe`) and the cream is mid grey (`livery_stripe_2`). Made by `generators/detailed/e235-1000/` with the same parts in `generators/detailed/e235/`, one drawn picture per car.
- JNR 381 (Yakumo) and N700S: no distinct liveries to strip, so they keep their colours. Both carry one drawn picture per car, made by their own `jnr_381_textures.py` and `n700s_textures.py` with `generators/detailed/texkit/`, and their displays are blank panels on their own materials.
- Odakyu 4000: as far as I know it runs in one livery only (the blue band), so it keeps its colours. It carries one drawn picture per car, made by its own `odakyu_4000_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- E531 and E259: as far as I know each runs in one livery in regular service (Joban blue on the E531, the current black nosed N'EX livery on the E259), so they keep their colours. The E531 carries one drawn picture per car, made by its own `e531_textures.py` with `generators/detailed/texkit/`, and its displays are blank panels on their own materials.
- 255: it runs in one livery only (Boso View Express), so it keeps its colours. It carries one drawn picture per car, made by its own `jre255_textures.py` with `generators/detailed/texkit/`, and its side displays are blank panels on their own material.
- E5: one livery, so it keeps its colours. It carries one drawn picture per car, made by its own `e5_textures.py`, and its displays are blank panels on their own material. The stripe is a material of its own.
- E6: one livery, so it keeps its colours. It carries one drawn picture per car, made by its own `e6_textures.py`, and its displays are blank panels on their own material.
- Placeholders: plain white, so nothing to strip.

The preview renders and the full colour models stay outside this repo. `generators/detailed/base_livery.py` turns full colour cars from the generators that have no drawn picture into base models; sets with a drawn picture write their base cars themselves; the name of each set's folder picks its greys.

## Changes to the detailed sets

- N700S: the wheels had their inside faces on the gauge line (1,435 mm apart), so the flanges would have run on top of the rails. They now sit at 1,360 mm back to back, 125 mm wide, and the set was rebuilt. Nothing else changed.
- N700S (25 December): new nose surface, body, windows, skirt, roof covers and pantograph side plates, and a drawn picture on every car; see its README.
- N700S (27 December): the passenger door behind the driver's cab on cars 1 and 16 opens like the others. It was only drawn on before. Shut, the cars look the same.
- E235-0 and E235-1000 (added later) are on 1,067 mm gauge the same way: 1,000 mm back to back, 120 mm wide treads.
- E231-500, E233-3000, Odakyu 4000 and JNR 381 were already on 1,067 mm gauge (1,000 mm back to back, within 5 mm a side of the standard 990 mm), so they are unchanged.
- E231-0, E233-1000, E531 and E259 (added later) are on 1,067 mm gauge the same way: 1,000 mm back to back.
- Keikyu New 1000 (added later) is on 1,435 mm gauge the same way as the N700S: 1,360 mm back to back, 125 mm wide treads.
- Doors (15 December): every set now has opening passenger doors. Shut, the cars look as they did before.
- E231-500: each car now has its own file (`car01_kuha_e231_500.glb` to `car11_kuha_e230_500.glb`). The five shared car type files are gone and `formation.json` points at the new names.

## Building

Needs Python 3 with numpy (and mapbox_earcut for the detailed sets).

```
python generators/placeholders/placeholder_builder.py <japanese-trains repo> <out dir> tyo-e231-500-6-door,tyo-e233-commuter,odq-4000-emu,jp-jnr-381-limited-express,jp-n700s-shinkansen,jp-e5-shinkansen,jp-e6-komachi,tyo-e235-yamanote,tyo-e235-1000,tyo-e231-commuter,tyo-e233-urban,tyo-e531-commuter,tyo-e259-narita-express,jre-e131-1000-tsurumi,jre-e131-500-sagami,kq-new-1000-emu,osa-jr-223-kansai,tyo-209-chiba,tyo-209-suburban,tyo-255-limited-express,tyo-e217-commuter,tyo-e231-800,tyo-e231-urban,tyo-e233-2000,tyo-e257-limited-express
python generators/detailed/base_livery.py models/detailed/e233-3000 models/detailed/e233-1000
```

The last argument lists the trains that have detailed sets, so they get no placeholder. The builder also writes `trains.csv`. `base_livery.py` changes the cars in place, so run it on freshly built full colour cars, not on the base models already here.

## Sources

- Train data: Japanese Trains 5.7.3, https://github.com/kaicardenas0618/japanese-trains (`src/data/trains/cities/*.json`)
- Monorail beam sizes: Hitachi Monorail, English Wikipedia, https://en.wikipedia.org/wiki/Hitachi_Monorail
- Track gauges of the standalone lines, the heights and the rubber tyre spacings are from general knowledge and are not checked against a source.
- Each detailed set's own sources are listed in its README in `models/detailed/`.

## License

This repository uses a split license:

- **Web Viewer & Metadata (`MIT`):** The 3D web viewer (`viewer/`, `index.html`), its signs and icons (`viewer/signage/`) and data tables (`models/trains.csv`, `formation.json`) are licensed under the [MIT License](LICENSE). The few signs and letters that come from others keep their own free terms, see [their README](viewer/signage/README.md).
- **Route map data (`CC BY-SA 4.0`):** `viewer/routes.json` and `viewer/routes-close.json` are made from [station_database](https://github.com/Seo-4d696b75/station_database), with data from MLIT and GSI, simplified, and stay under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **Sounds (not covered):** The sound files in `viewer/sounds/` are recordings of railway sounds that belong to their respective owners. Neither license covers them.
- **Blueprints (`CC BY-NC 4.0`):** The drawings in `blueprints/` are Copyright (c) 2026 YellowAquarium (and the respective model contributor, where applicable), licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). You may share, print and change them for any non-commercial purpose, as long as you credit the listed author(s), link the license and say what you changed. The models they are drawn from stay All Rights Reserved.
- **All 3D Models, Generators & Renders (`All Rights Reserved`):** All files in `models/`, `generators/`, and `showcase/` are **All Rights Reserved** (Copyright (c) 2026 YellowAquarium, unless credited otherwise in a set's `README.md`). You may view them in the browser and download/use them locally for personal gameplay or study, but you may not redistribute, re-upload, sell, or port them into other projects without written permission. When bundling these models into mod releases, include `ASSETS-LICENSE.md`. See [ASSETS-LICENSE.md](ASSETS-LICENSE.md) for full terms.

### Contributing Models
Community contributions are welcome! You keep copyright to the models you create, and by submitting a pull request, you grant permission for your models to be hosted in the viewer, distributed with the Japanese Trains mod under [ASSETS-LICENSE.md](ASSETS-LICENSE.md), and drawn into free schematic blueprints under CC BY-NC 4.0 (credited to both you and YellowAquarium). See [CONTRIBUTING.md](CONTRIBUTING.md) for submission guidelines and required metadata.

## Disclaimer

This is an independent, non-commercial fan project. All railway names, logos, train designations, and livery designs referenced or depicted are trademarks of their respective railway operators (such as JR East, JR West, Odakyu, and Keikyu). No affiliation, endorsement, or sponsorship is implied.
