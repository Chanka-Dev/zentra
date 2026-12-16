(function ($) {
  "use strict";

  $(function () {
    const $tablaEl = $("#tabla-usuarios");
    if ($tablaEl.length === 0) {
      return;
    }

    const urlDatos = $tablaEl.data("url-datos");
    const urlCrear = $tablaEl.data("url-crear");
    const urlEditarPlantilla = $tablaEl.data("url-editar-plantilla") || "/usuarios/0/editar/";
    const urlEstadoPlantilla = $tablaEl.data("url-estado-plantilla") || "/usuarios/0/estado/";

    function construirUrlUsuario(plantilla, id) {
      return plantilla.replace("/0/", "/" + id + "/");
    }
    const modalEl = document.getElementById("modal-usuario");
    const modal = new bootstrap.Modal(modalEl);

    const $form = $("#form-usuario");
    const $tituloModal = $("#modal-usuario-titulo");
    const $id = $("#usuario-id");
    const $username = $("#usuario-username");
    const $firstName = $("#usuario-first-name");
    const $lastName = $("#usuario-last-name");
    const $email = $("#usuario-email");
    const $rol = $("#usuario-rol");
    const $password = $("#usuario-password");
    const $confirmacion = $("#usuario-password-confirmacion");
    const $ayudaPassword = $("#usuario-password-ayuda");
    const $btnGuardar = $("#btn-guardar-usuario");

    function limpiarErrores() {
      $form.find(".is-invalid").removeClass("is-invalid");
      $form.find(".invalid-feedback").text("");
    }

    function mostrarErroresServidor(errores) {
      if (!errores) {
        return;
      }
      $.each(errores, function (campo, mensajes) {
        const $input = $form.find('[name="' + campo + '"]');
        const $feedback = $form.find('[data-error-for="' + campo + '"]');
        const texto = Array.isArray(mensajes) ? mensajes.join(" ") : String(mensajes);
        if ($input.length > 0) {
          $input.addClass("is-invalid");
        }
        if ($feedback.length > 0) {
          $feedback.text(texto);
        }
      });
    }

    function abrirModalCrear() {
      limpiarErrores();
      $form[0].reset();
      $id.val("");
      $username.prop("disabled", false);
      $ayudaPassword.addClass("d-none");
      $tituloModal.text("Nuevo usuario");
      modal.show();
    }

    function abrirModalEditar(fila) {
      limpiarErrores();
      $form[0].reset();
      $id.val(fila.id);
      $username.val(fila.username).prop("disabled", true);
      $firstName.val(fila.first_name || "");
      $lastName.val(fila.last_name || "");
      $email.val(fila.email || "");
      $rol.val(fila.rol);
      $ayudaPassword.removeClass("d-none");
      $tituloModal.text("Editar usuario: " + fila.username);
      modal.show();
    }

    const tabla = window.Contable.tabla("#tabla-usuarios", urlDatos, [
      { data: "username", render: DataTable.render.text() },
      { data: "nombre_completo", render: DataTable.render.text() },
      { data: "email", render: DataTable.render.text() },
      { data: "rol_display", render: DataTable.render.text() },
      {
        data: "is_active",
        render: function (activo) {
          const $badge = $("<span/>", {
            class: activo ? "badge text-bg-success" : "badge text-bg-secondary",
          }).text(activo ? "Activo" : "Inactivo");
          return $badge.get(0);
        },
      },
      {
        data: null,
        orderable: false,
        searchable: false,
        className: "text-end",
        render: function (_data, _type, fila) {
          const $grupo = $("<div/>", { class: "btn-group btn-group-sm" });
          const $btnEditar = $("<button/>", {
            type: "button",
            class: "btn btn-outline-primary btn-editar-usuario",
          }).text("Editar");
          $grupo.append($btnEditar);

          if (!fila.es_usuario_actual) {
            const $btnEstado = $("<button/>", {
              type: "button",
              class: fila.is_active
                ? "btn btn-outline-danger btn-estado-usuario"
                : "btn btn-outline-success btn-estado-usuario",
            }).text(fila.is_active ? "Desactivar" : "Activar");
            $grupo.append($btnEstado);
          }

          return $grupo.get(0);
        },
      },
    ]);

    $("#btn-nuevo-usuario").on("click", abrirModalCrear);

    $form.on("input change", "input, select", function () {
      const $el = $(this);
      $el.removeClass("is-invalid");
      $form.find('[data-error-for="' + $el.attr("name") + '"]').text("");
    });

    $("#tabla-usuarios tbody").on("click", ".btn-editar-usuario", function () {
      const fila = tabla.row($(this).closest("tr")).data();
      if (fila) {
        abrirModalEditar(fila);
      }
    });

    $("#tabla-usuarios tbody").on("click", ".btn-estado-usuario", function () {
      const fila = tabla.row($(this).closest("tr")).data();
      if (!fila) {
        return;
      }
      const accion = fila.is_active ? "desactivar" : "activar";
      if (!window.confirm("¿Seguro que deseas " + accion + " al usuario " + fila.username + "?")) {
        return;
      }
      window.Contable.enviarJSON(construirUrlUsuario(urlEstadoPlantilla, fila.id), {}, "POST", {
        boton: this,
      }).done(function (resp) {
        window.Contable.toast("success", resp.mensaje);
        tabla.ajax.reload(null, false);
      });
    });

    $form.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErrores();

      const editando = $.trim($id.val()) !== "";
      const datos = {
        username: $.trim($username.val()),
        first_name: $.trim($firstName.val()),
        last_name: $.trim($lastName.val()),
        email: $.trim($email.val()),
        rol: $rol.val(),
        password: $password.val(),
        password_confirmacion: $confirmacion.val(),
      };

      let valido = true;
      if (!editando && datos.username === "") {
        mostrarErroresServidor({ username: ["Ingresa el nombre de usuario."] });
        valido = false;
      }
      if (datos.email === "") {
        mostrarErroresServidor({ email: ["Ingresa el correo electrónico."] });
        valido = false;
      }
      if (!editando && datos.password === "") {
        mostrarErroresServidor({ password: ["Ingresa una contraseña."] });
        valido = false;
      }
      if ((datos.password !== "" || datos.password_confirmacion !== "") &&
          datos.password !== datos.password_confirmacion) {
        mostrarErroresServidor({ password_confirmacion: ["Las contraseñas no coinciden."] });
        valido = false;
      }

      if (!valido) {
        return;
      }

      const url = editando ? construirUrlUsuario(urlEditarPlantilla, $id.val()) : urlCrear;
      const disparador = evento.originalEvent && evento.originalEvent.submitter;

      window.Contable.enviarJSON(url, datos, "POST", {
        destinoAlerta: "#contable-alertas",
        omitirAlertaValidacion: true,
        boton: disparador || $btnGuardar[0],
      })
        .done(function (resp) {
          modal.hide();
          window.Contable.toast("success", resp.mensaje);
          tabla.ajax.reload(null, false);
        })
        .fail(function (xhr) {
          if ([400, 422].includes(xhr.status)) {
            const respuesta = xhr.responseJSON || {};
            const errores = respuesta.errores || {};
            if (Object.keys(errores).length > 0) {
              mostrarErroresServidor(errores);
            } else {
              window.Contable.mensaje(
                "danger",
                respuesta.mensaje || "Revisa los datos ingresados.",
                { destino: "#contable-alertas" }
              );
            }
          }
        });
    });
  });
})(jQuery);
