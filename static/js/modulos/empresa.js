(function ($) {
  "use strict";

  $(function () {
    const $form = $("#form-empresa");
    if ($form.length === 0) {
      return;
    }

    const urlDatos = $form.data("url-datos");
    const urlGuardar = $form.data("url-guardar");
    const $btnGuardar = $("#btn-guardar-empresa");
    const campos = [
      "razon_social",
      "nombre_comercial",
      "tipo_sociedad",
      "nit",
      "actividad_economica",
      "direccion",
      "telefono",
      "correo",
      "representante_legal",
    ];

    function limpiarErrores() {
      $form.find(".is-invalid").removeClass("is-invalid");
      $form.find(".invalid-feedback").text("");
    }

    function mostrarErrores(errores) {
      $.each(errores || {}, function (campo, mensajes) {
        const $input = $form.find('[name="' + campo + '"]');
        const $feedback = $form.find('[data-error-for="' + campo + '"]');
        const texto = Array.isArray(mensajes) ? mensajes.join(" ") : String(mensajes);
        $input.addClass("is-invalid");
        $feedback.text(texto);
      });
    }

    function aplicarDatos(datos) {
      $.each(campos, function (_indice, campo) {
        $form.find('[name="' + campo + '"]').val(datos[campo] || "");
      });
    }

    function validarFormulario() {
      let valido = true;
      $form.find("input[required]").each(function () {
        const $input = $(this);
        if ($.trim($input.val()) === "") {
          mostrarErrores({ [$input.attr("name")]: ["Este campo es obligatorio."] });
          valido = false;
        }
      });

      const correo = $form.find('[name="correo"]')[0];
      if (correo.value && !correo.checkValidity()) {
        mostrarErrores({ correo: ["Ingresa un correo electrónico válido."] });
        valido = false;
      }
      return valido;
    }

    $form.on("input change", "input", function () {
      const campo = $(this).attr("name");
      $(this).removeClass("is-invalid");
      $form.find('[data-error-for="' + campo + '"]').text("");
    });

    $form.on("submit", function (evento) {
      evento.preventDefault();
      limpiarErrores();
      if (!validarFormulario()) {
        return;
      }

      const datos = {};
      $.each(campos, function (_indice, campo) {
        datos[campo] = $.trim($form.find('[name="' + campo + '"]').val());
      });

      const disparador = evento.originalEvent && evento.originalEvent.submitter;
      window.Contable.enviarJSON(urlGuardar, datos, "POST", {
        destinoAlerta: "#empresa-alertas",
        omitirAlertaValidacion: true,
        boton: disparador || $btnGuardar[0],
      })
        .done(function (respuesta) {
          aplicarDatos(respuesta.data);
          window.Contable.toast("success", respuesta.mensaje);
        })
        .fail(function (xhr) {
          if ([400, 422].includes(xhr.status)) {
            const respuesta = xhr.responseJSON || {};
            const errores = respuesta.errores || {};
            if (Object.keys(errores).length > 0) {
              mostrarErrores(errores);
            } else {
              window.Contable.mensaje(
                "danger",
                respuesta.mensaje || "Revisa los datos ingresados.",
                { destino: "#empresa-alertas" }
              );
            }
          }
        });
    });

    window.Contable.ajax({
      url: urlDatos,
      method: "GET",
      destinoAlerta: "#empresa-alertas",
    }).done(function (respuesta) {
      aplicarDatos(respuesta.data || {});
    });
  });
})(jQuery);
