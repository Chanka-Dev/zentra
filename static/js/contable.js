(function ($) {
  "use strict";
  window.Contable = window.Contable || {};

  const TIPOS_ALERTA = new Set(["success", "danger", "warning", "info", "primary", "secondary"]);

  const csrf = function () {
    return $('meta[name="csrf-token"]').attr("content") || "";
  };

  // Llamada AJAX con CSRF y manejo uniforme de errores. Devuelve la promesa de jQuery.
  Contable.ajax = function (opciones) {
    const base = {
      method: "GET",
      dataType: "json",
      headers: { "X-CSRFToken": csrf() },
    };
    return $.ajax($.extend(true, base, opciones)).fail(Contable.errorAjax);
  };

  // Envía un objeto serializado como JSON (POST por defecto).
  Contable.enviarJSON = function (url, datos, metodo) {
    return Contable.ajax({
      url: url,
      method: metodo || "POST",
      contentType: "application/json",
      data: JSON.stringify(datos),
    });
  };

  // Muestra alertas Bootstrap en #contable-alertas usando construcción segura del DOM.
  Contable.mensaje = function (tipo, texto) {
    const tipoSeguro = TIPOS_ALERTA.has(tipo) ? tipo : "info";
    const $alerta = $("<div/>", {
      class: "alert alert-" + tipoSeguro + " alert-dismissible fade show",
      role: "alert",
    }).text(texto);

    const $cerrar = $("<button/>", {
      type: "button",
      class: "btn-close",
      "data-bs-dismiss": "alert",
      "aria-label": "Cerrar",
    });

    $alerta.append($cerrar);
    $("#contable-alertas").append($alerta);
  };

  Contable.errorAjax = function (xhr) {
    const respuesta = xhr.responseJSON || {};
    Contable.mensaje("danger", respuesta.mensaje || "Ocurrió un error. Intenta de nuevo.");
  };

  // Formato de moneda en español de Bolivia (1.234,56).
  Contable.moneda = function (valor) {
    return new Intl.NumberFormat("es-BO", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(Number(valor));
  };

  // Inicializa DataTables 2 del lado del servidor con configuración común.
  Contable.tabla = function (selector, url, columnas, extra) {
    return new DataTable(
      selector,
      $.extend(
        true,
        {
          serverSide: true,
          processing: true,
          ajax: { url: url, type: "GET" },
          columns: columnas,
          language: { url: "/static/vendor/datatables/es-ES.json" },
          pageLength: 10,
        },
        extra || {}
      )
    );
  };
})(jQuery);
