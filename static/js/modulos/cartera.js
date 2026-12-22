(function ($) {
  "use strict";

  function escaparHtml(valor) {
    return String(valor == null ? "" : valor)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function construirUrl(plantilla, id) {
    return plantilla.replace("/0/", "/" + id + "/");
  }

  $(function () {
    const $tablaEl = $("#tabla-cartera");
    if (!$tablaEl.length) {
      return;
    }

    const puedeEscribir = $tablaEl.data("puede-escribir") === 1;
    const hoyIso = $tablaEl.data("hoy");
    const modalCuenta = new bootstrap.Modal(document.getElementById("modal-cuenta"));
    const modalMov = new bootstrap.Modal(document.getElementById("modal-movimiento"));
    const modalDetalle = new bootstrap.Modal(document.getElementById("modal-detalle-cuenta"));

    const $formCuenta = $("#form-cuenta");
    const $formMov = $("#form-movimiento");

    function badgeEstado(fila) {
      if (fila.estado === "pagada") {
        return '<span class="badge bg-success-subtle text-success border border-success-subtle">Pagada</span>';
      }
      if (fila.estado === "anulada") {
        return '<span class="badge bg-secondary-subtle text-secondary border border-secondary-subtle">Anulada</span>';
      }
      if (fila.es_vencida) {
        return '<span class="badge bg-danger-subtle text-danger border border-danger-subtle">Vencida</span>';
      }
      if (fila.estado === "parcial") {
        return '<span class="badge bg-warning-subtle text-warning-emphasis border border-warning-subtle">Parcial</span>';
      }
      return '<span class="badge bg-info-subtle text-info-emphasis border border-info-subtle">Pendiente</span>';
    }

    function renderAcciones(fila) {
      const botones = [
        '<button type="button" class="btn btn-sm btn-outline-secondary btn-ver-cuenta">Ver</button>',
      ];
      if (puedeEscribir && (fila.estado === "pendiente" || fila.estado === "parcial")) {
        const label = fila.tipo === "por_cobrar" ? "Cobrar" : "Pagar";
        botones.push('<button type="button" class="btn btn-sm btn-outline-success btn-mov-cuenta">' + label + "</button>");
      }
      if (puedeEscribir && fila.estado === "pendiente" && Number(fila.monto_pagado) === 0) {
        botones.push('<button type="button" class="btn btn-sm btn-outline-danger btn-anular-cuenta">Anular</button>');
      }
      return '<div class="d-inline-flex gap-1">' + botones.join("") + "</div>";
    }

    const tabla = window.Contable.tabla(
      "#tabla-cartera",
      $tablaEl.data("url-datos"),
      [
        { data: "numero_documento", render: function (d) { return '<span class="font-monospace">' + escaparHtml(d) + "</span>"; } },
        {
          data: "tipo",
          render: function (d) {
            return d === "por_cobrar"
              ? '<span class="badge bg-primary-subtle text-primary border border-primary-subtle">Por cobrar</span>'
              : '<span class="badge bg-danger-subtle text-danger border border-danger-subtle">Por pagar</span>';
          },
        },
        { data: "tercero_nombre", render: escaparHtml },
        { data: "fecha_vencimiento", render: escaparHtml },
        { data: "monto_total", className: "text-end font-monospace", render: window.Contable.moneda },
        { data: "saldo_pendiente", className: "text-end font-monospace fw-semibold", render: window.Contable.moneda },
        { data: null, render: badgeEstado },
        { data: null, orderable: false, className: "text-end", render: renderAcciones },
      ],
      {
        mostrarBuscador: true,
        filtros: {
          "#filtro-tipo-cartera": "tipo",
          "#filtro-estado-cartera": "estado",
        },
      }
    );

    tabla.on("xhr", function (_ev, _settings, json) {
      if (json && json.resumen) {
        $("#kpi-por-cobrar").html(window.Contable.moneda(json.resumen.por_cobrar));
        $("#kpi-por-pagar").html(window.Contable.moneda(json.resumen.por_pagar));
        $("#kpi-vencidas").text(String(json.resumen.vencidas));
        $("#kpi-movilizado").html(window.Contable.moneda(json.resumen.movilizado));
      }
    });

    $("#btn-limpiar-filtros-cartera").on("click", function () {
      $("#filtro-tipo-cartera").val("");
      $("#filtro-estado-cartera").val("");
      tabla.ajax.reload();
    });

    function sincronizarTipoSelect() {
      const esCobrar = $("#cuenta-tipo").val() === "por_cobrar";
      $("#grupo-select-cliente").toggleClass("d-none", !esCobrar);
      $("#grupo-select-proveedor").toggleClass("d-none", esCobrar);
    }

    $("#cuenta-tipo").on("change", sincronizarTipoSelect);

    function cargarOpcionesTerceros() {
      return window.Contable.ajax({ url: $tablaEl.data("url-opciones") }).done(function (resp) {
        const $cli = $("#cuenta-cliente-id").empty().append('<option value="">Selecciona un cliente...</option>');
        (resp.data.clientes || []).forEach(function (c) {
          $cli.append($("<option/>", { value: c.id, text: c.codigo + " - " + c.nombre }));
        });
        const $prov = $("#cuenta-proveedor-id").empty().append('<option value="">Selecciona un proveedor...</option>');
        (resp.data.proveedores || []).forEach(function (p) {
          $prov.append($("<option/>", { value: p.id, text: p.codigo + " - " + p.nombre }));
        });
      });
    }

    function limpiarErrores($f) {
      $f.find(".is-invalid").removeClass("is-invalid");
      $f.find(".invalid-feedback").text("");
    }

    function mostrarErrores($f, errores) {
      $.each(errores || {}, function (campo, msgs) {
        const $input = $f.find('[name="' + campo + '"]');
        const $fb = $f.find('[data-error-for="' + campo + '"]');
        const texto = Array.isArray(msgs) ? msgs.join(" ") : String(msgs);
        if ($input.length) {
          $input.addClass("is-invalid");
        }
        if ($fb.length) {
          $fb.text(texto);
        }
      });
    }

    $("#btn-nueva-cuenta").on("click", function () {
      limpiarErrores($formCuenta);
      $formCuenta[0].reset();
      $("#cuenta-fecha-emision").val(hoyIso);
      $("#cuenta-fecha-vencimiento").val(hoyIso);
      sincronizarTipoSelect();
      cargarOpcionesTerceros().done(function () {
        modalCuenta.show();
      });
    });

    $formCuenta.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErrores($formCuenta);
      const tipo = $("#cuenta-tipo").val();
      const datos = {
        tipo: tipo,
        numero_documento: $.trim($("#cuenta-numero-documento").val()),
        cliente_id: tipo === "por_cobrar" ? $("#cuenta-cliente-id").val() : "",
        proveedor_id: tipo === "por_pagar" ? $("#cuenta-proveedor-id").val() : "",
        fecha_emision: $("#cuenta-fecha-emision").val(),
        fecha_vencimiento: $("#cuenta-fecha-vencimiento").val(),
        monto_total: $("#cuenta-monto-total").val(),
        descripcion: $.trim($("#cuenta-descripcion").val()),
      };
      window.Contable.enviarJSON($tablaEl.data("url-crear"), datos, "POST", {
        omitirAlertaValidacion: true,
        boton: $("#btn-guardar-cuenta")[0],
      })
        .done(function (resp) {
          modalCuenta.hide();
          window.Contable.toast("success", resp.mensaje);
          tabla.ajax.reload(null, false);
        })
        .fail(function (xhr) {
          if ([400, 422].includes(xhr.status)) {
            const respuesta = xhr.responseJSON || {};
            if (Object.keys(respuesta.errores || {}).length > 0) {
              mostrarErrores($formCuenta, respuesta.errores);
            } else {
              window.Contable.mensaje("danger", respuesta.mensaje || "Revisa los datos ingresados.");
            }
          }
        });
    });

    $("#tabla-cartera tbody").on("click", ".btn-mov-cuenta", function () {
      const fila = tabla.row($(this).closest("tr")).data();
      if (!fila) {
        return;
      }
      limpiarErrores($formMov);
      $formMov[0].reset();
      $("#mov-cuenta-id").val(fila.id);
      $("#mov-fecha").val(hoyIso);
      $("#mov-monto").val(fila.saldo_pendiente);
      $("#modal-movimiento-titulo").text(
        fila.tipo === "por_cobrar" ? "Registrar cobro" : "Registrar pago"
      );
      $("#mov-resumen-cuenta").empty().append(
        $("<div/>").text(fila.numero_documento + " · " + fila.tercero_nombre),
        $("<div/>", { class: "fw-semibold mt-1" }).html(
          "Saldo pendiente: " + window.Contable.moneda(fila.saldo_pendiente)
        )
      );
      modalMov.show();
    });

    $formMov.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErrores($formMov);
      const id = $("#mov-cuenta-id").val();
      const url = construirUrl($tablaEl.data("url-movimiento-plantilla"), id);
      const datos = {
        fecha: $("#mov-fecha").val(),
        monto: $("#mov-monto").val(),
        metodo_pago: $("#mov-metodo").val(),
        referencia: $.trim($("#mov-referencia").val()),
        observacion: $.trim($("#mov-observacion").val()),
      };
      window.Contable.enviarJSON(url, datos, "POST", {
        omitirAlertaValidacion: true,
        boton: $("#btn-guardar-movimiento")[0],
      })
        .done(function (resp) {
          modalMov.hide();
          window.Contable.toast("success", resp.mensaje);
          tabla.ajax.reload(null, false);
        })
        .fail(function (xhr) {
          if ([400, 422].includes(xhr.status)) {
            const respuesta = xhr.responseJSON || {};
            if (Object.keys(respuesta.errores || {}).length > 0) {
              mostrarErrores($formMov, respuesta.errores);
            } else {
              window.Contable.mensaje("danger", respuesta.mensaje || "No se pudo registrar el movimiento.");
            }
          }
        });
    });

    $("#tabla-cartera tbody").on("click", ".btn-ver-cuenta", function () {
      const fila = tabla.row($(this).closest("tr")).data();
      if (!fila) {
        return;
      }
      const url = construirUrl($tablaEl.data("url-detalle-plantilla"), fila.id);
      window.Contable.ajax({ url: url }).done(function (resp) {
        const d = resp.data;
        $("#modal-detalle-titulo").text("Cuenta " + d.numero_documento);
        $("#detalle-cuenta-resumen").empty().append(
          $("<div/>", { class: "fw-semibold" }).text(d.tipo_display + " · " + d.tercero_nombre),
          $("<div/>", { class: "small text-muted mb-2" }).text(d.descripcion),
          $("<div/>", { class: "d-flex flex-wrap gap-3 small" }).append(
            $("<span/>").html("Total: <strong>" + window.Contable.moneda(d.monto_total) + "</strong>"),
            $("<span/>").html("Pagado: <strong>" + window.Contable.moneda(d.monto_pagado) + "</strong>"),
            $("<span/>").html("Saldo: <strong>" + window.Contable.moneda(d.saldo_pendiente) + "</strong>")
          )
        );
        const $tbody = $("#detalle-cuenta-movimientos").empty();
        if (!d.movimientos || d.movimientos.length === 0) {
          $tbody.append('<tr><td colspan="6" class="text-center text-muted py-3">Sin cobros ni pagos registrados.</td></tr>');
        } else {
          d.movimientos.forEach(function (m) {
            $tbody.append(
              $("<tr/>").append(
                $("<td/>").text(m.fecha),
                $("<td/>").text(m.metodo_pago_display),
                $("<td/>").text(m.referencia || "—"),
                $("<td/>", { class: "font-monospace small" }).text(m.comprobante_numero || "—"),
                $("<td/>").text(m.registrado_por),
                $("<td/>", { class: "text-end font-monospace" }).html(window.Contable.moneda(m.monto))
              )
            );
          });
        }
        modalDetalle.show();
      });
    });

    $("#tabla-cartera tbody").on("click", ".btn-anular-cuenta", function () {
      const fila = tabla.row($(this).closest("tr")).data();
      if (!fila) {
        return;
      }
      if (!window.confirm("¿Seguro que deseas anular la cuenta " + fila.numero_documento + "?")) {
        return;
      }
      const url = construirUrl($tablaEl.data("url-anular-plantilla"), fila.id);
      window.Contable.enviarJSON(url, {}, "POST", { boton: this }).done(function (resp) {
        window.Contable.toast("success", resp.mensaje);
        tabla.ajax.reload(null, false);
      });
    });
  });
})(jQuery);
