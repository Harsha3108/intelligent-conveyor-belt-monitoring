/**
 * app.js - Shared UI utilities (clock, formatting, status helpers)
 */

(function () {
  function updateClock() {
    const el = document.getElementById('footerClock');
    if (el) {
      el.textContent = new Date().toLocaleTimeString();
    }
  }

  updateClock();
  setInterval(updateClock, 1000);
})();
