/* Scripts del módulo comprobantes. Cargar únicamente en extra_js usando window.Contable. */
(function ($) {
  "use strict";

  $(function () {
    const $tablaEl = $("#tabla-comprobantes");
    if (!$tablaEl.length) {
      return;
    }

    const config = document.getElementById("comprobantes-config");
    const urls = {
      datos: config.dataset.urlDatos,
      cuentas: config.dataset.urlCuentas,
      crear: config.dataset.urlCrear,
      detalle: config.dataset.urlDetalle,
      editar: config.dataset.urlEditar,
      confirmar: config.dataset.urlConfirmar,
      anular: config.dataset.urlAnular,
    };
    const puedeEditar = config.dataset.puedeEditar === "true";
    const errorModal = new bootstrap.Modal(
      document.getElementById("modal-error-ajax")
    );
    const detalleEl = document.getElementById("modal-detalle-comprobante");
    const detalleModal = new bootstrap.Modal(detalleEl);
    let comprobanteDetalleActual = null;
    const columnas = [
      { data: "numero", className: "font-mono", render: DataTable.render.text() },
      { data: "fecha", className: "font-mono", render: DataTable.render.text() },
      { data: "tipo_display", render: DataTable.render.text() },
      { data: "concepto", render: DataTable.render.text() },
      {
        data: "total_debe",
        className: "text-end num",
        render: function (valor, tipo) {
          return tipo === "display" ? window.Contable.moneda(valor) : Number(valor);
        },
      },
      {
        data: "total_haber",
        className: "text-end num",
        render: function (valor, tipo) {
          return tipo === "display" ? window.Contable.moneda(valor) : Number(valor);
        },
      },
      {
        data: "estado_display",
        render: function (estado, tipo, fila) {
          if (tipo !== "display") {
            return estado;
          }
          const clases = {
            borrador: "comprobantes-estado--borrador",
            confirmado: "comprobantes-estado--confirmado",
            anulado: "comprobantes-estado--anulado",
          };
          const $badge = $("<span/>", {
            class: "badge comprobantes-estado " +
              (clases[fila.estado] || "comprobantes-estado--borrador"),
          });
          if (fila.estado === "anulado") {
            $badge.append(
              $("<i/>", { class: "bi bi-ban me-1", "aria-hidden": "true" }),
              $("<span/>", { class: "text-decoration-line-through" }).text(estado)
            );
          } else {
            $badge.text(estado);
          }
          return $badge.get(0);
        },
      },
      {
        data: null,
        orderable: false,
        searchable: false,
        className: "text-end",
        render: function (_dato, _tipo, fila) {
          const $acciones = $("<div/>", { class: "d-inline-flex gap-1" });
          $acciones.append(
            $("<button/>", {
              type: "button",
              class: "btn btn-sm btn-outline-secondary btn-detalle-comprobante",
              title: "Ver detalle",
              "aria-label": "Ver comprobante " + fila.numero,
            }).append($("<i/>", { class: "bi bi-eye", "aria-hidden": "true" }))
          );
          if (puedeEditar && fila.estado === "borrador") {
            $acciones.append(
              $("<button/>", {
                type: "button",
                class: "btn btn-sm btn-outline-primary btn-editar-comprobante",
                title: "Editar comprobante",
                "aria-label": "Editar comprobante " + fila.numero,
              }).append($("<i/>", { class: "bi bi-pencil", "aria-hidden": "true" }))
            );
          }
          return $acciones.get(0);
        },
      },
    ];

    $.fn.dataTable.ext.errMode = "none";
    $tablaEl.on("error.dt", function () {
      $("#modal-error-ajax-mensaje").text(
        "No fue posible cargar los comprobantes. Verifica tu conexión e inténtalo nuevamente."
      );
      errorModal.show();
    });

    const tabla = window.Contable.tabla("#tabla-comprobantes", urls.datos, columnas, {
      order: [[1, "desc"], [0, "desc"]],
      filtros: {
        "#filtro-tipo-comprobante": "tipo",
        "#filtro-estado-comprobante": "estado",
        "#filtro-fecha-desde": "fecha_desde",
        "#filtro-fecha-hasta": "fecha_hasta",
      },
      mostrarBuscador: true,
      totales: {
        columnas: {
          total_debe: "total_debe",
          total_haber: "total_haber",
        },
        etiquetaTotal: "Totales filtrados",
      },
    });

    function cargarDetalle(id) {
      window.Contable.ajax({
        url: urls.detalle.replace("{id}", encodeURIComponent(id)),
        method: "GET",
      }).done(function (respuesta) {
        const comprobante = respuesta.data;
        comprobanteDetalleActual = comprobante;
        $("#detalle-acciones-alerta").empty();
        $("#detalle-numero").text(comprobante.numero);
        $("#detalle-fecha").text(comprobante.fecha);
        $("#detalle-tipo").text(comprobante.tipo_display);
        $("#detalle-estado").text(comprobante.estado_display);
        $("#detalle-referencia").text(comprobante.referencia || "—");
        $("#detalle-concepto").text(comprobante.concepto);
        $("#detalle-motivo-etiqueta, #detalle-motivo-anulacion").toggleClass(
          "d-none",
          !comprobante.motivo_anulacion
        );
        $("#detalle-motivo-anulacion").text(comprobante.motivo_anulacion || "");
        $("#detalle-total-debe").text(window.Contable.moneda(comprobante.total_debe));
        $("#detalle-total-haber").text(window.Contable.moneda(comprobante.total_haber));
        const $lineas = $("#detalle-lineas").empty();
        comprobante.lineas.forEach(function (linea) {
          const esHaber = Number(linea.haber) > 0 && Number(linea.debe) === 0;
          const $tdCuenta = $("<td/>", {
            class: esHaber ? "asiento-cuenta-haber" : "",
          }).append(
            $("<span/>", { class: "font-mono" }).text(linea.cuenta_codigo),
            $("<span/>").text(" - " + linea.cuenta_nombre)
          );
          const $tdDebe = $("<td/>", { class: "text-end num" });
          if (Number(linea.debe) > 0) {
            $tdDebe.append($("<strong/>").text(window.Contable.moneda(linea.debe)));
          } else {
            $tdDebe.addClass("text-muted").text("-");
          }
          const $tdHaber = $("<td/>", { class: "text-end num" });
          if (Number(linea.haber) > 0) {
            $tdHaber.append($("<strong/>").text(window.Contable.moneda(linea.haber)));
          } else {
            $tdHaber.addClass("text-muted").text("-");
          }
          const $fila = $("<tr/>").append(
            $tdCuenta,
            $("<td/>").text(linea.descripcion || "—"),
            $tdDebe,
            $tdHaber
          );
          $lineas.append($fila);
        });
        const auditoria = ["Creado por: " + (comprobante.creado_por || "—")];
        if (comprobante.confirmado_por) {
          auditoria.push("Confirmado por: " + comprobante.confirmado_por);
        }
        if (comprobante.anulado_por) {
          auditoria.push("Anulado por: " + comprobante.anulado_por);
        }
        $("#detalle-auditoria").text(auditoria.join(" · "));
        if (puedeEditar) {
          const esBorrador = comprobante.estado === "borrador";
          $("#btn-editar-detalle, #btn-confirmar-detalle").toggleClass(
            "d-none",
            !esBorrador
          );
          $("#btn-anular-detalle").toggleClass(
            "d-none",
            comprobante.estado === "anulado"
          );
        }
        detalleModal.show();
      });
    }

    $tablaEl.on("click", ".btn-detalle-comprobante", function () {
      const comprobante = tabla.row($(this).closest("tr")).data();
      if (comprobante) {
        cargarDetalle(comprobante.id);
      }
    });

    if (!puedeEditar) {
      return;
    }

    const $form = $("#form-comprobante");
    const formModal = new bootstrap.Modal(document.getElementById("modal-comprobante"));
    const $lineas = $("#comprobante-lineas");
    const $id = $("#comprobante-id");
    const $btnGuardar = $("#btn-guardar-borrador, #btn-guardar-confirmar");
    const anularEl = document.getElementById("modal-anular-comprobante");
    const anularModal = new bootstrap.Modal(anularEl);
    const $formAnular = $("#form-anular-comprobante");
    const $motivoAnulacion = $("#anular-comprobante-motivo");
    let cuentas = null;
    let solicitudCuentas = null;

    function convertirACentavos(valor) {
      const texto = String(valor || "").trim();
      if (!texto) {
        return 0;
      }
      if (!/^\d+(?:\.\d{0,2})?$/.test(texto)) {
        return null;
      }
      const partes = texto.split(".");
      const centavos = Number(partes[0]) * 100 +
        Number((partes[1] || "").padEnd(2, "0"));
      return Number.isSafeInteger(centavos) ? centavos : null;
    }

    function mostrarMonedaCentavos(centavos) {
      return window.Contable.moneda(centavos / 100);
    }

    function actualizarCuadre() {
      let totalDebe = 0;
      let totalHaber = 0;
      let importesValidos = true;
      const filas = $lineas.find("tr");
      const cantidadLineas = filas.length;

      filas.each(function () {
        const $fila = $(this);
        const debe = convertirACentavos($fila.find(".linea-debe").val());
        const haber = convertirACentavos($fila.find(".linea-haber").val());
        if (debe === null || haber === null || (debe > 0 && haber > 0)) {
          importesValidos = false;
          return;
        }
        totalDebe += debe;
        totalHaber += haber;
        if (!Number.isSafeInteger(totalDebe) || !Number.isSafeInteger(totalHaber)) {
          importesValidos = false;
        }
      });

      const diferencia = Math.abs(totalDebe - totalHaber);
      const balanceado = importesValidos && cantidadLineas >= 2 &&
        totalDebe > 0 && totalDebe === totalHaber;
      const $cuadre = $("#comprobante-cuadre");
      const $estado = $("#comprobante-cuadre-estado");
      $("#tabla-lineas-comprobante tfoot tr")
        .toggleClass("comprobantes-totales--descuadrados", !balanceado);
      $(".comprobantes-total-alerta").toggleClass("d-none", balanceado);
      $cuadre.removeClass("alert-success alert-danger alert-warning");
      $("#comprobante-total-debe").text(mostrarMonedaCentavos(totalDebe));
      $("#comprobante-total-haber").text(mostrarMonedaCentavos(totalHaber));
      $("#comprobante-total-debe-tabla").text(mostrarMonedaCentavos(totalDebe));
      $("#comprobante-total-haber-tabla").text(mostrarMonedaCentavos(totalHaber));
      $("#comprobante-diferencia").text(mostrarMonedaCentavos(diferencia));

      if (cantidadLineas < 2) {
        $cuadre.addClass("alert-warning");
        $estado.text("El comprobante requiere al menos dos líneas.");
      } else if (!importesValidos) {
        $cuadre.addClass("alert-warning");
        $estado.text("Revisa los importes: no deben ser negativos y admiten hasta dos decimales.");
      } else if (totalDebe === 0 && totalHaber === 0) {
        $cuadre.addClass("alert-warning");
        $estado.text("Ingresa importes para calcular el cuadre.");
      } else if (balanceado) {
        $cuadre.addClass("alert-success");
        $estado.text("Comprobante cuadrado.");
      } else {
        $cuadre.addClass("alert-danger");
        $estado.text("Comprobante descuadrado.");
      }

      $btnGuardar.prop("disabled", !balanceado);
      $lineas.find(".btn-quitar-linea").prop("disabled", cantidadLineas <= 2);
    }

    function cargarCuentas() {
      if (cuentas) {
        return $.Deferred().resolve(cuentas).promise();
      }
      if (!solicitudCuentas) {
        const diferido = $.Deferred();
        solicitudCuentas = diferido.promise();
        window.Contable.ajax({ url: urls.cuentas, method: "GET" })
          .done(function (respuesta) {
            cuentas = respuesta.data;
            diferido.resolve(cuentas);
          })
          .fail(function (xhr) {
            solicitudCuentas = null;
            diferido.reject(xhr);
          });
      }
      return solicitudCuentas;
    }

    function agregarLinea(linea) {
      const $fila = $("<tr/>", { class: "comprobante-linea" });
      const $cuenta = $("<select/>", {
        class: "form-select form-select-sm linea-cuenta",
        "aria-label": "Cuenta contable",
      }).append($("<option/>", { value: "" }).text("Selecciona una cuenta"));
      cuentas.forEach(function (cuenta) {
        $cuenta.append(
          $("<option/>", { value: cuenta.id }).text(
            cuenta.codigo + " - " + cuenta.nombre
          )
        );
      });
      if (
        linea &&
        linea.cuenta_id &&
        !$cuenta.find('option[value="' + String(linea.cuenta_id) + '"]').length
      ) {
        $cuenta.append(
          $("<option/>", { value: linea.cuenta_id }).text(
            linea.cuenta_codigo + " - " + linea.cuenta_nombre
          )
        );
      }
      if (linea && linea.cuenta_id) {
        $cuenta.val(String(linea.cuenta_id));
      }
      $fila.append(
        $("<td/>").append($cuenta),
        $("<td/>").append(
          $("<input/>", {
            type: "text",
            maxlength: 255,
            class: "form-control form-control-sm linea-descripcion",
            "aria-label": "Descripción de línea",
            value: linea ? linea.descripcion : "",
          })
        ),
        $("<td/>").append(
          $("<input/>", {
            type: "number",
            min: 0,
            step: "0.01",
            class: "form-control form-control-sm linea-debe font-mono text-end",
            "aria-label": "Debe",
            value: linea ? linea.debe : "0.00",
          })
        ),
        $("<td/>").append(
          $("<input/>", {
            type: "number",
            min: 0,
            step: "0.01",
            class: "form-control form-control-sm linea-haber font-mono text-end",
            "aria-label": "Haber",
            value: linea ? linea.haber : "0.00",
          })
        ),
        $("<td/>").append(
          $("<button/>", {
            type: "button",
            class: "btn btn-sm btn-outline-danger btn-quitar-linea",
            title: "Quitar línea",
            "aria-label": "Quitar línea",
          }).append($("<i/>", { class: "bi bi-trash", "aria-hidden": "true" }))
        )
      );
      $lineas.append($fila);
      actualizarCuadre();
    }

    function limpiarErrores() {
      $form.find(".is-invalid").removeClass("is-invalid");
      $form.find("[data-error-for]").empty();
      $("#comprobante-form-alerta").empty();
    }

    function mostrarErrores(errores, mensaje) {
      const noAsociados = [];
      Object.keys(errores || {}).forEach(function (campo) {
        const contenido = errores[campo];
        const texto = Array.isArray(contenido) ? contenido.join(" ") : String(contenido);
        const $input = $form.find('[name="' + campo + '"]');
        const $feedback = $form.find('[data-error-for="' + campo + '"]');
        if ($input.length) {
          $input.addClass("is-invalid");
        }
        if ($feedback.length) {
          $feedback.text(texto);
        } else {
          noAsociados.push(texto);
        }
      });
      const mensajesModal = [mensaje].concat(noAsociados).filter(Boolean);
      window.Contable.alertaInline(
        "danger",
        mensajesModal.join(" ") || "Revisa los datos ingresados.",
        { destino: "#comprobante-form-alerta" }
      );
    }

    function abrirFormulario(comprobante) {
      cargarCuentas().done(function () {
        limpiarErrores();
        $form[0].reset();
        $lineas.empty();
        $id.val(comprobante ? comprobante.id : "");
        if (comprobante) {
          $("#comprobante-tipo").val(comprobante.tipo);
          $("#comprobante-fecha").val(comprobante.fecha);
          $("#comprobante-referencia").val(comprobante.referencia);
          $("#comprobante-concepto").val(comprobante.concepto);
          comprobante.lineas.forEach(agregarLinea);
          $("#modal-comprobante-titulo").text("Editar comprobante " + comprobante.numero);
        } else {
          $("#comprobante-fecha").val(
            [new Date().getFullYear(), String(new Date().getMonth() + 1).padStart(2, "0"),
              String(new Date().getDate()).padStart(2, "0")].join("-")
          );
          agregarLinea();
          agregarLinea();
          $("#modal-comprobante-titulo").text("Nuevo comprobante");
        }
        formModal.show();
      });
    }

    function mostrarErrorAccion(destino, xhr) {
      const respuesta = xhr.responseJSON || {};
      const errores = respuesta.errores || {};
      const mensajes = Object.keys(errores).reduce(function (acumulados, campo) {
        const valor = errores[campo];
        return acumulados.concat(Array.isArray(valor) ? valor : [String(valor)]);
      }, []);
      window.Contable.alertaInline(
        "danger",
        [respuesta.mensaje].concat(mensajes).filter(Boolean).join(" ") ||
          "No se pudo completar la acción. Intenta nuevamente.",
        { destino: destino }
      );
    }

    function limpiarErroresAnulacion() {
      $formAnular.find(".is-invalid").removeClass("is-invalid");
      $formAnular.find("[data-error-for]").empty();
      $("#anular-comprobante-alerta").empty();
    }

    function mostrarErroresAnulacion(xhr) {
      const respuesta = xhr.responseJSON || {};
      const errores = respuesta.errores || {};
      const erroresMotivo = errores.motivo;
      if (erroresMotivo) {
        $motivoAnulacion.addClass("is-invalid");
        $formAnular.find('[data-error-for="motivo"]').text(
          Array.isArray(erroresMotivo) ? erroresMotivo.join(" ") : String(erroresMotivo)
        );
      }
      mostrarErrorAccion("#anular-comprobante-alerta", xhr);
    }

    $("#btn-nuevo-comprobante").on("click", function () {
      abrirFormulario(null);
    });
    $("#btn-agregar-linea").on("click", function () {
      agregarLinea();
    });
    $lineas.on("click", ".btn-quitar-linea", function () {
      if ($lineas.find("tr").length <= 2) {
        return;
      }
      $(this).closest("tr").remove();
      actualizarCuadre();
    });
    $lineas.on("input change", ".linea-debe", function () {
      const centavos = convertirACentavos(this.value);
      if (centavos !== null && centavos > 0) {
        $(this).closest("tr").find(".linea-haber").val("0.00");
      }
      actualizarCuadre();
    });
    $lineas.on("input change", ".linea-haber", function () {
      const centavos = convertirACentavos(this.value);
      if (centavos !== null && centavos > 0) {
        $(this).closest("tr").find(".linea-debe").val("0.00");
      }
      actualizarCuadre();
    });
    $("#btn-editar-detalle").on("click", function () {
      const comprobante = comprobanteDetalleActual;
      if (!comprobante || comprobante.estado !== "borrador") {
        return;
      }
      detalleEl.addEventListener("hidden.bs.modal", function () {
        abrirFormulario(comprobante);
      }, { once: true });
      detalleModal.hide();
    });
    $("#btn-confirmar-detalle").on("click", function () {
      const comprobante = comprobanteDetalleActual;
      if (!comprobante || comprobante.estado !== "borrador") {
        return;
      }
      window.Contable.enviarJSON(
        urls.confirmar.replace("{id}", encodeURIComponent(comprobante.id)),
        {},
        "POST",
        {
          boton: this,
          omitirAlertaValidacion: true,
          omitirToastError: true,
        }
      ).done(function (respuesta) {
        detalleModal.hide();
        window.Contable.toast("success", respuesta.mensaje);
        tabla.ajax.reload(null, false);
      }).fail(function (xhr) {
        mostrarErrorAccion("#detalle-acciones-alerta", xhr);
      });
    });
    $("#btn-anular-detalle").on("click", function () {
      const comprobante = comprobanteDetalleActual;
      if (!comprobante || comprobante.estado === "anulado") {
        return;
      }
      limpiarErroresAnulacion();
      $formAnular[0].reset();
      $("#anular-comprobante-numero").text(comprobante.numero);
      detalleEl.addEventListener("hidden.bs.modal", function () {
        anularModal.show();
      }, { once: true });
      detalleModal.hide();
    });
    $formAnular.on("input change", "textarea", function () {
      $(this).removeClass("is-invalid");
      $formAnular.find('[data-error-for="' + this.name + '"]').empty();
      $("#anular-comprobante-alerta").empty();
    });
    $formAnular.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErroresAnulacion();
      const comprobante = comprobanteDetalleActual;
      if (!comprobante || comprobante.estado === "anulado") {
        return;
      }
      window.Contable.enviarJSON(
        urls.anular.replace("{id}", encodeURIComponent(comprobante.id)),
        { motivo: $.trim($motivoAnulacion.val()) },
        "POST",
        {
          boton: $("#btn-ejecutar-anulacion")[0],
          omitirAlertaValidacion: true,
          omitirToastError: true,
        }
      ).done(function (respuesta) {
        anularModal.hide();
        window.Contable.toast("success", respuesta.mensaje);
        tabla.ajax.reload(null, false);
      }).fail(mostrarErroresAnulacion);
    });
    $tablaEl.on("click", ".btn-editar-comprobante", function () {
      const comprobante = tabla.row($(this).closest("tr")).data();
      if (!comprobante) {
        return;
      }
      cargarCuentas().done(function () {
        window.Contable.ajax({
          url: urls.detalle.replace("{id}", encodeURIComponent(comprobante.id)),
          method: "GET",
        }).done(function (respuesta) {
          abrirFormulario(respuesta.data);
        });
      });
    });

    $form.on("input change", "input, select", function () {
      $(this).removeClass("is-invalid");
      $form.find('[data-error-for="' + this.name + '"]').empty();
    });
    $form.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErrores();
      const lineas = $lineas.find("tr").map(function () {
        const $fila = $(this);
        const debeCentavos = convertirACentavos($fila.find(".linea-debe").val());
        const haberCentavos = convertirACentavos($fila.find(".linea-haber").val());
        return {
          cuenta_id: $fila.find(".linea-cuenta").val(),
          descripcion: $.trim($fila.find(".linea-descripcion").val()),
          debe: (debeCentavos / 100).toFixed(2),
          haber: (haberCentavos / 100).toFixed(2),
        };
      }).get();
      const datos = {
        tipo: $("#comprobante-tipo").val(),
        fecha: $("#comprobante-fecha").val(),
        concepto: $.trim($("#comprobante-concepto").val()),
        referencia: $.trim($("#comprobante-referencia").val()),
        confirmar: Boolean(
          evento.originalEvent &&
          evento.originalEvent.submitter &&
          evento.originalEvent.submitter.value === "true"
        ),
        lineas: lineas,
      };
      const editando = $.trim($id.val()) !== "";
      const url = editando
        ? urls.editar.replace("{id}", encodeURIComponent($id.val()))
        : urls.crear;
      window.Contable.enviarJSON(url, datos, "POST", {
        omitirAlertaValidacion: true,
        omitirToastError: true,
        boton: evento.originalEvent && evento.originalEvent.submitter
          ? evento.originalEvent.submitter
          : $btnGuardar[0],
      }).done(function (respuesta) {
        formModal.hide();
        window.Contable.toast("success", respuesta.mensaje);
        tabla.ajax.reload(null, false);
      }).fail(function (xhr) {
        const respuesta = xhr.responseJSON || {};
        mostrarErrores(respuesta.errores || {}, respuesta.mensaje);
      });
    });
  });
})(jQuery);
