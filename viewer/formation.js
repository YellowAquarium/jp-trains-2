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
 * turned end for end, and every gap stays between the same two cars.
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
  if (numbers.includes(1) && numbers.indexOf(1) > numbers.length - 1 - numbers.lastIndexOf(1)) {
    const n = cars.length;
    cars = cars
      .map((c, i) => ({ ...c, flip: !c.flip, gap: i + 1 < n ? cars[i + 1].gap : 0 }))
      .reverse();
  }
  return place(cars);
}

/** The cars of an entry of formations.json: car 1 first, each with its number and, where the entry has them, its own name and note. */
function realCars(formation, { cars, turned = false, gaps = {}, names = {} }) {
  return cars.map((file, i) => {
    const model = formation.find((c) => c.file === file), number = i + 1;
    if (!model) throw new Error(`${file} is not in formation.json`);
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

function place(cars) {
  let x = 0;
  for (const c of cars) {
    x += c.gap;
    c.x = x;
    x += c.length;
  }
  return { cars, length: x };
}
