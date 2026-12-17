/* Scripts del módulo libros. Cargar únicamente en extra_js usando window.Contable. */
(() => {
  function mostrarEstado(estado, mensaje, tipo) {
    const iconos = {
      danger: "bi-exclamation-triangle-fill",
      info: "bi-info-circle-fill",
    };
    const icono = document.createElement("i");
    icono.className = `bi ${iconos[tipo] || "bi-info-circle-fill"}`;
    icono.setAttribute("aria-hidden", "true");
    estado.className = `alert alert-${tipo} libros-alerta d-flex align-items-center gap-2`;
    estado.replaceChildren(icono, document.createTextNode(mensaje));
    estado.hidden = false;
  }

  function ocultarEstado(estado) {
    estado.hidden = true;
    estado.classList.add("d-none");
  }

  function mensajeError(datos, mensajePredeterminado) {
    const detalle = Object.values(datos.errores || {}).flat().join(" ");
    return detalle || datos.mensaje || mensajePredeterminado;
  }

  function capitalizarTipo(tipo) {
    const texto = String(tipo ?? "").toLocaleLowerCase("es");
    return texto ? texto[0].toLocaleUpperCase("es") + texto.slice(1) : "";
  }

  function mostrarDescripcion(descripcion) {
    return typeof descripcion === "string" && descripcion.trim()
      ? descripcion
      : "—";
  }

  function fechaLocal(fecha) {
    const anio = fecha.getFullYear();
    const mes = String(fecha.getMonth() + 1).padStart(2, "0");
    const dia = String(fecha.getDate()).padStart(2, "0");
    return `${anio}-${mes}-${dia}`;
  }

  function agregarCelda(fila, valor, clase) {
    const celda = document.createElement("td");
    if (clase) celda.className = clase;
    celda.textContent = valor ?? "";
    fila.append(celda);
    return celda;
  }

  function mostrarImporte(elemento, valor) {
    elemento.innerHTML = window.Contable.moneda(valor);
  }

  function agregarImporte(fila, valor) {
    const celda = agregarCelda(fila, "", "text-end monto-tabla");
    mostrarImporte(celda, valor);
  }

  function agregarCuenta(fila, codigo, nombre) {
    const celda = document.createElement("td");
    const codigoCuenta = document.createElement("span");
    codigoCuenta.className = "font-mono";
    codigoCuenta.textContent = codigo;
    celda.append(codigoCuenta, document.createTextNode(` – ${nombre}`));
    fila.append(celda);
  }

  function mostrarCuenta(elemento, codigo, nombre) {
    const codigoCuenta = document.createElement("span");
    codigoCuenta.className = "font-mono";
    codigoCuenta.textContent = codigo;
    elemento.replaceChildren(codigoCuenta, document.createTextNode(` – ${nombre}`));
  }

  function iniciarDiario() {
    const seccion = document.getElementById("libro-diario");
    if (!seccion) return;

    const formulario = document.getElementById("filtros-libro-diario");
    const estado = document.getElementById("estado-libro-diario");
    const resultados = document.getElementById("resultados-libro-diario");
    const tabla = document.getElementById("tabla-libro-diario");
    const cuerpo = document.getElementById("movimientos-libro-diario");
    const fechaDesde = document.getElementById("fecha_desde");
    const fechaHasta = document.getElementById("fecha_hasta");

    async function consultar(evento) {
      if (evento) evento.preventDefault();
      mostrarEstado(estado, "Cargando movimientos…", "info");
      resultados.hidden = true;
      tabla.hidden = true;

      const parametros = new URLSearchParams({
        fecha_desde: fechaDesde.value,
        fecha_hasta: fechaHasta.value,
      });

      try {
        const respuesta = await fetch(`${seccion.dataset.urlDatos}?${parametros}`, {
          headers: { Accept: "application/json" },
        });
        const datos = await respuesta.json();
        if (!respuesta.ok || datos.ok === false) {
          throw new Error(
            mensajeError(datos, "No fue posible consultar el libro diario.")
          );
        }

        document.getElementById("total-comprobantes").textContent =
          String(datos.totales.comprobantes);
        mostrarImporte(document.getElementById("total-debe"), datos.totales.total_debe);
        mostrarImporte(document.getElementById("total-haber"), datos.totales.total_haber);
        mostrarImporte(
          document.getElementById("total-debe-tabla-diario"),
          datos.totales.total_debe
        );
        mostrarImporte(
          document.getElementById("total-haber-tabla-diario"),
          datos.totales.total_haber
        );
        const totalesDescuadrados =
          datos.totales.total_debe !== datos.totales.total_haber;
        const filaTotales = document.getElementById("totales-libro-diario");
        filaTotales.classList.toggle("libros-totales--descuadrados", totalesDescuadrados);
        document.getElementById("alerta-totales-libro-diario").hidden =
          !totalesDescuadrados;

        cuerpo.replaceChildren();
        datos.data.forEach((comprobante) => {
          comprobante.lineas.forEach((linea) => {
            const fila = document.createElement("tr");
            agregarCelda(fila, comprobante.fecha, "text-center font-mono");
            agregarCelda(fila, comprobante.numero, "font-mono");
            agregarCelda(fila, capitalizarTipo(comprobante.tipo));
            agregarCuenta(fila, linea.cuenta_codigo, linea.cuenta_nombre);
            agregarCelda(fila, comprobante.concepto);
            agregarCelda(fila, mostrarDescripcion(linea.descripcion));
            agregarImporte(fila, linea.debe);
            agregarImporte(fila, linea.haber);
            cuerpo.append(fila);
          });
        });

        resultados.hidden = false;
        if (datos.data.length === 0) {
          mostrarEstado(estado, "No hay movimientos para el periodo seleccionado.", "info");
        } else {
          ocultarEstado(estado);
          tabla.hidden = false;
        }
      } catch (error) {
        mostrarEstado(
          estado,
          error.message || "No fue posible cargar el libro diario.",
          "danger"
        );
      }
    }

    const hoy = new Date();
    fechaDesde.value = fechaLocal(new Date(hoy.getFullYear(), hoy.getMonth(), 1));
    fechaHasta.value = fechaLocal(new Date(hoy.getFullYear(), hoy.getMonth() + 1, 0));
    formulario.addEventListener("submit", consultar);
    consultar();
  }

  function iniciarMayor() {
    const seccion = document.getElementById("libro-mayor");
    if (!seccion) return;

    const formulario = document.getElementById("filtros-libro-mayor");
    const cuenta = document.getElementById("cuenta_id");
    const fechaDesde = document.getElementById("fecha_desde");
    const fechaHasta = document.getElementById("fecha_hasta");
    const botonConsultar = document.getElementById("consultar-libro-mayor");
    const estado = document.getElementById("estado-libro-mayor");
    const resultados = document.getElementById("resultados-libro-mayor");
    const tabla = document.getElementById("tabla-libro-mayor");
    const cuerpo = document.getElementById("movimientos-libro-mayor");

    async function cargarCuentas() {
      try {
        const respuesta = await fetch(seccion.dataset.urlCuentas, {
          headers: { Accept: "application/json" },
        });
        const datos = await respuesta.json();
        if (!respuesta.ok || datos.ok === false) {
          throw new Error(mensajeError(datos, "No fue posible cargar las cuentas."));
        }

        const cuentas = datos.data;
        cuenta.replaceChildren();
        const opcionInicial = document.createElement("option");
        opcionInicial.value = "";
        opcionInicial.textContent = "Selecciona una cuenta";
        cuenta.append(opcionInicial);
        cuentas.forEach((item) => {
          const opcion = document.createElement("option");
          opcion.value = item.id;
          opcion.textContent = `${item.codigo} – ${item.nombre}`;
          cuenta.append(opcion);
        });
        cuenta.disabled = cuentas.length === 0;
        botonConsultar.disabled = cuentas.length === 0;
        if (cuentas.length === 0) {
          mostrarEstado(estado, "No hay cuentas de detalle activas disponibles.", "info");
        } else {
          mostrarEstado(
            estado,
            "Selecciona una cuenta y un periodo para consultar sus movimientos.",
            "info"
          );
        }
      } catch (error) {
        mostrarEstado(
          estado,
          error.message || "No fue posible cargar las cuentas.",
          "danger"
        );
        cuenta.disabled = true;
        botonConsultar.disabled = true;
      }
    }

    async function consultar(evento) {
      if (evento) evento.preventDefault();
      if (!formulario.reportValidity()) return;

      mostrarEstado(estado, "Cargando movimientos…", "info");
      resultados.hidden = true;
      tabla.hidden = true;

      const parametros = new URLSearchParams({
        fecha_desde: fechaDesde.value,
        fecha_hasta: fechaHasta.value,
        cuenta_id: cuenta.value,
      });

      try {
        const respuesta = await fetch(`${seccion.dataset.urlDatos}?${parametros}`, {
          headers: { Accept: "application/json" },
        });
        const datos = await respuesta.json();
        if (!respuesta.ok || datos.ok === false) {
          throw new Error(
            mensajeError(datos, "No fue posible consultar el libro mayor.")
          );
        }

        mostrarCuenta(
          document.getElementById("nombre-cuenta-libro-mayor"),
          datos.cuenta.codigo,
          datos.cuenta.nombre
        );
        const etiquetasNaturaleza = {
          deudora: "Deudora",
          acreedora: "Acreedora",
        };
        const etiquetaNaturaleza = etiquetasNaturaleza[datos.cuenta.naturaleza];
        if (!etiquetaNaturaleza) {
          throw new Error("La naturaleza de la cuenta no es válida.");
        }
        const badgeNaturaleza = document.getElementById("naturaleza-cuenta-libro-mayor");
        badgeNaturaleza.textContent = etiquetaNaturaleza;
        badgeNaturaleza.hidden = false;
        mostrarImporte(document.getElementById("saldo-anterior"), datos.saldo_anterior);
        mostrarImporte(document.getElementById("total-debe-mayor"), datos.totales.total_debe);
        mostrarImporte(document.getElementById("total-haber-mayor"), datos.totales.total_haber);
        mostrarImporte(document.getElementById("saldo-final"), datos.totales.saldo_final);
        mostrarImporte(
          document.getElementById("total-debe-tabla-mayor"),
          datos.totales.total_debe
        );
        mostrarImporte(
          document.getElementById("total-haber-tabla-mayor"),
          datos.totales.total_haber
        );
        mostrarImporte(
          document.getElementById("saldo-final-tabla-mayor"),
          datos.totales.saldo_final
        );

        cuerpo.replaceChildren();
        datos.data.forEach((movimiento) => {
          const fila = document.createElement("tr");
          agregarCelda(fila, movimiento.fecha, "text-center font-mono");
          agregarCelda(fila, movimiento.comprobante_numero, "font-mono");
          agregarCelda(fila, movimiento.referencia || "—");
          agregarCelda(fila, movimiento.concepto);
          agregarCelda(fila, mostrarDescripcion(movimiento.descripcion));
          agregarImporte(fila, movimiento.debe);
          agregarImporte(fila, movimiento.haber);
          agregarImporte(fila, movimiento.saldo_acumulado);
          cuerpo.append(fila);
        });

        resultados.hidden = false;
        if (datos.data.length === 0) {
          mostrarEstado(
            estado,
            "No hay movimientos para la cuenta y el periodo seleccionados.",
            "info"
          );
        } else {
          ocultarEstado(estado);
          tabla.hidden = false;
        }
      } catch (error) {
        mostrarEstado(
          estado,
          error.message || "No fue posible cargar el libro mayor.",
          "danger"
        );
      }
    }

    const hoy = new Date();
    fechaDesde.value = fechaLocal(new Date(hoy.getFullYear(), hoy.getMonth(), 1));
    fechaHasta.value = fechaLocal(new Date(hoy.getFullYear(), hoy.getMonth() + 1, 0));
    formulario.addEventListener("submit", consultar);
    cuenta.addEventListener("change", () => {
      if (cuenta.value) consultar();
    });
    cargarCuentas();
  }

  iniciarDiario();
  iniciarMayor();
})();
