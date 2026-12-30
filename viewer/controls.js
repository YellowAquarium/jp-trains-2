// Moving the view with the mouse, the fingers or the keys. Everything follows directly: no smoothing, no drift after letting go.
//
//   left button, drag        move: the spot that was taken hold of stays under the cursor
//   right button, drag       turn round the train; in first person, look round from where the camera is
//   middle button            back to the opening view, like a double click or double tap
//   wheel                    zoom towards the cursor; three times as fast with Shift
//   one finger               turn
//   two fingers              move and zoom: the spot between the fingers stays between them
//   thumb stick              like W, A, S and D, the faster the further it is pushed; it is drawn by the page, see lean()
//   W, A, S, D               move the camera forwards (the way it looks), left, back and right
//   Q, E                     straight down and straight up from the ground, however the camera is tilted; three times as fast with Shift, like W, A, S, D
//   C                        swap between turning round the train and first person
//   Space                    open or close the doors and everything else that moves
import { Plane, Quaternion, Raycaster, Spherical, Vector2, Vector3, Matrix4 } from 'three';

const CLOSEST = 0.9; // metres between the camera and what it looks at
const STEP = 0.95; // what one notch of the wheel leaves of the distance
const ROLLS = 250; // ms: a wheel that was turned this shortly ago is still being turned
const FAST = 3; // Shift: as many notches at once, and as many times the speed of the keys
const LOWEST = 0.25; // metres between the camera and the baseboard
const PACE = { share: 0.5, least: 3, most: 30 }; // the keys, each second: half the way to the train, in metres within these two
// The keys by where they sit, so that they lie together on any keyboard: [forwards, right, up]
const KEYS = { KeyW: [1, 0, 0], KeyS: [-1, 0, 0], KeyD: [0, 1, 0], KeyA: [0, -1, 0], KeyE: [0, 0, 1], KeyQ: [0, 0, -1] };
const TAP = { time: 300, again: 350, mouse: 5, touch: 14, apart: 34 }; // a press this short (ms) and still (pixels) is a tap; two of them this soon and close are a double one
const UP = new Vector3(0, 1, 0);

/** Whether letters typed there are text. */
const typing = (el) => !!el?.matches?.('input:not([type="range"]), textarea, select, [contenteditable]');

export class Controls {
  /**
   * scene() gives what is on show: {box, solid, ground, farthest, rows}: the train's box, the objects that can be taken hold of,
   * the height of the baseboard, the longest distance from the train, and where the trains of a line-up stand, from side to side.
   */
  constructor(camera, canvas, { scene, onChange, onStart, onReset, onDoors, onHorn, onAgain }) {
    Object.assign(this, { camera, canvas, scene, onChange, onStart, onReset, onDoors, onHorn, onAgain });
    this.target = new Vector3(); // the point straight ahead that the view was set up with; it moves along with the camera
    this.fingers = new Map();
    this.drag = null;
    this.hand = null; // what a drag of the view cube turns the view round, see turnStart()
    this.ray = new Raycaster();
    this.held = new Set(); // the keys that are down
    this.wheeled = -Infinity; // when the wheel was last turned
    this.stick = [0, 0]; // the thumb stick: how far forwards and to the right, from -1 to 1
    this.paused = false; // while the menu lies over the picture
    this.fast = false;
    this.firstPerson = false;
    this.tabbed = false; // whether the keyboard, not the mouse, was the last to move the focus
    this.clock = 0; // up to when the keys have been followed
    canvas.addEventListener('pointerdown', (e) => this.#down(e));
    canvas.addEventListener('pointermove', (e) => this.#move(e));
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) canvas.addEventListener(t, (e) => this.#up(e));
    canvas.addEventListener('wheel', (e) => this.#wheel(e), { passive: false });
    // The middle button would start the browser's own scrolling, the right one would open its menu
    canvas.addEventListener('mousedown', (e) => { if (e.button === 1) e.preventDefault(); });
    canvas.addEventListener('auxclick', (e) => e.preventDefault());
    canvas.addEventListener('contextmenu', (e) => e.preventDefault());
    // Letting go of a turn outside the 3D view must not open the menu there either
    document.addEventListener('contextmenu', (e) => { if (performance.now() - (this.turned ?? -1e9) < 400) e.preventDefault(); }, true);
    addEventListener('keydown', (e) => this.#press(e));
    addEventListener('keyup', (e) => this.#release(e));
    addEventListener('pointerdown', () => { this.tabbed = false; }, true);
    // A key let go in another window or while typing is never reported here
    addEventListener('blur', () => this.#letGo());
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.#letGo(); });
    document.addEventListener('focusin', (e) => { if (typing(e.target)) this.#letGo(); });
  }

  // -------------------------------------------------------------- where the pointer is

  /** The pointer's place in the picture, from -1 to 1 each way. */
  #place(p) {
    const r = this.canvas.getBoundingClientRect();
    return new Vector2(((p.clientX - r.left) / r.width) * 2 - 1, 1 - ((p.clientY - r.top) / r.height) * 2);
  }

  /** The spot in the scene under the pointer; over the empty backdrop, one as far away as the train. */
  #spot(p) {
    const { camera, ray } = this;
    camera.updateMatrixWorld();
    ray.setFromCamera(this.#place(p), camera);
    const hit = ray.intersectObjects(this.scene().solid, true)[0];
    return hit ? hit.point.clone() : this.#onSheet(p, this.#ahead());
  }

  /** Where the line through the pointer meets the sheet that faces the camera and runs through a point. */
  #onSheet(p, through) {
    const { camera, ray } = this;
    camera.updateMatrixWorld();
    ray.setFromCamera(this.#place(p), camera);
    const sheet = new Plane().setFromNormalAndCoplanarPoint(camera.getWorldDirection(new Vector3()), through);
    return ray.ray.intersectPlane(sheet, new Vector3()) ?? through.clone();
  }

  /** The point on the train's centre line that is nearest to the middle of the picture: the view turns round this. */
  #centre() {
    const { box, rows } = this.scene(), o = this.camera.position, d = this.camera.getWorldDirection(new Vector3());
    const y = Math.max(0, box.min.y) + (Math.min(4, box.max.y) - Math.max(0, box.min.y)) / 2;
    const z = rows ? this.#row(rows, box, o, d) : 0;
    const w = new Vector3(-o.x, y - o.y, z - o.z), slope = d.x, bend = 1 - slope * slope;
    const x = bend < 1e-6 ? box.min.x : (slope * w.dot(d) - w.x) / bend;
    return new Vector3(Math.min(box.max.x, Math.max(box.min.x, x)), y, z);
  }

  /** The train of a line-up that the middle of the picture meets first, or else the nearest one. */
  #row(rows, box, eye, look) {
    const near = [...rows].sort((a, b) => Math.abs(a - eye.z) - Math.abs(b - eye.z));
    return near.find((z) => {
      const far = (z - eye.z) / look.z, x = eye.x + far * look.x;
      return far > 0 && x > box.min.x - 1 && x < box.max.x;
    }) ?? near[0];
  }

  /** Where a point lies in the picture, from -1 to 1 each way; null behind the camera. */
  #seen(point) {
    const { camera } = this;
    camera.updateMatrixWorld();
    const v = point.clone().applyMatrix4(camera.matrixWorldInverse);
    if (v.z > -0.5) return null;
    const h = Math.tan((camera.fov * Math.PI) / 360) * -v.z;
    return { x: v.x / (h * camera.aspect), y: v.y / h, w: h * camera.aspect, h };
  }

  /** A point in front of the camera, about as far away as the train. The keys can take the camera past the train, which is then behind it. */
  #ahead() {
    const centre = this.#centre(), eye = this.camera.position;
    if (this.#seen(centre)) return centre;
    return eye.clone().addScaledVector(this.camera.getWorldDirection(new Vector3()), Math.max(5, this.scene().box.distanceToPoint(eye)));
  }

  /** How far the view turns for each pixel, in radians, with a clear ball that just fits the picture. */
  #ball() {
    const r = this.canvas.getBoundingClientRect(), ball = Math.min(r.width, r.height) / 2;
    const depth = r.height / 2 / Math.tan((this.camera.fov * Math.PI) / 360); // of the picture, in pixels
    return (1 - ball / depth) / ball;
  }

  /**
   * How far the view turns for each pixel, in radians. As if the train sat in a clear ball that just fits the picture: the near
   * side of the ball goes along with the pointer. Where the train's nearest part sticks out of that ball and would run ahead of
   * the pointer, as on a long consist, the turn is slower, so that this part goes along with the pointer instead.
   */
  #gearing(centre) {
    const { camera } = this, { box } = this.scene();
    const r = this.canvas.getBoundingClientRect(), angle = this.#ball(), step = 1e-3;
    camera.updateMatrixWorld();
    const eye = camera.position, near = new Vector3(Math.min(box.max.x, Math.max(box.min.x, eye.x)), centre.y, centre.z);
    const moved = near.clone().sub(centre).applyAxisAngle(UP, step).add(centre);
    if (near.clone().applyMatrix4(camera.matrixWorldInverse).z > -0.5) return angle;
    const run = (Math.abs(moved.project(camera).x - near.project(camera).x) / 2) * r.width * (angle / step); // pixels, for one of the pointer
    return angle * Math.max(0.6, Math.min(1, 1 / run));
  }

  // -------------------------------------------------------------- the three movements

  #shift(by) {
    this.camera.position.add(by);
    this.target.add(by);
  }

  /** Moves the view so that spot lies under the pointer, without changing direction or distance. */
  #carry(spot, p) {
    const before = this.#seen(this.#centre());
    this.#shift(spot.clone().sub(this.#onSheet(p, spot)));
    this.#stayNear(before);
  }

  /** Turns the view by angles, round a point that keeps its place in the picture. Only in first person can it look up into the sky. */
  #turn(centre, across, down) {
    const { camera } = this, { ground } = this.scene();
    const back = new Vector3(0, 0, 1).applyQuaternion(camera.quaternion);
    const from = new Spherical().setFromVector3(back);
    const facing = (phi, theta) => new Quaternion().setFromRotationMatrix(new Matrix4().lookAt(new Vector3().setFromSpherical(new Spherical(1, phi, theta)), new Vector3(), UP));
    const before = facing(from.phi, from.theta).invert();
    const theta = from.theta - across;
    const steepest = this.firstPerson ? Math.PI - 0.03 : Math.max(Math.PI / 2, from.phi);
    for (const phi of [Math.min(steepest, Math.max(0.03, from.phi - down)), from.phi]) {
      const by = facing(phi, theta).multiply(before);
      const eye = camera.position.clone().sub(centre).applyQuaternion(by).add(centre);
      if (eye.y < ground + LOWEST && eye.y < camera.position.y) continue; // not below the baseboard: then only sideways
      camera.position.copy(eye);
      this.target.sub(centre).applyQuaternion(by).add(centre);
      camera.quaternion.copy(facing(phi, theta));
      break;
    }
  }

  /** Brings the camera to `left` of its distance from a spot, which keeps its place in the picture. */
  #zoom(spot, left) {
    const { box, ground, farthest } = this.scene(), eye = this.camera.position;
    const away = eye.distanceTo(spot);
    if (left < 1) left = Math.min(1, Math.max(left, CLOSEST / away));
    const to = eye.clone().sub(spot).multiplyScalar(left).add(spot);
    const far = box.distanceToPoint(to);
    if (far > farthest && far > box.distanceToPoint(eye)) return;
    if (to.y < ground + LOWEST) return;
    eye.copy(to);
    this.target.sub(spot).multiplyScalar(left).add(spot);
  }

  /**
   * The train cannot be dragged out of the picture altogether. Where the keys had already moved it out, it can stay as far out as it
   * was before the drag: `before` says where that was.
   */
  #stayNear(before) {
    const { ground } = this.scene(), { camera } = this, now = this.#seen(this.#centre());
    if (now && before) {
      const x = Math.max(0.96, Math.abs(before.x)), y = Math.max(0.92, Math.abs(before.y));
      const over = new Vector3((now.x - Math.min(x, Math.max(-x, now.x))) * now.w, (now.y - Math.min(y, Math.max(-y, now.y))) * now.h, 0);
      if (over.x || over.y) this.#shift(over.applyQuaternion(camera.quaternion));
    }
    if (camera.position.y < ground + LOWEST) this.#shift(new Vector3(0, ground + LOWEST - camera.position.y, 0));
  }

  // -------------------------------------------------------------- keys

  #press(e) {
    if (e.ctrlKey || e.altKey || e.metaKey) { this.#letGo(); return; } // a shortcut of the browser. On a Mac, keys let go during one are not reported
    this.#follow(performance.now());
    this.fast = e.shiftKey;
    if (e.code === 'Tab') this.tabbed = true;
    if (e.defaultPrevented || typing(e.target) || !this.scene().box || this.paused) return; // no box: no train has been picked yet
    if (e.code === 'KeyC' || e.code === 'KeyH' || e.code === 'KeyJ' || (e.code === 'Space' && !this.#presses(e))) {
      e.preventDefault(); // Space would scroll the page or press the button that was clicked last
      if (e.repeat) return;
      if (e.code === 'KeyC') this.setFirstPerson(!this.firstPerson);
      else if (e.code === 'KeyH') this.onHorn();
      else if (e.code === 'KeyJ') this.onAgain();
      else this.onDoors();
      return;
    }
    if (!KEYS[e.code]) return;
    e.preventDefault(); // some browsers start a search in the page
    if (e.repeat) return;
    this.onStart();
    this.held.add(e.code);
  }

  #release(e) {
    this.#follow(performance.now());
    this.fast = e.shiftKey;
    this.held.delete(e.code);
    if (e.code === 'Space' && !typing(e.target) && !this.#presses(e)) e.preventDefault(); // some browsers press a button only now
  }

  /** Whether Space belongs to a button: one that was reached with the keyboard, not one that still has the focus from a click. */
  #presses(e) { return this.tabbed && !!e.target?.closest?.('button'); }

  /** Whether the visitor is moving the view at this moment, or holds it: with a button, fingers, keys, the thumb stick or the wheel. */
  get busy() { return !!this.drag || !!this.hand || this.fingers.size > 0 || this.held.size > 0 || this.stick.some(Boolean) || performance.now() - this.wheeled < ROLLS; }

  /** What a right drag does: look round from where the camera is, or turn round the train. The picture stays as it is. */
  setFirstPerson(on) {
    if (on === this.firstPerson) return;
    this.firstPerson = on;
    if (this.drag && !this.drag.spot) Object.assign(this.drag, this.#pivot());
  }

  /** The view cube is being dragged: the view turns as with the right button, by angles in radians. */
  turnStart() {
    if (!this.scene().box || this.paused) return;
    this.onStart();
    this.hand = this.#pivot();
  }

  turnBy(across, down) {
    if (!this.hand) return;
    this.#turn(this.hand.centre, across, down);
    this.onChange();
  }

  turnEnd() { this.hand = null; }

  /** Where along the train the view is. */
  get along() { return this.#centre().x; }

  /** Leans the thumb stick: how far forwards and to the right, together at most 1. */
  lean(ahead, right) {
    this.#follow(performance.now());
    if (!this.scene().box || this.paused) return;
    if (ahead || right) this.onStart();
    this.stick = [ahead, right];
  }

  /** Stops the keys and the thumb stick while something else lies over the picture. */
  pause(on) {
    this.#letGo();
    this.paused = on;
  }

  #letGo() {
    this.held.clear();
    this.stick = [0, 0];
    this.fast = false;
  }

  /** Called for each picture. still: something else is moving the camera just now, so the keys wait. */
  step(now, still) {
    if (still) this.clock = Math.max(this.clock, now);
    else this.#follow(now);
  }

  /** Moves the camera for the time since the last call. It goes by the clock, so the speed is the same at any number of pictures a second. */
  #follow(now) {
    const time = Math.min(0.25, (now - this.clock) / 1000);
    if (time <= 0) return;
    this.clock = now;
    const { box, ground, farthest } = this.scene(), { camera } = this, eye = camera.position;
    const way = [...this.stick, 0];
    for (const k of this.held) KEYS[k].forEach((v, i) => { way[i] += v; });
    const pull = Math.hypot(...way); // a key counts as 1, and the stick by how far it is pushed
    if (!pull || !box) return;
    const pace = Math.min(PACE.most, Math.max(PACE.least, PACE.share * box.distanceToPoint(eye))) * (this.fast ? FAST : 1);
    const from = eye.clone();
    const axes = [camera.getWorldDirection(new Vector3()), new Vector3(1, 0, 0).applyQuaternion(camera.quaternion), UP];
    axes.forEach((axis, i) => {
      if (!way[i]) return;
      const to = eye.clone().addScaledVector(axis, (way[i] * pace * time) / Math.max(1, pull));
      if (to.y < ground + LOWEST) to.y = Math.max(ground + LOWEST, Math.min(eye.y, to.y)); // along the baseboard, not through it
      const far = box.distanceToPoint(to);
      if (far > farthest && far > box.distanceToPoint(eye)) return;
      this.#shift(to.sub(eye));
    });
    const by = eye.clone().sub(from);
    if (!by.lengthSq()) return;
    // A drag goes on from the new place
    if (this.drag?.spot) this.drag.spot.add(by);
    else if (this.drag) Object.assign(this.drag, this.#pivot());
    if (this.hand) this.hand = this.#pivot();
    this.onChange();
  }

  // -------------------------------------------------------------- pointers

  #down(e) {
    if (!this.scene().box) return;
    e.preventDefault();
    this.canvas.focus?.({ preventScroll: true });
    if (e.pointerType === 'touch') {
      this.canvas.setPointerCapture(e.pointerId);
      this.#touched(e, !this.fingers.size);
      this.fingers.set(e.pointerId, { clientX: e.clientX, clientY: e.clientY });
      this.onStart();
      this.#hold();
      return;
    }
    if (e.button === 1) { this.drag = null; this.onReset(); return; }
    if (e.button !== 0 && e.button !== 2) return;
    this.#touched(e, e.button === 0);
    this.onStart();
    this.canvas.setPointerCapture(e.pointerId);
    this.drag = e.button === 0
      ? { button: 1, spot: this.#spot(e) }
      : { button: 2, ...this.#grip(e) };
    this.canvas.style.cursor = e.button === 0 ? 'grabbing' : 'move';
  }

  /** A press that may become a tap: only the left button or a single finger can. */
  #touched(e, can) {
    this.press = can ? { x: e.clientX, y: e.clientY, at: performance.now(), type: e.pointerType } : null;
    if (!can) this.tap = null;
  }

  /** The end of a press: two taps in the same place go back to the opening view. */
  #tapped(e) {
    const now = performance.now(), p = this.press, last = this.tap;
    this.press = this.tap = null;
    if (!p || e.type !== 'pointerup' || now - p.at > TAP.time) return;
    if (last && now - last.at < TAP.again && Math.hypot(p.x - last.x, p.y - last.y) < TAP.apart) this.onReset();
    else this.tap = { x: p.x, y: p.y, at: now };
  }

  #grip(p) {
    return { ...this.#pivot(), x: p.clientX, y: p.clientY };
  }

  /**
   * What the view turns round, and how fast: the camera itself in first person, or else the train. Where the train is out of the
   * picture, or only its far end is in the middle of it, the turn goes round a point straight ahead, about as far off as the train.
   */
  #pivot() {
    const eye = this.camera.position;
    if (this.firstPerson) return { centre: eye.clone(), angle: this.#ball() };
    const centre = this.#centre(), seen = this.#seen(centre), away = this.scene().box.distanceToPoint(eye);
    const good = seen && Math.abs(seen.x) <= 1 && Math.abs(seen.y) <= 1 && eye.distanceTo(centre) <= Math.max(40, 4 * away);
    if (!good) centre.copy(eye).addScaledVector(this.camera.getWorldDirection(new Vector3()), Math.max(5, away));
    return { centre, angle: this.#gearing(centre) };
  }

  /** The fingers changed: take hold afresh with those that are down. */
  #hold() {
    const f = [...this.fingers.values()];
    if (f.length === 1) this.drag = this.#grip(f[0]);
    else if (f.length >= 2) this.drag = { spot: this.#spot(this.#between(f)), apart: this.#apart(f) };
    else this.drag = null;
  }

  #between([a, b]) { return { clientX: (a.clientX + b.clientX) / 2, clientY: (a.clientY + b.clientY) / 2 }; }
  #apart([a, b]) { return Math.max(10, Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY)); }

  #move(e) {
    const { drag, press: p } = this;
    if (p && Math.hypot(e.clientX - p.x, e.clientY - p.y) > (p.type === 'touch' ? TAP.touch : TAP.mouse)) this.press = this.tap = null; // a drag
    if (!drag) return;
    if (e.pointerType === 'touch') {
      if (!this.fingers.has(e.pointerId)) return;
      this.fingers.set(e.pointerId, { clientX: e.clientX, clientY: e.clientY });
      if (this.fingers.size >= 2) {
        const f = [...this.fingers.values()], apart = this.#apart(f);
        this.#zoom(drag.spot, drag.apart / apart);
        drag.apart = apart;
        this.#carry(drag.spot, this.#between(f));
        this.onChange();
        return;
      }
    } else if (!(e.buttons & drag.button)) { // the button was let go where the page could not see it
      this.#up(e);
      return;
    }
    if (drag.spot) {
      this.#carry(drag.spot, e);
    } else {
      this.#turn(drag.centre, (e.clientX - drag.x) * drag.angle, (e.clientY - drag.y) * drag.angle);
      drag.x = e.clientX;
      drag.y = e.clientY;
    }
    this.onChange();
  }

  #up(e) {
    if (e.pointerType === 'touch') {
      if (!this.fingers.delete(e.pointerId)) return;
      this.#hold();
      this.#tapped(e);
      return;
    }
    if (this.drag?.button === 2) this.turned = performance.now();
    const pressed = !!this.drag;
    this.drag = null;
    this.canvas.style.cursor = '';
    if (pressed) this.#tapped(e); // not again when the pointer's capture ends
  }

  #wheel(e) {
    e.preventDefault();
    if (!this.scene().box) return;
    // With Shift held, many browsers report a turn of the wheel as sideways scrolling
    let turn = e.deltaY || (e.shiftKey ? e.deltaX : 0);
    if (!turn) return;
    if (e.deltaMode === 1) turn *= 100 / 3; // lines
    else if (e.deltaMode === 2) turn *= 100; // pages
    let notches = turn / 100;
    if (e.ctrlKey) notches *= 10; // two fingers on a touchpad arrive as a wheel with Ctrl
    if (e.shiftKey) notches *= FAST;
    this.wheeled = performance.now();
    this.onStart();
    const before = this.#seen(this.#centre());
    this.#zoom(this.#spot(e), STEP ** -notches);
    this.#stayNear(before);
    this.onChange();
  }
}
