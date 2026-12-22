(function ($) {
  "use strict";

  const $app = $("#pos-app");
  if (!$app.length) {
    return;
  }

  const puedeEditar = $app.data("puede-editar") === 1 || $app.data("puede-editar") === "1";
  const urlCatalogo = $app.data("url-catalogo");
  const urlVentasDatos = $app.data("url-ventas-datos");
  const urlRegistrar = $app.data("url-registrar");
  const urlDetalleTpl = $app.data("url-detalle-tpl");
  const urlAnularTpl = $app.data("url-anular-tpl");
  const urlClienteCrear = $app.data("url-cliente-crear");

  const urlPorId = (tpl, id) => String(tpl).replace(/\/0\//, "/" + id + "/");
  const esc = (valor) => $("<div>").text(valor == null ? "" : String(valor)).html();
  const moneda = (v, tipo) => Contable.moneda(v, tipo);

  const modalDetalle = new bootstrap.Modal(document.getElementById("modalDetalleVenta"));
  const modalAnular = new bootstrap.Modal(document.getElementById("modalAnularVenta"));
  const elModalNuevoCliente = document.getElementById("modalNuevoClientePos");
  const modalNuevoCliente = elModalNuevoCliente ? new bootstrap.Modal(elModalNuevoCliente) : null;

  let catalogo = [];
  let carrito = [];
  let dtVentas = null;

  function renderCatalogo() {
    const q = ($("#pos-buscar-producto").val() || "").trim().toLowerCase();
    const $cont = $("#pos-catalogo").empty();
    const filtrados = catalogo.filter(function (p) {
      if (!q) {
        return true;
      }
      return (
        p.codigo.toLowerCase().includes(q) ||
        p.nombre.toLowerCase().includes(q) ||
        p.categoria.toLowerCase().includes(q)
      );
    });
    if (!filtrados.length) {
      $cont.append('<div class="col-12 text-center text-muted py-4">No se encontraron productos.</div>');
      return;
    }
    filtrados.forEach(function (p) {
      const stock = Number(p.stock_actual);
      const sinStock = stock <= 0;
      const badgeCls = sinStock
        ? "bg-danger-subtle text-danger-emphasis"
        : p.bajo_stock
          ? "bg-warning-subtle text-warning-emphasis"
          : "bg-success-subtle text-success-emphasis";
      const $card = $(
        '<div class="col-sm-6 col-md-4">' +
          '<div class="card border h-100">' +
            '<div class="card-body d-flex flex-column p-2">' +
              '<div class="d-flex justify-content-between align-items-start gap-1 mb-1">' +
                '<span class="small text-muted fw-semibold">' + esc(p.codigo) + "</span>" +
                '<span class="badge ' + badgeCls + '">Stock: ' + esc(p.stock_actual) + "</span>" +
              "</div>" +
              '<div class="fw-semibold small mb-1">' + esc(p.nombre) + "</div>" +
              '<div class="text-muted small mb-2">' + esc(p.categoria) + " · " + esc(p.unidad_medida) + "</div>" +
              '<div class="mt-auto d-flex justify-content-between align-items-center">' +
                '<span class="fw-bold text-primary">' + moneda(p.precio_venta) + "</span>" +
                (puedeEditar
                  ? '<button type="button" class="btn btn-sm btn-primary btn-agregar-pos" data-id="' + p.id + '"' + (sinStock ? " disabled" : "") + '><i class="bi bi-plus-lg"></i></button>'
                  : "") +
              "</div>" +
            "</div>" +
          "</div>" +
        "</div>"
      );
      $cont.append($card);
    });
  }

  function cargarCatalogo() {
    Contable.ajax({ url: urlCatalogo }).done(function (resp) {
      if (resp.ok) {
        catalogo = resp.data;
        renderCatalogo();
      }
    });
  }

  function recalcularTotales() {
    let totalCent = 0;
    carrito.forEach(function (item) {
      totalCent += Math.round(item.cantidad * item.precio * 100);
    });
    const conFactura = $("#pos-con-factura").is(":checked");
    const ivaCent = conFactura ? Math.round(totalCent * 0.13) : 0;
    const itCent = conFactura ? Math.round(totalCent * 0.03) : 0;
    const netoCent = totalCent - ivaCent;
    $("#pos-resumen-neto").text(moneda(netoCent / 100));
    $("#pos-resumen-iva").text(moneda(ivaCent / 100));
    $("#pos-resumen-it").text(moneda(itCent / 100));
    $("#pos-resumen-total").text(moneda(totalCent / 100));
  }

  function renderCarrito() {
    const $tbody = $("#tabla-pos-carrito tbody").empty();
    if (!carrito.length) {
      $tbody.append('<tr><td colspan="5" class="text-center text-muted small py-3">Agrega productos del catálogo.</td></tr>');
      recalcularTotales();
      return;
    }
    carrito.forEach(function (item, idx) {
      const subCent = Math.round(item.cantidad * item.precio * 100);
      const $tr = $(
        "<tr>" +
          '<td class="small"><strong>' + esc(item.codigo) + "</strong><br>" + esc(item.nombre) + "</td>" +
          '<td><input type="number" step="0.01" min="0.01" max="' + esc(item.stock_max) + '" class="form-control form-control-sm pos-cant" data-idx="' + idx + '" value="' + esc(item.cantidad) + '"></td>' +
          '<td><input type="number" step="0.01" min="0.01" class="form-control form-control-sm pos-precio" data-idx="' + idx + '" value="' + esc(item.precio.toFixed(2)) + '"></td>' +
          '<td class="text-end small fw-semibold">' + moneda(subCent / 100) + "</td>" +
          '<td><button type="button" class="btn btn-outline-danger btn-sm btn-quitar-pos" data-idx="' + idx + '">&times;</button></td>' +
        "</tr>"
      );
      $tbody.append($tr);
    });
    recalcularTotales();
  }

  $("#pos-buscar-producto").on("input", renderCatalogo);

  $("#pos-catalogo").on("click", ".btn-agregar-pos", function () {
    const id = Number($(this).data("id"));
    const prod = catalogo.find((p) => p.id === id);
    if (!prod) {
      return;
    }
    const existente = carrito.find((i) => i.producto_id === id);
    const stockMax = Number(prod.stock_actual);
    if (existente) {
      if (existente.cantidad + 1 > stockMax) {
        Contable.mensaje("warning", "Stock máximo disponible para " + prod.nombre + ": " + stockMax);
        return;
      }
      existente.cantidad = Math.round((existente.cantidad + 1) * 100) / 100;
    } else {
      carrito.push({
        producto_id: prod.id,
        codigo: prod.codigo,
        nombre: prod.nombre,
        cantidad: 1,
        precio: Number(prod.precio_venta),
        stock_max: stockMax,
      });
    }
    renderCarrito();
  });

  $("#tabla-pos-carrito").on("input", ".pos-cant", function () {
    const idx = Number($(this).data("idx"));
    const val = Number($(this).val()) || 0;
    if (carrito[idx]) {
      carrito[idx].cantidad = val;
      recalcularTotales();
    }
  });

  $("#tabla-pos-carrito").on("input", ".pos-precio", function () {
    const idx = Number($(this).data("idx"));
    const val = Number($(this).val()) || 0;
    if (carrito[idx]) {
      carrito[idx].precio = val;
      recalcularTotales();
    }
  });

  $("#tabla-pos-carrito").on("click", ".btn-quitar-pos", function () {
    carrito.splice(Number($(this).data("idx")), 1);
    renderCarrito();
  });

  $("#btn-pos-limpiar").on("click", function () {
    carrito = [];
    renderCarrito();
  });

  $("#pos-con-factura").on("change", recalcularTotales);

  $("#pos-condicion").on("change", function () {
    const esCredito = $(this).val() === "credito";
    $("#grupo-pos-vencimiento").toggleClass("d-none", !esCredito);
    $("#grupo-pos-metodo").toggleClass("d-none", esCredito);
    $("#pos-cliente-req").text(esCredito ? "(obligatorio en crédito)" : "(opcional en contado)");
  });

  function generarCodigoCliente() {
    const sufijo = String(Date.now()).slice(-6);
    return "CLI-" + sufijo;
  }

  $("#btn-pos-nuevo-cliente").on("click", function () {
    if (!modalNuevoCliente) {
      return;
    }
    $("#form-pos-nuevo-cliente")[0].reset();
    $("#pos-cli-codigo").val(generarCodigoCliente());
    $("#pos-cli-tipo").val("persona");
    $("#pos-cli-errores").addClass("d-none").empty();
    modalNuevoCliente.show();
    setTimeout(function () {
      $("#pos-cli-nombre").trigger("focus");
    }, 200);
  });

  $("#form-pos-nuevo-cliente").on("submit", function (e) {
    e.preventDefault();
    const $errores = $("#pos-cli-errores").addClass("d-none").empty();
    const payload = {
      codigo: ($("#pos-cli-codigo").val() || "").trim(),
      tipo: $("#pos-cli-tipo").val() || "persona",
      nombre: ($("#pos-cli-nombre").val() || "").trim(),
      nit: ($("#pos-cli-nit").val() || "").trim(),
      ci: ($("#pos-cli-ci").val() || "").trim(),
      telefono: ($("#pos-cli-telefono").val() || "").trim(),
      email: ($("#pos-cli-email").val() || "").trim(),
      direccion: ($("#pos-cli-direccion").val() || "").trim(),
    };
    const $btn = $("#btn-pos-guardar-cliente").prop("disabled", true);
    Contable.enviarJSON(urlClienteCrear, payload, "POST", {
      omitirAlertaValidacion: true,
      omitirToastError: true,
    })
      .done(function (resp) {
        if (resp.ok && resp.data) {
          const cli = resp.data;
          const $select = $("#pos-cliente");
          const $existente = $select.find('option[value="' + cli.id + '"]');
          if (!$existente.length) {
            $select.append($("<option>").val(cli.id).text(cli.nombre));
          }
          $select.val(String(cli.id));
          if (modalNuevoCliente) {
            modalNuevoCliente.hide();
          }
          Contable.mensaje("success", resp.mensaje || "Cliente creado y seleccionado.");
        }
      })
      .fail(function (xhr) {
        const datos = (xhr && xhr.responseJSON) || {};
        const lista = Object.entries(datos.errores || {}).flatMap(function (par) {
          return (par[1] || []).map(function (msg) {
            return msg;
          });
        });
        const mensaje = lista.length
          ? lista.join(" ")
          : datos.mensaje || "No fue posible registrar el cliente.";
        $errores.text(mensaje).removeClass("d-none");
      })
      .always(function () {
        $btn.prop("disabled", false);
      });
  });

  $("#form-pos-venta").on("submit", function (e) {
    e.preventDefault();
    if (!carrito.length) {
      Contable.mensaje("warning", "Agrega al menos un producto al carrito.");
      return;
    }
    const payload = {
      fecha: $("#pos-fecha").val(),
      condicion_pago: $("#pos-condicion").val(),
      metodo_pago: $("#pos-metodo").val(),
      cliente_id: $("#pos-cliente").val() || null,
      fecha_vencimiento: $("#pos-vencimiento").val() || null,
      con_factura: $("#pos-con-factura").is(":checked"),
      detalles: carrito.map((i) => ({
        producto_id: i.producto_id,
        cantidad: String(i.cantidad),
        precio_unitario: i.precio.toFixed(2),
      })),
    };
    const $btn = $("#btn-pos-confirmar").prop("disabled", true);
    Contable.enviarJSON(urlRegistrar, payload)
      .done(function (resp) {
        if (resp.ok) {
          Contable.mensaje("success", resp.mensaje);
          carrito = [];
          renderCarrito();
          cargarCatalogo();
          if (dtVentas) {
            dtVentas.ajax.reload(null, false);
          }
        }
      })
      .always(function () {
        $btn.prop("disabled", false);
      });
  });

  function asegurarTablaVentas() {
    if (dtVentas) {
      dtVentas.ajax.reload(null, false);
      return;
    }
    dtVentas = Contable.tabla("#tabla-ventas", urlVentasDatos, [
      { data: "numero", render: (d) => '<span class="fw-semibold">' + esc(d) + "</span>" },
      { data: "fecha", render: esc },
      { data: "cliente", render: esc },
      { data: "condicion_pago", render: esc },
      { data: "total", className: "text-end", render: moneda },
      { data: "costo_total_peps", className: "text-end", render: moneda },
      {
        data: "comprobante_numero",
        render: (d) => (d ? '<span class="badge bg-info-subtle text-info-emphasis">' + esc(d) + "</span>" : "—"),
      },
      {
        data: "estado_label",
        render: (d, t, row) =>
          row.estado === "completada"
            ? '<span class="badge bg-success-subtle text-success-emphasis">' + esc(d) + "</span>"
            : '<span class="badge bg-danger-subtle text-danger-emphasis">' + esc(d) + "</span>",
      },
      {
        data: null,
        orderable: false,
        className: "text-end",
        render: function (d, t, row) {
          let html =
            '<div class="btn-group btn-group-sm">' +
            '<button type="button" class="btn btn-outline-secondary btn-ver-venta" data-id="' + row.id + '">Ver</button>';
          if (puedeEditar && row.estado === "completada") {
            html += '<button type="button" class="btn btn-outline-danger btn-anular-venta" data-id="' + row.id + '" data-numero="' + esc(row.numero) + '">Anular</button>';
          }
          html += "</div>";
          return html;
        },
      },
    ], {
      order: [[1, "desc"]],
      ajax: {
        url: urlVentasDatos,
        type: "GET",
        data: function (d) {
          d.estado = $("#filtro-estado-venta").val() || "";
        },
      },
    });
  }

  $("#tab-pos-historial-btn").on("shown.bs.tab", asegurarTablaVentas);
  $("#filtro-estado-venta").on("change", asegurarTablaVentas);

  $("#tabla-ventas").on("click", ".btn-ver-venta", function () {
    const id = $(this).data("id");
    Contable.ajax({ url: urlPorId(urlDetalleTpl, id) }).done(function (resp) {
      if (!resp.ok) {
        return;
      }
      const d = resp.data;
      $("#detalle-venta-titulo").text("Venta " + d.numero + " (" + d.estado_label + ")");
      const filas = d.detalles
        .map(
          (i) =>
            "<tr><td>" + esc(i.producto_codigo + " – " + i.producto_nombre) + "</td>" +
            "<td>" + esc(i.lote) + "</td>" +
            '<td class="text-end">' + esc(i.cantidad) + "</td>" +
            '<td class="text-end">' + moneda(i.precio_unitario) + "</td>" +
            '<td class="text-end">' + moneda(i.costo_unitario_peps) + "</td>" +
            '<td class="text-end fw-semibold">' + moneda(i.subtotal) + "</td></tr>"
        )
        .join("");
      const html =
        '<div class="row g-2 small mb-3">' +
        '<div class="col-md-4"><strong>Cliente:</strong> ' + esc(d.cliente) + "</div>" +
        '<div class="col-md-4"><strong>Fecha:</strong> ' + esc(d.fecha) + "</div>" +
        '<div class="col-md-4"><strong>Condición:</strong> ' + esc(d.condicion_pago) + " (" + esc(d.metodo_pago) + ")</div>" +
        '<div class="col-md-4"><strong>Comprobante:</strong> ' + esc(d.comprobante_numero || "—") + "</div>" +
        '<div class="col-md-4"><strong>Cuenta CxC:</strong> ' + esc(d.cartera_numero || "—") + "</div>" +
        '<div class="col-md-4"><strong>Margen bruto:</strong> ' + moneda(d.margen_bruto) + "</div>" +
        "</div>" +
        '<div class="table-responsive mb-3"><table class="table table-sm table-bordered"><thead><tr><th>Producto</th><th>Lote PEPS</th><th class="text-end">Cant.</th><th class="text-end">P. Venta</th><th class="text-end">Costo PEPS</th><th class="text-end">Subtotal</th></tr></thead><tbody>' +
        filas +
        "</tbody></table></div>" +
        '<div class="text-end small">Neto: <strong>' + moneda(d.subtotal_neto) + "</strong> | IVA 13%: <strong>" + moneda(d.debito_fiscal_iva) + "</strong> | IT 3%: <strong>" + moneda(d.impuesto_it) + "</strong> | Total: <strong>" + moneda(d.total) + "</strong> | Costo PEPS: <strong>" + moneda(d.costo_total_peps) + "</strong></div>";
      $("#detalle-venta-body").html(html);
      modalDetalle.show();
    });
  });

  $("#tabla-ventas").on("click", ".btn-anular-venta", function () {
    $("#anular-venta-id").val($(this).data("id"));
    $("#anular-venta-label").text($(this).data("numero"));
    $("#anular-venta-motivo").val("");
    modalAnular.show();
  });

  $("#form-anular-venta").on("submit", function (e) {
    e.preventDefault();
    const id = $("#anular-venta-id").val();
    Contable.enviarJSON(urlPorId(urlAnularTpl, id), {
      motivo: $("#anular-venta-motivo").val(),
    }).done(function (resp) {
      if (resp.ok) {
        modalAnular.hide();
        Contable.mensaje("success", resp.mensaje);
        cargarCatalogo();
        if (dtVentas) {
          dtVentas.ajax.reload(null, false);
        }
      }
    });
  });

  renderCarrito();
  cargarCatalogo();
})(jQuery);
