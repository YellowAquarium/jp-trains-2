// The view cube: a small cube that turns with the camera, so that it always shows which side of the train is in view. A press on a side, an edge or a
// corner goes to exactly that view, a drag turns the view, and the house goes back to the opening one. Square on to a side, four arrows lead to the
// sides next to it. The train stands along x with its front, the end with car 1, at the low end; its left is towards +z.
//
// Every side is drawn flat, as nine parts, and laid into place by a matrix. The parts that lie together on an edge or a corner stand for one view.
import { t } from './words.js';

const HALF = 34; // of the length of an edge, in units of the drawing, which has its middle at 0
const RIM = 11; // how far the edges and corners reach into a side
const TAP = { mouse: 4, touch: 9 }; // pixels: less is a press, not a drag
const FACES = [ // where each looks, and which way its words run
  ['Front', [-1, 0, 0], [0, 0, 1]], ['Rear', [1, 0, 0], [0, 0, -1]], ['Left', [0, 0, 1], [1, 0, 0]], ['Right', [0, 0, -1], [-1, 0, 0]], ['Top', [0, 1, 0], [1, 0, 0]],
];
const SHORT = { Front: '前', Rear: '後', Left: '左', Right: '右', Top: '上' };

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const sum = (a, b, k = 1) => a.map((v, i) => v + k * b[i]);
const less = (a) => a.map((v) => -v);
const draw = (tag, props, ...children) => {
  const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const k in props) e.setAttribute(k, props[k]);
  e.append(...children);
  return e;
};

/** The name of the view from a side, an edge or a corner: "Top, Front, Left". */
const nameOf = (to) => FACES.filter(([, n]) => dot(n, to) > 0).map(([name]) => t(name)).reverse().join(t(', '));

export class Cube {
  /** svg: where it is drawn. go(to) is called with the side to look from, [x, y, z] of -1, 0 and 1; turn has start(), by(x, y) in radians, and end(). */
  constructor(svg, { go, turn }) {
    Object.assign(this, { svg, go, turn, at: null, press: null });
    this.faces = FACES.map(([name, n, along]) => {
      const up = cross(n, along), words = draw('text', { class: 'words' }), g = draw('g', {}, draw('rect', { x: -HALF, y: -HALF, width: 2 * HALF, height: 2 * HALF })); // so that nothing shines through between the parts
      this.#parts(g, n, along, up);
      g.append(draw('rect', { class: 'side', x: -HALF, y: -HALF, width: 2 * HALF, height: 2 * HALF }), words);
      return { name, n, along, up, words, g };
    });
    this.under = draw('rect', { class: 'under', x: -HALF, y: -HALF, width: 2 * HALF, height: 2 * HALF }); // only in first person can one see it
    this.arrows = ['M0 -56l7 8h-14z', 'M56 0l-8 7v-14z', 'M0 56l7 -8h-14z', 'M-56 0l8 7v-14z'].map((d) => {
      const [x, y] = d.match(/-?\d+/g).map(Number);
      return draw('g', { class: 'arrow' }, draw('rect', { x: x * 0.93 - 11, y: y * 0.93 - 11, width: 22, height: 22 }), draw('path', { d }));
    });
    svg.append(this.under, ...this.faces.map((f) => f.g), ...this.arrows);
    svg.addEventListener('pointerdown', (e) => this.#down(e));
    svg.addEventListener('pointermove', (e) => this.#move(e));
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) svg.addEventListener(type, (e) => this.#up(e));
    svg.addEventListener('pointerover', (e) => this.#light(e.pointerType === 'mouse' && !this.press ? e.target.closest('[data-to]')?.dataset.to : null));
    svg.addEventListener('pointerleave', () => this.#light(null));
    svg.addEventListener('contextmenu', (e) => e.preventDefault()); // a long press
    svg.addEventListener('keydown', (e) => {
      const to = e.key === 'Enter' && e.target.dataset?.to;
      if (to) { e.preventDefault(); this.go(to.split(' ').map(Number)); }
    });
    this.speak();
  }

  /** The parts of one side. There is no view from below, so the lowest row belongs to the parts over it. */
  #parts(g, n, along, up) {
    const lines = [-HALF, -HALF + RIM, HALF - RIM, HALF], done = {};
    for (const [j, v] of [[0, 1], [1, 0], [2, -1]]) for (const [i, u] of [[0, -1], [1, 0], [2, 1]]) {
      const to = sum(sum(n, along, u), up, v), low = to[1] < 0;
      if (low && u) { // longer by a row
        done[u].setAttribute('height', HALF - Number(done[u].getAttribute('y')));
        continue;
      }
      const part = draw('rect', { x: lines[i], y: lines[j], width: lines[i + 1] - lines[i], height: lines[j + 1] - lines[j], 'data-to': (low ? n : to).join(' ') });
      if (low) part.setAttribute('class', 'low');
      if (!u && !v) { part.setAttribute('tabindex', 0); part.setAttribute('role', 'button'); }
      if (!v) done[u] = part;
      g.append(part);
    }
  }

  /** The words, after a change of the language. */
  speak() {
    for (const f of this.faces) {
      f.words.textContent = t(f.name) === f.name ? f.name.toUpperCase() : SHORT[f.name];
      f.words.classList.toggle('sign', t(f.name) !== f.name);
    }
    for (const p of this.svg.querySelectorAll('[role=button]')) p.setAttribute('aria-label', t('View: {0}', nameOf(p.dataset.to.split(' ').map(Number))));
  }

  /** Turns the cube the way that the camera sees the train. `camera` is that of three.js. */
  show(camera) {
    const [a, b, c, , d, e, f, , g, h, i] = camera.matrixWorld.elements, key = [a, b, c, d, e, f].map((v) => v.toFixed(4)).join();
    if (key === this.at) return;
    this.at = key;
    const right = [a, b, c], up = [d, e, f], back = [g, h, i];
    const lay = (n, along, over) => `matrix(${[dot(along, right), -dot(along, up), -dot(over, right), dot(over, up), HALF * dot(n, right), -HALF * dot(n, up)].map((v) => v.toFixed(4)).join(' ')})`;
    let square = null;
    for (const s of this.faces) {
      const facing = dot(s.n, back);
      s.g.style.display = facing > 0.004 ? '' : 'none';
      if (facing > 0.9999) square = s;
      s.g.setAttribute('transform', lay(s.n, s.along, s.up));
      s.g.style.setProperty('--shade', (0.16 * (1 - Math.max(0, 0.75 * s.n[1] + 0.25 * facing))).toFixed(3));
      if (!s.n[1]) continue;
      // The word on the top is never upside down
      const turns = [0, 90, 180, 270].map((by) => { const [x, y] = [Math.cos(by * Math.PI / 180), Math.sin(by * Math.PI / 180)]; return { by, reads: dot(sum(s.along.map((v) => v * x), s.up, -y), right) + 0.01 * (by === (this.word ?? 0)) }; });
      this.word = turns.reduce((best, w) => (w.reads > best.reads ? w : best)).by;
      s.words.setAttribute('transform', `rotate(${this.word})`);
    }
    this.under.style.display = back[1] < -0.004 ? '' : 'none';
    this.under.setAttribute('transform', lay([0, -1, 0], [1, 0, 0], [0, 0, 1]));
    // Exactly the view of one of the parts: that one is lit
    const on = back.map((v) => (Math.abs(v) < 0.01 ? 0 : Math.sign(v))), long = Math.hypot(...on), exact = on[1] >= 0 && on.every((v, k) => Math.abs(v / long - back[k]) < 0.004) ? on.join(' ') : null;
    for (const p of this.svg.querySelectorAll('[data-to]')) p.classList.toggle('on', p.dataset.to === exact);
    const near = (v) => v.map((w) => Math.round(w));
    [near(up), near(right), less(near(up)), less(near(right))].forEach((to, k) => {
      const there = square && to[1] >= 0;
      this.arrows[k].style.display = there ? '' : 'none';
      if (there) this.arrows[k].dataset.to = to.map((v) => v + 0).join(' ');
    });
  }

  #light(to) { for (const p of this.svg.querySelectorAll('[data-to]')) p.classList.toggle('lit', p.dataset.to === to); }

  #down(e) {
    if (e.button || this.press) return;
    e.preventDefault();
    this.press = { id: e.pointerId, x: e.clientX, y: e.clientY, to: e.target.closest('[data-to]')?.dataset.to, far: TAP[e.pointerType] ?? TAP.touch, drags: false };
    this.svg.setPointerCapture(e.pointerId);
  }

  #move(e) {
    const p = this.press;
    if (p?.id !== e.pointerId) return;
    const x = e.clientX - p.x, y = e.clientY - p.y;
    if (!p.drags) {
      if (Math.hypot(x, y) < p.far) return;
      p.drags = true;
      this.#light(null);
      this.svg.classList.add('held');
      this.turn.start();
    } else {
      const ball = (HALF * 1.3 * this.svg.clientWidth) / this.svg.viewBox.baseVal.width; // pixels: the near corner goes along with the pointer
      this.turn.by(x / ball, y / ball);
    }
    p.x = e.clientX;
    p.y = e.clientY;
  }

  #up(e) {
    const p = this.press;
    if (p?.id !== e.pointerId) return;
    this.press = null;
    this.svg.classList.remove('held');
    if (p.drags) this.turn.end();
    else if (e.type === 'pointerup' && p.to) this.go(p.to.split(' ').map(Number));
  }
}
