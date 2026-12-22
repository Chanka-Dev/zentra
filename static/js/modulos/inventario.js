(function ($) {
  "use strict";

  const $app = $("#inventario-app");
  if (!$app.length) {
    return;
  }

  const puedeEditar = $app.data("puede-editar") === 1 || $app.data("puede-editar") === "1";
  const urlResumen = $app.data("url-resumen");
  const urlProductosDatos = $app.data("url-productos-datos");
  const urlProductosCatalogo = $app.data("url-productos-catalogo");
  const urlProductoCrear = $app.data("url-producto-crear");
  const urlProductoEditarTpl = $app.data("url-producto-editar-tpl");
  const urlProductoEstadoTpl = $app.data("url-producto-estado-tpl");
  const urlLotesDatos = $app.data("url-lotes-datos");
  const urlLoteIngresar = $app.data("url-lote-ingresar");
  const urlLoteAjustarTpl = $app.data("url-lote-ajustar-tpl");
  const urlLoteMermaTpl = $app.data("url-lote-merma-tpl");
  const urlKardexDatos = $app.data("url-kardex-datos");

  const urlPorId = (tpl, id) => String(tpl).replace(/\/0\//, "/" + id + "/");
  const esc = (valor) => $("<div>").text(valor == null ? "" : String(valor)).html();
  const moneda = (v, tipo) => Contable.moneda(v, tipo);

  const modalProducto = new bootstrap.Modal(document.getElementById("modalProducto"));
  const modalLote = new bootstrap.Modal(document.getElementById("modalLote"));
  const modalAjuste = new bootstrap.Modal(document.getElementById("modalAjuste"));
  const modalMerma = new bootstrap.Modal(document.getElementById("modalMerma"));

  function cargarResumen() {
    Contable.ajax({ url: urlResumen }).done(function (resp) {
      if (!resp.ok) {
        return;
      }
      const d = resp.data;
      $("#kpi-inv-productos").text(d.productos_activos);
      $("#kpi-inv-valor").text(moneda(d.valor_total));
      $("#kpi-inv-bajo-stock").text(d.bajo_stock);
      $("#kpi-inv-alertas").text(d.por_vencer + " / " + d.vencidos);
    });
  }

  function cargarSelectProductosLote() {
    Contable.ajax({ url: urlProductosCatalogo }).done(function (resp) {
      if (!resp.ok) {
        return;
      }
      const $sel = $("#lote-producto").empty();
      $sel.append($("<option>").val("").text("Selecciona un producto"));
      resp.data.forEach(function (p) {
        $sel.append(
          $("<option>").val(p.id).text(p.codigo + " – " + p.nombre)
        );
      });
    });
  }

  const dtProductos = Contable.tabla("#tabla-productos", urlProductosDatos, [
    { data: "codigo", render: (d) => '<span class="fw-semibold">' + esc(d) + "</span>" },
    {
      data: "nombre",
      render: function (d, t, row) {
        const badge = row.perecedero
          ? ' <span class="badge bg-warning-subtle text-warning-emphasis ms-1">Perecedero</span>'
          : "";
        return esc(d) + badge;
      },
    },
    { data: "categoria", render: esc },
    {
      data: "stock_actual",
      className: "text-end",
      render: function (d, t, row) {
        const cls = row.bajo_stock ? "text-danger fw-bold" : "";
        return '<span class="' + cls + '">' + esc(d) + " " + esc(row.unidad_medida) + "</span>";
      },
    },
    { data: "precio_compra", className: "text-end", render: moneda },
    { data: "precio_venta", className: "text-end", render: moneda },
    { data: "valor_inventario", className: "text-end", render: moneda },
    {
      data: "activo",
      render: (d) =>
        d
          ? '<span class="badge bg-success-subtle text-success-emphasis">Activo</span>'
          : '<span class="badge bg-secondary-subtle text-secondary-emphasis">Inactivo</span>',
    },
    {
      data: null,
      orderable: false,
      className: "text-end",
      render: function (d, t, row) {
        if (!puedeEditar) {
          return '<span class="text-muted small">Solo lectura</span>';
        }
        const labelEstado = row.activo ? "Desactivar" : "Activar";
        return (
          '<div class="btn-group btn-group-sm">' +
          '<button type="button" class="btn btn-outline-primary btn-editar-prod" data-id="' + row.id + '">Editar</button>' +
          '<button type="button" class="btn btn-outline-secondary btn-estado-prod" data-id="' + row.id + '">' + labelEstado + "</button>" +
          "</div>"
        );
      },
    },
  ]);

  let dtLotes = null;

  function asegurarTablaLotes() {
    if (dtLotes) {
      dtLotes.ajax.reload(null, false);
      return;
    }
    dtLotes = Contable.tabla("#tabla-lotes", urlLotesDatos, [
      { data: "numero_lote", render: (d) => '<span class="fw-semibold">' + esc(d) + "</span>" },
      {
        data: "producto_nombre",
        render: (d, t, row) => esc(row.producto_codigo + " – " + d),
      },
      { data: "compra_numero", render: esc },
      {
        data: "cantidad_actual",
        className: "text-end",
        render: (d, t, row) => esc(d) + " / " + esc(row.cantidad_inicial),
      },
      { data: "costo_unitario", className: "text-end", render: moneda },
      { data: "fecha_ingreso", render: esc },
      {
        data: "fecha_caducidad",
        render: function (d, t, row) {
          if (!d) {
            return "—";
          }
          if (row.vencido) {
            return '<span class="badge bg-danger">' + esc(d) + " (Vencido)</span>";
          }
          if (row.por_vencer) {
            return '<span class="badge bg-warning text-dark">' + esc(d) + " (" + row.dias_vencer + "d)</span>";
          }
          return esc(d);
        },
      },
      {
        data: "estado_label",
        render: function (d, t, row) {
          const mapa = {
            activo: "bg-success-subtle text-success-emphasis",
            agotado: "bg-secondary-subtle text-secondary-emphasis",
            vencido: "bg-danger-subtle text-danger-emphasis",
            anulado: "bg-dark-subtle text-dark-emphasis",
          };
          return '<span class="badge ' + (mapa[row.estado] || "bg-light text-dark") + '">' + esc(d) + "</span>";
        },
      },
      {
        data: null,
        orderable: false,
        className: "text-end",
        render: function (d, t, row) {
          if (!puedeEditar || row.estado === "anulado") {
            return '<span class="text-muted small">—</span>';
          }
          const btnMerma =
            Number(row.cantidad_actual) > 0
              ? '<button type="button" class="btn btn-outline-danger btn-merma-lote" data-id="' + row.id + '" data-lote="' + esc(row.numero_lote) + '" data-saldo="' + esc(row.cantidad_actual) + '">Merma</button>'
              : "";
          return (
            '<div class="btn-group btn-group-sm">' +
            '<button type="button" class="btn btn-outline-primary btn-ajustar-lote" data-id="' + row.id + '" data-lote="' + esc(row.numero_lote) + '" data-saldo="' + esc(row.cantidad_actual) + '">Ajustar</button>' +
            btnMerma +
            "</div>"
          );
        },
      },
    ], {
      ajax: {
        url: urlLotesDatos,
        type: "GET",
        data: function (d) {
          d.alerta = $("#filtro-alerta-lote").val() || "";
        },
      },
    });
  }

  let ultimosDatosKardex = null;
  let kardexCargado = false;

  function escaparCsv(valor) {
    return '"' + String(valor == null ? "" : valor).replace(/"/g, '""') + '"';
  }

  function badgeTipoKardex(tipo, label) {
    const mapa = {
      entrada: "bg-info text-white",
      salida: "bg-warning text-dark",
      ajuste_entrada: "bg-info-subtle text-info-emphasis",
      ajuste_salida: "bg-warning-subtle text-warning-emphasis",
      merma: "bg-danger-subtle text-danger-emphasis",
      anulacion: "bg-dark-subtle text-dark-emphasis",
    };
    return '<span class="badge ' + (mapa[tipo] || "bg-light text-dark") + '">' + esc(label) + "</span>";
  }

  function renderKardex(resp) {
    ultimosDatosKardex = resp;
    const $tbody = $("#kardex-tbody").empty();
    const $tfoot = $("#kardex-tfoot").empty();
    const filas = resp.data || [];
    const ini = resp.saldo_inicial || {};
    const tieneSaldoInicial = Number(ini.cantidad || 0) !== 0;

    if (tieneSaldoInicial) {
      $tbody.append(
        '<tr class="kardex-saldo-inicial">' +
          '<td colspan="3">Saldo inicial anterior al periodo</td>' +
          '<td></td><td></td><td></td>' +
          '<td></td><td></td><td></td>' +
          '<td class="text-end fw-semibold">' + esc(ini.cantidad) + "</td>" +
          '<td class="text-end fw-semibold">' + moneda(ini.pu) + "</td>" +
          '<td class="text-end fw-semibold">' + moneda(ini.total) + "</td>" +
        "</tr>"
      );
    }

    if (!filas.length) {
      $tbody.append(
        '<tr><td colspan="12" class="text-center text-muted py-4">No hay movimientos en el periodo seleccionado.</td></tr>'
      );
      return;
    }

    filas.forEach(function (mov) {
      const tituloDetalle = mov.referencia || mov.observacion || "Movimiento";
      const subDetalle = mov.producto + " · Lote: " + mov.lote;
      const obsExtra =
        mov.referencia && mov.observacion && mov.observacion !== mov.referencia
          ? '<div class="small text-muted">' + esc(mov.observacion) + "</div>"
          : "";
      const entCeldas = mov.es_entrada
        ? '<td class="text-end">' + esc(mov.entrada_cant) + "</td>" +
          '<td class="text-end">' + moneda(mov.entrada_pu) + "</td>" +
          '<td class="text-end">' + moneda(mov.entrada_total) + "</td>"
        : "<td></td><td></td><td></td>";
      const salCeldas = !mov.es_entrada
        ? '<td class="text-end">' + esc(mov.salida_cant) + "</td>" +
          '<td class="text-end">' + moneda(mov.salida_pu) + "</td>" +
          '<td class="text-end">' + moneda(mov.salida_total) + "</td>"
        : "<td></td><td></td><td></td>";
      const saldoCeldas =
        '<td class="text-end fw-bold">' + esc(mov.saldo_cant) + "</td>" +
        '<td class="text-end fw-bold">' + moneda(mov.saldo_pu) + "</td>" +
        '<td class="text-end fw-bold">' + moneda(mov.saldo_total) + "</td>";

      $tbody.append(
        "<tr>" +
          "<td>" + esc(mov.fecha_display || mov.fecha) + "</td>" +
          "<td>" + badgeTipoKardex(mov.tipo, mov.tipo_label) + "</td>" +
          '<td class="kardex-detalle"><div class="fw-semibold">' + esc(tituloDetalle) + "</div>" +
          '<div class="small text-muted">' + esc(subDetalle) + "</div>" + obsExtra + "</td>" +
          entCeldas +
          salCeldas +
          saldoCeldas +
        "</tr>"
      );
    });

    const r = resp.resumen || {};
    $tfoot.append(
      "<tr>" +
        '<td colspan="3" class="text-end">TOTALES / SALDO FINAL:</td>' +
        '<td class="text-end">' + esc(r.entradas_cant || "0.00") + "</td>" +
        "<td></td>" +
        '<td class="text-end">' + moneda(r.entradas_total || 0) + "</td>" +
        '<td class="text-end">' + esc(r.salidas_cant || "0.00") + "</td>" +
        "<td></td>" +
        '<td class="text-end">' + moneda(r.salidas_total || 0) + "</td>" +
        '<td class="text-end">' + esc(r.saldo_final_cant || "0.00") + "</td>" +
        '<td class="text-end">' + moneda(r.saldo_final_pu || 0) + "</td>" +
        '<td class="text-end">' + moneda(r.saldo_final_total || 0) + "</td>" +
      "</tr>"
    );
  }

  function asegurarTablaKardex() {
    kardexCargado = true;
    const params = {
      producto_id: $("#kardex-producto").val() || "",
      tipo: $("#kardex-tipo").val() || "",
      fecha_desde: $("#kardex-desde").val() || "",
      fecha_hasta: $("#kardex-hasta").val() || "",
    };
    $("#kardex-tbody").html(
      '<tr><td colspan="12" class="text-center text-muted py-4">Cargando Kardex PEPS…</td></tr>'
    );
    Contable.ajax({ url: urlKardexDatos, data: params }).done(function (resp) {
      if (resp && resp.ok) {
        renderKardex(resp);
      }
    });
  }

  function exportarKardexCsv() {
    if (!ultimosDatosKardex || !(ultimosDatosKardex.data || []).length) {
      Contable.mensaje("info", "No hay movimientos de Kardex para exportar.");
      return;
    }
    const headers = [
      "Fecha", "Tipo", "Detalle", "Producto", "Lote",
      "Ent. Cant.", "Ent. P.U.", "Ent. Total",
      "Sal. Cant.", "Sal. P.U.", "Sal. Total",
      "Saldo Cant.", "Saldo P.U.", "Saldo Total",
    ];
    const csv = [headers.map(escaparCsv).join(",")];
    ultimosDatosKardex.data.forEach(function (mov) {
      csv.push(
        [
          mov.fecha_display || mov.fecha,
          mov.tipo_label,
          mov.referencia || mov.observacion || "",
          mov.producto,
          mov.lote,
          mov.entrada_cant || "",
          mov.entrada_pu || "",
          mov.entrada_total || "",
          mov.salida_cant || "",
          mov.salida_pu || "",
          mov.salida_total || "",
          mov.saldo_cant,
          mov.saldo_pu,
          mov.saldo_total,
        ].map(escaparCsv).join(",")
      );
    });
    const blob = new Blob(["\uFEFF" + csv.join("\r\n")], { type: "text/csv;charset=utf-8;" });
    const enlace = document.createElement("a");
    enlace.href = URL.createObjectURL(blob);
    enlace.download = "kardex_peps.csv";
    document.body.appendChild(enlace);
    enlace.click();
    enlace.remove();
    URL.revokeObjectURL(enlace.href);
  }

  function refrescarTodo() {
    cargarResumen();
    dtProductos.ajax.reload(null, false);
    if (dtLotes) {
      dtLotes.ajax.reload(null, false);
    }
    if (kardexCargado) {
      asegurarTablaKardex();
    }
  }

  $("#tab-lotes-btn").on("shown.bs.tab", asegurarTablaLotes);
  $("#tab-kardex-btn").on("shown.bs.tab", asegurarTablaKardex);
  $("#filtro-alerta-lote").on("change", asegurarTablaLotes);
  $("#btn-kardex-filtrar").on("click", asegurarTablaKardex);
  $("#btn-kardex-exportar").on("click", exportarKardexCsv);
  $("#btn-kardex-limpiar").on("click", function () {
    $("#kardex-producto, #kardex-tipo, #kardex-desde, #kardex-hasta").val("");
    asegurarTablaKardex();
  });

  $("#btn-nuevo-producto").on("click", function () {
    $("#form-producto")[0].reset();
    $("#prod-id").val("");
    $("#prod-categoria").val("General");
    $("#prod-unidad").val("unidad");
    $("#prod-precio-compra").val("0.00");
    $("#prod-stock-min").val("5.00");
    $("#modalProductoTitulo").text("Nuevo producto");
    modalProducto.show();
  });

  $("#tabla-productos").on("click", ".btn-editar-prod", function () {
    const row = dtProductos.row($(this).closest("tr")).data();
    if (!row) {
      return;
    }
    $("#prod-id").val(row.id);
    $("#prod-codigo").val(row.codigo);
    $("#prod-nombre").val(row.nombre);
    $("#prod-categoria").val(row.categoria);
    $("#prod-unidad").val(row.unidad_medida);
    $("#prod-precio-compra").val(row.precio_compra);
    $("#prod-precio-venta").val(row.precio_venta);
    $("#prod-stock-min").val(row.stock_minimo);
    $("#prod-descripcion").val(row.descripcion);
    $("#prod-perecedero").prop("checked", !!row.perecedero);
    $("#modalProductoTitulo").text("Editar producto " + row.codigo);
    modalProducto.show();
  });

  $("#tabla-productos").on("click", ".btn-estado-prod", function () {
    const id = $(this).data("id");
    Contable.enviarJSON(urlPorId(urlProductoEstadoTpl, id), {}).done(function (resp) {
      if (resp.ok) {
        Contable.mensaje("success", resp.mensaje);
        refrescarTodo();
      }
    });
  });

  $("#form-producto").on("submit", function (e) {
    e.preventDefault();
    const id = $("#prod-id").val();
    const url = id ? urlPorId(urlProductoEditarTpl, id) : urlProductoCrear;
    const payload = {
      codigo: $("#prod-codigo").val(),
      nombre: $("#prod-nombre").val(),
      categoria: $("#prod-categoria").val(),
      unidad_medida: $("#prod-unidad").val(),
      precio_compra: $("#prod-precio-compra").val(),
      precio_venta: $("#prod-precio-venta").val(),
      stock_minimo: $("#prod-stock-min").val(),
      descripcion: $("#prod-descripcion").val(),
      perecedero: $("#prod-perecedero").is(":checked"),
    };
    Contable.enviarJSON(url, payload).done(function (resp) {
      if (resp.ok) {
        modalProducto.hide();
        Contable.mensaje("success", resp.mensaje);
        refrescarTodo();
      }
    });
  });

  $("#btn-ingresar-lote").on("click", function () {
    $("#form-lote")[0].reset();
    $("#lote-fecha-ingreso").val($app.data("hoy"));
    cargarSelectProductosLote();
    modalLote.show();
  });

  $("#form-lote").on("submit", function (e) {
    e.preventDefault();
    Contable.enviarJSON(urlLoteIngresar, {
      producto_id: $("#lote-producto").val(),
      proveedor_id: $("#lote-proveedor").val() || null,
      cantidad: $("#lote-cantidad").val(),
      costo_unitario: $("#lote-costo").val(),
      fecha_ingreso: $("#lote-fecha-ingreso").val(),
      fecha_caducidad: $("#lote-fecha-caducidad").val() || null,
      observacion: $("#lote-observacion").val(),
    }).done(function (resp) {
      if (resp.ok) {
        modalLote.hide();
        Contable.mensaje("success", resp.mensaje);
        refrescarTodo();
      }
    });
  });

  $("#tabla-lotes").on("click", ".btn-ajustar-lote", function () {
    const $btn = $(this);
    $("#ajuste-lote-id").val($btn.data("id"));
    $("#ajuste-lote-label").text($btn.data("lote") + " (actual: " + $btn.data("saldo") + ")");
    $("#ajuste-cantidad").val($btn.data("saldo"));
    $("#ajuste-motivo").val("");
    modalAjuste.show();
  });

  $("#form-ajuste").on("submit", function (e) {
    e.preventDefault();
    const id = $("#ajuste-lote-id").val();
    Contable.enviarJSON(urlPorId(urlLoteAjustarTpl, id), {
      nueva_cantidad: $("#ajuste-cantidad").val(),
      motivo: $("#ajuste-motivo").val(),
    }).done(function (resp) {
      if (resp.ok) {
        modalAjuste.hide();
        Contable.mensaje("success", resp.mensaje);
        refrescarTodo();
      }
    });
  });

  $("#tabla-lotes").on("click", ".btn-merma-lote", function () {
    const $btn = $(this);
    $("#merma-lote-id").val($btn.data("id"));
    $("#merma-lote-label").text($btn.data("lote") + " (disponible: " + $btn.data("saldo") + ")");
    $("#merma-cantidad").val($btn.data("saldo"));
    $("#merma-motivo").val("");
    modalMerma.show();
  });

  $("#form-merma").on("submit", function (e) {
    e.preventDefault();
    const id = $("#merma-lote-id").val();
    Contable.enviarJSON(urlPorId(urlLoteMermaTpl, id), {
      cantidad: $("#merma-cantidad").val(),
      motivo: $("#merma-motivo").val(),
    }).done(function (resp) {
      if (resp.ok) {
        modalMerma.hide();
        Contable.mensaje("success", resp.mensaje);
        refrescarTodo();
      }
    });
  });

  cargarResumen();
})(jQuery);
