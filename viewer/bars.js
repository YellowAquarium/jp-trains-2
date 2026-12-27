// The scroll bars are trains, drawn in style.css. This gives each bar as many cars as its length asks for, so that none of them is stretched.
const LONG = 81; // pixels of a car seen from above, as long for its width as the real one, and
const BESIDE = 77; // of one seen from the side
const MOST = 15; // cars
const MIDDLE = 'mpggmmmpmmmpm'; // the cars behind the first cab, as in the real set: p has a pantograph, g is a double-deck Green Car
const drawn = {};

/** The picture --name of style.css as a train of n cars. */
function train(name, n) {
  return (drawn[name + n] ??= (() => {
    const [, head, defs] = getComputedStyle(document.documentElement).getPropertyValue(name).match(/^\s*(.*?)(%3Cdefs.*%3C\/defs%3E)/s), size = 100 * n, use = (id, move) => `%3Cuse href='%23${id}' ${move}/%3E`;
    const above = name.startsWith('--above'), at = (k) => (above ? `y='${100 * k}'` : `x='${100 * k}'`), ends = n > 1 ? size - 98 : size;
    const parts = [...MIDDLE.slice(0, Math.max(0, n - 2))].map((id, k) => (id === 'p' ? use('m', at(k + 1)) : '') + use(id, at(k + 1)));
    return head.replace(above ? '17 200' : '1000 23', above ? `17 ${size}` : `${size} 23`) + defs
      + (n > 1 ? `%3Cpath fill='%234b5056' d='${above ? `M4.4 98H12.6V${ends}H4.4z` : `M98 7.4H${ends}V17.2H98z`}'/%3E` : '')
      + use('c', '') + parts.join('') + (n > 1 ? use('c', `transform='matrix(${above ? `1 0 0 -1 0 ${size}` : `-1 0 0 1 ${size} 0`})'`) : '') + '%3C/svg%3E")';
  })());
}

function fit(box) {
  const { clientHeight: high, scrollHeight: all, clientWidth: wide, scrollWidth: across, style } = box, put = (name, value) => { if (style.getPropertyValue(name) !== value) style.setProperty(name, value); };
  if (high && all > high) {
    const least = LONG * (high > 4 * LONG ? 2 : 1), n = Math.min(MOST, Math.max(1, Math.round(Math.max(least, (high * high) / all) / LONG)));
    put('--least', `${least}px`);
    for (const name of ['--above', '--above-lit']) put(name, train(name, n));
  }
  if (wide && across > wide) { // the ten cars of the basic set, and more once they would be stretched
    const n = Math.min(MOST, Math.max(10, Math.round((wide * wide) / across / BESIDE)));
    for (const name of ['--side', '--side-lit']) put(name, train(name, n));
  }
}

const sizes = window.ResizeObserver && new ResizeObserver((all) => { for (const box of new Set(all.map(({ target }) => target.closest('[data-bar]')))) if (box) fit(box); });

/** Looks after the scroll bars of a box, also when it or what is in it changes its size. */
export function bars(box) {
  if (!sizes || !CSS.supports('selector(::-webkit-scrollbar)')) return;
  const watch = () => { for (const part of box.children) sizes.observe(part); };
  box.dataset.bar = '';
  sizes.observe(box);
  watch();
  new MutationObserver(watch).observe(box, { childList: true });
}
