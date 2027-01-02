import { t } from './words.js';

// Pictograms in the manner of Japanese station signs, drawn for this page: black, or the usual colours, on a white square. 24 units each way.
const RING = "M12 3.6a8.4 8.4 0 1 0 0 16.8a8.4 8.4 0 1 0 0 -16.8z";
const INK = '#16181a';
const EYE = 'M2.8 12Q7 6 12 6T21.2 12Q17 18 12 18T2.8 12z';
// The train and the member of staff keep the proportions of the public pictogram for station staff, 1600 units each way
const TRAIN = `<path fill="${INK}" fill-rule="evenodd" d="M1083 166H1277A56 56 0 0 1 1333 222V412Q1333 462 1309 510L1271 517L1339 602H1290L1250 552H1109L1069 602H1020L1089 517L1050 510Q1026 462 1026 412V222A57 56 0 0 1 1083 166zM1112 187Q1104 187 1104 195V214Q1104 222 1112 222H1247Q1255 222 1255 214V195Q1255 187 1247 187zM1076 252Q1057 252 1057 271V357Q1057 376 1076 376H1283Q1302 376 1302 357V271Q1302 252 1283 252zM1095 421a25 25 0 1 0 0 50a25 25 0 1 0 0 -50zM1264 421a25 25 0 1 0 0 50a25 25 0 1 0 0 -50z"/>`;
const SHAPES = {
  // a track that runs off into the distance; the sleepers go as the button is switched off, see #bed in style.css
  bed: `<path class="ties" fill="${INK}" d="M7 4.200H17V5.900H7zM5.600 8H18.400V10.100H5.600zM4 12.400H20V14.900H4zM2.200 17.400H21.800V20.300H2.200z"/><path fill="none" stroke="#ffffff" stroke-width="4" d="M9.900 3L6.700 21.400M14.100 3L17.300 21.400"/><path fill="none" stroke="${INK}" stroke-width="2" d="M9.900 3L6.700 21.400M14.100 3L17.300 21.400"/>`,
  // a train from the front
  car: `<g transform="translate(-35.660 -3.500) scale(.0404)">${TRAIN}</g>`,
  // three coupled cars from the side
  set: `<path fill="${INK}" fill-rule="evenodd" d="M2.6 14.6V11.4Q3 8.6 5.2 8.4H8.2V14.6zM4 11.4H5.2V9.6Q4.3 9.9 4 11.4zM6 9.6V11.4H7.3V9.6zM9 8.4H15V14.6H9zM10 9.6V11.4H11.5V9.6zM12.5 9.6V11.4H14V9.6zM15.8 8.4H18.8Q21 8.6 21.4 11.4V14.6H15.8zM16.7 9.6V11.4H18V9.6zM18.8 9.6V11.4H20Q19.7 9.9 18.8 9.6z"/><path fill="${INK}" d="M2.6 17.4H21.4V18.5H2.6zM4.2 15.1h1.5v1.5h-1.5zM6.2 15.1h1.5v1.5h-1.5zM9.6 15.1h1.5v1.5h-1.5zM12.9 15.1h1.5v1.5h-1.5zM16.3 15.1h1.5v1.5h-1.5zM18.3 15.1h1.5v1.5h-1.5z"/>`,
  // a meeting point: four arrows to one spot
  meet: `<circle cx="12" cy="12" r="2.2" fill="${INK}"/><path fill="${INK}" d="M12 8.6L9.2 5.6H11V3H13V5.6H14.8zM12 15.4L14.8 18.4H13V21H11V18.4H9.2zM8.6 12L5.6 14.8V13H3V11H5.6V9.2zM15.4 12L18.4 9.2V11H21V13H18.4V14.8z"/>`,
  // sliding doors: two leaves on their way apart
  doors: `<path fill="${INK}" fill-rule="evenodd" d="M2.8 4.200H9V19.800H2.800zM4.4 6.200V12H7.400V6.200zM15 4.200H21.200V19.800H15zM16.6 6.200V12H19.600V6.200z"/><path fill="${INK}" d="M11.5 8.800V10.800H12.500V8.800L14.3 10.800L12.5 12.800V12H11.500V12.800L9.7 10.800zM10.3 16h3.400v1.600h-3.400z"/>`,
  // two trains, nose to nose, with the coupler between them
  couple: `<path fill="${INK}" fill-rule="evenodd" d="M1.8 6.4H6Q9.400 6.8 9.400 11.400V15.800H1.800zM3.2 8V11.200H7.500Q7.200 8.300 5.600 8zM22.2 6.4H18Q14.600 6.8 14.600 11.400V15.800H22.200zM20.8 8V11.200H16.500Q16.800 8.300 18.400 8z"/><path fill="${INK}" d="M9.4 13H11.200V11.800H12.800V13H14.600V14.600H12.800V15.800H11.200V14.600H9.400zM1.8 17.6H22.200V18.900H1.800z"/>`,
  // a line with its stations
  route: `<path fill="none" stroke="${INK}" stroke-width="2.2" d="M5.6 18.4H13.500L17.500 14.4V6"/><g fill="#ffffff" stroke="${INK}" stroke-width="1.7"><circle cx="5.600" cy="18.400" r="2.500"/><circle cx="17.500" cy="5.600" r="2.500"/><circle cx="16" cy="15.700" r="2.200"/></g>`,
  // three sliders
  gear: `<path fill="none" stroke="${INK}" stroke-width="1.6" d="M3.6 6.6H20.4M3.6 12H20.4M3.6 17.4H20.4"/><path fill="${INK}" d="M13.6 4H17.2V9.2H13.6zM6.6 9.4H10.2V14.6H6.6zM12 14.8H15.6V20H12z"/>`,
  // to play a sound, and to stop it
  play: `<path fill="${INK}" d="M7.4 4.6L19 12L7.4 19.4z"/>`,
  stop: `<path fill="${INK}" d="M6 6H18V18H6z"/>`,
  // the horn of a train, as it is blown
  horn: `<path fill="${INK}" d="M2.6 8.6H5.8V10.7H10Q14.6 10.7 16.2 5.8H17.8V17.8H16.2Q14.6 12.9 10 12.9V15.8H12.4V17.4H5.8V15.8H8.200V12.9H5.800V15H2.600z"/><path fill="none" stroke="${INK}" stroke-width="1.6" d="M19.6 11.8H22M19.4 8L21.4 6.800M19.4 15.600L21.4 16.800"/>`,
  // to play a sound once more: an arrow going round, and a note in it
  again: `<path fill="none" stroke="${INK}" stroke-width="2" d="M17.2 6.2A7.8 7.8 0 1 0 19.8 12"/><path fill="${INK}" d="M20.2 3V8.8H14.400z"/><path fill="${INK}" d="M11.2 8.4H12.700Q13 10.200 14.900 10.900V12.500Q13.500 12.300 12.700 11.500V14.800A2 1.700 0 1 1 11.200 13.200z"/>`,
  // an eye, and one with a stroke through it
  show: `<path fill="none" stroke="${INK}" stroke-width="1.7" d="${EYE}"/><circle cx="12" cy="12" r="3" fill="${INK}"/>`,
  hide: `<path fill="none" stroke="${INK}" stroke-width="1.7" d="${EYE}"/><circle cx="12" cy="12" r="3" fill="${INK}"/><path stroke="#ffffff" stroke-width="4.6" d="M5.4 18.6L18.6 5.4"/><path stroke="${INK}" stroke-width="1.9" d="M4.6 19.4L19.4 4.6"/>`,
  // information
  ask: `<path fill="none" stroke="${INK}" stroke-width="1.7" d="${RING}"/><path fill="none" stroke="${INK}" stroke-width="2.1" d="M9.2 10Q9.2 7.4 12 7.4T14.8 9.8Q14.8 11.3 13.2 12.1Q12 12.8 12 14.2"/><circle cx="12" cy="16.6" r="1.3" fill="${INK}"/>`,
  // a loudspeaker
  sound: `<path fill="${INK}" d="M3.4 9H7L12 4.4V19.6L7 15H3.4z"/><path fill="none" stroke="${INK}" stroke-width="1.8" d="M14.6 8.8Q17 12 14.6 15.2M17.4 6.2Q21.6 12 17.4 17.8"/>`,
  // lockers: a key over a bag
  locker: `<path fill="${INK}" fill-rule="evenodd" d="M8 3.2a2.1 2.1 0 1 0 2 2.8H15.6V7.6H17V6H18V4.6H10A2.1 2.1 0 0 0 8 3.2zM8 4.4a.9 .9 0 1 1 0 1.8a.9 .9 0 1 1 0 -1.8zM4 9H20V20.8H4zM5.5 10.4V19.4H18.5V10.4z"/><path fill="${INK}" fill-rule="evenodd" d="M10 13V11.6H14V13H17V18.2H7V13zM11 12.5V13H13V12.5z"/>`,
  // a coin on its way into a slot
  coin: `<circle cx="12" cy="7.4" r="4.6" fill="none" stroke="${INK}" stroke-width="1.8"/><path fill="${INK}" d="M11.2 5.200H12.800V9.600H11.200z"/><path fill="${INK}" fill-rule="evenodd" d="M3.6 13.600H20.400V20.600H3.600zM6.800 15.400V17H17.200V15.400z"/>`,
  // a big seat, for a Green Car
  green: `<path fill="#ffffff" d="M7.6 4.2Q9.6 3.6 10.2 5.4L12 12.4H16.6Q18 12.4 18 13.8T16.6 15.2H11Q9.6 15.2 9.2 13.8L6.6 6Q6.2 4.7 7.6 4.2zM11.6 9.2H16V10.6H12zM8.6 16.4H17V17.8H8.6zM11.6 17.8H14V20H16V21H9.6V20H11.6z"/>`,
  // a woman and a man with a wall between them
  toilet: `<path fill="${INK}" d="M11.5 3.6h1v16.8h-1z"/><circle cx="6.8" cy="5.4" r="1.75" fill="#e0457b"/><path fill="#e0457b" d="M5.4 7.7H8.2L10.2 13L9.2 13.4L8.1 11L9.4 15.6H8.3V20.4H7.1V15.6H6.5V20.4H5.3V15.6H4.2L5.5 11L4.4 13.4L3.4 13z"/><circle cx="17.2" cy="5.4" r="1.75" fill="#1c7fc4"/><path fill="#1c7fc4" d="M15 7.7H19.4Q20.4 7.7 20.4 8.8V13.6H19.3V9.6H19V20.4H17.6V14.4H16.8V20.4H15.4V9.6H15.1V13.6H14V8.8Q14 7.7 15 7.7z"/>`,
  // a person in a wheelchair
  chair: `<circle cx="10" cy="4.8" r="1.8" fill="#1c57b0"/><path fill="none" stroke="#1c57b0" stroke-width="1.9" stroke-linejoin="round" d="M10.2 7.4V13.4H15.2L17.4 18.4H19.6M10.4 10H14.8"/><path fill="none" stroke="#1c57b0" stroke-width="1.7" d="M8.2 11.2A4.7 4.7 0 1 0 14.6 16.8"/>`,
};

/** One pictogram as markup. With a label it speaks for itself; without, it only decorates the words beside it. */
export const pictogram = (name, label = '') => `<svg class="pict pict-${name}" viewBox="0 0 24 24" ${label ? `role="img" aria-label="${label}"` : 'aria-hidden="true"'}>${label ? `<title>${label}</title>` : ''}${SHAPES[name]}</svg>`;

/** Station staff with a train, over a few words in Japanese. */
export const staff = `<svg class="staff" viewBox="320 156 1030 980" aria-hidden="true"><g fill="${INK}">
  <path d="M589 296L857 334L838 387H632z"/>
  <path d="M632 412H838V469A98.500 98.500 0 0 1 641 469V461H591z"/>
  <path d="M675 601L739.500 711L804 601Q855 606 905 620A124 124 0 0 1 995 748L962 1127H569V796L502 863A66 66 0 0 1 390 834L329 607H417L465 725L531 640Q537 631 547 628Q610 608 675 601z"/></g>${TRAIN}</svg>`;

/**
 * What a car has, by the number it carries, or by its type where two cars of a folder share a number. Toilets as on the models; wheelchair spaces as the Wikipedia articles of the series give them.
 * Trains and cars that could not be confirmed have none here, so a car without a sign says nothing.
 */
export const HAS = {
  '209-1000': { chair: [2, 9] }, '209-2100': { toilet: [2] },
  'e131-0': { toilet: [2], chair: [1, 2] }, 'e131-200': { toilet: [3], chair: [1, 2, 3] }, 'e131-500': { chair: [1, 2, 3, 4] }, 'e131-600': { toilet: [3], chair: [1, 2, 3] }, 'e131-1000': { chair: [1, 2, 3] }, 'e131-800': { toilet: [4], chair: [1, 2, 3, 4] },
  e217: { toilet: ['増1', 11, 5, 1] }, 'e231-500': { chair: [1, 11] }, 'e231-1000': { toilet: [1, 5, 10, 11], chair: [1, 10, 11, 15] },
  'e233-0': { toilet: [4, 6], chair: [1, 6, 12] }, 'e233-2000': { chair: [2, 9] }, 'e233-3000': { toilet: [1, 5, 6, 10, 11], chair: [1, 10, 11, 15] }, 'e233-5000': { chair: [1, 10] }, 'e233-6000': { chair: [1, 8] },
  'e233-7000': { chair: [1, 10] }, 'e233-8000': { chair: [1, 6] }, 'e233-8500': { chair: [1] },
  'e235-0': { chair: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] },
  'e235-1000': { toilet: ['増1', 1, 5, 6], chair: [1, 2, 3, 6, 7, 8, 9, 10, 11] }, e531: { toilet: [1, 5, 10, 11], chair: [1, 10, 11, 15] },
  e5: { toilet: [1, 3, 5, 7, 9], chair: [5, 9] }, e6: { toilet: [12, 13, 14, 16], chair: [12] }, n700s: { toilet: [3, 5, 7, 9, 11, 13, 15], chair: [11] },
  'odakyu-4000': { chair: [1, 10] }, 'keikyu-1000': { chair: [1, 8] },
  'e257-500': { toilet: [2, 3, 5], chair: [2] }, e259: { toilet: [1, 6, 7, 12], chair: [5, 11] }, 255: { toilet: [2, 4, 5, 7, 9], chair: [4, 5] },
  '223-0': { toilet: [1] }, '223-1000': { toilet: [1] }, '223-2000': { toilet: [1, 9] }, '223-2500': { toilet: [1] }, '223-5000': { toilet: [1] }, '223-5500': { toilet: [1] },
};
const LABELS = { green: 'Green Car', toilet: 'Toilet', chair: 'Wheelchair space' };

/** The signs for a car. The number is the one in the table of the models folder, so the signs stay with their car when a line numbers it otherwise. */
export function signsOf(train, [number, name, note]) {
  const has = ['toilet', 'chair'].filter((k) => HAS[train.id]?.[k]?.some((n) => String(n) === number || n === name));
  if (/^(Sa|Ku|Mo|KuMo)Ro /.test(name) || /\bGreen\b/.test(note)) has.unshift('green');
  return has.map((k) => pictogram(k, t(LABELS[k]))).join('');
}
