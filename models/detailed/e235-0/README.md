# JR East E235-0, low poly set for JP Trains (Chuo-Sobu Line yellow)

A 10-car JR East E235-0 in the Chuo-Sobu Line canary yellow, in the same simplified low poly style as the E231-500, E233-3000, Odakyu 4000, JNR 381 and N700S sets: flat colour panels, see-through windows, a basic lit interior (floor, lit ceiling, longitudinal seats with grab poles and draught screens) and blocky running gear, with the details that make the car recognisable kept in.

Kept details: the E235 face with its coloured frame, whose top is a flat lip standing proud of the roof and running 0.44 m back from the face, the recessed black panel with the windscreen, the destination display between square headlamps, the dot pattern on the lower panel growing into solid colour, the black under-front, coupler box and skirt; on the sides, the large windows with no mullion, the painted door leaves and the band of livery colour on the shoulder above each door that ends in squares, the roof air conditioner with its grilles and louvres, single arm pantographs, antennas on the cab cars, and round wheels on 1,067 mm gauge.

## Base train colours

In this repo the set is the plain base train for Subway Builder 2, so the livery can be coloured on afterwards. The livery colours are flat greys, only to show where each colour goes, with the same greys and material names as the E231-500 and E233-3000: the canary yellow (face frame, dots, door leaves and the shoulder band above each door) is dark grey (`livery_stripe`). Nothing else changed: stainless body, black face panel, glass, roof, running gear and interior keep their colours. The full colour models and preview renders stay outside this repo.

## Files

- One .glb per car and `formation.json`. The generator is in `generators/detailed/e235/` (`python e235_lowpoly.py 0 <out dir> mono` builds this folder; leave out `mono` for full colour).

## Formation

Built as set B31, the ex Yamanote set Tou 31 moved to the Chuo-Sobu Line at Mitaka in 10 cars (SaHa E235-4634 removed). Car 1 leads with its headlamps on; car 10 is turned round (`flip: true`) with its tail lamps on. Which end of the real set faces Chiba is not in the sources I found, so car 1 leading is my choice.

The mod's entry for this train (JRE E235-0, `tyo-e235-yamanote`) allows up to 11 cars, as on the Yamanote Line; this set has the 10 cars of the Chuo-Sobu set.

| Car | Type | File | Triangles |
|---|---|---|---|
| 1 | KuHa E235 (Tc), cab, headlamps on | car01_kuha_e235 | 4,688 |
| 2 | MoHa E235 (M), one pantograph | car02_moha_e235 | 3,604 |
| 3 | MoHa E234 (M') | car03_moha_e234 | 3,508 |
| 4 | SaHa E234 (T) | car04_saha_e234 | 3,448 |
| 5 | MoHa E235 (M), two pantographs | car05_moha_e235 | 3,728 |
| 6 | MoHa E234 (M') | car06_moha_e234 | 3,508 |
| 7 | SaHa E235 (T) | car07_saha_e235 | 3,448 |
| 8 | MoHa E235 (M), one pantograph | car08_moha_e235 | 3,604 |
| 9 | MoHa E234 (M') | car09_moha_e234 | 3,508 |
| 10 | KuHa E234 (Tc'), cab, turned round, tail lamps on | car10_kuha_e234 | 4,688 |

Total: 37,732 triangles, 3,448 to 4,688 a car.

`formation.json` lists the cars front to rear as `file`, `flip` (car turned round), `gap` (extra space in front of the car) and `length`. Cab cars are 19.82 m (body 19.57 m from the face plus the rear coupler), intermediate cars 20.0 m (body 0.25 to 19.75).

## Units and axes

Metres, Y up, one mesh with one primitive per material, flat shaded. Cab cars have the face at x = 0. The rail top is at height 0. The wheels are on 1,067 mm gauge: the treads run 0.50 to 0.62 m out from the centre line (1,000 mm back to back, 120 mm wide), the same as the E231-500, E233-3000, Odakyu 4000 and JNR 381 sets, which the repo counts as within 5 mm a side of the standard 990 mm. Wheels are 0.86 m across.

## How it matches the references

The body is the same on both E235 sets, so these figures hold for both. The side views use a line scan of a Yamanote E235 at true scale (42.8 px per metre up, 43.5 px per metre along, from the door pitch of 4.94 m); the front view uses a photo of set J-10 at 286 px per metre.

| Overlay | Body outline | Everything | Windows and doors |
|---|---|---|---|
| Side, whole cab car | 95.8% | 84.1% | 72.0% |
| Side, cab end | 96.7% | 85.3% | 57.5% |
| Side, intermediate car | 94.0% | 84.0% | 76.6% |
| Front (J-10) | 92.4% | 90.4% | not measured |

"Everything" includes the running gear and roof equipment. The windows and doors figure is lower than the outline because picking out the door leaves from the photo's colours is not exact; the front figure is lowered by trees in the photo's background. The face frame stands about 0.1 m above the roof in the line scan but less in the J-10 photo, so the model splits the difference at 3.70 m. The top of the frame is a flat lip with a vertical step down to the roof 0.44 m back from the face, as in the line scan.

## What is assumed or simplified

- Livery: the yellow sits everywhere the Yamanote set has its green (face frame, dots, door leaves, shoulder bands). The yellow livery is real: B31 ran trials in July 2026 and is expected in service around the March 2027 timetable change.
- Seat colour is approximate; I don't know whether set B31's interior changed when it moved to the Chuo-Sobu Line.
- Pantograph positions on each car are assumed.
- Underfloor equipment is simplified to blocks laid out by car type, not copied from photos.
- Tail lamp placement on the face is assumed.
- No logos, car numbers or line names are modelled; the destination displays are plain glowing panels.

## Sources

- Formations and car types: E235 series, English and Japanese Wikipedia, https://en.wikipedia.org/wiki/E235_series and https://ja.wikipedia.org/wiki/JR東日本E235系電車
- Side line scan of a Yamanote E235 (MoHa E234-27 and others) by Dllu, Wikimedia Commons, CC BY-SA 4.0
- Front and three-quarter photos of E235-1000 set J-10 by MaedaAkihiko, Wikimedia Commons, CC BY-SA 4.0
- E235-0 at Shibuya by S5A-0043, Wikimedia Commons, CC BY 4.0
- The Sketchfab model "JR East E235-0 series" has no licence and no download, so none of its geometry was used; only its thumbnail was looked at.
- The models are built from scratch; no reference image is part of them.
