// drag.js - pick up a seat on the felt (you or a bot) with a mouse or a finger and drop it on another spot.

const START = 6;       // pixels to move before a press becomes a drag, so clicks still work
const REACH = 90;      // how close to a spot a drop has to be, in the felt's own units

/** Let the "you" and "bot" spots of a layout be dragged. onMove(from, to) gets seat numbers, starting at 1. */
export function makeDraggable(svg, onMove) {
  let press = null, dragged = false;
  const spots = () => [...svg.querySelectorAll(".spot")];
  const centre = (spot) => spot.transform.baseVal[0].matrix;

  function point(e) {
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.getScreenCTM().inverse());
    return [p.x, p.y];
  }

  /** The spot under (or nearest to) a point: its index, or -1 when none is close. */
  function nearest([x, y]) {
    const away = spots().map((s) => Math.hypot(centre(s).e - x, centre(s).f - y));
    const best = away.indexOf(Math.min(...away));
    return away[best] <= REACH ? best : -1;
  }

  function stop() {
    press?.ghost?.remove();
    press = null;
    svg.classList.remove("layout--dragging");
    spots().forEach((s) => s.classList.remove("spot--lifted", "spot--target"));
  }

  svg.addEventListener("pointerdown", (e) => {
    dragged = false;
    const spot = e.target.closest(".spot--you, .spot--bot");
    if (!spot || e.button !== 0 || !e.isPrimary) return;
    press = { id: e.pointerId, from: spots().indexOf(spot), x: e.clientX, y: e.clientY, ghost: null };
  });

  svg.addEventListener("pointermove", (e) => {
    if (press?.id !== e.pointerId) return;
    if (!press.ghost) {
      if (Math.hypot(e.clientX - press.x, e.clientY - press.y) < START) return;
      press.ghost = spots()[press.from].cloneNode(true);
      press.ghost.setAttribute("class", `${press.ghost.getAttribute("class")} spot--ghost`.replace(/^spot /, ""));   // not a spot itself
      for (const name of ["role", "tabindex", "aria-label", "aria-pressed"]) press.ghost.removeAttribute(name);
      press.ghost.setAttribute("aria-hidden", "true");
      svg.append(press.ghost);
      svg.setPointerCapture(e.pointerId);
      svg.classList.add("layout--dragging");
      dragged = true;
    }
    const at = point(e), target = nearest(at);
    press.ghost.setAttribute("transform", `translate(${at[0].toFixed(1)} ${at[1].toFixed(1)})`);
    spots().forEach((s, i) => {                       // every move, because the spots may have been redrawn meanwhile
      s.classList.toggle("spot--lifted", i === press.from);
      s.classList.toggle("spot--target", i === target && i !== press.from);
    });
  });

  svg.addEventListener("pointerup", (e) => {
    if (press?.id !== e.pointerId) return;
    const { from, ghost } = press, to = ghost ? nearest(point(e)) : -1;
    stop();
    if (to >= 0 && to !== from) onMove(from + 1, to + 1);
  });
  svg.addEventListener("pointercancel", stop);
  // a finger on a seat drags it instead of scrolling the page (touch-action in CSS does not work on shapes inside an <svg>)
  svg.addEventListener("touchmove", (e) => { if (press && e.cancelable) e.preventDefault(); }, { passive: false });
  svg.addEventListener("click", (e) => { if (dragged) { e.stopPropagation(); dragged = false; } }, true);   // the end of a drag is not a click
}
