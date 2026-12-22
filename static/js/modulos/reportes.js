(() => {
  const formatoMoneda = new Intl.NumberFormat("es-BO", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  let graficoMensual = null;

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

    const cuadrado = datos.balance_verificacion === true;
    const alerta = crearElemento(
      "div",
      `alert reportes-alerta ${cuadrado ? "reportes-alerta--cuadrado" : "reportes-alerta--descuadrado"} mb-4`
    );
    alerta.setAttribute("role", "status");
    const iconoAlerta = crearElemento(
      "i",
      `bi ${cuadrado ? "bi-check-circle" : "bi-exclamation-triangle"}`
    );
    iconoAlerta.setAttribute("aria-hidden", "true");
    const operador = cuadrado ? "=" : "≠";
    const ecuacion = `Activo Bs ${importe(datos.activo.total)} ${operador} Pasivo + Patrimonio + Resultado Bs ${importe(datos.total_pasivo_mas_patrimonio_y_resultado)}`;
    alerta.append(
      iconoAlerta,
      crearElemento("span", "fw-semibold", cuadrado ? "Balance cuadrado" : "Balance descuadrado"),
      crearElemento("span", "ms-2 small font-mono", ecuacion)
    );
    resultados.append(alerta);

    const columnasBalance = [
      { etiqueta: "Código", campo: "codigo" },
      { etiqueta: "Cuenta", campo: "nombre" },
      { etiqueta: "Saldo (Bs)", campo: "saldo", moneda: true },
    ];

    renderizarTabla(resultados, "Activo", columnasBalance, datos.activo.data);
    const tfootActivo = resultados.lastElementChild?.querySelector("tfoot");
    if (tfootActivo) {
      tfootActivo.replaceChildren(
        crearFilaTotalBalance("Total Activo", datos.activo.total, true)
      );
    }

    renderizarTabla(resultados, "Pasivo", columnasBalance, datos.pasivo.data);
    const tfootPasivo = resultados.lastElementChild?.querySelector("tfoot");
    if (tfootPasivo) {
      tfootPasivo.replaceChildren(
        crearFilaTotalBalance("Total Pasivo", datos.pasivo.total, true)
      );
    }

    renderizarTabla(resultados, "Patrimonio", columnasBalance, datos.patrimonio.data);
    const tfootPatrimonio = resultados.lastElementChild?.querySelector("tfoot");
    if (tfootPatrimonio) {
      tfootPatrimonio.replaceChildren(
        crearFilaTotalBalance("Total Patrimonio", datos.patrimonio.total, false),
        crearFilaTotalBalance(
          "Resultado del ejercicio (antes de IUE)",
          datos.resultado_ejercicio,
          false
        ),
        crearFilaTotalBalance(
          "Total Pasivo + Patrimonio + Resultado",
          datos.total_pasivo_mas_patrimonio_y_resultado,
          true
        )
      );
    }
  }

  function renderizarEstadoResultados(resultados, datos) {
    renderizarIndicadores(resultados, [
      { etiqueta: "Utilidad antes de impuestos", valor: datos.utilidad_antes_impuestos, moneda: true },
      { etiqueta: "IUE", valor: datos.iue, moneda: true },
      { etiqueta: "Utilidad neta", valor: datos.utilidad_neta, moneda: true },
    ]);
    const filas = [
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
    ], filas);

    const tfoot = resultados.lastElementChild?.querySelector("tfoot");
    if (tfoot) {
      if (!filas.length) {
        tfoot.remove();
      } else {
        const totalMonto = Number(datos.utilidad_antes_impuestos) || 0;
        const filaTotal = document.createElement("tr");
        const celdaEtiqueta = crearElemento("td", "fw-bold", "Total");
        celdaEtiqueta.colSpan = 3;
        const celdaMonto = crearElemento(
          "td",
          `text-end fw-bold font-mono num${totalMonto < 0 ? " num-neg" : ""}`,
          importe(totalMonto)
        );
        filaTotal.append(celdaEtiqueta, celdaMonto);
        tfoot.replaceChildren(filaTotal);
      }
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
