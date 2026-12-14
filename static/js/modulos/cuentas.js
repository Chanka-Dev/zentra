(function ($) {
  "use strict";

  $(function () {
    const $tablaEl = $("#tabla-plan-cuentas");
    if ($tablaEl.length === 0) {
      return;
    }

    const urls = JSON.parse(document.getElementById("plan-cuentas-urls").textContent);
    const puedeEditar = JSON.parse(
      document.getElementById("plan-cuentas-puede-editar").textContent
    );
    const modalError = new bootstrap.Modal(
      document.getElementById("modal-error-plan-cuentas")
    );
    const columnas = [
      { data: "codigo", className: "font-mono", render: DataTable.render.text() },
      {
        data: "nombre",
        render: function (_nombre, tipo, fila) {
          if (tipo !== "display") {
            return fila.nombre;
          }
          const $contenido = $("<div/>").append(
            $("<div/>", { class: "fw-semibold" }).text(fila.nombre)
          );
          if (fila.cuenta_padre_codigo) {
            $contenido.append(
              $("<div/>", { class: "small text-body-secondary" }).append(
                $("<span/>").text("Padre: "),
                $("<span/>", { class: "font-mono" }).text(fila.cuenta_padre_codigo)
              )
            );
          }
          return $contenido.get(0);
        },
      },
      { data: "tipo_cuenta_display", render: DataTable.render.text() },
      { data: "subtipo", render: DataTable.render.text() },
      { data: "nivel", className: "text-center font-mono", render: DataTable.render.text() },
      {
        data: "acepta_movimientos",
        className: "text-center",
        render: function (acepta) {
          return acepta ? "Sí" : "No";
        },
      },
      {
        data: "activa",
        render: function (activa) {
          return $("<span/>", {
            class: activa
              ? "badge-estado badge-estado--activa"
              : "badge-estado badge-estado--inactiva",
          })
            .append(
              $("<i/>", {
                class: activa ? "bi bi-check-circle" : "bi bi-slash-circle",
                "aria-hidden": "true",
              }),
              " " + (activa ? "Activa" : "Inactiva")
            )
            .get(0);
        },
      },
    ];

    if (puedeEditar) {
      columnas.push({
        data: null,
        orderable: false,
        searchable: false,
        className: "text-end",
        render: function (_dato, _tipo, fila) {
          const $grupo = $("<div/>", { class: "d-inline-flex gap-1" });
          $grupo.append(
            $("<button/>", {
              type: "button",
              class: "btn btn-sm btn-outline-primary cuentas-accion btn-editar-cuenta",
              title: "Editar cuenta",
              "aria-label": "Editar " + fila.codigo + " - " + fila.nombre,
            }).append($("<i/>", { class: "bi bi-pencil", "aria-hidden": "true" }))
          );
          $grupo.append(
            $("<button/>", {
              type: "button",
              class: fila.activa
                ? "btn btn-sm btn-outline-danger cuentas-accion btn-estado-cuenta"
                : "btn btn-sm btn-outline-success cuentas-accion btn-estado-cuenta",
              title: fila.activa ? "Desactivar cuenta" : "Activar cuenta",
              "aria-label": (fila.activa ? "Desactivar " : "Activar ") + fila.codigo,
            }).append(
              $("<i/>", {
                class: fila.activa ? "bi bi-toggle-on" : "bi bi-toggle-off",
                "aria-hidden": "true",
              })
            )
          );
          return $grupo.get(0);
        },
      });
    }

    $.fn.dataTable.ext.errMode = "none";
    $tablaEl.on("error.dt", function () {
      modalError.show();
    });

    const tabla = window.Contable.tabla("#tabla-plan-cuentas", urls.datos, columnas, {
      filtros: {
        "#filtro-tipo-cuenta": "tipo_cuenta",
        "#filtro-estado-cuenta": "activa",
      },
      mostrarBuscador: true,
    });

    if (!puedeEditar) {
      return;
    }

    const modalEl = document.getElementById("modal-cuenta");
    const modal = new bootstrap.Modal(modalEl);
    const modalEstado = new bootstrap.Modal(document.getElementById("modal-estado-cuenta"));
    const $form = $("#form-cuenta");
    const $id = $("#cuenta-id");
    const $codigo = $("#cuenta-codigo");
    const $nombre = $("#cuenta-nombre");
    const $tipo = $("#cuenta-tipo");
    const $subtipo = $("#cuenta-subtipo");
    const $nivel = $("#cuenta-nivel");
    const $padre = $("#cuenta-padre");
    const $naturaleza = $("#cuenta-naturaleza");
    const $aceptaMovimientos = $("#cuenta-acepta-movimientos");
    const $tituloModal = $("#modal-cuenta-titulo");
    const $btnGuardar = $("#btn-guardar-cuenta");
    const $btnConfirmarEstado = $("#btn-confirmar-estado-cuenta");
    let cuentasDisponibles = null;
    let solicitudCuentas = null;
    let cuentaPendienteEstado = null;

    function limpiarErrores() {
      $form.find(".is-invalid").removeClass("is-invalid");
      $form.find("[data-error-for]").empty().addClass("d-none");
      $form.find(".invalid-feedback").removeClass("d-block");
      $form.find(".cuenta-alerta-formulario").remove();
    }

    function mostrarErrores(errores) {
      const noAsociados = [];
      Object.keys(errores || {}).forEach(function (campo) {
        const mensajes = errores[campo];
        const texto = Array.isArray(mensajes) ? mensajes.join(" ") : String(mensajes);
        const $feedback = $form.find('[data-error-for="' + campo + '"]');
        const $input = $form.find('[name="' + campo + '"]');
        if ($input.length) {
          $input.addClass("is-invalid");
        }
        if ($feedback.length) {
          $feedback.text(texto).removeClass("d-none");
          if ($feedback.hasClass("invalid-feedback")) {
            $feedback.addClass("d-block");
          }
        } else {
          noAsociados.push(texto);
        }
      });
      return noAsociados;
    }

    function mostrarAlertaModal(tipo, texto) {
      const alerta = window.Contable.alertaInline(tipo, texto, {
        destino: "#modal-cuenta .modal-body",
      });
      $(alerta).addClass("cuenta-alerta-formulario");
    }

    function cargarCuentas() {
      if (cuentasDisponibles) {
        return $.Deferred().resolve(cuentasDisponibles).promise();
      }
      if (!solicitudCuentas) {
        const diferido = $.Deferred();
        solicitudCuentas = diferido.promise();
        window.Contable.ajax({
          url: urls.datos,
          method: "GET",
          data: { draw: 1, start: 0, length: -1 },
        })
          .done(function (respuesta) {
            cuentasDisponibles = respuesta.data;
            diferido.resolve(cuentasDisponibles);
          })
          .fail(function (xhr) {
            solicitudCuentas = null;
            diferido.reject(xhr);
          });
      }
      return solicitudCuentas;
    }

    function cargarOpcionesPadre(cuenta, tipoCuenta) {
      const codigoActual = cuenta ? cuenta.codigo + "." : "";
      $padre.empty().append(
        $("<option/>", { value: "", class: "font-mono" }).text("Sin cuenta padre (raíz)")
      );
      cuentasDisponibles.forEach(function (candidata) {
        const esDescendiente = codigoActual && candidata.codigo.indexOf(codigoActual) === 0;
        if (
          candidata.acepta_movimientos ||
          !candidata.activa ||
          candidata.tipo_cuenta !== tipoCuenta ||
          (cuenta && (candidata.id === cuenta.id || esDescendiente))
        ) {
          return;
        }
        $padre.append(
          $("<option/>", { value: candidata.id, class: "font-mono" }).text(
            candidata.codigo + " - " + candidata.nombre
          )
        );
      });
      if (cuenta && cuenta.cuenta_padre_id) {
        $padre.val(String(cuenta.cuenta_padre_id));
      }
    }

    function abrirModalCrear() {
      cargarCuentas().done(function () {
        limpiarErrores();
        $form[0].reset();
        $id.val("");
        $codigo.prop("disabled", false);
        $nivel.val("1");
        $subtipo.val("raiz");
        $aceptaMovimientos.prop("checked", false);
        cargarOpcionesPadre(null, $tipo.val());
        $tituloModal.text("Nueva cuenta");
        modal.show();
      });
    }

    function abrirModalEditar(cuenta) {
      cargarCuentas().done(function () {
        window.Contable.ajax({
          url: urls.detalle.replace("{id}", encodeURIComponent(cuenta.id)),
          method: "GET",
        }).done(function (respuesta) {
          const cuentaActualizada = respuesta.data;
          const indiceCuenta = cuentasDisponibles.findIndex(function (cuentaDisponible) {
            return String(cuentaDisponible.id) === String(cuentaActualizada.id);
          });
          if (indiceCuenta !== -1) {
            cuentasDisponibles[indiceCuenta] = cuentaActualizada;
          }
          limpiarErrores();
          $form[0].reset();
          $id.val(cuentaActualizada.id);
          $codigo.val(cuentaActualizada.codigo).prop("disabled", false);
          $nombre.val(cuentaActualizada.nombre);
          $tipo.val(cuentaActualizada.tipo_cuenta);
          $subtipo.val(cuentaActualizada.subtipo);
          $nivel.val(cuentaActualizada.nivel);
          $naturaleza.val(cuentaActualizada.naturaleza);
          $aceptaMovimientos.prop("checked", cuentaActualizada.acepta_movimientos);
          cargarOpcionesPadre(cuentaActualizada, $tipo.val());
          $tituloModal.text("Editar cuenta: " + cuentaActualizada.codigo);
          modal.show();
        });
      });
    }

    $("#btn-nueva-cuenta").on("click", abrirModalCrear);

    $tipo.on("change", function () {
      const idActual = String($id.val());
      const cuentaActual = cuentasDisponibles.find(function (cuenta) {
        return String(cuenta.id) === idActual;
      });
      cargarOpcionesPadre(cuentaActual || null, $tipo.val());
    });

    $form.on("input change", "input, select", function () {
      const campo = this.name;
      $(this).removeClass("is-invalid");
      $form.find('[data-error-for="' + campo + '"]').empty().addClass("d-none");
    });

    $("#tabla-plan-cuentas tbody").on("click", ".btn-editar-cuenta", function () {
      const cuenta = tabla.row($(this).closest("tr")).data();
      if (cuenta) {
        abrirModalEditar(cuenta);
      }
    });

    $("#tabla-plan-cuentas tbody").on("click", ".btn-estado-cuenta", function () {
      const cuenta = tabla.row($(this).closest("tr")).data();
      if (!cuenta) {
        return;
      }
      cuentaPendienteEstado = cuenta;
      $("#modal-estado-cuenta-alerta").empty();
      const accion = cuenta.activa ? "desactivar" : "activar";
      $("#modal-estado-cuenta-mensaje").text(
        "¿Deseas " + accion + " la cuenta " + cuenta.codigo + " - " + cuenta.nombre + "?"
      );
      $btnConfirmarEstado
        .text(cuenta.activa ? "Desactivar cuenta" : "Activar cuenta")
        .toggleClass("btn-danger", cuenta.activa)
        .toggleClass("btn-success", !cuenta.activa);
      modalEstado.show();
    });

    $btnConfirmarEstado.on("click", function () {
      if (!cuentaPendienteEstado) {
        return;
      }
      const cuenta = cuentaPendienteEstado;
      window.Contable.enviarJSON(
        urls.estado.replace("{id}", encodeURIComponent(cuenta.id)),
        {},
        "POST",
        { boton: this, omitirToastError: true }
      ).done(function (respuesta) {
        cuentaPendienteEstado = null;
        modalEstado.hide();
        window.Contable.toast("success", respuesta.mensaje);
        tabla.ajax.reload(null, false);
      }).fail(function (xhr) {
        const respuesta = xhr.responseJSON || {};
        if (xhr.status === 409) {
          window.Contable.alertaInline(
            "danger",
            respuesta.mensaje || "No se pudo cambiar el estado de la cuenta.",
            { destino: "#modal-estado-cuenta-alerta" }
          );
        } else if (![400, 422].includes(xhr.status)) {
          window.Contable.toast(
            "error",
            respuesta.mensaje || "Ocurrió un error. Intenta de nuevo."
          );
        }
      });
    });

    $form.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErrores();

      const editando = $.trim($id.val()) !== "";
      const datos = {
        codigo: $.trim($codigo.val()),
        nombre: $.trim($nombre.val()),
        tipo_cuenta: $tipo.val(),
        subtipo: $subtipo.val(),
        nivel: $nivel.val(),
        acepta_movimientos: $aceptaMovimientos.prop("checked"),
        naturaleza: $naturaleza.val(),
        cuenta_padre: $padre.val(),
      };
      const url = editando
        ? urls.editar.replace("{id}", encodeURIComponent($id.val()))
        : urls.crear;
      const disparador = evento.originalEvent && evento.originalEvent.submitter;

      window.Contable.enviarJSON(url, datos, "POST", {
        omitirAlertaValidacion: true,
        omitirToastError: true,
        boton: disparador || $btnGuardar[0],
      })
        .done(function (respuesta) {
          modal.hide();
          window.Contable.toast("success", respuesta.mensaje);
          tabla.ajax.reload(null, false);
        })
        .fail(function (xhr) {
          if ([400, 422].includes(xhr.status)) {
            const respuesta = xhr.responseJSON || {};
            const errores = respuesta.errores || {};
            const noAsociados = mostrarErrores(errores);
            if (!Object.keys(errores).length || noAsociados.length) {
              mostrarAlertaModal(
                "danger",
                noAsociados.join(" ") || respuesta.mensaje || "Revisa los datos ingresados."
              );
            }
          } else {
            const respuesta = xhr.responseJSON || {};
            mostrarAlertaModal(
              "danger",
              respuesta.mensaje || "No se pudo guardar la cuenta. Intenta de nuevo."
            );
          }
        });
    });
  });
})(jQuery);
