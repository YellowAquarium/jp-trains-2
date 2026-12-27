// How the cars of a set couple up, from its formation.json. No drawing here.
//
// formation.json is a list of {file, flip, gap, length}, front to rear:
//   file    the car's .glb, without the ending
//   flip    true if the car is turned round (its own x = 0 end, the cab end on a cab car, points to the rear)
//   gap     metres left free in front of this car, on top of the usual spacing
//   length  metres the car takes up in the set; 20 when it is left out
//
// These are the same rules as in the renderer that makes the preview pictures.
//
// Some trains run on a line with other cars, or numbered from the other end, than their formation.json has it. For those,
// formations.json lists the real train of each livery, see the README.

export const DEFAULT_LENGTH = 20;

/** The number in a car's file name: car04_saro... is 4. Add-on cars such as car_p2_... and placeholders have none. */
export function carNumber(file) {
  const m = /^car_?(\d+)/.exec(file);
  return m ? Number(m[1]) : null;
}

/**
 * The cars in the order they are shown, each with x, the place of its front end in metres.
 * Car 1 always leads, at x = 0. When the file lists the set the other way round, the whole set is
 * turned end for end, and every gap stays between the same two cars. Trains with cars added beyond car 1,
 * such as the E217 with 11 to 1 and +4 to +1, stay as their file has them.
 */
export function layOut(formation, real) {
  if (real) return place(realCars(formation, real));
  let cars = formation.map((c) => ({
    file: c.file,
    flip: Boolean(c.flip),
    gap: Number(c.gap) || 0,
    length: Number(c.length) || DEFAULT_LENGTH,
  }));
  const numbers = cars.map((c) => carNumber(c.file));
  const within = cars.some((c) => /^car_p\d/.test(c.file)) && numbers.at(-1) !== 1; // cars added at the car 1 end: the file has them in their place
  if (!within && numbers.includes(1) && numbers.indexOf(1) > numbers.length - 1 - numbers.lastIndexOf(1)) {
    const n = cars.length;
    cars = cars
      .map((c, i) => ({ ...c, flip: !c.flip, gap: i + 1 < n ? cars[i + 1].gap : 0 }))
      .reverse();
  }
  return place(cars);
}

/** The cars of an entry of formations.json: car 1 first, each with its number and, where the entry has them, its own name and note. */
function realCars(formation, { cars, turned = false, gaps = {}, names = {}, lengths = {} }) {
  return cars.map((file, i) => {
    const number = i + 1, model = formation.find((c) => c.file === file) ?? { flip: false, length: lengths[number] }; // a car that only this train has
    const round = turned === true || (turned && turned.includes(number));
    return {
      file,
      key: cars.indexOf(file) < i ? `car${String(number).padStart(2, '0')}` : file, // a second car from the same file needs a name of its own
      flip: Boolean(model.flip) !== round,
      gap: gaps[number] ?? 0,
      length: Number(model.length) || DEFAULT_LENGTH,
      number: String(number),
      named: names[number],
      round,
    };
  });
}

/**
 * Two trains coupled into one, from their sets as layOut() gives them. `gap` is the room left between them in metres, less than nothing
 * where two open noses reach into one another. The set `stays` keeps its place on the track. The numbers of the cars run on where both trains
 * would start with car 1. Returns the cars of both, the length, and {x, second, side} for the place where they meet, see show() in stage.js.
 */
export function coupleUp(front, rear, gap, stays) {
  const n = front.cars.length, move = front.length + gap, back = stays === rear ? move : 0;
  const first = (set) => Number(set.cars[0].number ?? carNumber(set.cars[0].file)), on = first(front) === 1 && first(rear) === 1;
  const cars = [
    ...front.cars.map((c) => ({ ...c, x: c.x - back })),
    ...rear.cars.map((c, i) => ({ ...c, x: c.x + move - back, ...(on && { number: String(n + i + 1) }) })),
  ];
  return { cars, length: move + rear.length, joint: { x: move - gap / 2 - back, second: n, side: stays === rear ? -1 : 1 } };
}

/** Cuts a set of layOut() behind its first `n` cars into two sets, each with its own first car at x = 0. The gap between them is that of coupleUp(). */
export function split({ cars }, n) {
  const bare = ({ x, ...c }, i) => (i ? c : { ...c, gap: 0 });
  return [place(cars.slice(0, n).map(bare)), place(cars.slice(n).map(bare))];
}

function place(cars) {
  let x = 0;
  for (const c of cars) {
    x += c.gap;
    c.x = x;
    x += c.length;
  }
  return { cars, length: x };
}
