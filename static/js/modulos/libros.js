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

  function formatearFechaCorta(fechaIso) {
    const partes = String(fechaIso || "").split("-");
    return partes.length === 3 ? `${partes[2]}/${partes[1]}/${partes[0]}` : String(fechaIso || "");
  }

  function escaparCsv(valor) {
    const texto = String(valor ?? "").replace(/"/g, '""');
    return `"${texto}"`;
  }

  function iniciarDiario() {
    const seccion = document.getElementById("libro-diario");
    if (!seccion) return;

    const formulario = document.getElementById("filtros-libro-diario");
    const estado = document.getElementById("estado-libro-diario");
    const resultados = document.getElementById("resultados-libro-diario");
    const listaAsientos = document.getElementById("lista-asientos-diario");
    const resumenTotales = document.getElementById("resumen-totales-diario");
    const fechaDesde = document.getElementById("fecha_desde");
    const fechaHasta = document.getElementById("fecha_hasta");
    const selectTipo = document.getElementById("tipo_comprobante");
    const btnImprimir = document.getElementById("btn-imprimir-diario");
    const btnExportarCsv = document.getElementById("btn-exportar-diario-csv");
    let ultimosAsientos = [];

    function crearTarjetaAsiento(comprobante) {
      const tipoSlug = String(comprobante.tipo || "ajuste").toLowerCase();
      const tarjeta = document.createElement("div");
      tarjeta.className = `card mb-3 diario-asiento diario-asiento--${tipoSlug}`;

      const encabezado = document.createElement("div");
      encabezado.className = `card-header diario-asiento__header diario-asiento__header--${tipoSlug}`;

      const filaSup = document.createElement("div");
      filaSup.className = "d-flex flex-wrap justify-content-between align-items-center gap-2";

      const izquierda = document.createElement("div");
      const titulo = document.createElement("strong");
      titulo.textContent = `Asiento N° ${comprobante.numero}`;
      const badge = document.createElement("span");
      badge.className = "badge bg-light text-dark ms-2";
      badge.textContent = capitalizarTipo(comprobante.tipo);
      izquierda.append(titulo, badge);

      const derecha = document.createElement("div");
      derecha.className = "small";
      const lblFecha = document.createElement("strong");
      lblFecha.textContent = "Fecha: ";
      derecha.append(lblFecha, document.createTextNode(formatearFechaCorta(comprobante.fecha)));
      filaSup.append(izquierda, derecha);
      encabezado.append(filaSup);

      if (comprobante.concepto) {
        const glosa = document.createElement("div");
        glosa.className = "mt-1 small diario-asiento__glosa";
        glosa.textContent = comprobante.referencia
          ? `${comprobante.concepto} · Ref.: ${comprobante.referencia}`
          : comprobante.concepto;
        encabezado.append(glosa);
      }

      const cuerpoCard = document.createElement("div");
      cuerpoCard.className = "card-body p-0";
      const responsive = document.createElement("div");
      responsive.className = "table-responsive";
      const tabla = document.createElement("table");
      tabla.className = "table table-sm table-hover align-middle mb-0 diario-asiento__tabla";

      const thead = document.createElement("thead");
      thead.className = "table-light";
      const trHead = document.createElement("tr");
      [
        { texto: "Código", clase: "diario-col-codigo" },
        { texto: "Cuenta", clase: "" },
        { texto: "DEBE", clase: "text-end diario-col-monto" },
        { texto: "HABER", clase: "text-end diario-col-monto" },
      ].forEach((col) => {
        const th = document.createElement("th");
        th.scope = "col";
        if (col.clase) th.className = col.clase;
        th.textContent = col.texto;
        trHead.append(th);
      });
      thead.append(trHead);

      const tbody = document.createElement("tbody");
      comprobante.lineas.forEach((linea) => {
        const tr = document.createElement("tr");

        const tdCod = document.createElement("td");
        const code = document.createElement("code");
        code.className = "diario-codigo";
        code.textContent = linea.cuenta_codigo;
        tdCod.append(code);

        const tdCta = document.createElement("td");
        if (Number(linea.haber) > 0 && Number(linea.debe) === 0) {
          tdCta.classList.add("asiento-cuenta-haber");
        }
        tdCta.textContent = linea.cuenta_nombre;
        const desc = typeof linea.descripcion === "string" ? linea.descripcion.trim() : "";
        if (desc && desc !== String(comprobante.concepto || "").trim()) {
          const detalle = document.createElement("div");
          detalle.className = "small text-muted";
          detalle.textContent = desc;
          tdCta.append(detalle);
        }

        const tdDebe = document.createElement("td");
        tdDebe.className = "text-end monto-tabla";
        if (Number(linea.debe) > 0) {
          const strongDebe = document.createElement("strong");
          mostrarImporte(strongDebe, linea.debe);
          tdDebe.append(strongDebe);
        } else {
          tdDebe.classList.add("text-muted");
          tdDebe.textContent = "-";
        }

        const tdHaber = document.createElement("td");
        tdHaber.className = "text-end monto-tabla";
        if (Number(linea.haber) > 0) {
          const strongHaber = document.createElement("strong");
          mostrarImporte(strongHaber, linea.haber);
          tdHaber.append(strongHaber);
        } else {
          tdHaber.classList.add("text-muted");
          tdHaber.textContent = "-";
        }

        tr.append(tdCod, tdCta, tdDebe, tdHaber);
        tbody.append(tr);
      });

      const trTotal = document.createElement("tr");
      trTotal.className = "table-active fw-bold";
      const tdLbl = document.createElement("td");
      tdLbl.colSpan = 2;
      tdLbl.className = "text-end";
      tdLbl.textContent = "TOTALES:";
      const tdTotDebe = document.createElement("td");
      tdTotDebe.className = "text-end monto-tabla";
      mostrarImporte(tdTotDebe, comprobante.total_debe);
      const tdTotHaber = document.createElement("td");
      tdTotHaber.className = "text-end monto-tabla";
      mostrarImporte(tdTotHaber, comprobante.total_haber);
      trTotal.append(tdLbl, tdTotDebe, tdTotHaber);
      tbody.append(trTotal);

      tabla.append(thead, tbody);
      responsive.append(tabla);
      cuerpoCard.append(responsive);
      tarjeta.append(encabezado, cuerpoCard);
      return tarjeta;
    }

    function exportarCsv() {
      if (!ultimosAsientos.length) {
        if (window.Contable && window.Contable.mensaje) {
          window.Contable.mensaje("info", "No hay asientos para exportar.");
        }
        return;
      }
      const filas = [
        ["Fecha", "Asiento", "Tipo", "Concepto", "Codigo", "Cuenta", "Descripcion", "Debe", "Haber"].map(escaparCsv).join(","),
      ];
      ultimosAsientos.forEach((comp) => {
        comp.lineas.forEach((linea) => {
          filas.push(
            [
              formatearFechaCorta(comp.fecha),
              comp.numero,
              capitalizarTipo(comp.tipo),
              comp.concepto,
              linea.cuenta_codigo,
              linea.cuenta_nombre,
              linea.descripcion || "",
              linea.debe,
              linea.haber,
            ].map(escaparCsv).join(",")
          );
        });
      });
      const blob = new Blob(["\uFEFF" + filas.join("\r\n")], { type: "text/csv;charset=utf-8;" });
      const enlace = document.createElement("a");
      enlace.href = URL.createObjectURL(blob);
      enlace.download = `libro_diario_${fechaDesde.value}_${fechaHasta.value}.csv`;
      document.body.appendChild(enlace);
      enlace.click();
      enlace.remove();
      URL.revokeObjectURL(enlace.href);
    }

    async function consultar(evento) {
      if (evento) evento.preventDefault();
      mostrarEstado(estado, "Cargando movimientos…", "info");
      resultados.hidden = true;
      listaAsientos.hidden = true;
      resumenTotales.hidden = true;

      const parametros = new URLSearchParams({
        fecha_desde: fechaDesde.value,
        fecha_hasta: fechaHasta.value,
      });
      if (selectTipo && selectTipo.value) {
        parametros.set("tipo", selectTipo.value);
      }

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

        ultimosAsientos = datos.data || [];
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

        listaAsientos.replaceChildren();
        ultimosAsientos.forEach((comprobante) => {
          listaAsientos.append(crearTarjetaAsiento(comprobante));
        });

        resultados.hidden = false;
        if (ultimosAsientos.length === 0) {
          mostrarEstado(estado, "No hay movimientos para el periodo seleccionado.", "info");
        } else {
          ocultarEstado(estado);
          listaAsientos.hidden = false;
          resumenTotales.hidden = false;
        }
      } catch (error) {
        ultimosAsientos = [];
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
    const btnImprimirMayor = document.getElementById("btn-imprimir-mayor");
    if (btnImprimirMayor) {
      btnImprimirMayor.addEventListener("click", () => window.print());
    }
    formulario.addEventListener("submit", consultar);
    if (selectTipo) selectTipo.addEventListener("change", consultar);
    if (btnImprimir) btnImprimir.addEventListener("click", () => window.print());
    if (btnExportarCsv) btnExportarCsv.addEventListener("click", exportarCsv);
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

          const tdDebe = document.createElement("td");
          tdDebe.className = "text-end monto-tabla";
          if (Number(movimiento.debe) > 0) {
            tdDebe.classList.add("text-success", "fw-semibold");
            mostrarImporte(tdDebe, movimiento.debe);
          } else {
            tdDebe.classList.add("text-muted");
            tdDebe.textContent = "-";
          }

          const tdHaber = document.createElement("td");
          tdHaber.className = "text-end monto-tabla";
          if (Number(movimiento.haber) > 0) {
            tdHaber.classList.add("text-danger", "fw-semibold");
            mostrarImporte(tdHaber, movimiento.haber);
          } else {
            tdHaber.classList.add("text-muted");
            tdHaber.textContent = "-";
          }

          const tdSaldo = document.createElement("td");
          const saldoNum = Number(movimiento.saldo_acumulado) || 0;
          tdSaldo.className = `text-end monto-tabla fw-bold ${saldoNum >= 0 ? "text-success" : "text-danger"}`;
          mostrarImporte(tdSaldo, movimiento.saldo_acumulado);

          fila.append(tdDebe, tdHaber, tdSaldo);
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
    const btnImprimirMayor = document.getElementById("btn-imprimir-mayor");
    if (btnImprimirMayor) {
      btnImprimirMayor.addEventListener("click", () => window.print());
    }
    formulario.addEventListener("submit", consultar);
    cuenta.addEventListener("change", () => {
      if (cuenta.value) consultar();
    });
    cargarCuentas();
  }

  iniciarDiario();
  iniciarMayor();
})();
