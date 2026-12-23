// The joystick and fire button under the screen, for phones and tablets.
// style.css shows it only where the main pointer is a finger. It presses the
// same keys the emulator listens for (arrows and Space) on the screen element.
//   AstronPad.mount(screenElement, padElement)
(() => {
  const CODES = { ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40, " ": 32 };
  function mount(screen, pad) {
    const stick = pad.querySelector(".pad-stick"), fire = pad.querySelector(".pad-fire");
    function send(type, key) {
      const e = new KeyboardEvent(type, { key, bubbles: true, cancelable: true });
      Object.defineProperty(e, "keyCode", { get: () => CODES[key] });   // the emulator reads keyCode
      screen.dispatchEvent(e);
    }
    let held = null, finger = null;
    function lean(key) {
      if (key === held) return;
      if (held) send("keyup", held);
      held = key;
      if (held) send("keydown", held);
      stick.dataset.lean = held || "";
    }
    function follow(e) {
      const r = stick.getBoundingClientRect();
      const x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
      if (Math.hypot(x, y) < r.width * 0.12) lean(null);
      else if (Math.abs(x) > Math.abs(y)) lean(x < 0 ? "ArrowLeft" : "ArrowRight");
      else lean(y < 0 ? "ArrowUp" : "ArrowDown");
    }
    stick.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (finger !== null) return;
      finger = e.pointerId;
      stick.setPointerCapture(finger);
      follow(e);
    });
    stick.addEventListener("pointermove", (e) => { if (e.pointerId === finger) follow(e); });
    const centre = (e) => { if (e.pointerId === finger) { finger = null; lean(null); } };
    ["pointerup", "pointercancel", "lostpointercapture"].forEach((t) => stick.addEventListener(t, centre));

    let firing = null;
    fire.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      if (firing !== null) return;
      firing = e.pointerId;
      fire.setPointerCapture(firing);
      fire.classList.add("down");
      send("keydown", " ");
    });
    const letGo = (e) => {
      if (e.pointerId !== firing) return;
      firing = null;
      fire.classList.remove("down");
      send("keyup", " ");
    };
    ["pointerup", "pointercancel", "lostpointercapture"].forEach((t) => fire.addEventListener(t, letGo));
    pad.addEventListener("contextmenu", (e) => e.preventDefault());
  }
  window.AstronPad = { mount };
})();
