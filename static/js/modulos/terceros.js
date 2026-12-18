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
    const $tablaClientes = $("#tabla-clientes");
    const $tablaProveedores = $("#tabla-proveedores");
    if (!$tablaClientes.length || !$tablaProveedores.length) {
      return;
    }

    const puedeEscribir = $("#tercerosConfig").data("puede-escribir") === 1;
    const modal = new bootstrap.Modal(document.getElementById("modal-tercero"));
    const $form = $("#form-tercero");
    const $titulo = $("#modal-tercero-titulo");
    const $entidad = $("#tercero-entidad");
    const $id = $("#tercero-id");
    const $grupoTipo = $("#grupo-tercero-tipo");

    function renderEstado(activo) {
      return activo
        ? '<span class="badge bg-success-subtle text-success border border-success-subtle">Activo</span>'
        : '<span class="badge bg-secondary-subtle text-secondary border border-secondary-subtle">Inactivo</span>';
    }

    function renderAcciones(fila, entidad) {
      if (!puedeEscribir) {
        return '<span class="text-muted small">Solo lectura</span>';
      }
      const claseToggle = fila.activo ? "btn-outline-danger" : "btn-outline-success";
      const textoToggle = fila.activo ? "Desactivar" : "Activar";
      return (
        '<div class="d-inline-flex gap-1">' +
        '<button type="button" class="btn btn-sm btn-outline-primary btn-editar-tercero" data-entidad="' + entidad + '">Editar</button>' +
        '<button type="button" class="btn btn-sm ' + claseToggle + ' btn-estado-tercero" data-entidad="' + entidad + '">' + textoToggle + "</button>" +
        "</div>"
      );
    }

    const tablaClientes = window.Contable.tabla(
      "#tabla-clientes",
      $tablaClientes.data("url-datos"),
      [
        { data: "codigo", render: function (d) { return '<span class="font-monospace">' + escaparHtml(d) + "</span>"; } },
        { data: "nombre", render: escaparHtml },
        { data: "tipo_display", render: escaparHtml },
        { data: null, orderable: false, render: function (f) { return escaparHtml(f.nit || f.ci || "—"); } },
        { data: "telefono", render: function (d) { return escaparHtml(d || "—"); } },
        { data: "ciudad", render: function (d) { return escaparHtml(d || "—"); } },
        { data: "activo", render: renderEstado },
        { data: null, orderable: false, className: "text-end", render: function (f) { return renderAcciones(f, "cliente"); } },
      ]
    );

    const tablaProveedores = window.Contable.tabla(
      "#tabla-proveedores",
      $tablaProveedores.data("url-datos"),
      [
        { data: "codigo", render: function (d) { return '<span class="font-monospace">' + escaparHtml(d) + "</span>"; } },
        { data: "nombre", render: escaparHtml },
        { data: null, orderable: false, render: function (f) { return escaparHtml(f.nit || f.ci || "—"); } },
        { data: "telefono", render: function (d) { return escaparHtml(d || "—"); } },
        { data: "ciudad", render: function (d) { return escaparHtml(d || "—"); } },
        { data: "activo", render: renderEstado },
        { data: null, orderable: false, className: "text-end", render: function (f) { return renderAcciones(f, "proveedor"); } },
      ]
    );

    $('button[data-bs-toggle="tab"]').on("shown.bs.tab", function () {
      tablaClientes.columns.adjust();
      tablaProveedores.columns.adjust();
    });

    function limpiarErrores() {
      $form.find(".is-invalid").removeClass("is-invalid");
      $form.find(".invalid-feedback").text("");
    }

    function mostrarErrores(errores) {
      $.each(errores || {}, function (campo, mensajes) {
        const $input = $form.find('[name="' + campo + '"]');
        const $fb = $form.find('[data-error-for="' + campo + '"]');
        const texto = Array.isArray(mensajes) ? mensajes.join(" ") : String(mensajes);
        if ($input.length) {
          $input.addClass("is-invalid");
        }
        if ($fb.length) {
          $fb.text(texto);
        }
      });
    }

    function abrirModal(entidad, fila) {
      limpiarErrores();
      $form[0].reset();
      $entidad.val(entidad);
      $id.val(fila ? fila.id : "");
      $grupoTipo.toggleClass("d-none", entidad !== "cliente");
      $("#tercero-pais").val(fila ? (fila.pais || "Bolivia") : "Bolivia");

      if (fila) {
        $titulo.text(entidad === "cliente" ? "Editar cliente" : "Editar proveedor");
        $("#tercero-codigo").val(fila.codigo);
        $("#tercero-nombre").val(fila.nombre);
        if (entidad === "cliente") {
          $("#tercero-tipo").val(fila.tipo || "empresa");
        }
        $("#tercero-nit").val(fila.nit || "");
        $("#tercero-ci").val(fila.ci || "");
        $("#tercero-telefono").val(fila.telefono || "");
        $("#tercero-email").val(fila.email || "");
        $("#tercero-ciudad").val(fila.ciudad || "");
        $("#tercero-direccion").val(fila.direccion || "");
      } else {
        $titulo.text(entidad === "cliente" ? "Nuevo cliente" : "Nuevo proveedor");
      }
      modal.show();
    }

    $("#btn-nuevo-cliente").on("click", function () {
      abrirModal("cliente", null);
    });
    $("#btn-nuevo-proveedor").on("click", function () {
      abrirModal("proveedor", null);
    });

    $("#tabla-clientes tbody").on("click", ".btn-editar-tercero", function () {
      abrirModal("cliente", tablaClientes.row($(this).closest("tr")).data());
    });
    $("#tabla-proveedores tbody").on("click", ".btn-editar-tercero", function () {
      abrirModal("proveedor", tablaProveedores.row($(this).closest("tr")).data());
    });

    function alternarEstado(entidad, tabla, $tablaEl, fila, boton) {
      if (!fila) {
        return;
      }
      const accion = fila.activo ? "desactivar" : "activar";
      if (!window.confirm("¿Seguro que deseas " + accion + " a " + fila.nombre + "?")) {
        return;
      }
      const url = construirUrl($tablaEl.data("url-estado-plantilla"), fila.id);
      window.Contable.enviarJSON(url, {}, "POST", { boton: boton }).done(function (resp) {
        window.Contable.toast("success", resp.mensaje);
        tabla.ajax.reload(null, false);
      });
    }

    $("#tabla-clientes tbody").on("click", ".btn-estado-tercero", function () {
      alternarEstado("cliente", tablaClientes, $tablaClientes, tablaClientes.row($(this).closest("tr")).data(), this);
    });
    $("#tabla-proveedores tbody").on("click", ".btn-estado-tercero", function () {
      alternarEstado("proveedor", tablaProveedores, $tablaProveedores, tablaProveedores.row($(this).closest("tr")).data(), this);
    });

    $form.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErrores();

      const entidad = $entidad.val();
      const id = $.trim($id.val());
      const $tablaEl = entidad === "cliente" ? $tablaClientes : $tablaProveedores;
      const tabla = entidad === "cliente" ? tablaClientes : tablaProveedores;
      const url = id
        ? construirUrl($tablaEl.data("url-editar-plantilla"), id)
        : $tablaEl.data("url-crear");

      const datos = {
        codigo: $.trim($("#tercero-codigo").val()),
        nombre: $.trim($("#tercero-nombre").val()),
        nit: $.trim($("#tercero-nit").val()),
        ci: $.trim($("#tercero-ci").val()),
        telefono: $.trim($("#tercero-telefono").val()),
        email: $.trim($("#tercero-email").val()),
        ciudad: $.trim($("#tercero-ciudad").val()),
        direccion: $.trim($("#tercero-direccion").val()),
        pais: $.trim($("#tercero-pais").val()) || "Bolivia",
      };
      if (entidad === "cliente") {
        datos.tipo = $("#tercero-tipo").val();
      }

      window.Contable.enviarJSON(url, datos, "POST", {
        omitirAlertaValidacion: true,
        boton: $("#btn-guardar-tercero")[0],
      })
        .done(function (resp) {
          modal.hide();
          window.Contable.toast("success", resp.mensaje);
          tabla.ajax.reload(null, false);
        })
        .fail(function (xhr) {
          if ([400, 422].includes(xhr.status)) {
            const respuesta = xhr.responseJSON || {};
            if (Object.keys(respuesta.errores || {}).length > 0) {
              mostrarErrores(respuesta.errores);
            } else {
              window.Contable.mensaje("danger", respuesta.mensaje || "Revisa los datos ingresados.");
            }
          }
        });
    });
  });
})(jQuery);
