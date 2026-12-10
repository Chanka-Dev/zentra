(function ($) {
  "use strict";

  $(function () {
    const $form = $("#form-login");
    if ($form.length === 0) {
      return;
    }

    const $usuario = $("#id_username");
    const $password = $("#id_password");

    function limpiarError($campo, $mensaje) {
      $campo.removeClass("is-invalid");
      $mensaje.text("");
    }

    function marcarError($campo, $mensaje, texto) {
      $campo.addClass("is-invalid");
      $mensaje.text(texto);
    }

    $usuario.on("input", function () {
      limpiarError($usuario, $("#error-username"));
    });

    $password.on("input", function () {
      limpiarError($password, $("#error-password"));
    });

    $form.on("submit", function (evento) {
      let valido = true;
      let $primero = null;

      if ($.trim($usuario.val()) === "") {
        marcarError($usuario, $("#error-username"), "Ingresa tu nombre de usuario.");
        $primero = $primero || $usuario;
        valido = false;
      }

      if ($password.val() === "") {
        marcarError($password, $("#error-password"), "Ingresa tu contraseña.");
        $primero = $primero || $password;
        valido = false;
      }

      if (!valido) {
        evento.preventDefault();
        if ($primero) {
          $primero.trigger("focus");
        }
      }
    });
  });
})(jQuery);
