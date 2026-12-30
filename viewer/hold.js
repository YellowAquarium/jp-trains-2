// Moving a drawing about under the mouse or the fingers, for the route map and the blueprints: the wheel zooms towards the cursor, a drag moves it, two
// fingers do both, and a double click or double tap goes back to the first view.
const STEP = 0.0016; // how much of a zoom one pixel of the wheel is

/**
 * `svg` hears the mouse and has the class "held" during a drag. `spot` gives the place of an event in the units of the drawing's view. `change` zooms by a
 * factor round a place and then moves everything by [dx, dy]; `first` goes back to the first view.
 */
export function hold(svg, spot, change, first) {
  const fingers = new Map();
  let tapped = 0;
  svg.addEventListener('wheel', (e) => {
    e.preventDefault();
    change(Math.exp(Math.max(-240, Math.min(240, e.deltaY * [1, 34, 300][e.deltaMode])) * STEP), spot(e));
  }, { passive: false });
  svg.addEventListener('pointerdown', (e) => {
    if (e.button) return;
    fingers.set(e.pointerId, spot(e));
    svg.setPointerCapture(e.pointerId);
    svg.classList.add('held');
  });
  svg.addEventListener('pointermove', (e) => {
    const before = fingers.get(e.pointerId);
    if (!before) return;
    const now = spot(e);
    if (fingers.size > 1) {
      const other = [...fingers].find(([id]) => id !== e.pointerId)[1], apart = (p) => Math.max(8, Math.hypot(p[0] - other[0], p[1] - other[1]));
      change(apart(before) / apart(now), [(before[0] + other[0]) / 2, (before[1] + other[1]) / 2], [(now[0] - before[0]) / 2, (now[1] - before[1]) / 2]);
    } else change(1, now, [now[0] - before[0], now[1] - before[1]]);
    fingers.set(e.pointerId, now);
  });
  const release = (e) => { fingers.delete(e.pointerId); if (!fingers.size) svg.classList.remove('held'); };
  svg.addEventListener('pointerup', release);
  svg.addEventListener('pointercancel', release);
  svg.addEventListener('click', (e) => { // twice in a row
    if (e.timeStamp - tapped < 350) { first(); tapped = 0; } else tapped = e.timeStamp;
  });
}
