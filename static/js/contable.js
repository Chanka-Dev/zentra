(function ($) {
  "use strict";
  window.Contable = window.Contable || {};

  const TIPOS_ALERTA = new Set(["success", "danger", "warning", "info", "primary", "secondary"]);
  const ICONOS_ALERTA = {
    success: "bi-check-circle-fill",
    danger: "bi-exclamation-triangle-fill",
    warning: "bi-exclamation-triangle-fill",
    info: "bi-info-circle-fill",
    primary: "bi-info-circle-fill",
    secondary: "bi-info-circle-fill",
  };
  const ICONOS_TOAST = {
    success: "bi-check-circle-fill",
    danger: "bi-exclamation-triangle-fill",
    warning: "bi-exclamation-triangle-fill",
    info: "bi-info-circle-fill",
  };
  const FORMATO_MONEDA = new Intl.NumberFormat("es-BO", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  let contadorTablas = 0;

  const csrf = function () {
    const meta = document.querySelector('meta[name="csrf-token"]');
    const tokenMeta = meta && meta.getAttribute("content");
    if (tokenMeta) {
      return tokenMeta;
    }

    const prefijo = "csrftoken=";
    const cookie = document.cookie.split(";").map(function (parte) {
      return parte.trim();
    }).find(function (parte) {
      return parte.indexOf(prefijo) === 0;
    });
    return cookie ? cookie.slice(prefijo.length) : "";
  };

  function mismoOrigen(url) {
    try {
      return new URL(url || window.location.href, window.location.href).origin === window.location.origin;
    } catch (error) {
      return false;
    }
  }

  // Llamada AJAX con CSRF y manejo uniforme de errores. Devuelve la promesa de jQuery.
  Contable.ajax = function (opciones) {
    const solicitud = $.extend(true, {
      method: "GET",
      dataType: "json",
      headers: {},
    }, opciones || {});
    const destinoAlerta = solicitud.destinoAlerta;
    const alertaBloqueante = solicitud.alertaBloqueante;
    const omitirAlertaValidacion = solicitud.omitirAlertaValidacion === true;
    const omitirToastError = solicitud.omitirToastError === true;
    const boton = solicitud.boton;
    const metodo = String(
      (opciones && (opciones.method || opciones.type)) || solicitud.method || "GET"
    ).toUpperCase();
    solicitud.method = metodo;
    delete solicitud.destinoAlerta;
    delete solicitud.alertaBloqueante;
    delete solicitud.omitirAlertaValidacion;
    delete solicitud.omitirToastError;
    delete solicitud.boton;

    const $boton = boton == null ? $() : $(boton);
    const estadosBoton = $boton.map(function () {
      return this.disabled;
    }).get();
    $boton.prop("disabled", true);

    const headers = $.extend({}, solicitud.headers || {});
    Object.keys(headers).forEach(function (nombre) {
      if (nombre.toLowerCase() === "x-csrftoken") {
        delete headers[nombre];
      }
    });
    if (
      ["POST", "PUT", "PATCH", "DELETE"].includes(metodo) &&
      solicitud.crossDomain !== true &&
      mismoOrigen(solicitud.url)
    ) {
      const token = csrf();
      if (token) {
        headers["X-CSRFToken"] = token;
      }
    }
    solicitud.headers = headers;

    return $.ajax(solicitud)
      .fail(function (xhr) {
        Contable.errorAjax(
          xhr,
          destinoAlerta,
          alertaBloqueante,
          omitirAlertaValidacion,
          omitirToastError
        );
      })
      .always(function () {
        $boton.each(function (indice) {
          this.disabled = estadosBoton[indice];
        });
      });
  };

  // Envía un objeto serializado como JSON (POST por defecto).
  Contable.enviarJSON = function (url, datos, metodo, opciones) {
    return Contable.ajax($.extend(true, {}, opciones || {}, {
      url: url,
      method: metodo || "POST",
      contentType: "application/json",
      data: JSON.stringify(datos),
    }));
  };

  // Muestra alertas Bootstrap en el destino indicado o en #contable-alertas.
  Contable.alertaInline = function (tipo, texto, opciones) {
    const tipoSeguro = TIPOS_ALERTA.has(tipo) ? tipo : "info";
    const configuracion = typeof opciones === "string" ? { destino: opciones } : (opciones || {});
    const bloqueante = configuracion.bloqueante !== false;
    const $alerta = $("<div/>", {
      class: "alert alert-" + tipoSeguro + (bloqueante ? "" : " alert-dismissible fade show"),
      role: "alert",
      "aria-atomic": "true",
    });
    const $icono = $("<i/>", {
      class: "bi " + ICONOS_ALERTA[tipoSeguro],
      "aria-hidden": "true",
    });
    const $texto = $("<span/>").text(texto);

    if (configuracion.titulo) {
      const $contenido = $("<div/>");
      $contenido.append(
        $("<div/>", { class: "alert-heading" }).text(configuracion.titulo),
        $texto
      );
      $alerta.append($icono, $contenido);
    } else {
      $alerta.append($icono, $texto);
    }

    if (!bloqueante) {
      $alerta.append($("<button/>", {
        type: "button",
        class: "btn-close",
        "data-bs-dismiss": "alert",
        "aria-label": "Cerrar",
      }));
    }

    const $destino = $(configuracion.destino || "#contable-alertas");
    if (!$destino.length) {
      throw new Error("No se encontró el destino indicado para la alerta.");
    }
    $destino.append($alerta);
    return $alerta[0];
  };

  Contable.mensaje = Contable.alertaInline;

  Contable.toast = function (tipo, texto) {
    const tipoSolicitado = tipo === "error" ? "danger" : tipo;
    const tipoSeguro = Object.prototype.hasOwnProperty.call(ICONOS_TOAST, tipoSolicitado)
      ? tipoSolicitado
      : "info";
    let contenedor = document.querySelector(".toast-container");
    if (!contenedor) {
      contenedor = document.createElement("div");
      contenedor.className = "toast-container";
      document.body.appendChild(contenedor);
    }

    const persistente = tipoSeguro === "danger";
    const $toast = $("<div/>", {
      class: "toast toast-" + tipoSeguro,
      role: persistente ? "alert" : "status",
      "aria-live": persistente ? "assertive" : "polite",
      "aria-atomic": "true",
    });
    const $contenido = $("<div/>", { class: "d-flex align-items-center" });
    const $icono = $("<i/>", {
      class: "bi " + ICONOS_TOAST[tipoSeguro] + " toast-icon me-2 flex-shrink-0",
      "aria-hidden": "true",
    });
    const $texto = $("<div/>", { class: "toast-body" }).text(texto);
    const $cerrar = $("<button/>", {
      type: "button",
      class: "btn-close ms-2 me-2 flex-shrink-0",
      "data-bs-dismiss": "toast",
      "aria-label": "Cerrar",
    });

    $contenido.append($icono, $texto, $cerrar);
    $toast.append($contenido);
    contenedor.appendChild($toast[0]);
    $toast[0].addEventListener("hidden.bs.toast", function () {
      $toast.remove();
    }, { once: true });

    const toast = new bootstrap.Toast($toast[0], {
      autohide: !persistente,
      delay: 5000,
    });
    toast.show();
    return toast;
  };

  Contable.errorAjax = function (
    xhr,
    destinoAlerta,
    alertaBloqueante,
    omitirAlertaValidacion,
    omitirToastError
  ) {
    const respuesta = xhr.responseJSON || {};
    const mensaje = respuesta.mensaje || "Ocurrió un error. Intenta de nuevo.";
    if ([400, 422].includes(xhr.status)) {
      if (!omitirAlertaValidacion) {
        Contable.alertaInline("danger", mensaje, {
          destino: destinoAlerta,
          bloqueante: alertaBloqueante !== false,
        });
      }
      return;
    }
    if (!omitirToastError) {
      Contable.toast("error", mensaje);
    }
  };

  // Formato de moneda en español de Bolivia; conserva el valor numérico para ordenar.
  Contable.moneda = function (valor, opciones) {
    const tipo = typeof opciones === "string" ? opciones : null;
    const formato = opciones && typeof opciones === "object" ? opciones : {};
    const numero = Number(valor);
    if (tipo && tipo !== "display" && tipo !== "filter") {
      return numero;
    }
    if (formato.zeroAsDash && numero === 0) {
      return "—";
    }

    const negativo = numero < 0;
    const simbolo = formato.showSymbol === false ? "" : "Bs ";
    const importe = FORMATO_MONEDA.format(Math.abs(numero));
    const texto = simbolo + (negativo ? "(" + importe + ")" : importe);
    return negativo ? '<span class="num-neg">' + texto + "</span>" : texto;
  };

  function normalizarTotales(configuracion) {
    if (Array.isArray(configuracion)) {
      const campos = {};
      configuracion.forEach(function (campo) {
        if (typeof campo !== "string" || !campo) {
          throw new TypeError("Cada campo totalizable debe ser una cadena.");
        }
        campos[campo] = campo;
      });
      return {
        campos: campos,
        cuadre: Object.prototype.hasOwnProperty.call(campos, "debe") &&
          Object.prototype.hasOwnProperty.call(campos, "haber")
          ? { debe: "debe", haber: "haber" }
          : null,
        etiqueta: "Total",
        mostrarSimbolo: true,
        ceroComoGuion: false,
      };
    }
    if (!configuracion || typeof configuracion !== "object") {
      throw new TypeError("La configuración de totales debe ser un objeto o una lista de campos.");
    }

    let campos = configuracion.columnas || configuracion.campos;
    if (campos === undefined) {
      campos = {};
      Object.keys(configuracion).forEach(function (clave) {
        if (!["etiquetaTotal", "cuadre", "showSymbol", "zeroAsDash"].includes(clave)) {
          campos[clave] = configuracion[clave];
        }
      });
    }
    if (Array.isArray(campos)) {
      const listaCampos = {};
      campos.forEach(function (campo) {
        if (typeof campo !== "string" || !campo) {
          throw new TypeError("Cada campo totalizable debe ser una cadena.");
        }
        listaCampos[campo] = campo;
      });
      campos = listaCampos;
    }
    if (!campos || typeof campos !== "object" || Array.isArray(campos)) {
      throw new TypeError("Las columnas totalizables deben ser un mapa o una lista.");
    }

    Object.keys(campos).forEach(function (alias) {
      if (!alias || typeof campos[alias] !== "string" || !campos[alias]) {
        throw new TypeError("Cada total debe mapear un alias a un campo de datos.");
      }
    });
    if (Object.keys(campos).length === 0) {
      throw new TypeError("Configura al menos una columna totalizable.");
    }

    let cuadre = configuracion.cuadre;
    if (!cuadre && Object.prototype.hasOwnProperty.call(campos, "debe") &&
        Object.prototype.hasOwnProperty.call(campos, "haber")) {
      cuadre = { debe: "debe", haber: "haber" };
    }
    if (cuadre) {
      if (
        typeof cuadre !== "object" ||
        !Object.prototype.hasOwnProperty.call(campos, cuadre.debe) ||
        !Object.prototype.hasOwnProperty.call(campos, cuadre.haber)
      ) {
        throw new TypeError("El cuadre debe referenciar alias configurados de debe y haber.");
      }
    }

    return {
      campos: campos,
      cuadre: cuadre || null,
      etiqueta: configuracion.etiquetaTotal == null ? "Total" : String(configuracion.etiquetaTotal),
      mostrarSimbolo: configuracion.showSymbol !== false,
      ceroComoGuion: configuracion.zeroAsDash === true,
    };
  }

  function valorDeFila(fila, campo) {
    if (typeof campo !== "string") {
      return fila[campo];
    }
    return campo.split(".").reduce(function (valor, parte) {
      return valor == null ? undefined : valor[parte];
    }, fila);
  }

  function valorNumerico(valor, descripcion) {
    const numero = valor == null || valor === "" ? 0 : Number(valor);
    if (!Number.isFinite(numero)) {
      throw new TypeError(descripcion + " debe contener un valor numérico.");
    }
    return numero;
  }

  // Inicializa DataTables 2 con configuración común y conserva sus opciones nativas.
  Contable.tabla = function (selector, url, columnas, extra) {
    const personalizacion = $.extend(true, {}, extra || {});
    const tieneUrl = typeof url === "string" && url.trim() !== "";
    const tieneAjaxPersonalizado =
      Object.prototype.hasOwnProperty.call(personalizacion, "ajax") &&
      personalizacion.ajax !== null &&
      personalizacion.ajax !== false;
    const modo = personalizacion.modo ||
      (personalizacion.serverSide === false
        ? "cliente"
        : personalizacion.serverSide === true || tieneUrl || tieneAjaxPersonalizado
          ? "servidor"
          : "cliente");
    const filtros = personalizacion.filtros || {};
    const descuadre = personalizacion.descuadre;
    const selectorFila = descuadre && (descuadre.selector || ".table-total");
    const mostrarBuscador = personalizacion.mostrarBuscador === true;
    const configuracionTotales = personalizacion.totales == null
      ? null
      : normalizarTotales(personalizacion.totales);

    if (modo !== "cliente" && modo !== "servidor") {
      throw new Error('El modo de la tabla debe ser "cliente" o "servidor".');
    }
    if (typeof filtros !== "object" || Array.isArray(filtros)) {
      throw new TypeError("Los filtros externos deben ser un mapa de selectores a parámetros.");
    }
    if (
      descuadre &&
      (typeof descuadre !== "object" || !descuadre.debe || !descuadre.haber)
    ) {
      throw new TypeError("El control de descuadre requiere los campos debe y haber.");
    }
    if (descuadre && typeof selectorFila !== "string") {
      throw new TypeError("El selector de la fila de totales debe ser una cadena.");
    }

    delete personalizacion.modo;
    delete personalizacion.filtros;
    delete personalizacion.descuadre;
    delete personalizacion.mostrarBuscador;
    delete personalizacion.totales;

    const filtrosExternos = Object.keys(filtros).map(function (selectorFiltro) {
      const parametro = filtros[selectorFiltro];
      const $filtro = $(selectorFiltro);
      if (!parametro || typeof parametro !== "string" || !$filtro.length) {
        throw new Error("Cada filtro externo requiere un selector existente y un parámetro GET.");
      }
      return { parametro: parametro, elemento: $filtro };
    });

    const opcionesBase = {
      serverSide: modo === "servidor",
      processing: modo === "servidor",
      language: {
        url: document.body.dataset.dtLang,
        info: "_START_-_END_ de _TOTAL_",
      },
      pageLength: 10,
      lengthMenu: [10, 25, 50],
      layout: {
        topStart: "pageLength",
        topEnd: "search",
        bottomStart: "info",
        bottomEnd: "paging",
      },
    };
    if (columnas !== undefined && columnas !== null) {
      opcionesBase.columns = columnas;
    }
    if (tieneUrl) {
      opcionesBase.ajax = { url: url, type: "GET" };
    }
    const opciones = $.extend(true, {}, opcionesBase, personalizacion);
    opciones.serverSide = modo === "servidor";
    opciones.lengthMenu = [10, 25, 50];
    opciones.language = $.extend(true, {}, opciones.language, {
      info: "_START_-_END_ de _TOTAL_",
    });

    if (opciones.ajax == null || opciones.ajax === false) {
      delete opciones.ajax;
    }
    if (modo === "servidor" && !opciones.ajax) {
      throw new Error("El modo servidor requiere una URL o una configuración AJAX.");
    }
    if (filtrosExternos.length > 0 && !opciones.ajax) {
      throw new Error("Los filtros externos requieren una fuente AJAX.");
    }
    if (filtrosExternos.length > 0 && !mostrarBuscador) {
      opciones.searching = false;
    } else if (mostrarBuscador) {
      opciones.searching = true;
    }

    if (filtrosExternos.length > 0) {
      if (typeof opciones.ajax === "function") {
        throw new TypeError("Los filtros externos requieren opciones.ajax como objeto o URL.");
      }
      if (typeof opciones.ajax === "string") {
        opciones.ajax = { url: opciones.ajax, type: "GET" };
      }
      if (!opciones.ajax || typeof opciones.ajax !== "object") {
        throw new TypeError("Las opciones AJAX deben ser un objeto o una URL.");
      }
      const datosOriginales = opciones.ajax.data;
      opciones.ajax.data = function (datos, ajustes) {
        let datosEnvio = datos;
        if (typeof datosOriginales === "function") {
          const resultado = datosOriginales.call(this, datos, ajustes);
          if (resultado !== undefined) {
            datosEnvio = resultado;
          }
        } else if (datosOriginales && typeof datosOriginales === "object") {
          datosEnvio = $.extend(true, {}, datos, datosOriginales);
        }

        const valoresFiltros = {};
        filtrosExternos.forEach(function (filtro) {
          valoresFiltros[filtro.parametro] = filtro.elemento.val();
        });

        if (typeof datosEnvio === "string") {
          const serializados = $.param(valoresFiltros);
          return datosEnvio + (datosEnvio ? "&" : "") + serializados;
        }
        if (!datosEnvio || typeof datosEnvio !== "object") {
          throw new TypeError("ajax.data debe producir un objeto o una cadena de parámetros.");
        }
        return $.extend(datosEnvio, valoresFiltros);
      };
    }

    const $tablaElemento = $(selector);
    if (!$tablaElemento.length) {
      throw new Error("No se encontró la tabla indicada por el selector.");
    }
    const espacioEvento = ".contableTabla" + (++contadorTablas);
    let $filaTotales = null;
    let posicionesTotales = {};
    let totalesServidor = null;

    if (configuracionTotales) {
      const definicionesColumnas = opciones.columns || columnas || [];
      const cantidadColumnas = definicionesColumnas.length ||
        $tablaElemento.find("thead th").length;
      if (!cantidadColumnas) {
        throw new Error("La tabla requiere columnas para ubicar la fila de totales.");
      }

      Object.keys(configuracionTotales.campos).forEach(function (alias) {
        const campo = configuracionTotales.campos[alias];
        const indice = definicionesColumnas.findIndex(function (definicion) {
          return definicion && typeof definicion === "object" && definicion.data === campo;
        });
        if (indice < 1) {
          throw new Error(
            "El campo totalizable '" + campo + "' debe corresponder a una columna después de la etiqueta."
          );
        }
        posicionesTotales[alias] = indice;
      });

      let $tfoot = $tablaElemento.children("tfoot");
      if (!$tfoot.length) {
        $tfoot = $("<tfoot/>").appendTo($tablaElemento);
      }
      const $fila = $("<tr/>", { class: "table-total" });
      for (let indice = 0; indice < cantidadColumnas; indice += 1) {
        const $celda = $("<th/>", { scope: "col" });
        if (indice === 0) {
          $celda.text(configuracionTotales.etiqueta);
        }
        $fila.append($celda);
      }
      $tfoot.empty().append($fila);
      $filaTotales = $fila;

    }

    const tabla = new DataTable(selector, opciones);

    if (configuracionTotales && modo === "servidor") {
      tabla.on("xhr", function (_evento, _ajustes, json) {
        if (!json || !json.totales || typeof json.totales !== "object") {
          throw new Error("La respuesta del servidor debe incluir el objeto 'totales'.");
        }
        totalesServidor = json.totales;
      });
    }

    if (filtrosExternos.length > 0) {
      filtrosExternos.forEach(function (filtro) {
        filtro.elemento.on("change" + espacioEvento, function () {
          tabla.ajax.reload();
        });
      });
    }

    if (configuracionTotales) {
      const actualizarTotales = function () {
        let valores;
        if (modo === "servidor") {
          if (totalesServidor === null) {
            return;
          }
          valores = totalesServidor;
        } else {
          valores = {};
          Object.keys(configuracionTotales.campos).forEach(function (alias) {
            valores[alias] = 0;
          });
          tabla.rows({ search: "applied" }).data().toArray().forEach(function (fila) {
            Object.keys(configuracionTotales.campos).forEach(function (alias) {
              const campo = configuracionTotales.campos[alias];
              const numero = valorNumerico(valorDeFila(fila, campo), "El total de " + alias);
              valores[alias] += Math.round(numero * 100);
            });
          });
          Object.keys(configuracionTotales.campos).forEach(function (alias) {
            valores[alias] /= 100;
          });
        }

        Object.keys(configuracionTotales.campos).forEach(function (alias) {
          if (!Object.prototype.hasOwnProperty.call(valores, alias)) {
            throw new Error("La respuesta de totales no contiene el alias '" + alias + "'.");
          }
          const indice = posicionesTotales[alias];
          const numero = valorNumerico(valores[alias], "El total de " + alias);
          $filaTotales.children().eq(indice)
            .addClass("num col-num")
            .html(Contable.moneda(numero, {
              showSymbol: configuracionTotales.mostrarSimbolo,
              zeroAsDash: configuracionTotales.ceroComoGuion,
            }));
        });

        const cuadre = configuracionTotales.cuadre;
        const desbalanceado = cuadre
          ? Math.abs(
              valorNumerico(valores[cuadre.debe], "El total de " + cuadre.debe) -
              valorNumerico(valores[cuadre.haber], "El total de " + cuadre.haber)
            ) > 0.005
          : false;
        $filaTotales.toggleClass("is-unbalanced", desbalanceado);
        if (desbalanceado) {
          $filaTotales.children().eq(posicionesTotales[cuadre.debe])
            .addClass("is-unbalanced");
          $filaTotales.children().eq(posicionesTotales[cuadre.haber])
            .addClass("is-unbalanced");
          const $etiqueta = $filaTotales.children().eq(0);
          if (!$etiqueta.find(".bi-exclamation-triangle-fill").length) {
            $etiqueta.append(" ").append($("<i/>", {
              class: "bi bi-exclamation-triangle-fill",
              role: "img",
              "aria-label": "Debe y Haber no cuadran",
              title: "Debe y Haber no cuadran",
            }));
          }
        } else {
          $filaTotales.children().removeClass("is-unbalanced");
          $filaTotales.children().eq(0).find(".bi-exclamation-triangle-fill").remove();
        }
      };

      tabla.on("draw", actualizarTotales);
      actualizarTotales();
    }

    if (descuadre && !configuracionTotales) {
      const actualizarDescuadre = function () {
        let debeCentavos = 0;
        let haberCentavos = 0;
        tabla.rows({ search: "applied" }).data().toArray().forEach(function (fila) {
          const debe = Number(fila[descuadre.debe]);
          const haber = Number(fila[descuadre.haber]);
          if (!Number.isFinite(debe) || !Number.isFinite(haber)) {
            throw new TypeError("Los campos de debe y haber deben contener valores numéricos.");
          }
          debeCentavos += Math.round(debe * 100);
          haberCentavos += Math.round(haber * 100);
        });
        $(tabla.table().node())
          .find(selectorFila)
          .toggleClass("is-unbalanced", debeCentavos !== haberCentavos);
      };

      tabla.on("draw", actualizarDescuadre);
      actualizarDescuadre();
    }

    return tabla;
  };
})(jQuery);
