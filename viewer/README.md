# Model viewer

The web page where you can explore every train in this repo in 3D, car by car or as a full consist: https://jptrains-viewer.pages.dev/

- **Trains:** the list on the left has every detailed set and every placeholder, with a search box. It finds names, lines, services, cities and the mod's own names and ids. The detailed sets stand under their railway and region, the placeholders under their region. The Shinkansen have a heading of their own, and their placeholders another, both in order of their numbers. A click on a heading folds its group up or out again. A search looks into the folded groups too. Placeholders are marked as placeholders.
- **Title:** a click on it goes back to the start, as if the page had just been opened: the menu, with no train picked or loaded, nothing playing, and the list at All. The browser's way back leads to the train again.
- **Clock:** a click on the one on the station sign, or on the time in the lights where the sign has no room for it, changes the light. The first click lights the train by the visitor's own time of day, the second one brings a slider for any time from 0:00 to 24:00, which the clock then shows, and the third one leads back to the normal light. An orange line under the clock says that the light goes by it, and the choice is remembered on that device. The sun rises at 6 and sets at 18, wherever the visitor is, and at night the moon shines, the cars are lit inside, and so are their displays, but for those of a line-up. The backdrop follows too, deeper in dark mode. `daylight.js` has the whole day in one table.
- **Menu:** the page opens with that list over the whole window and loads no train before one is picked. A link to a train puts it at the top of the menu, in its livery. Browsers keep a page silent until the first click, so this way even the first train arrives with its sound.
- **Japanese and English:** the switch right of the title, over the search bar. A click anywhere on it changes to the other language, like the switch for light and dark. The page is in English at first, and remembers the choice on that device. It covers the buttons, headings, hints, search, notes, windows, messages and what screen readers say, and the names of the lines, series and cars. The station sign has both languages in either case, the changes to the site stay English, and the placeholders keep the names they have in the mod.
- **Station sign:** the name of the train stands on a sign like those over the platforms: the railway line and a block in the colours of the livery, then rows of lights with the type of service, the number of cars and the length, in Japanese and English in turn. While a train loads, the announcement of JR East for an arriving train runs across: "まもなく、4番線に、蘇我行きがまいります。危ないですから、黄色い線までお下がりください。" The destination is an end of the train's own line; the track number is made up. For visitors whose device asks for less movement, nothing runs or changes. A platform clock at the end of the board shows the time of your own device; where there is no room for it, the time stands in the lights.
- **About:** the question mark in the search box opens a note about the site, under the mouse, with the keyboard or on a tap. On a first visit it pulses, until the note has been opened once on that device. It counts the detailed sets by itself. "Playlists" opens a window with the arrival sounds that are picked at random and how often each comes up, straight from the lists in `sounds.js`, with a button beside each that plays it at the volume of the slider and stops it again. These do not count as arrivals. "Changes to the site" opens one with a fold for each day, the newest one open. A day opens with a summary of its major things, new and rebuilt trains included, and has every change to the site itself in a second fold under that, none of them for the models. Both are written by hand in `index.html`, newest first and with their times in UTC, see below. The page puts them under their days by the clock of the visitor's device. "Leave a tip", which is also under the list, opens one with links to GitHub Sponsors and Ko-fi: plain links, so nothing of theirs is loaded. The last line of the note is a small count of the visits, in all and this month, on the public site only.
- **Pictograms:** the buttons carry framed signs like those on a station map, and messages come with the station staff sign. Each car has its number on a white plate over the colours of the livery. Small signs mark Green Cars, toilets and wheelchair spaces, only where a model, its notes or the Wikipedia article of the series confirms them: a car without a sign may still have one.
- **Single car or consist:** the switch at the top. A consist opens with car 1 at the front, whichever way round `formation.json` lists it. The E217 and E235-1000 are the exception: their 4 extra cars stand at the car 1 end, so car 11 is at the front, as `formation.json` has it. The opening view fits the first five cars or so beside the station sign, a little above the middle. The camera stands in the same place for every train, measured from the middle of the two rails at the front of car 1, so that only the train changes as another one is picked. That place suits the largest of them, see `SIZE` in `stage.js`, and there is one for single cars too.
- **Showcase:** the last heading of the list, with a choice of its own beside All, Detailed and Placeholders. It holds line-ups of several full trains side by side, each on its own track under overhead wires. One has six E233 trains, 61 cars in all. The other has four E231 and four 209 trains, 80 cars in all. Each opens at the angle of a photo of real ones. The question mark beside it in the list opens a note with a few words and a link to that photo, or to several, which floats over the page: under the mouse, with the keyboard or on a tap, like the note about the site.
  - It stands there, so it comes without an arrival sound, and the replay button is grey. The doors of all the trains open and close together, with one sound.
  - The row at the bottom has a button for each train, which moves the view to its front and picks it out: the others fade to a quarter, shadows included, so that it can be seen through them. They stay so however the view is moved. A second press or Reset view goes back to all of them, solid again. The station sign gives the number of trains and cars, and no length. There is no single car, no coupling and no choice of livery: each train wears the one that `showcases.json` gives it. Wireframe works as for one train.
  - Nothing of it is loaded before it is picked. How the page keeps it light stands at the top of `lineup.js`.
- **Coupling:** trains that run coupled in real life have a button over the row of cars. It brings the other train in on the same track, with its arrival sound, never as silence. If an arrival sound is still playing as the button is pressed, that one plays to its end and the other train comes without one; the replay button plays it all the same. Where a train has several partners, a choice beside the button says which one comes in.
  - Coming in: the buffer stop fades out while the track for the other train fades in, with the train on it. The train that waits opens its nose and slides its coupler out, the one that comes in follows on the way. It brakes to a full stop 2.4 m short of the other, with a low squeal that gives way to a high one, sounds its horn, and closes up. The poles of the couplers reach the holes at the first knock of the sound, and the faces meet at the last one, as the lock snaps in, so the pace of the last centimetres depends on which sound was drawn. Then both couplers are pushed back on their dampers, by 4 to 15 cm between them: a train that closes up slowly presses them in only a little, a brisk one much more. They slowly ease out again, over two to three seconds: that is the sign that the two are coupled. Where the trains have a gangway between them, its doors open once the couplers are at rest, those of the waiting train first and those of the other one a second later. The bellows come last, out of one of the two trains only, and reach over to the other. Doors and bellows keep to the pace of the sounds drawn for them.
  - Parting: the gangway folds in where there is one, at the pace of its sound, the doors of the two trains shut one after the other, then the horn sounds. If doors had to shut first, the horn waits for 2 to 2.5 seconds after the last of them, those of the gangway and the end of their sounds included. The brakes let go with a hiss 0.5 to 1 second after the last that is heard of the horn, drawn afresh each time. The one that leaves sets off half a second before the hiss ends, and draws away for the 16 seconds of its sound. It sets off at 2 km/h a second, like the E217 that the sound is from, pulls harder and harder, and does 64 km/h at the end. The nose covers shut on the way. From the 9th second to the 16th it fades out with its track, and the buffer stop fades back in.
  - The view goes to the place where they meet or part and looks along the track that the other train comes and goes on. Coming in, it glides up to the couplers 2 seconds after the horn starts, and back to the wide view 1 second after the last movement: that of the dampers, or of the gangway where there is one. That close-up is square on from the side, with the joint left of the middle, so that most of the picture is for the train that comes in. As two trains with a gangway part, the view goes to the same close-up, stays until 1 second after the gangway is in, and glides back before the train sets off. As trains part, nothing starts before the view is in its place. Moving the camera yourself ends only the movement that is on: the next one comes at its time, from wherever the view is by then, unless you are moving it at that very moment. The trains wait for no view that was cut short. Reset view goes back to the whole train.
  - A train that is made of two sets, such as the E231-1000 with 10 + 5 cars or the 223-2000 with 8 + 4, opens with both of them coupled up, so that the button first says Uncouple. The shorter set leaves, and the button brings it back.
  - The cars of both stand in the row, with their numbers running on, and the station sign has both names. Doors that are open shut first. While two trains are coupled, the covers between them stay open, whatever the doors do. Another train, the single car view or the menu ends the movement and its sounds at once. People who want no movement get the coupled train at once, with the arrival sound by the same rule. `couples.json` lists the pairs, see below.
- **Cars:** the row at the bottom. In a consist, a car's button moves the view along to it, and a second press goes back to the whole train; in the single car view, it shows that car. The row and the scroll bar under it keep their room for every train, also where there is nothing to scroll, so nothing on the page moves as another train is picked.
- **Wireframe:** the last choice in the row of colours, for every train. It shows every line of the mesh over a plain, shaded body, with the glass solid as well, so that only the near side shows. The lines get fainter where they crowd together, far away or on faces seen at a flat angle. It stays picked from train to train until a colour is picked, and leaves the colours and textures as they were. Meanwhile the station sign and the cars go on following the livery picked last.
- **Blueprint:** a button after Wireframe, for every train. One that has no drawings yet shows a blank sheet, a placeholder. It opens the way the route map does: out of its button, by a click or a mouse that rests on it, with the page dark behind it. The window is just large enough for a whole sheet and leaves the page free beside it, so that the mouse easily gets off it. On phones it fills the screen. Close, its head, Escape, a click beside it and the phone's own way back close it.
  - It shows the sheet of one car, first that of the car on show, or else car 1. The row on top picks another, and so do the left and right arrow keys.
  - The wheel zooms towards the cursor, a drag moves the sheet, two fingers do both, and a double click or double tap goes back to the whole sheet.
  - Download PDF saves one file with every car.
  - While two different trains are coupled, such as the E5 and E6, the row has the cars of both in the order they stand. Each opens its own sheet, or the blank one where its train has no drawings yet, and every train with drawings has a PDF button of its own.
- **View cube:** a small cube over the row of cars, on phones under the sign, that turns with the camera and so shows which side of the train is in view. The front is the end with car 1; left and right are as seen by someone who looks out of it.
  - A press on a side, an edge or a corner goes round the train to exactly that view, and that part of the cube is lit until the view is turned. There is no view from below.
  - It shows the car or the train of a line-up that is picked in the row. Otherwise the front and the rear are those of the whole train, coupled sets included, and the side and the top start at car 1, or at the part that the view was at where that is further back. Like the opening view, each of them has one place for all trains.
  - Square on to a side, four small arrows lead to the sides next to it. A drag turns the view, or looks round in first person. The house goes back to the opening view, like the Reset view button.
  - The sign of a track under it, beside the house on phones, takes the sleepers, the ballast and the buffer stops away and leaves the rails, for every train and line-up, and brings them back. The browser remembers the choice. A train on a guideway has no such button, since the guideway is what carries it.
- **No limits:** the camera goes anywhere, by mouse, touch or keys: as far away as one likes, sideways until the train is out of the picture, under the track, and through walls into the cars. Turned over the top, the picture stands on its head; the horizon always stays level, and Reset view and the view cube turn it the right way up again. What is right in front of the lens is drawn in a go of its own, so that nothing is cut open there and nothing flickers further off, see `#shoot()` in `stage.js`.
- **Mouse:** everything follows the cursor directly, with no smoothing.
  - Left button and drag: move. The spot you take hold of stays under the cursor.
  - Right button and drag: turn round the train, or in first person look round from where the camera is. The C key swaps between the two.
  - Wheel: zoom towards the cursor, and on through what is there. With Shift held it is three times as fast.
  - Middle button, or a double click: back to the opening view, like the Reset view button.
- **Keyboard:** W, A, S, D, Q and E move the camera itself, for as long as they are held.
  - W, A, S and D: forwards (the way the camera looks), left, back and right.
  - Q and E: straight down and straight up from the ground, however the camera is tilted.
  - Shift: three times as fast.
  - The speed goes by the distance from the train, from 3 metres a second close up to 30, and faster from more than 90 metres away.
  - The keys go by their place on the keyboard, so they lie together on other layouts too. They do nothing while you type in the search box, and shortcuts such as Ctrl + S stay with the browser.
  - They work during a drag as well.
  - C: swaps the right drag between turning round the train and first person. The picture stays as it is. The page opens turning round the train, and Reset view goes back to that.
  - Space: opens the doors of every car on show, on both sides, together with everything else that moves, such as the nose covers and couplers of the E5 and E6 and the folding steps of the E6, and closes them again. The gangways at the free ends of the E259, E257-500 and E131-600 open too: first the doors, then the bellows come out, and back the other way round, with the sounds and at the pace that they have as two trains couple up. The E257-500 has bellows at one end only, at car 5, and the E131-600 at car 3: at car 1 on its own only the door moves, with its own sound. Where two trains are coupled, the gangway between them stays joined, and the outer ones move. Two trains that are about to couple up or part shut everything first. Any clip of a model whose name ends in `_open` joins in, in the time that the doors take. Pressed while they move, it turns them back. They start closed whenever another train, car or livery is picked. The placeholders have no doors.
  - B: shows or hides the sleepers, the ballast and the buffer stops, like the sign under the view cube.
  - H: sounds the horn of the train on show, the same one as when it couples up, see Sounds. A new press starts it afresh. As two trains couple up or part, theirs goes first.
  - J: plays the arrival sound again, like the button beside the volume.
  - The line at the bottom has only what most visitors need. The note about the site has the full list, which is left out on touch screens. A new key goes in that list, in `ja.js` and in the label of the canvas.
- **Sounds:** a train plays one sound when the announcement of its arrival comes up, by the first line that fits. While one still plays, the next train's is left out.
  - Limited expresses: `tr1`.
  - Shinkansen of JR East and JR Hokkaido: the first 3.5 seconds of `bell-a`.
  - Shinkansen of the Tokaido, Sanyo and Kyushu lines, whichever railway runs them: `4tone-tokai-1`, `4tone-tokai-2` or one of the five `nozomi-` chimes, equally often.
  - Other trains of JR East: `station-notification` four times in ten, and one of the six `sh-` melodies for the rest. On the urban lines, such as the Yamanote, Chuo-Sobu, Keihin-Tohoku and Nambu lines: `station-notification` twice in ten, `pirara` twice, and an `sh-` melody for the rest. The livery on show decides which line it is.
  - Trains of JR West: `osaka-loop-1` to `osaka-loop-4`, equally often.
  - All others: `station-notification-3` four times in ten, or else no sound.
- **Random sounds:** none repeats one of the last two that were played, whichever trains they were of, silent arrivals included. Each train on show has one pick, which its arrival and the replay button share, and it counts once it has been played. The shares above hold among the sounds that are left, so the biggest ones come out lower: `station-notification` at about a quarter on most trains of JR East, and at one in six on the urban lines. `station-notification-3`, which has no other to change with, stays silent for two arrivals after it was played, and then has its four in ten again. Trains with one sound of their own always have it.
- **Sounds of coupling:** they go with the movement, see Coupling above. `sounds.js` has them all in one place, under "Trains that couple up or part".
  - The horn is that of the train that moves, by the first line that fits: `horn-shinkansen` for every Shinkansen, `horn-e257` for the limited expresses of JR East, `horn-681` for the expresses of the JNR, the limited expresses of JR West and the 285, but not for the JNR 381, which has `horn-e231`, `whistle-high` for the locomotives of JR Freight and for other trains from the days of the JNR, such as the 115, `whistle-low` for the trains of JR Hokkaido and three of JR East for the snowy north or for lines without wires, the 701, KiHa110 and GV-E400, `den-e231` for the other trains of JR East, `horn-223` for JR West and `horn-e231` for all others. The movement waits for as long as the horn sounds, so another file needs no other change.
  - `brake-1` and `brake-2` as a train comes in, for every train. Both are loops: the low squeal fades in over 3 seconds, starts to give way to the high one 4 seconds before the stop, over 2.8 seconds, and the high one fades out over the last 0.85. All four stand together in `sounds.js`.
  - `brake-release` as the brakes of a train that leaves let go, for every train. How long it lasts, and how long after the horn it comes, stand beside its name in `sounds.js`.
  - `e217a` as it leaves, for every train.
  - The gangway: one of the three `gangway-door-open-` files for the doors of each train, never the same one twice running, one of the two `gangway-door-close-` files as they shut, drawn freely each time, `gangway-out` as the bellows come out, and `gangway-in` as they go back in. The seconds in which each has the part on the move stand beside its name, and the movement follows them.
  - The brakes, the gangway doors and the bellows are up to 5% louder or softer each time.
  - The couplers: every second time a sound in one piece, `couple-full-1`, `couple-full-3` or one of the three `couple-yoko-` files, all five equally often. Otherwise it is stitched together from two halves, one of the three `pole-insert-` files and one of three locks, `latch-1`, `latch-2` or the whole of `couple-full-2`, each drawn by itself. Any of them can come twice in a row. The seconds to the two knocks of each file stand beside its name: a new file needs its own. One with more knocks than two has its first and its last there.
- **Loudness:** the arrival and door sounds are equally loud, at -30.8 LUFS. A new one should come at that level too. For the horns, the couplers and `brake-release` it is the loudest point that counts: -20.4 dBFS, which is 80% of where it usually is in the others. `brake-2` is at -26.3 LUFS over the part that sounds, and `brake-1` stands 6.6 dB above it, as in the recordings; both play at 80% of that, see `SQUEAL` in `sounds.js`. The gangway doors and the bellows are at -40 LUFS, about as loud as the couplers. `gangway-in` is turned down by as much as `gangway-out`, so that the two stand to each other as in the recordings. `e217a` is as it came. The `couple-yoko-` files are as loud as a whole as the other sounds of the couplers on average. `horn-223` and `horn-681` are long ones, so they go by how loud they are as a whole, like the other horns on average. So do `whistle-low` and `whistle-high`, the latter 2 dB below that, as it is so shrill. The horns play 1.2 times as loud on every train that is neither a Shinkansen nor an express, see `hornLevel` in `sounds.js`.
- **Volume:** the slider under the buttons at the top right, or in the settings on phones, for all sounds. It starts at 25%, goes down to silence, works at once on a sound that is playing, and is remembered on that device. The button beside it plays the last arrival sound that was heard again, exactly that one, and it does not count as an arrival. It is grey until the first train with a sound has arrived.
- **Doors:** they have a sound as they open and as they close, and it ends as they come to rest. When it is longer than the doors take, they set off after it; when it is shorter, it starts after them. While one still plays there is no second one, and the doors move at once.
  - Limited expresses and every Shinkansen: `ltd-door-open` and `ltd-door-close`. These start together with the doors instead, and ring on for a few seconds after them. Doors that open or close again in that time cut the sound short, and the other one plays.
  - Other trains of JR East: `door-open` and `door-close`.
  - Trains of JR West: `223-door-open` and `223-door-close`, chime and knock in one. They ring on after the doors as well, and the doors come to rest at the knock, whose seconds stand beside their names in `sounds.js`.
  - All others: `door-chime`.
- **Touch:** one finger turns, two fingers move and zoom, and a double tap goes back to the opening view. Phones and tablets also have:
  - a thumb stick on the left, which moves the camera like W, A, S and D. The further it is pushed, the faster it goes, up to the speed of the keys.
  - a button for the horn on the right, across from the stick, which does what H does, also with a thumb on the stick.
  - a button for the doors, on trains that have some.
  - on phones, a button for the settings (the colours, the volume and the light and dark mode), and one that hides everything but the train and the stick until it is pressed again.
  - on phones, the name on the station sign, which opens the list as a sheet over the lower part of the picture, or beside it when the phone is held sideways. A pull on its top, a tap on the picture, Close and the phone's own way back close it.
  - on phones, arrows beside the name, which lead to the train before or after in the same group of the list.
  - on phones, a back button, which leads to the menu. The phone's own way back does the same, and leads on from there to the train.
- **Liveries:** the models in this repo have grey stripes; the page paints them in the colours of the real trains. A train that wore several liveries has a button for each under its name, and the grey of the files comes after them.
- **Search:** by name, series, city, railway line or the name of a service, such as Shonan, Sazanami or Nozomi, in English or Japanese ("tokaido", "Tōkaidō" and "東海道" find the same trains). When the line belongs to one livery of a train, the train opens in that livery.
- **Scroll bars:** E231-1000 trains. Under the row of cars, from the side: the ten-car basic set, with car 1 on the left and the two double-deck Green Cars. Beside the list and in the popups, from above: two cab cars, and on a longer bar as many middle cars between them as fit, up to 15 cars in all, so that no car is stretched (`bars.js`). Firefox shows plain bars.
- **Light and dark:** the button beside Reset view, or in the settings on phones, switches between light and dark mode, for the page and the scene round the train. The page opens in dark mode, in the colours of the game (near black, dark grey, white and orange), and remembers the choice on that device.
- **Phones:** windows up to 820 pixels wide, and touch screens up to 500 pixels high, get a layout of their own, with the list as a page before the train and as a sheet over it. Its groups are folded up at first, all but the one with the train on show, and the last five trains looked at stand at its top, in their liveries. The phone remembers them, and nobody else learns of them. Held sideways, a phone has the sign on the left and the buttons on the right. Tablets have the layout of computers.
- **Links:** the address in the browser names what is on show, so it can be copied, for example `#e231-1000` or `#e231-1000/car04_saro_e230_1000`. A livery other than the first goes behind an @, for example `#209-500@keihin-tohoku`, or `@grey`. A train that is coupled up goes behind a +, for example `#e5+e6`. The two sets of one train, such as the E231-1000, need no naming while they are coupled; `#e231-1000+none` has the first of them by itself. A line-up has an address like a train: `#e233-line-up`. A link to a placeholder that has made way for a detailed set opens that set, by the mod's id in the "Detailed sets" table of the main README.

## Liveries

`liveries.json` holds, for each detailed set, one entry for each livery: its name, a line of text, its railway lines and its colours. An entry with `sets` stands for another make-up of the train in the same colours, such as the E233-5000 of 6 + 4 cars; its cars are in `formations.json`. A colour belongs to a material of the .glb files whose name starts with `livery_` (`stripe` stands for `livery_stripe`). A list of colours is for files with several materials of that name, in the order of the file. A name that a file does not have is passed over, and a material without a colour stays grey, so a changed model still shows.

Only the colours change, so a livery is listed only when its stripes sit in the same places as on the model. Left out for that reason: the Musashino Line 209-500 (orange with thin white and brown lines) and the Tokaido Line E217 (two broad stripes, orange over green). The first livery of a train is the one that it opens in.

`services` holds the names of the trains' services, such as Odoriko and 踊り子, each with the ids of the trains that run or ran under it. Only services that the Japanese Wikipedia articles of the series or their lines give are listed.

`lines` holds the names of the railway lines that the search knows, and `others` the lines of the trains without liveries, placeholders included, and the Musashino Line of the 209-500, whose livery there is left out. The placeholders' lines come from the descriptions in the mod; a placeholder whose description names no line is found by its name and city only.

Sets without `livery_` materials (255, E259, E531, E5, E6, JNR 381, N700S, Odakyu 4000) keep the colours of their files.

## Formations

A consist follows `formation.json` in the set's folder. Where the real train of a livery differs from that, `formations.json` has it: the E235-0 has 11 cars on the Yamanote Line and 10 on the Chuo-Sobu Line, and some lines number their cars from the other end. Each entry holds:

- `liveries`: the liveries it is for; all of them when left out. Grey goes with the first livery.
- `cars`: the files, from car 1 to the last. A file that is listed twice stands in for a car that has no model of its own yet.
- `turned`: `true` if the cars face the other way round than in `formation.json`, or the numbers of the cars that do.
- `gaps`: metres left free in front of a car, by its number.
- `names`: the type and note of a car, by its number, where they differ from the table in the set's README.
- `lengths`: the length of a car that isn't in `formation.json`, by its number, where it isn't 20 m. The E233-5000 of 6 + 4 cars has such cars of its own, in the same folder, and so have the E231-0 trains of the Chuo-Sobu and Musashino lines.

The number painted on a car stays as it is in its file. Orders and types come from the Wikipedia articles of the series and from 4gousya.net.

## Coupled trains

`couples.json` lists the trains that couple up, one entry for each pair:

- `front` and `rear`: the ids of the two trains, the one with car 1 at the front first. The same id twice stands for two sets of one kind.
- `gap`: metres left free between them, on top of the usual spacing, so that the faces of the couplers meet. Less than nothing for the E5 and E6, whose open noses reach into one another.
- `split`: for a train that `formation.json` already has as one long train of two sets, such as the E231-1000 with 10 + 5 cars: how many cars the first set has, counted from car 1. `front` and `rear` are both that train. It opens with the two sets coupled, and `gap` takes the place of the one in `formation.json`.
- `liveries`: the liveries that the entry is for, when a train couples up in some of them only. The E233-5000 is one set of 10 cars, and in its second entry of the picker 6 + 4 cars.
- `about`: a line of text for the train in a link. Without it the train keeps its own.
- `to`: where the two run to while they are coupled, in Japanese and English, for the station sign, as they couple up and for as long as they stay so. The E5 and E6 meet on the way to Tokyo. Without it the train that comes in names the end of its own line.
- `second`: the cars of the second set, written as in `formations.json`, where they have files of their own, as those of the E259 do.
- `bellows`: `front` or `rear`, for the train that the bellows of the gangway come from. Without it they come from the train that waits, or from the only one that has them.

A train can have several partners, with an entry for each. With more than one, a choice beside the button says which one couples up, in the order of the entries. A new pair needs its entry and nothing else: the horn, the brakes and the gangway follow from the trains, and the Japanese of `about` goes into `ja.js`. A set that `formation.json` has as one long train starts as one: the E231-1000 has an entry with `split`, so that its 5 cars can leave. The E259 has one all the same: `formations.json` makes it start as one set of 6 cars. A model with a nose cover needs a clip called `nose_open`. A model with a gangway that joins it to the next train needs two: `gangway_doors_out`, 2.5 seconds long, whose doors are open at 2 seconds and settle in the rest, and `gangway_out` for the bellows, 1.25 seconds long, which can be in one of the two trains only. They can slide, turn and stretch their parts, and are played at the joint only, never with the doors, at the pace of their sounds. The coupler that is pushed back on its damper is the part called `coupler`, which every cab car that couples needs, see `coupler.py` in `generators/detailed/texkit/`.

## Showcase

`showcases.json` lists the line-ups, one entry for each:

- `id`, `name`, `series` and `note`: its address, its name in English and in Japanese, and the small print in the list.
- `about` and `photos`: the words behind the question mark, and the photos that they link to: for each one the words of the link, its address and, if need be, a line about who took it. One photo is a single link, several are a list.
- `trains`: the ids of the trains from the first track to the last, each with the metres that its front stands back from the first one's, and the id of its livery in `liveries.json` if it is not to be its first one. Car 1 stands at the front.
- `spacing` and `empty`: metres from one track to the next, and how many empty tracks lie beside the trains, on the side that the view opens on.
- `view`: the opening view: where the camera stands (metres along the tracks, up from the rails and across, from the front of the first train), where it looks (`yaw` from straight across the tracks towards the trains, and `pitch` upwards, both in radians), the angle of the lens from top to bottom in degrees, and the width of the picture for a height of 1 (`frame`). Wider windows show more at the sides. In narrower ones the lens takes in more, up to 52 degrees or those of `widest`, and beyond that the camera stands further back. It may open from the side of the first train or of the last: the sun and the view of a single train come from the same side.

New words in an entry need their Japanese in `ja.js`. The cars come from the models folder, so a changed model changes in the line-up too.

## After a change to the models

| Change | What to do |
|---|---|
| New .glb files or a new `formation.json` in a set that is already listed | Nothing, unless the set is in `formations.json`: then check its entry there. The page reads the files straight from `models/`. |
| A set or placeholder added, renamed or taken away, or a README's car table changed | Run `python viewer/build_list.py` and commit `viewer/trains.json`. The public site has only the trains listed there. |
| A set or placeholder added or renamed | Add its id to its services in `liveries.json`. Check in `signs.js` that `SETS` puts a new detailed set under the right heading. Check in `sounds.js` that `arrivalsOf`, `doorsOf` and `hornOf` give it the right sounds: they go by the id, the name and the lines, with a list of the limited expresses whose names do not say so. A new kind of random group needs an entry in `PLAYLISTS` there, which the page lists. |
| A new Japanese name in `signs.js` or `liveries.json` | Run `python viewer/make_dots.py` with the path of the DotGothic16 font file, then `stamp.py`. It needs Pillow. |
| A railway line added to `liveries.json` | Add it to `make_routes.py` and run that, then commit `routes.json` and `routes-close.json`. |
| A word on the page changed or added, in `index.html`, `app.js`, `trains.json`, `liveries.json` or `couples.json` | Give it its Japanese in `ja.js`, by the English words exactly as they stand there. What is missing stays English. In the scripts such words go through `t()`. |
| Anything pushed, a model too | Keep the summary of the day up to date in `index.html`: a line in the list `major` for each major thing, such as "Added the E6", with the time of the push in UTC. One line for each thing, however often it is refined: no line for a later touch to it. |
| The site itself changed | A line in the list `log` in `index.html` as well, with the time of the push in UTC. |
| `style.css` or a `.js` file of the viewer changed | Run `python viewer/stamp.py` and commit `viewer/index.html`. |
| A sign, icon or letter of the page changed, in `icons.js`, `index.html`, `style.css`, `dots.js` or `ends.js` | Run `node viewer/make_signage.mjs`, then `node viewer/make_signage_png.mjs`, and commit `viewer/signage/`. The second one needs playwright-core and Chrome. |

`build_list.py` needs only Python 3. It takes the names from the tables in the READMEs and from `models/trains.csv`, and prints a note about anything it could not find there.

**A train is listed once.** A placeholder goes when its train has a detailed set. The column "Mod entry" of the "Detailed sets" table in the main README says which placeholders a set stands for. `python viewer/build_list.py --check` stops and says what to put right when one of them is still there, when `models/trains.csv` or `liveries.json` still name it, or when a set has no row in that table. `build_list.py` and `build_site.py --check` look for the same.

## Trying it on your own computer

The page has to come from a web server, because browsers do not let a page opened as a file read other files. From the repo's main folder:

```
python -m http.server
```

Then open http://localhost:8000/viewer/

## Adding blueprints

The [blueprint generator](blueprint-generator/README.md) draws them: enter your key, drop the train on its page, save everything, and unpack the .zip file in the main folder of the repo. The files then are where the page looks for them.

That is `blueprints/<set>/`, where `<set>` is its folder name under `models/detailed/`:

- **A sheet for each car:** an .svg file with the name of the car's .glb file, such as `car04_saro_e230_1000.svg`. It has a `viewBox`, and everything it needs is in it. Its own styles do not touch the page.
- **The nose in contour lines:** `<set>_nose.svg`, or `<set>_nose_car01.svg` and so on where the two ends differ. Its button comes after the cars.
- **All of them in one:** `<set>.pdf`.
- **The whole set on one sheet:** `<set>_whole_set.svg`, if there is one. The page does not show it, but it is in the .pdf as well.

Then run `python viewer/build_list.py`, which adds the sheets to `trains.json`, and the page shows them. It stops when a sheet has no car or the .pdf is missing. `python viewer/build_site.py` also stops when a file has no good stamp, as only official sheets go on the site: `python viewer/check_stamps.py` lists every sheet and whose key stamped it. The stamps are checked with the public key in `blueprint-generator/stamps.json`. The page looks at the stamp once more before it shows a sheet. The page fetches a sheet when it is first looked at. A train without sheets of its own shows `blueprints/placeholder.svg`, one blank sheet for all of them, and so does a car without one, such as the extra cab cars of the E233-0 as 8 + 4.

## Packing the public site

`python viewer/build_site.py` writes the folder `site/`, which is not part of the repo. It holds only what the page loads: the page itself, the cars and `formation.json` of every train in `trains.json`, the blueprints, the sounds and the licences. READMEs, generators, showcase pictures and sets that `trains.json` does not list stay off the site.

- **Cars:** packed with gzip, to about a fifth of their size, and unpacked in the browser. Nothing is lost: the script unpacks every car again and compares it with the original. The files in the repo stay plain, and the page reads both kinds.
- **Scripts of the page:** without their comments.
- **Blueprint generator:** the addresses of its scripts get the number of its version, so a browser never mixes old and new ones. If it still does, the page asks the visitor to refresh and draws nothing. This happens by itself, there is nothing to run.
- **Page:** in the main folder of the site, so its address has no `viewer/` in it. Addresses with `viewer/` lead there too.
- **Old address:** the viewer used to be on GitHub Pages. `index.html` here and in the main folder send visitors from there to the new address, with the train they had picked. The script leaves that part out of the public site.
- **Missing files:** the script stops with an error, so that a broken site is not published.

It needs only Python 3, and [Cloudflare Pages](https://developers.cloudflare.com/pages/) runs it at every push. To try the packed site: `python -m http.server --directory site`, then open http://localhost:8000/

**Visits:** `functions/visits.js` in the main folder of the repo keeps the count at the end of the note about the site. It stores one number for each day in a small database (Cloudflare D1), and nothing about who came: no cookies, no addresses. A page that is reloaded in the same tab counts once. Where there is no database, as on your own computer, the line stays hidden.

## Files

| File | What it does |
|---|---|
| `index.html`, `style.css`, `app.js` | The page: list, search, switches, the thumb stick and the row of cars |
| `words.js`, `ja.js` | The language of the page, and all its Japanese in one place, fetched only when it is needed |
| `bars.js` | Gives the scroll bars as many cars as fit |
| `stage.js` | The 3D part: train, doors, wireframe, track, light, shadows and camera |
| `ends.js` | The ends of the track: buffer stops and the bed of stones |
| `controls.js` | Moving, turning and zooming with the mouse, the fingers or the keys |
| `cube.js` | The view cube: drawing it, and which view a press on it asks for |
| `formation.js` | Couples the cars up from `formation.json`: order, direction, gaps and lengths, and two trains into one |
| `formations.json` | The real trains of the liveries that differ from the set in the models folder, see above |
| `couples.json` | The trains that couple up, see above |
| `daylight.js` | The light and the backdrop at any time of day, for the clock |
| `lineup.js` | The line-ups of the showcase: their cars in a few pieces each, the tracks and the overhead wires. Fetched only when one is opened |
| `showcases.json` | The line-ups, see above |
| `liveries.json` | The liveries, their colours, and the names of the railway lines and services, see above |
| `routes.js` | The route map: drawing it |
| `blueprint.js` | The sheet in the blueprint window |
| `check_stamps.py` | Checks the stamps on the blueprints |
| `one_version.py` | Keeps the files of the blueprint generator of one version on the public site, see above |
| `blueprint-generator/` | The page that draws the blueprints, see its [README](blueprint-generator/README.md). It is linked in the note about the site. |
| `hold.js` | Zooming and moving the route map and the blueprints |
| `routes.json`, `routes-close.json` | The coast, railway lines and stations of the map, written by `make_routes.py`. The page fetches them when the map is opened and when somebody zooms in. Made from [station_database](https://github.com/Seo-4d696b75/station_database), with lines from MLIT and a coast from GSI, simplified: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), not MIT. |
| `icons.js` | The pictograms, and which cars have a toilet or a wheelchair space |
| `signs.js`, `board.js` | The headings of the list, and the station sign: its words, with one end of each railway line, and its lights |
| `dots.js` | The letters of the lights, written by `make_dots.py` |
| `sounds.js` | Which sounds a train and its doors have, and playing them |
| `sounds/` | The sounds. The page fetches each one when it is first needed. They are recordings from elsewhere and not covered by the licences of this repo. |
| `signage/` | The signs and icons of the page as .svg and .png files of their own, free to use, see its [README](signage/README.md). The page does not load them. |
| `make_signage.mjs`, `make_signage_png.mjs` | Write `signage/`: the .svg files, and the .png files from them |
| `trains.json` | The list of trains, written by `build_list.py` |
| `build_site.py` | Packs the public site, see above. With `--check` it only looks whether every car still has its coupler and the materials for its liveries, and whether a train is listed twice: run it before every push. The site is not built when one is missing |
| `make_routes.py` | Writes `routes.json` and `routes-close.json` from a copy of station_database and a map of Japan, see the top of the file |
| `stamp.py` | Gives changed page files a new address, so that browsers fetch them at once |
| `lib/dotgothic16/` | The licence of [DotGothic16](https://github.com/fontworks-fonts/DotGothic16) (SIL Open Font License), the font that the Japanese letters of the lights come from. The capitals and digits were drawn for this page. |
| `lib/three/` | A copy of the parts of [three.js](https://threejs.org) 0.188.0 that the page uses, unchanged, with its MIT licence, so the page needs no other site |

The track under each train has the train's own gauge. The rubber-tyred, monorail and maglev placeholders stand on a plain guideway. Both ends of the track have a buffer stop, 14 m clear of the train: on rails it is the second of the four usual Japanese types, built up from old rails and common in sidings and depots, with the black and white sign for the end of the line. Close to a long train, the sun's shadows are drawn for the part in the picture alone, so that they stay sharp. Track, light and shadows belong to the page only, in both modes; apart from the liveries, the models are shown as they are in their files. The stones are closed from below as well, a little lighter there than the light would make them, and nothing of the track can be seen through, even with the camera inside it. What can be taken away from the rails is marked by `bedding()` in `ends.js`; without it the shadows lie at the foot of the rails.
