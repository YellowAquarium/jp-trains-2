// The light of the day, for the clock on the station sign: what the sun, the sky and the lamps in the cars do at any hour, and the backdrop that goes with it.
// The sun rises at 6 and sets at 18, wherever the visitor is. At night the same lamp is the moon, which never leaves the train in the dark.

// hour | the sun or the moon: colour, strength | the open sky above: colour, strength | what the metal reflects | the air all round: colour, strength | how deep the shadows are | the lamps in the cars, 0 to 1 | the backdrop, from the top to the ground
const DAY = [
  [0, 0xa9c0ff, 1.25, 0x8ea6e6, 0.42, 0.17, 0x8fa4dc, 0.3, 0.6, 1, [0x070b18, 0x101832, 0x1c2745, 0x141b30]],
  [4.6, 0xa9c0ff, 1.15, 0x8ea6e6, 0.42, 0.17, 0x8fa4dc, 0.3, 0.6, 1, [0x0a1024, 0x18223f, 0x2f3756, 0x1b2238]],
  [5.6, 0xc9b9e6, 0, 0xa9a9d6, 0.75, 0.24, 0xb4a7cf, 0.4, 0.5, 0.9, [0x26345c, 0x5c5a86, 0xc08a86, 0x4a4660]],
  [6.1, 0xff9455, 0, 0xc3b4d2, 0.8, 0.28, 0xd8b8b4, 0.4, 0.45, 0.6, [0x486093, 0x9b8fb0, 0xf2b08a, 0x857584]],
  [6.9, 0xffa766, 2.2, 0xc9cfe6, 0.62, 0.32, 0xe6cfc0, 0.28, 0.45, 0.2, [0x6e93c4, 0xb4bfd2, 0xf6cfa8, 0xb3a59f]],
  [8.5, 0xffe0b8, 2.8, 0xe4ecfb, 0.6, 0.4, 0xeef2fa, 0.18, 0.42, 0, [0x7fb0de, 0xb4d1e8, 0xe6e8e2, 0xc6c8c4]],
  [12, 0xfffaf2, 3, 0xf1f6ff, 0.62, 0.43, 0xf4f8ff, 0.16, 0.42, 0, [0x74aee3, 0xaed2ee, 0xdfebf0, 0xcbd0cf]],
  [15.5, 0xfff0d8, 2.9, 0xecf1fb, 0.6, 0.41, 0xf2f4fa, 0.17, 0.42, 0, [0x7badda, 0xb6d0e4, 0xeae6da, 0xc9c8c2]],
  [17.1, 0xffa35c, 2.3, 0xd0cde2, 0.62, 0.32, 0xecc9b4, 0.28, 0.45, 0.2, [0x5f82b6, 0xb9a9b8, 0xffb879, 0xae9688]],
  [17.9, 0xff7440, 0, 0xb6a4c8, 0.8, 0.27, 0xd9a8a0, 0.42, 0.45, 0.65, [0x34487e, 0x8b6f96, 0xf28a5c, 0x74606e]],
  [18.5, 0xc9b9e6, 0, 0x9d9fd0, 0.72, 0.22, 0xaaa0cc, 0.42, 0.5, 0.95, [0x18244a, 0x454673, 0x9c6a80, 0x363653]],
  [19.6, 0xa9c0ff, 1.15, 0x8ea6e6, 0.42, 0.17, 0x8fa4dc, 0.3, 0.6, 1, [0x0a1024, 0x18223f, 0x2c3554, 0x1b2238]],
  [24, 0xa9c0ff, 1.25, 0x8ea6e6, 0.42, 0.17, 0x8fa4dc, 0.3, 0.6, 1, [0x070b18, 0x101832, 0x1c2745, 0x141b30]],
];
const MOON = [-0.42, 0.72, 0.62];
const NIGHT = [0x0b, 0x0d, 0x0f]; // the backdrop of the dark mode, which the skies there lean to

const rgb = (c) => [c >> 16, (c >> 8) & 255, c & 255];
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);

/** The two rows round an hour, and how far it is from the one to the other. */
function between(hour) {
  const h = ((hour % 24) + 24) % 24, i = DAY.findIndex(([at]) => at > h), a = DAY[i - 1], b = DAY[i];
  return [a, b, (h - a[0]) / (b[0] - a[0]), h];
}

/** The light at an hour, 0 to 24, in the terms of look() in stage.js. */
export function daylight(hour) {
  const [a, b, k, h] = between(hour), one = (i) => a[i] + (b[i] - a[i]) * k, colour = (i) => mix(rgb(a[i]), rgb(b[i]), k);
  const up = h > 5.8 && h < 18.2, way = ((h - 6) / 12) * Math.PI; // the lamp changes places while it is out
  return {
    from: up ? [-0.6 * Math.cos(way), 0.4 + 0.5 * Math.sin(way), 0.7] : MOON, // always on the side that the view opens on, and never so low that the shadows run far out over the ground
    sun: [...colour(1), one(2)], above: [...colour(3), one(4)], sky: one(5), air: [...colour(6), one(7)], depth: one(8), lamps: one(9),
  };
}

/** The backdrop at an hour: {sky, ground, bright}. The dark mode has the same skies, deeper. bright: whether dark letters can be read on the ground. */
export function backdrop(hour, dark) {
  const [a, b, k] = between(hour), [top, mid, low, ground] = a[10].map((c, i) => { const m = mix(rgb(c), rgb(b[10][i]), k); return (dark ? mix(m, NIGHT, 0.5) : m).map(Math.round); });
  const css = (c) => `rgb(${c.join(' ')})`, [r, g, bl] = ground.map((v) => (v / 255) ** 2.2);
  return { sky: `linear-gradient(${css(top)} 0%, ${css(mid)} 34%, ${css(low)} 62%, ${css(ground)} 82%)`, ground: ground.join(' '), bright: 0.21 * r + 0.72 * g + 0.07 * bl > 0.18 };
}
