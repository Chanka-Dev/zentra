// Acciones de las páginas de error (404 y 500).
// Sin JavaScript en línea: la CSP solo permite scripts propios (script-src 'self').
(function () {
  "use strict";

  document.addEventListener("click", function (evento) {
    var objetivo = evento.target.closest("[data-history-back], [data-reload]");
    if (!objetivo) {
      return;
    }

    if (objetivo.hasAttribute("data-reload")) {
      window.location.reload();
    } else if (window.history.length > 1) {
      window.history.back();
    } else {
      window.location.assign(objetivo.getAttribute("data-home") || "./");
    }
  });
})();
