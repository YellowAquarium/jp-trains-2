// The rows of lights under the station sign. What they say comes from signs.js, the shapes of the letters from dots.js.
import { DOTS } from './dots.js';

const COLOURS = { green: '#a4f02c', orange: '#ff9a1f', red: '#ff3b30' };
const TALL = 16, ROWS = 2, EDGE = 2, BETWEEN = 3; // in dots
const MOST = 264; // dots across, at most
const TURN = 6000; // ms that each language stays
const SPEED = 110; // dots a second, for the running text

const wide = (ch) => (DOTS[ch]?.length ?? 32) / TALL * 4; // 8 or 16 dots
const width = (text) => [...text].reduce((n, ch) => n + wide(ch), 0);

export class Board {
  /** still: a media query that is on for people who want no movement. */
  constructor(canvas, still) {
    this.canvas = canvas;
    this.still = still;
    this.pages = [];
    this.page = 0;
    this.time = ''; // shown at the end of the lower row, "10:37", when it is not empty
    this.run = null; // the running text: {texts, from, last}
    this.ink = canvas.getContext('2d');
    still.addEventListener('change', () => this.draw());
    document.addEventListener('visibilitychange', () => { if (!document.hidden) this.renew(); });
  }

  /** Makes the board as wide as fits into room, in CSS pixels, and returns its width. A dot is a whole number of the screen's own pixels, so that every dot looks the same. */
  resize(room) {
    const ratio = devicePixelRatio || 1, roomy = innerWidth >= 2400 && innerHeight >= 1200;
    this.dot = Math.max(2, Math.round((roomy ? 2.5 : innerWidth < 500 ? 1.4 : 1.5) * ratio));
    this.across = Math.min(MOST, Math.floor((room * ratio) / this.dot));
    const down = 2 * EDGE + ROWS * TALL + (ROWS - 1) * BETWEEN;
    this.canvas.width = this.across * this.dot;
    this.canvas.height = down * this.dot;
    this.canvas.style.width = `${this.canvas.width / ratio}px`;
    this.canvas.style.height = `${this.canvas.height / ratio}px`;
    this.letters = {};
    this.draw();
    return this.canvas.width / ratio;
  }

  /** Draws the letters afresh: a phone can have wiped them while the page was out of sight. */
  renew() {
    this.letters = {};
    this.draw();
  }

  /** Puts pages up, each a list of rows as rows() in signs.js writes them. They take turns. After running text has run through, if there is any. */
  show(pages) {
    this.pages = pages;
    this.page = 0;
    if (this.run) this.run.last = true;
    if (!this.run || this.still.matches) { this.run = null; this.draw(); }
    clearInterval(this.turns);
    this.turns = setInterval(() => { if (!this.run && !this.still.matches && this.pages.length > 1) { this.page = (this.page + 1) % this.pages.length; this.draw(); } }, TURN);
  }

  setTime(text) {
    if (text === this.time) return;
    this.time = text;
    if (!this.run) this.draw();
  }

  /** All lights out. */
  clear() {
    this.pages = [];
    this.run = null;
    clearInterval(this.turns);
    this.draw();
  }

  /** Runs two lines of text across, over and over until show() is called. brief: what stands still instead, for people who want no movement. */
  arrive({ texts, brief }) {
    this.pages = [];
    cancelAnimationFrame(this.frame);
    this.run = { texts, brief, from: null, last: false };
    this.draw();
    if (!this.still.matches) this.frame = requestAnimationFrame((t) => this.step(t));
  }

  step(time) {
    const run = this.run;
    if (!run) return;
    run.from ??= time;
    const gone = Math.floor((time - run.from) / 1000 * SPEED), far = this.across + Math.max(...run.texts.map(width));
    if (gone >= far) {
      if (run.last) { this.run = null; this.page = 0; this.draw(); return; }
      run.from = time;
    }
    if (gone !== run.gone) { run.gone = gone; this.draw(); }
    this.frame = requestAnimationFrame((t) => this.step(t));
  }

  draw() {
    const { ink, dot, across } = this;
    if (!ink || !dot) return;
    ink.fillStyle = '#070605';
    ink.fillRect(0, 0, this.canvas.width, this.canvas.height);
    for (let r = 0; r < ROWS; r++) {
      const y = EDGE + r * (TALL + BETWEEN);
      for (let x = 0; x < across; x += 8) ink.drawImage(this.letter(null, 'off'), x * dot, y * dot);
      if (this.run && this.still.matches) this.write(this.run.brief[r], r ? 'green' : 'orange', 4, y);
      else if (this.run) this.write(this.run.texts[r], r ? 'green' : 'orange', across - (this.run.gone ?? 0), y);
      else if (this.pages.length) {
        // Both languages at once when they are not to take turns: Japanese above, English below
        const row = this.still.matches && this.pages.length > 1 ? this.pages[r][0] : this.pages[this.page][r];
        const clock = r === ROWS - 1 && this.time ? width(this.time) : 0;
        this.row(row, y, across - 8 - (clock && clock + 16));
        if (clock) this.write(this.time, 'orange', across - 4 - clock, y);
      }
    }
  }

  row(ways, y, room) {
    for (const parts of ways ?? []) {
      const long = parts.reduce((n, [text]) => n + width(text), 0), gaps = parts.length - 1, free = room - long;
      if (free < gaps * 8) continue;
      const gap = gaps && Math.min(24, Math.floor(free / gaps / 4) * 4);
      let x = 4;
      for (const [text, colour] of parts) { this.write(text, colour, x, y); x += width(text) + gap; }
      return;
    }
  }

  write(text, colour, x, y) {
    for (const ch of text) {
      const w = wide(ch);
      if (x + w > 0 && x < this.across && DOTS[ch] && ch !== ' ') this.ink.drawImage(this.letter(ch, colour), x * this.dot, y * this.dot);
      x += w;
      if (x >= this.across) return;
    }
  }

  /** A letter in one colour, drawn once and kept. Without a letter: a patch of lights that are out. */
  letter(ch, colour) {
    const key = colour + (ch ?? '');
    if (this.letters[key]) return this.letters[key];
    const { dot } = this, w = ch ? wide(ch) : 8, hex = ch && DOTS[ch], digits = w / 4;
    const c = document.createElement('canvas');
    c.width = w * dot; c.height = TALL * dot;
    const ink = c.getContext('2d');
    ink.fillStyle = ch ? COLOURS[colour] : '#2b241c';
    const size = ch ? (dot < 3 ? dot * 0.86 : dot * 0.84) : Math.max(1, dot * 0.5), off = ch ? (dot - size) / 2 : Math.floor((dot - size) / 2);
    for (let y = 0; y < TALL; y++) {
      const bits = ch ? parseInt(hex.slice(y * digits, (y + 1) * digits), 16) : -1;
      for (let x = 0; x < w; x++) {
        if (!(bits >> (w - 1 - x) & 1)) continue;
        if (dot < 4 || !ch) { ink.fillRect(x * dot + off, y * dot + off, size, size); continue; }
        ink.beginPath(); ink.arc((x + 0.5) * dot, (y + 0.5) * dot, size / 2, 0, 7); ink.fill();
      }
    }
    return (this.letters[key] = c);
  }
}
