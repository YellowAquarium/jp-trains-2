// Moving the view with the mouse or the fingers. Everything follows the pointer directly: no smoothing, no drift after letting go.
//
//   left button, drag        move: the spot that was taken hold of stays under the cursor
//   right button, drag       turn round the train
//   middle button            back to the opening view
//   wheel                    zoom towards the cursor; three times as fast with Shift
//   one finger               turn
//   two fingers              move and zoom: the spot between the fingers stays between them
import { Plane, Quaternion, Raycaster, Spherical, Vector2, Vector3, Matrix4 } from 'three';

const CLOSEST = 0.9; // metres between the camera and what it looks at
const STEP = 0.95; // what one notch of the wheel leaves of the distance
const FAST = 3; // Shift: as many notches at once
const UP = new Vector3(0, 1, 0);

export class Controls {
  /**
   * scene() gives what is on show: {box, solid, ground, farthest}: the train's box, the objects that can be taken hold of,
   * the height of the baseboard and the longest distance from the train.
   */
  constructor(camera, canvas, { scene, onChange, onStart, onReset }) {
    Object.assign(this, { camera, canvas, scene, onChange, onStart, onReset });
    this.target = new Vector3(); // the point straight ahead that the view was set up with; it moves along with the camera
    this.fingers = new Map();
    this.drag = null;
    this.ray = new Raycaster();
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
    return hit ? hit.point.clone() : this.#onSheet(p, this.#centre());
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
    const { box } = this.scene(), o = this.camera.position, d = this.camera.getWorldDirection(new Vector3());
    const y = Math.max(0, box.min.y) + (Math.min(4, box.max.y) - Math.max(0, box.min.y)) / 2;
    const w = new Vector3(-o.x, y - o.y, -o.z), slope = d.x, bend = 1 - slope * slope;
    const x = bend < 1e-6 ? box.min.x : (slope * w.dot(d) - w.x) / bend;
    return new Vector3(Math.min(box.max.x, Math.max(box.min.x, x)), y, 0);
  }

  /**
   * How far the view turns for each pixel, in radians. As if the train sat in a clear ball that just fits the picture: the near
   * side of the ball goes along with the pointer. Where the train's nearest part sticks out of that ball and would run ahead of
   * the pointer, as on a long consist, the turn is slower, so that this part goes along with the pointer instead.
   */
  #gearing(centre) {
    const { camera } = this, { box } = this.scene();
    const r = this.canvas.getBoundingClientRect(), ball = Math.min(r.width, r.height) / 2;
    const depth = r.height / 2 / Math.tan((camera.fov * Math.PI) / 360); // of the picture, in pixels
    const angle = (1 - ball / depth) / ball, step = 1e-3;
    camera.updateMatrixWorld();
    const eye = camera.position, near = new Vector3(Math.min(box.max.x, Math.max(box.min.x, eye.x)), centre.y, 0);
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
    this.#shift(spot.clone().sub(this.#onSheet(p, spot)));
    this.#stayNear();
  }

  /** Turns the view by angles, round a point that keeps its place in the picture. */
  #turn(centre, across, down) {
    const { camera } = this, { ground } = this.scene();
    const back = new Vector3(0, 0, 1).applyQuaternion(camera.quaternion);
    const from = new Spherical().setFromVector3(back);
    const facing = (phi, theta) => new Quaternion().setFromRotationMatrix(new Matrix4().lookAt(new Vector3().setFromSpherical(new Spherical(1, phi, theta)), new Vector3(), UP));
    const before = facing(from.phi, from.theta).invert();
    const theta = from.theta - across;
    for (const phi of [Math.min(Math.PI / 2, Math.max(0.03, from.phi - down)), from.phi]) {
      const by = facing(phi, theta).multiply(before);
      const eye = camera.position.clone().sub(centre).applyQuaternion(by).add(centre);
      if (eye.y < ground + 0.25 && eye.y < camera.position.y) continue; // not below the baseboard: then only sideways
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
    if (left > 1 && box.distanceToPoint(to) > farthest) return;
    if (to.y < ground + 0.25) return;
    eye.copy(to);
    this.target.sub(spot).multiplyScalar(left).add(spot);
  }

  /** The train cannot be dragged out of the picture altogether. */
  #stayNear() {
    const { box, ground } = this.scene(), { camera } = this;
    camera.updateMatrixWorld();
    const c = this.#centre(), v = c.clone().applyMatrix4(camera.matrixWorldInverse);
    if (v.z < 0) {
      const h = Math.tan((camera.fov * Math.PI) / 360) * -v.z, w = h * camera.aspect;
      const x = v.x - Math.min(w * 0.96, Math.max(-w * 0.96, v.x)), y = v.y - Math.min(h * 0.92, Math.max(-h * 0.92, v.y));
      if (x || y) this.#shift(new Vector3(x, y, 0).applyQuaternion(camera.quaternion));
    }
    if (camera.position.y < ground + 0.25) this.#shift(new Vector3(0, ground + 0.25 - camera.position.y, 0));
  }

  // -------------------------------------------------------------- pointers

  #down(e) {
    if (!this.scene().box) return;
    e.preventDefault();
    this.canvas.focus?.({ preventScroll: true });
    if (e.pointerType === 'touch') {
      this.canvas.setPointerCapture(e.pointerId);
      this.fingers.set(e.pointerId, { clientX: e.clientX, clientY: e.clientY });
      this.onStart();
      this.#hold();
      return;
    }
    if (e.button === 1) { this.drag = null; this.onReset(); return; }
    if (e.button !== 0 && e.button !== 2) return;
    this.onStart();
    this.canvas.setPointerCapture(e.pointerId);
    this.drag = e.button === 0
      ? { button: 1, spot: this.#spot(e) }
      : { button: 2, ...this.#grip(e) };
    this.canvas.style.cursor = e.button === 0 ? 'grabbing' : 'move';
  }

  #grip(p) {
    const centre = this.#centre();
    return { centre, angle: this.#gearing(centre), x: p.clientX, y: p.clientY };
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
    const { drag } = this;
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
      if (this.fingers.delete(e.pointerId)) this.#hold();
      return;
    }
    if (this.drag?.button === 2) this.turned = performance.now();
    this.drag = null;
    this.canvas.style.cursor = '';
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
    this.onStart();
    this.#zoom(this.#spot(e), STEP ** -notches);
    this.#stayNear();
    this.onChange();
  }
}
