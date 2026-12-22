(() => {
  const formatoMoneda = new Intl.NumberFormat("es-BO", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  let graficoMensual = null;
  let ultimosDatosReporte = null;
  let tipoReporteActual = null;

  function escaparCsv(valor) {
    return `"${String(valor ?? "").replace(/"/g, '""')}"`;
  }

  function descargarCsv(nombreArchivo, encabezados, filas) {
    const lineas = [encabezados.map(escaparCsv).join(",")];
    filas.forEach((fila) => lineas.push(fila.map(escaparCsv).join(",")));
    const blob = new Blob(["\uFEFF" + lineas.join("\r\n")], { type: "text/csv;charset=utf-8;" });
    const enlace = document.createElement("a");
    enlace.href = URL.createObjectURL(blob);
    enlace.download = nombreArchivo;
    document.body.appendChild(enlace);
    enlace.click();
    enlace.remove();
    URL.revokeObjectURL(enlace.href);
  }

  function crearTarjetaSeccion(titulo, claseHeader, columnas, filas, filasPie) {
    const card = crearElemento("section", "card h-100 shadow-sm reporte-seccion-card");
    const hdr = crearElemento("div", `card-header ${claseHeader}`);
    hdr.append(crearElemento("h2", "h6 fw-bold mb-0", titulo));
    const responsive = crearElemento("div", "table-responsive");
    const tabla = crearElemento("table", "table table-sm table-hover align-middle mb-0");
    const thead = document.createElement("thead");
    thead.className = "table-light";
    const trHead = document.createElement("tr");
    columnas.forEach((col) => {
      const th = crearElemento("th", col.clase || "", col.etiqueta);
      th.scope = "col";
      trHead.append(th);
    });
    thead.append(trHead);

    const tbody = document.createElement("tbody");
    if (!filas.length) {
      const trVacio = document.createElement("tr");
      const tdVacio = crearElemento("td", "text-center text-muted py-3", "Sin movimientos en el periodo.");
      tdVacio.colSpan = columnas.length;
      trVacio.append(tdVacio);
      tbody.append(trVacio);
    } else {
      filas.forEach((fila) => {
        const tr = document.createElement("tr");
        if (fila._claseFila) tr.className = fila._claseFila;
        columnas.forEach((col) => {
          const val = fila[col.campo];
          const esNeg = col.moneda && Number(val) < 0;
          const td = document.createElement("td");
          if (col.clase) td.className = col.clase;
          if (col.moneda) {
            td.classList.add("text-end", "font-mono", "num");
            if (esNeg) td.classList.add("num-neg");
            td.textContent = importe(val);
          } else if (col.codigo) {
            const code = crearElemento("code", "diario-codigo", texto(val));
            td.append(code);
          } else if (col.render) {
            td.append(col.render(fila));
          } else {
            td.textContent = texto(val);
          }
          tr.append(td);
        });
        tbody.append(tr);
      });
    }

    const tfoot = document.createElement("tfoot");
    (filasPie || []).forEach((pie) => {
      const trPie = document.createElement("tr");
      trPie.className = pie.clase || "table-light fw-bold";
      const tdLbl = crearElemento("td", pie.claseEtiqueta || "text-end", pie.etiqueta);
      tdLbl.colSpan = Math.max(1, columnas.length - 1);
      const montoNum = Number(pie.valor) || 0;
      const tdVal = crearElemento(
        "td",
        `text-end font-mono num${montoNum < 0 ? " num-neg" : ""}`,
        `Bs ${importe(montoNum)}`
      );
      trPie.append(tdLbl, tdVal);
      tfoot.append(trPie);
    });

    tabla.append(thead, tbody);
    if (filasPie && filasPie.length) tabla.append(tfoot);
    responsive.append(tabla);
    card.append(hdr, responsive);
    return card;
  }

  function fechaLocal(fecha) {
    const anio = fecha.getFullYear();
    const mes = String(fecha.getMonth() + 1).padStart(2, "0");
    const dia = String(fecha.getDate()).padStart(2, "0");
    return `${anio}-${mes}-${dia}`;
  }

  function mostrarEstado(estado, mensaje, tipo) {
    const iconos = {
      info: "bi-info-circle",
      danger: "bi-exclamation-triangle",
      success: "bi-check-circle",
    };
    const icono = crearElemento("i", `bi ${iconos[tipo] || iconos.info}`);
    icono.setAttribute("aria-hidden", "true");
    const textoEstado = crearElemento("span", "", mensaje);
    estado.className = `alert alert-${tipo} reportes-alerta`;
    estado.replaceChildren(icono, textoEstado);
    estado.hidden = false;
  }

  function mensajeError(datos, mensajePredeterminado) {
    const errores = datos && datos.errores ? datos.errores : {};
    const detalle = Object.values(errores).flat().join(" ");
    return detalle || (datos && datos.mensaje) || mensajePredeterminado;
  }

  function texto(valor) {
    if (valor === null || valor === undefined || valor === "") return "—";
    return String(valor);
  }

  function importe(valor) {
    const numero = Number(valor);
    if (!Number.isFinite(numero)) return texto(valor);
    const importeAbsoluto = formatoMoneda.format(Math.abs(numero));
    return numero < 0 ? `(${importeAbsoluto})` : importeAbsoluto;
  }

  function crearElemento(nombre, clase, contenido) {
    const elemento = document.createElement(nombre);
    if (clase) elemento.className = clase;
    if (contenido !== undefined) elemento.textContent = contenido;
    return elemento;
  }

  function renderizarIndicadores(contenedor, indicadores) {
    if (!indicadores.length) return;
    const fila = crearElemento("div", "row g-3 mb-4");
    indicadores.forEach((indicador) => {
      const columna = crearElemento("div", "col-12 col-md-6 col-xl-3");
      const tarjeta = crearElemento("div", "card card-body h-100 reportes-kpi");
      const valor = crearElemento(
        "strong",
        `reportes-kpi__valor${indicador.moneda ? " font-mono" : ""}`,
        indicador.moneda ? importe(indicador.valor) : texto(indicador.valor)
      );
      if (indicador.moneda && Number(indicador.valor) < 0) {
        valor.classList.add("num-neg");
      }
      tarjeta.append(
        crearElemento("span", "small text-muted", indicador.etiqueta),
        valor
      );
      columna.append(tarjeta);
      fila.append(columna);
    });
    contenedor.append(fila);
  }

  function renderizarTabla(contenedor, titulo, columnas, filas) {
    const tarjeta = crearElemento("section", "card mb-4");
    const encabezado = crearElemento("div", "card-header bg-white");
    encabezado.append(crearElemento("h2", "h6 fw-bold mb-0", titulo));
    const responsive = crearElemento("div", "table-responsive");
    const tabla = crearElemento("table", "table table-hover align-middle mb-0");
    const thead = document.createElement("thead");
    thead.className = "table-light";
    const filaEncabezado = document.createElement("tr");
    columnas.forEach((columna) => {
      const th = crearElemento("th", columna.moneda ? "text-end" : "", columna.etiqueta);
      th.scope = "col";
      filaEncabezado.append(th);
    });
    thead.append(filaEncabezado);
    const tbody = document.createElement("tbody");
    if (!filas.length) {
      const filaVacia = document.createElement("tr");
      const celda = crearElemento("td", "text-center text-muted py-4", "Sin datos para mostrar.");
      celda.colSpan = columnas.length;
      filaVacia.append(celda);
      tbody.append(filaVacia);
    } else {
      filas.forEach((fila) => {
        const tr = document.createElement("tr");
        columnas.forEach((columna) => {
          const esNegativo = columna.moneda && Number(fila[columna.campo]) < 0;
          const celda = crearElemento(
            "td",
            columna.moneda ? `text-end num${esNegativo ? " num-neg" : ""}` : "",
            columna.moneda ? importe(fila[columna.campo]) : texto(fila[columna.campo])
          );
          if (columna.estado) {
            const clasesEstado = {
              confirmado: "badge-estado--contabilizado",
              borrador: "badge-estado--pendiente",
              anulado: "badge-estado--anulado",
            };
            const badge = crearElemento(
              "span",
              `badge-estado ${clasesEstado[fila.estado] || "badge-estado--observado"}`,
              texto(fila[columna.campo])
            );
            celda.replaceChildren(badge);
          }
          tr.append(celda);
        });
        tbody.append(tr);
      });
    }
    const tfoot = document.createElement("tfoot");
    const filaPie = document.createElement("tr");
    const celdaPie = crearElemento(
      "td",
      "small text-muted",
      `${filas.length} ${filas.length === 1 ? "registro" : "registros"}`
    );
    celdaPie.colSpan = columnas.length;
    filaPie.append(celdaPie);
    tfoot.append(filaPie);
    tabla.append(thead, tbody, tfoot);
    responsive.append(tabla);
    tarjeta.append(encabezado, responsive);
    contenedor.append(tarjeta);
  }

  function destruirGraficoMensual() {
    if (graficoMensual) {
      graficoMensual.destroy();
      graficoMensual = null;
    }
  }

  function renderizarGraficoMensual(contenedor, serie) {
    destruirGraficoMensual();
    const tarjeta = crearElemento("section", "card mb-4 reportes-chart-card");
    const encabezado = crearElemento("div", "card-header bg-white");
    encabezado.append(crearElemento("h2", "h6 fw-bold mb-0", "Evolución mensual"));
    const cuerpo = crearElemento("div", "card-body");
    const grafico = crearElemento("div", "reportes-grafico");
    tarjeta.append(encabezado, cuerpo);
    cuerpo.append(grafico);

    if (!serie.length) {
      grafico.append(
        crearElemento(
          "p",
          "text-center text-muted py-4 mb-0",
          "No hay datos mensuales para mostrar."
        )
      );
      contenedor.append(tarjeta);
      return;
    }
    if (!window.Chart) {
      throw new Error("Chart.js no está disponible para mostrar el gráfico.");
    }

    const canvas = document.createElement("canvas");
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", "Evolución mensual de ingresos, gastos y resultado neto");
    grafico.append(canvas);
    contenedor.append(tarjeta);
    const valorGrafico = (valor) => {
      const numero = Number(valor);
      return Number.isFinite(numero) ? formatoMoneda.format(numero) : texto(valor);
    };

    graficoMensual = new window.Chart(canvas, {
      type: "bar",
      data: {
        labels: serie.map((mes) => mes.mes),
        datasets: [
          {
            label: "Ingresos",
            data: serie.map((mes) => Number(mes.ingresos)),
            backgroundColor: "#067647",
          },
          {
            label: "Gastos",
            data: serie.map((mes) => Number(mes.gastos)),
            backgroundColor: "#B42318",
            borderColor: "#0B1A5C",
            borderWidth: 1,
          },
          {
            type: "line",
            label: "Resultado neto",
            data: serie.map((mes) => Number(mes.neto)),
            borderColor: "#2F5BFF",
            backgroundColor: "#2F5BFF",
            pointBackgroundColor: "#2F5BFF",
            tension: 0.25,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: {
            grid: { color: "#EEF1F6" },
            ticks: { color: "#5B6678" },
          },
          y: {
            beginAtZero: true,
            grid: { color: "#EEF1F6" },
            ticks: {
              color: "#5B6678",
              callback: (valor) => valorGrafico(valor),
            },
          },
        },
        plugins: {
          tooltip: {
            backgroundColor: "#0B0F14",
            titleColor: "#FFFFFF",
            bodyColor: "#FFFFFF",
            callbacks: {
              label: (contexto) =>
                `${contexto.dataset.label}: Bs ${valorGrafico(contexto.raw)}`,
            },
          },
        },
      },
    });
  }

  function crearFilaTotalBalance(etiqueta, monto, destacar) {
    const numero = Number(monto) || 0;
    const tr = document.createElement("tr");
    if (destacar) tr.className = "table-light";
    const celdaEtiqueta = crearElemento("td", "fw-bold", etiqueta);
    celdaEtiqueta.colSpan = 2;
    const celdaMonto = crearElemento(
      "td",
      `text-end fw-bold font-mono num${numero < 0 ? " num-neg" : ""}`,
      importe(numero)
    );
    tr.append(celdaEtiqueta, celdaMonto);
    return tr;
  }

  function renderizarBalance(resultados, datos) {
    renderizarIndicadores(resultados, [
      { etiqueta: "Total activo", valor: datos.activo.total, moneda: true },
      { etiqueta: "Total pasivo", valor: datos.pasivo.total, moneda: true },
      { etiqueta: "Total patrimonio", valor: datos.patrimonio.total, moneda: true },
      {
        etiqueta: "Resultado del ejercicio (antes de IUE)",
        valor: datos.resultado_ejercicio,
        moneda: true,
      },
    ]);

    const columnasBalance = [
      { etiqueta: "Código", campo: "codigo", codigo: true, clase: "diario-col-codigo" },
      { etiqueta: "Cuenta", campo: "nombre" },
      { etiqueta: "Saldo (Bs)", campo: "saldo", moneda: true, clase: "text-end" },
    ];

    const grid = crearElemento("div", "row g-4 align-items-start");

    // Columna izquierda: ACTIVO
    const colIzq = crearElemento("div", "col-12 col-lg-6");
    colIzq.append(
      crearTarjetaSeccion(
        "ACTIVO",
        "reporte-hdr--activo",
        columnasBalance,
        datos.activo.data || [],
        [{ etiqueta: "TOTAL ACTIVO", valor: datos.activo.total, clase: "table-light fw-bold" }]
      )
    );

    // Columna derecha: PASIVO + PATRIMONIO + ECUACIÓN PATRIMONIAL
    const colDer = crearElemento("div", "col-12 col-lg-6 d-flex flex-column gap-4");
    colDer.append(
      crearTarjetaSeccion(
        "PASIVO",
        "reporte-hdr--pasivo",
        columnasBalance,
        datos.pasivo.data || [],
        [{ etiqueta: "TOTAL PASIVO", valor: datos.pasivo.total, clase: "table-light fw-bold" }]
      )
    );

    const resultadoNum = Number(datos.resultado_ejercicio) || 0;
    const tieneDetalleIngGto =
      datos.total_ingresos !== undefined && datos.total_gastos !== undefined;
    const filasPatrimonio = (datos.patrimonio.data || []).slice();
    const cardPatrimonio = crearTarjetaSeccion(
      "PATRIMONIO",
      "reporte-hdr--patrimonio",
      columnasBalance,
      filasPatrimonio,
      [
        { etiqueta: "Total Patrimonio", valor: datos.patrimonio.total, clase: "fw-semibold" },
        {
          etiqueta: "TOTAL PASIVO + PATRIMONIO + RESULTADO",
          valor: datos.total_pasivo_mas_patrimonio_y_resultado,
          clase: "table-light fw-bold",
        },
      ]
    );
    const tbodyPat = cardPatrimonio.querySelector("tbody");
    if (tbodyPat) {
      const trRes = document.createElement("tr");
      trRes.className = `fw-semibold ${resultadoNum >= 0 ? "text-success" : "text-danger"}`;
      const tdResLbl = document.createElement("td");
      tdResLbl.colSpan = 2;
      tdResLbl.append(
        crearElemento(
          "div",
          "",
          resultadoNum >= 0
            ? "Utilidad del ejercicio (antes de IUE)"
            : "Pérdida del ejercicio (antes de IUE)"
        )
      );
      if (tieneDetalleIngGto) {
        tdResLbl.append(
          crearElemento(
            "small",
            "text-muted fw-normal",
            `(Ingresos: Bs ${importe(datos.total_ingresos)} - Gastos: Bs ${importe(datos.total_gastos)})`
          )
        );
      }
      const tdResVal = crearElemento(
        "td",
        `text-end font-mono num${resultadoNum < 0 ? " num-neg" : ""}`,
        importe(resultadoNum)
      );
      trRes.append(tdResLbl, tdResVal);
      tbodyPat.append(trRes);
    }
    colDer.append(cardPatrimonio);

    const cuadrado = datos.balance_verificacion === true;
    const cardEq = crearElemento(
      "section",
      `card reporte-ecuacion ${cuadrado ? "reporte-ecuacion--ok" : "reporte-ecuacion--error"}`
    );
    const eqBody = crearElemento("div", "card-body");
    eqBody.append(
      crearElemento("h2", "h6 fw-bold mb-2", "Ecuación Patrimonial"),
      crearElemento("div", "small fw-semibold", "ACTIVO = PASIVO + PATRIMONIO + RESULTADO"),
      crearElemento(
        "div",
        "font-mono small mt-2",
        `Bs ${importe(datos.activo.total)} = Bs ${importe(datos.pasivo.total)} + Bs ${importe(datos.patrimonio.total)} + Bs ${importe(datos.resultado_ejercicio)}`
      ),
      crearElemento(
        "div",
        "font-mono fw-bold mt-1",
        `Bs ${importe(datos.activo.total)} ${cuadrado ? "=" : "≠"} Bs ${importe(datos.total_pasivo_mas_patrimonio_y_resultado)}`
      )
    );
    const estadoEq = crearElemento("div", "mt-2 fw-semibold small");
    estadoEq.append(
      crearElemento("i", `bi ${cuadrado ? "bi-check-circle-fill" : "bi-exclamation-triangle-fill"} me-1`),
      document.createTextNode(cuadrado ? "Balance Cuadrado" : "Balance Descuadrado")
    );
    eqBody.append(estadoEq);
    cardEq.append(eqBody);
    colDer.append(cardEq);

    grid.append(colIzq, colDer);
    resultados.append(grid);
  }

  function renderizarEstadoResultados(resultados, datos) {
    renderizarIndicadores(resultados, [
      { etiqueta: "Total ingresos", valor: datos.ingresos.total, moneda: true },
      { etiqueta: "Total gastos", valor: datos.gastos.total, moneda: true },
      { etiqueta: "Utilidad antes de impuestos", valor: datos.utilidad_antes_impuestos, moneda: true },
      { etiqueta: "Utilidad neta (después de IUE)", valor: datos.utilidad_neta, moneda: true },
    ]);

    const columnas = [
      { etiqueta: "Código", campo: "codigo", codigo: true, clase: "diario-col-codigo" },
      { etiqueta: "Cuenta", campo: "nombre" },
      { etiqueta: "Monto (Bs)", campo: "monto", moneda: true, clase: "text-end" },
    ];

    const grid = crearElemento("div", "row g-4 mb-4");
    const colIng = crearElemento("div", "col-12 col-lg-6");
    colIng.append(
      crearTarjetaSeccion(
        "INGRESOS (Cuentas 5.x)",
        "reporte-hdr--activo",
        columnas,
        datos.ingresos.data || [],
        [{ etiqueta: "TOTAL INGRESOS", valor: datos.ingresos.total, clase: "table-light fw-bold" }]
      )
    );
    const colGto = crearElemento("div", "col-12 col-lg-6");
    colGto.append(
      crearTarjetaSeccion(
        "EGRESOS / GASTOS (Cuentas 6.x)",
        "reporte-hdr--pasivo",
        columnas,
        datos.gastos.data || [],
        [{ etiqueta: "TOTAL EGRESOS", valor: datos.gastos.total, clase: "table-light fw-bold" }]
      )
    );
    grid.append(colIng, colGto);
    resultados.append(grid);

    const utilAntes = Number(datos.utilidad_antes_impuestos) || 0;
    const iue = Number(datos.iue) || 0;
    const utilNeta = Number(datos.utilidad_neta) || 0;

    const cardResumen = crearElemento("section", "card border-dark-subtle shadow-sm");
    const bodyResumen = crearElemento("div", "card-body");
    const tabla = crearElemento("table", "table table-bordered mb-0");
    const tbody = document.createElement("tbody");

    function agregarFilaResumen(etiqueta, valor, claseFila, bold) {
      const tr = document.createElement("tr");
      if (claseFila) tr.className = claseFila;
      const tdLbl = crearElemento("td", bold ? "fw-bold" : "", etiqueta);
      const tdVal = crearElemento(
        "td",
        `text-end font-mono${bold ? " fw-bold" : ""}`,
        `Bs ${importe(valor)}`
      );
      tr.append(tdLbl, tdVal);
      tbody.append(tr);
    }

    agregarFilaResumen("TOTAL INGRESOS", datos.ingresos.total, "table-light", true);
    agregarFilaResumen("(-) TOTAL EGRESOS / GASTOS", datos.gastos.total, "", false);
    agregarFilaResumen(
      utilAntes >= 0 ? "= UTILIDAD ANTES DE IMPUESTOS" : "= PÉRDIDA DEL PERIODO",
      Math.abs(utilAntes),
      utilAntes >= 0 ? "er-fila-utilidad" : "er-fila-perdida",
      true
    );
    if (utilAntes > 0) {
      agregarFilaResumen("(-) IUE 25% (Impuesto sobre las Utilidades)", iue, "er-fila-iue", false);
      agregarFilaResumen("= UTILIDAD NETA DESPUÉS DE IUE", utilNeta, "er-fila-neta", true);
    }

    tabla.append(tbody);
    bodyResumen.append(tabla);
    if (datos.periodo) {
      bodyResumen.append(
        crearElemento(
          "div",
          "text-center small text-muted mt-3",
          `Periodo: ${datos.periodo.fecha_desde} al ${datos.periodo.fecha_hasta}`
        )
      );
    }
    cardResumen.append(bodyResumen);
    resultados.append(cardResumen);
  }

  function renderizarIva(resultados, datos) {
    const aPagar = datos.tipo_saldo === "a_pagar";
    renderizarIndicadores(resultados, [
      { etiqueta: "Débito Fiscal IVA (Ventas)", valor: datos.debito_fiscal.total, moneda: true },
      { etiqueta: "Crédito Fiscal IVA (Compras)", valor: datos.credito_fiscal.total, moneda: true },
      {
        etiqueta: aPagar ? "IVA a pagar (Bs)" : "Saldo a favor (Bs)",
        valor: datos.saldo_iva_absoluto,
        moneda: true,
      },
      {
        etiqueta: "Transacciones facturadas",
        valor: (datos.debito_fiscal.data || []).length + (datos.credito_fiscal.data || []).length,
      },
    ]);

    const grid = crearElemento("div", "row g-4 mb-4");

    const colDeb = crearElemento("div", "col-12 col-lg-6");
    colDeb.append(
      crearTarjetaSeccion(
        "Débito Fiscal IVA (Ventas facturadas)",
        "reporte-hdr--debito",
        [
          { etiqueta: "Fecha", campo: "fecha_display" },
          { etiqueta: "Venta", campo: "numero", codigo: true },
          { etiqueta: "Cliente", campo: "cliente" },
          { etiqueta: "Total", campo: "total", moneda: true, clase: "text-end" },
          { etiqueta: "IVA 13%", campo: "iva", moneda: true, clase: "text-end" },
        ],
        datos.debito_fiscal.data || [],
        [{ etiqueta: "TOTAL DÉBITO FISCAL:", valor: datos.debito_fiscal.total, clase: "table-success fw-bold" }]
      )
    );

    const colCre = crearElemento("div", "col-12 col-lg-6");
    colCre.append(
      crearTarjetaSeccion(
        "Crédito Fiscal IVA (Compras facturadas)",
        "reporte-hdr--credito",
        [
          { etiqueta: "Fecha", campo: "fecha_display" },
          { etiqueta: "Factura", campo: "numero_factura", codigo: true },
          { etiqueta: "Proveedor", campo: "proveedor" },
          { etiqueta: "Total", campo: "total", moneda: true, clase: "text-end" },
          { etiqueta: "IVA 13%", campo: "credito_fiscal", moneda: true, clase: "text-end" },
        ],
        datos.credito_fiscal.data || [],
        [{ etiqueta: "TOTAL CRÉDITO FISCAL:", valor: datos.credito_fiscal.total, clase: "table-primary fw-bold" }]
      )
    );

    grid.append(colDeb, colCre);
    resultados.append(grid);

    const cardLiq = crearElemento("section", "card shadow-sm");
    const hdrLiq = crearElemento("div", `card-header ${aPagar ? "reporte-hdr--pasivo" : "reporte-hdr--credito"}`);
    hdrLiq.append(crearElemento("h2", "h6 fw-bold mb-0", "Liquidación de IVA (Bolivia — Ley N.º 843)"));
    const bodyLiq = crearElemento("div", "card-body");
    const tblLiq = crearElemento("table", "table table-bordered mb-3");
    const tbLiq = document.createElement("tbody");

    [
      { lbl: "Débito Fiscal (IVA por Ventas)", val: datos.debito_fiscal.total, cls: "" },
      { lbl: "(-) Crédito Fiscal (IVA por Compras)", val: datos.credito_fiscal.total, cls: "" },
      {
        lbl: aPagar ? "IVA A PAGAR" : "SALDO A FAVOR (COMPENSABLE)",
        val: datos.saldo_iva_absoluto,
        cls: aPagar ? "table-danger fw-bold fs-5" : "table-info fw-bold fs-5",
      },
    ].forEach((r) => {
      const tr = document.createElement("tr");
      if (r.cls) tr.className = r.cls;
      tr.append(
        crearElemento("th", "", r.lbl),
        crearElemento("td", "text-end font-mono", `Bs ${importe(r.val)}`)
      );
      tbLiq.append(tr);
    });
    tblLiq.append(tbLiq);
    bodyLiq.append(tblLiq);

    const alertaNota = crearElemento(
      "div",
      `alert ${aPagar ? "alert-danger" : "alert-info"} mb-0 small`
    );
    alertaNota.textContent = aPagar
      ? `Importante: Corresponde declarar y pagar Bs ${importe(datos.saldo_iva_absoluto)} ante el Servicio de Impuestos Nacionales (SIN) para el periodo ${datos.periodo.fecha_desde} al ${datos.periodo.fecha_hasta}.`
      : `Nota: Existe un saldo a favor de Bs ${importe(datos.saldo_iva_absoluto)} compensable en el siguiente periodo fiscal.`;
    bodyLiq.append(alertaNota);
    cardLiq.append(hdrLiq, bodyLiq);
    resultados.append(cardLiq);
  }

  function renderizarIt(resultados, datos) {
    renderizarIndicadores(resultados, [
      { etiqueta: "Transacciones gravadas", valor: datos.totales.transacciones },
      { etiqueta: "Base imponible total (Bs)", valor: datos.totales.base_imponible, moneda: true },
      { etiqueta: "IT acumulado 3% (Bs)", valor: datos.totales.it_acumulado, moneda: true },
    ]);

    resultados.append(
      crearTarjetaSeccion(
        "Detalle de Transacciones Gravadas con IT (3%)",
        "reporte-hdr--it",
        [
          { etiqueta: "Fecha", campo: "fecha_display" },
          { etiqueta: "Venta", campo: "numero", codigo: true },
          { etiqueta: "Comprobante", campo: "comprobante_numero" },
          { etiqueta: "Cliente", campo: "cliente" },
          { etiqueta: "Base Imponible (Bs)", campo: "base_imponible", moneda: true, clase: "text-end" },
          { etiqueta: "IT 3% (Bs)", campo: "it", moneda: true, clase: "text-end" },
        ],
        datos.data || [],
        [{ etiqueta: "TOTAL IT A PAGAR:", valor: datos.totales.it_acumulado, clase: "table-danger fw-bold" }]
      )
    );

    const cardInfo = crearElemento("div", "alert alert-info mt-4 mb-0 small");
    cardInfo.append(
      crearElemento("div", "fw-bold mb-1", "Información IT (Impuesto a las Transacciones)"),
      crearElemento("div", "", "Base legal: Ley N.º 843 — Texto Ordenado Vigente. Alícuota: 3% sobre ventas brutas facturadas sin deducciones."),
      crearElemento("div", "", `Periodo evaluado: ${datos.periodo.fecha_desde} al ${datos.periodo.fecha_hasta}.`)
    );
    resultados.append(cardInfo);
  }

  function exportarReporteCsv() {
    if (!ultimosDatosReporte || !tipoReporteActual) return;
    const p = ultimosDatosReporte.periodo || {};
    if (tipoReporteActual === "iva") {
      const filas = [];
      (ultimosDatosReporte.debito_fiscal.data || []).forEach((v) => {
        filas.push(["DEBITO (Venta)", v.fecha_display, v.numero, v.cliente, v.total, v.iva]);
      });
      (ultimosDatosReporte.credito_fiscal.data || []).forEach((c) => {
        filas.push(["CREDITO (Compra)", c.fecha_display, c.numero_factura, c.proveedor, c.total, c.credito_fiscal]);
      });
      descargarCsv(
        `reporte_iva_${p.anio || ""}_${p.mes || ""}.csv`,
        ["Tipo", "Fecha", "Documento/Factura", "Cliente/Proveedor", "Total (Bs)", "IVA 13% (Bs)"],
        filas
      );
    } else if (tipoReporteActual === "it") {
      const filas = (ultimosDatosReporte.data || []).map((v) => [
        v.fecha_display,
        v.numero,
        v.comprobante_numero,
        v.cliente,
        v.base_imponible,
        v.it,
      ]);
      descargarCsv(
        `reporte_it_${p.anio || ""}_${p.mes || ""}.csv`,
        ["Fecha", "Venta", "Comprobante", "Cliente", "Base Imponible (Bs)", "IT 3% (Bs)"],
        filas
      );
    }
  }

  function renderizarComprobantes(resultados, datos) {
    renderizarIndicadores(resultados, [
      { etiqueta: "Comprobantes", valor: datos.totales.comprobantes },
      { etiqueta: "Confirmados", valor: datos.totales.confirmados },
      { etiqueta: "Borradores", valor: datos.totales.borradores },
      { etiqueta: "Anulados", valor: datos.totales.anulados },
    ]);
    const primeraFilaKpi = resultados.lastElementChild;
    if (primeraFilaKpi) {
      primeraFilaKpi.classList.replace("mb-4", "mb-3");
    }

    const soloConfirmados = !(datos.filtros && datos.filtros.estado);
    const filaTotalesKpi = crearElemento("div", "row g-3 mb-4");
    [
      {
        etiqueta: soloConfirmados ? "Total debe confirmados (Bs)" : "Total debe (Bs)",
        valor: datos.totales.total_debe,
      },
      {
        etiqueta: soloConfirmados ? "Total haber confirmados (Bs)" : "Total haber (Bs)",
        valor: datos.totales.total_haber,
      },
    ].forEach((indicador) => {
      const columna = crearElemento("div", "col-12 col-md-6");
      const tarjeta = crearElemento("div", "card card-body h-100 reportes-kpi");
      const valor = crearElemento(
        "strong",
        "reportes-kpi__valor font-mono",
        importe(indicador.valor)
      );
      if (Number(indicador.valor) < 0) {
        valor.classList.add("num-neg");
      }
      tarjeta.append(
        crearElemento("span", "small text-muted", indicador.etiqueta),
        valor
      );
      columna.append(tarjeta);
      filaTotalesKpi.append(columna);
    });
    resultados.append(filaTotalesKpi);

    renderizarTabla(resultados, "Comprobantes", [
      { etiqueta: "Fecha", campo: "fecha" },
      { etiqueta: "Número", campo: "numero" },
      { etiqueta: "Tipo", campo: "tipo_display" },
      { etiqueta: "Concepto", campo: "concepto" },
      { etiqueta: "Referencia", campo: "referencia" },
      { etiqueta: "Estado", campo: "estado_display", estado: true },
      { etiqueta: "Debe (Bs)", campo: "total_debe", moneda: true },
      { etiqueta: "Haber (Bs)", campo: "total_haber", moneda: true },
    ], datos.data);

    const tarjetaTabla = resultados.lastElementChild;
    const tfoot = tarjetaTabla?.querySelector("tfoot");
    if (tfoot) {
      const totalDebe = Number(datos.totales.total_debe) || 0;
      const totalHaber = Number(datos.totales.total_haber) || 0;
      const filaTotal = document.createElement("tr");
      const celdaEtiqueta = crearElemento(
        "td",
        "fw-bold",
        soloConfirmados ? "Total (solo confirmados)" : "Total"
      );
      celdaEtiqueta.colSpan = 6;
      const celdaDebe = crearElemento(
        "td",
        `text-end fw-bold font-mono num${totalDebe < 0 ? " num-neg" : ""}`,
        importe(totalDebe)
      );
      const celdaHaber = crearElemento(
        "td",
        `text-end fw-bold font-mono num${totalHaber < 0 ? " num-neg" : ""}`,
        importe(totalHaber)
      );
      filaTotal.append(celdaEtiqueta, celdaDebe, celdaHaber);
      tfoot.replaceChildren(filaTotal);

      const conteo = crearElemento(
        "div",
        "card-footer reportes-tabla-conteo",
        `${datos.data.length} ${datos.data.length === 1 ? "registro" : "registros"}`
      );
      tarjetaTabla.append(conteo);
    }
  }

  function renderizarMovimientos(resultados, datos) {
    const indicadores = [
      { etiqueta: "Movimientos", valor: datos.totales.movimientos },
      { etiqueta: "Total debe (Bs)", valor: datos.totales.total_debe, moneda: true },
      { etiqueta: "Total haber (Bs)", valor: datos.totales.total_haber, moneda: true },
    ];
    let columnas;
    let filas;
    let titulo;
    if (datos.modo === "detalle") {
      indicadores.unshift({
        etiqueta: "Saldo anterior (Bs)",
        valor: datos.saldo_anterior,
        moneda: true,
      });
      indicadores.push({
        etiqueta: "Saldo final (Bs)",
        valor: datos.totales.saldo_final,
        moneda: true,
      });
      titulo = `${datos.cuenta.codigo} – ${datos.cuenta.nombre}`;
      columnas = [
        { etiqueta: "Fecha", campo: "fecha" },
        { etiqueta: "Comprobante", campo: "numero" },
        { etiqueta: "Concepto", campo: "concepto" },
        { etiqueta: "Descripción", campo: "descripcion" },
        { etiqueta: "Debe (Bs)", campo: "debe", moneda: true },
        { etiqueta: "Haber (Bs)", campo: "haber", moneda: true },
        { etiqueta: "Saldo (Bs)", campo: "saldo", moneda: true },
      ];
      filas = datos.data;
    } else if (datos.modo === "resumen") {
      indicadores.unshift({ etiqueta: "Cuentas", valor: datos.totales.cuentas });
      titulo = "Resumen por cuenta";
      columnas = [
        { etiqueta: "Código", campo: "codigo" },
        { etiqueta: "Cuenta", campo: "nombre" },
        { etiqueta: "Tipo", campo: "tipo_cuenta" },
        { etiqueta: "Movimientos", campo: "movimientos" },
        { etiqueta: "Debe (Bs)", campo: "total_debe", moneda: true },
        { etiqueta: "Haber (Bs)", campo: "total_haber", moneda: true },
        { etiqueta: "Saldo del periodo (Bs)", campo: "saldo_periodo", moneda: true },
      ];
      filas = datos.data;
    } else {
      throw new Error("La respuesta de movimientos por cuenta no es válida.");
    }
    renderizarIndicadores(resultados, indicadores);
    renderizarTabla(resultados, titulo, columnas, filas);

    const tarjetaTabla = resultados.lastElementChild;
    const tfoot = tarjetaTabla?.querySelector("tfoot");
    if (tfoot) {
      if (!filas.length) {
        tfoot.remove();
      } else {
        const filaTotal = document.createElement("tr");
        const celdaEtiqueta = crearElemento("td", "fw-bold", "Total");
        const crearCeldaTotalMoneda = (valor) => {
          const numero = Number(valor) || 0;
          return crearElemento(
            "td",
            `text-end fw-bold font-mono num${numero < 0 ? " num-neg" : ""}`,
            importe(numero)
          );
        };
        if (datos.modo === "detalle") {
          celdaEtiqueta.colSpan = 4;
          filaTotal.append(
            celdaEtiqueta,
            crearCeldaTotalMoneda(datos.totales.total_debe),
            crearCeldaTotalMoneda(datos.totales.total_haber),
            crearCeldaTotalMoneda(datos.totales.saldo_final)
          );
        } else {
          const totalSaldoPeriodo = filas.reduce(
            (acumulado, fila) => acumulado + (Number(fila.saldo_periodo) || 0),
            0
          );
          celdaEtiqueta.colSpan = 3;
          const celdaMovimientos = crearElemento(
            "td",
            "text-end fw-bold font-mono num",
            texto(datos.totales.movimientos)
          );
          filaTotal.append(
            celdaEtiqueta,
            celdaMovimientos,
            crearCeldaTotalMoneda(datos.totales.total_debe),
            crearCeldaTotalMoneda(datos.totales.total_haber),
            crearCeldaTotalMoneda(totalSaldoPeriodo)
          );
        }
        tfoot.replaceChildren(filaTotal);
      }

      const conteo = crearElemento(
        "div",
        "card-footer reportes-tabla-conteo",
        `${filas.length} ${filas.length === 1 ? "registro" : "registros"}`
      );
      tarjetaTabla.append(conteo);
    }
  }

  function renderizarResumenIngresosGastos(resultados, datos) {
    renderizarIndicadores(resultados, [
      { etiqueta: "Total ingresos (Bs)", valor: datos.totales.total_ingresos, moneda: true },
      { etiqueta: "Total gastos (Bs)", valor: datos.totales.total_gastos, moneda: true },
      { etiqueta: "Resultado neto (Bs)", valor: datos.totales.resultado_neto, moneda: true },
    ]);
    const filasCuentas = [
      ["Ingresos", datos.ingresos.data],
      ["Gastos", datos.gastos.data],
    ].flatMap(([grupo, cuentas]) =>
      cuentas.map((cuenta) => ({
        grupo,
        codigo: cuenta.codigo,
        nombre: cuenta.nombre,
        monto: cuenta.monto,
      }))
    );
    renderizarTabla(resultados, "Ingresos y gastos por cuenta", [
      { etiqueta: "Grupo", campo: "grupo" },
      { etiqueta: "Código", campo: "codigo" },
      { etiqueta: "Cuenta", campo: "nombre" },
      { etiqueta: "Monto (Bs)", campo: "monto", moneda: true },
    ], filasCuentas);

    const tfootCuentas = resultados.lastElementChild?.querySelector("tfoot");
    if (tfootCuentas) {
      if (!filasCuentas.length) {
        tfootCuentas.remove();
      } else {
        const totalMonto = Number(datos.totales.resultado_neto) || 0;
        const filaTotal = document.createElement("tr");
        const celdaEtiqueta = crearElemento("td", "fw-bold", "Total");
        celdaEtiqueta.colSpan = 3;
        const celdaMonto = crearElemento(
          "td",
          `text-end fw-bold font-mono num${totalMonto < 0 ? " num-neg" : ""}`,
          importe(totalMonto)
        );
        filaTotal.append(celdaEtiqueta, celdaMonto);
        tfootCuentas.replaceChildren(filaTotal);
      }
    }

    renderizarGraficoMensual(resultados, datos.serie_mensual);
    renderizarTabla(resultados, "Evolución mensual", [
      { etiqueta: "Mes", campo: "mes" },
      { etiqueta: "Ingresos (Bs)", campo: "ingresos", moneda: true },
      { etiqueta: "Gastos (Bs)", campo: "gastos", moneda: true },
      { etiqueta: "Neto (Bs)", campo: "neto", moneda: true },
    ], datos.serie_mensual);
  }

  const renderizadores = {
    "balance-general": renderizarBalance,
    "estado-resultados": renderizarEstadoResultados,
    comprobantes: renderizarComprobantes,
    "movimientos-cuenta": renderizarMovimientos,
    "resumen-ingresos-gastos": renderizarResumenIngresosGastos,
    iva: renderizarIva,
    it: renderizarIt,
  };

  async function obtenerJson(url, mensajePredeterminado) {
    const respuesta = await fetch(url, {
      headers: { Accept: "application/json" },
    });
    let datos;
    try {
      datos = await respuesta.json();
    } catch {
      throw new Error(
        respuesta.ok
          ? "El servidor devolvió una respuesta inválida."
          : mensajePredeterminado
      );
    }
    if (!respuesta.ok || !datos || typeof datos !== "object" || datos.ok === false) {
      throw new Error(mensajeError(datos, mensajePredeterminado));
    }
    return datos;
  }

  function actualizarFechas(formulario, datos) {
    const periodo = datos.periodo || {};
    const fecha = datos.fecha_corte || periodo.fecha;
    const desde = periodo.fecha_desde;
    const hasta = periodo.fecha_hasta;
    const asignarFecha = (campo, valor) => {
      if (!campo || !valor) return;
      const [anio, mes, dia] = valor.split("-").map(Number);
      const fechaLocalValor = new Date(anio, mes - 1, dia);
      if (fechaLocal(fechaLocalValor) === valor) {
        campo.value = fechaLocal(fechaLocalValor);
      }
    };
    asignarFecha(formulario.elements.namedItem("fecha"), fecha);
    asignarFecha(formulario.elements.namedItem("fecha_desde"), desde);
    asignarFecha(formulario.elements.namedItem("fecha_hasta"), hasta);
  }

  function inicializarFechas(formulario) {
    const hoy = new Date();
    const fecha = formulario.elements.namedItem("fecha");
    if (fecha) {
      fecha.value = fechaLocal(hoy);
      return;
    }
    const desde = formulario.elements.namedItem("fecha_desde");
    const hasta = formulario.elements.namedItem("fecha_hasta");
    if (desde && hasta) {
      desde.value = fechaLocal(new Date(hoy.getFullYear(), hoy.getMonth(), 1));
      hasta.value = fechaLocal(new Date(hoy.getFullYear(), hoy.getMonth() + 1, 0));
    }
  }

  async function cargarCuentas(seccion, selector) {
    const datos = await obtenerJson(
      seccion.dataset.urlCuentas,
      "No fue posible cargar las cuentas."
    );
    datos.data.forEach((cuenta) => {
      const opcion = document.createElement("option");
      opcion.value = cuenta.id;
      opcion.textContent = `${cuenta.codigo} – ${cuenta.nombre}`;
      selector.append(opcion);
    });
  }

  async function consultar(seccion, formulario, estado, resultados) {
    mostrarEstado(estado, "Cargando reporte…", "info");
    destruirGraficoMensual();
    resultados.replaceChildren();
    resultados.hidden = true;
    const parametros = new URLSearchParams();
    new FormData(formulario).forEach((valor, clave) => {
      if (valor !== "") parametros.set(clave, valor);
    });

    try {
      const separador = seccion.dataset.urlDatos.includes("?") ? "&" : "?";
      const url = `${seccion.dataset.urlDatos}${separador}${parametros.toString()}`;
      const datos = await obtenerJson(url, "No fue posible consultar el reporte.");
      const renderizador = renderizadores[seccion.dataset.reporte];
      if (!renderizador) throw new Error("El reporte solicitado no es válido.");
      actualizarFechas(formulario, datos);
      ultimosDatosReporte = datos;
      tipoReporteActual = seccion.dataset.reporte;
      resultados.hidden = false;
      renderizador(resultados, datos);
      const reporteVacio = {
        "balance-general": () =>
          !datos.activo.data.length &&
          !datos.pasivo.data.length &&
          !datos.patrimonio.data.length,
        "estado-resultados": () =>
          !datos.ingresos.data.length && !datos.gastos.data.length,
        comprobantes: () => !datos.data.length,
        "movimientos-cuenta": () => !datos.data.length,
        "resumen-ingresos-gastos": () =>
          !datos.ingresos.data.length &&
          !datos.gastos.data.length &&
          !datos.serie_mensual.length,
        iva: () =>
          !(datos.debito_fiscal && datos.debito_fiscal.data.length) &&
          !(datos.credito_fiscal && datos.credito_fiscal.data.length),
        it: () => !(datos.data && datos.data.length),
      }[seccion.dataset.reporte]();
      if (reporteVacio) {
        mostrarEstado(estado, "No hay datos para los filtros seleccionados.", "info");
      } else {
        estado.hidden = true;
      }
    } catch (error) {
      resultados.replaceChildren();
      resultados.hidden = true;
      mostrarEstado(
        estado,
        error.message || "No fue posible cargar el reporte.",
        "danger"
      );
    }
  }

  document.querySelectorAll(".reportes-vista").forEach((seccion) => {
    const formulario = seccion.querySelector("[data-filtros]");
    const estado = seccion.querySelector("[data-estado]");
    const resultados = seccion.querySelector("[data-resultados]");
    if (!formulario || !estado || !resultados) return;

    inicializarFechas(formulario);
    formulario.addEventListener("submit", (evento) => {
      evento.preventDefault();
      if (formulario.reportValidity()) {
        consultar(seccion, formulario, estado, resultados);
      }
    });
    seccion.querySelectorAll("[data-accion-imprimir]").forEach((boton) => {
      boton.addEventListener("click", () => window.print());
    });
    seccion.querySelectorAll("[data-accion-exportar-csv]").forEach((boton) => {
      boton.addEventListener("click", exportarReporteCsv);
    });

    const selectorCuenta = formulario.elements.namedItem("cuenta_id");
    const iniciar = selectorCuenta
      ? cargarCuentas(seccion, selectorCuenta)
      : Promise.resolve();
    iniciar
      .then(() => consultar(seccion, formulario, estado, resultados))
      .catch((error) => {
        mostrarEstado(
          estado,
          error.message || "No fue posible cargar los datos del reporte.",
          "danger"
        );
      });
  });
})();
