(function ($) {
  "use strict";

  const $app = $("#compras-app");
  if (!$app.length) {
    return;
  }

  const puedeEditar = $app.data("puede-editar") === 1 || $app.data("puede-editar") === "1";
  const urlResumen = $app.data("url-resumen");
  const urlDatos = $app.data("url-datos");
  const urlCatalogo = $app.data("url-catalogo");
  const urlProductoCrear = $app.data("url-producto-crear");
  const urlCrear = $app.data("url-crear");
  const urlDetalleTpl = $app.data("url-detalle-tpl");
  const urlRecibirTpl = $app.data("url-recibir-tpl");
  const urlAnularTpl = $app.data("url-anular-tpl");

  const urlPorId = (tpl, id) => String(tpl).replace(/\/0\//, "/" + id + "/");
  const esc = (valor) => $("<div>").text(valor == null ? "" : String(valor)).html();
  const moneda = (v, tipo) => Contable.moneda(v, tipo);

  const modalCompra = new bootstrap.Modal(document.getElementById("modalCompra"));
  const modalDetalle = new bootstrap.Modal(document.getElementById("modalDetalleCompra"));
  const modalAnular = new bootstrap.Modal(document.getElementById("modalAnularCompra"));
  const elModalNuevoProd = document.getElementById("modalNuevoProductoCompra");
  const modalNuevoProducto = elModalNuevoProd ? new bootstrap.Modal(elModalNuevoProd) : null;

  let catalogo = [];

  function cargarResumen() {
    Contable.ajax({ url: urlResumen }).done(function (resp) {
      if (!resp.ok) {
        return;
      }
      const d = resp.data;
      $("#kpi-comp-recibidas").text(d.recibidas);
      $("#kpi-comp-pendientes").text(d.pendientes);
      $("#kpi-comp-total").text(moneda(d.total_comprado));
      $("#kpi-comp-credito").text(d.a_credito);
    });
  }

  function cargarCatalogo(cb) {
    Contable.ajax({ url: urlCatalogo }).done(function (resp) {
      if (resp.ok) {
        catalogo = resp.data;
        if (cb) {
          cb();
        }
      }
    });
  }

  const dtCompras = Contable.tabla("#tabla-compras", urlDatos, [
    { data: "numero", render: (d) => '<span class="fw-semibold">' + esc(d) + "</span>" },
    { data: "fecha", render: esc },
    { data: "proveedor", render: esc },
    { data: "numero_factura", render: esc },
    { data: "condicion_pago", render: esc },
    { data: "total", className: "text-end", render: moneda },
    {
      data: "comprobante_numero",
      render: (d) => (d ? '<span class="badge bg-info-subtle text-info-emphasis">' + esc(d) + "</span>" : "—"),
    },
    {
      data: "estado_label",
      render: function (d, t, row) {
        const mapa = {
          pendiente: "bg-warning-subtle text-warning-emphasis",
          recibida: "bg-success-subtle text-success-emphasis",
          anulada: "bg-danger-subtle text-danger-emphasis",
        };
        return '<span class="badge ' + (mapa[row.estado] || "bg-light text-dark") + '">' + esc(d) + "</span>";
      },
    },
    {
      data: null,
      orderable: false,
      className: "text-end",
      render: function (d, t, row) {
        let html =
          '<div class="btn-group btn-group-sm">' +
          '<button type="button" class="btn btn-outline-secondary btn-ver-compra" data-id="' + row.id + '">Ver</button>';
        if (puedeEditar && row.estado === "pendiente") {
          html += '<button type="button" class="btn btn-outline-success btn-recibir-compra" data-id="' + row.id + '" data-numero="' + esc(row.numero) + '">Recibir</button>';
        }
        if (puedeEditar && row.estado !== "anulada") {
          html += '<button type="button" class="btn btn-outline-danger btn-anular-compra" data-id="' + row.id + '" data-numero="' + esc(row.numero) + '">Anular</button>';
        }
        html += "</div>";
        return html;
      },
    },
  ], {
    order: [[1, "desc"]],
    ajax: {
      url: urlDatos,
      type: "GET",
      data: function (d) {
        d.estado = $("#filtro-estado-compra").val() || "";
      },
    },
  });

  $("#filtro-estado-compra").on("change", () => dtCompras.ajax.reload());

  function opcionesProductos() {
    return (
      '<option value="">Selecciona un producto</option>' +
      catalogo
        .map(
          (p) =>
            '<option value="' + p.id + '" data-costo="' + esc(p.precio_compra) + '">' +
            esc(p.codigo + " – " + p.nombre) +
            "</option>"
        )
        .join("")
    );
  }

  function agregarLineaCompra() {
    const $tr = $(
      "<tr>" +
        '<td><select class="form-select form-select-sm linea-prod" required>' + opcionesProductos() + "</select></td>" +
        '<td><input type="number" step="0.01" min="0.01" class="form-control form-control-sm linea-cant" value="1"></td>' +
        '<td><input type="number" step="0.01" min="0.01" class="form-control form-control-sm linea-costo" value="0.00"></td>' +
        '<td><input type="date" class="form-control form-control-sm linea-cad"></td>' +
        '<td class="text-end fw-semibold linea-sub">Bs 0,00</td>' +
        '<td class="text-center"><button type="button" class="btn btn-outline-danger btn-sm btn-quitar-linea">&times;</button></td>' +
        "</tr>"
    );
    $("#tabla-lineas-compra tbody").append($tr);
    recalcularCompra();
  }

  function recalcularCompra() {
    let totalCent = 0;
    $("#tabla-lineas-compra tbody tr").each(function () {
      const cant = Number($(this).find(".linea-cant").val()) || 0;
      const costo = Number($(this).find(".linea-costo").val()) || 0;
      const subCent = Math.round(cant * costo * 100);
      totalCent += subCent;
      $(this).find(".linea-sub").text(moneda(subCent / 100));
    });
    const conFactura = $("#compra-con-factura").is(":checked");
    const ivaCent = conFactura ? Math.round(totalCent * 0.13) : 0;
    const netoCent = totalCent - ivaCent;
    $("#compra-resumen-neto").text(moneda(netoCent / 100));
    $("#compra-resumen-iva").text(moneda(ivaCent / 100));
    $("#compra-resumen-total").text(moneda(totalCent / 100));
  }

  $("#compra-condicion").on("change", function () {
    const esCredito = $(this).val() === "credito";
    $("#grupo-compra-vencimiento").toggleClass("d-none", !esCredito);
    $("#grupo-compra-metodo").toggleClass("d-none", esCredito);
  });

  $("#btn-nueva-compra").on("click", function () {
    $("#form-compra")[0].reset();
    $("#compra-fecha").val($app.data("hoy"));
    $("#compra-vencimiento").val($app.data("vencimiento"));
    $("#compra-con-factura, #compra-recibir-ahora").prop("checked", true);
    $("#grupo-compra-vencimiento").addClass("d-none");
    $("#grupo-compra-metodo").removeClass("d-none");
    $("#tabla-lineas-compra tbody").empty();
    cargarCatalogo(function () {
      agregarLineaCompra();
      modalCompra.show();
    });
  });

  $("#btn-agregar-linea-compra").on("click", agregarLineaCompra);

  function generarCodigoProducto() {
    return "PRD-" + String(Date.now()).slice(-6);
  }

  $("#btn-compra-nuevo-producto").on("click", function () {
    if (!modalNuevoProducto) {
      return;
    }
    $("#form-compra-nuevo-producto")[0].reset();
    $("#comp-prod-codigo").val(generarCodigoProducto());
    $("#comp-prod-categoria").val("General");
    $("#comp-prod-unidad").val("unidad");
    $("#comp-prod-precio-compra").val("0.00");
    $("#comp-prod-stock-min").val("5.00");
    $("#comp-prod-errores").addClass("d-none").empty();
    modalNuevoProducto.show();
    setTimeout(function () {
      $("#comp-prod-nombre").trigger("focus");
    }, 200);
  });

  if (elModalNuevoProd) {
    elModalNuevoProd.addEventListener("hidden.bs.modal", function () {
      if (document.getElementById("modalCompra").classList.contains("show")) {
        document.body.classList.add("modal-open");
      }
    });
  }

  $("#form-compra-nuevo-producto").on("submit", function (e) {
    e.preventDefault();
    const $errores = $("#comp-prod-errores").addClass("d-none").empty();
    const payload = {
      codigo: ($("#comp-prod-codigo").val() || "").trim(),
      nombre: ($("#comp-prod-nombre").val() || "").trim(),
      categoria: ($("#comp-prod-categoria").val() || "General").trim(),
      unidad_medida: ($("#comp-prod-unidad").val() || "unidad").trim(),
      precio_compra: $("#comp-prod-precio-compra").val() || "0.00",
      precio_venta: $("#comp-prod-precio-venta").val(),
      stock_minimo: $("#comp-prod-stock-min").val() || "5.00",
      perecedero: $("#comp-prod-perecedero").is(":checked"),
    };
    const $btn = $("#btn-comp-guardar-producto").prop("disabled", true);
    Contable.enviarJSON(urlProductoCrear, payload, "POST", {
      omitirAlertaValidacion: true,
      omitirToastError: true,
    })
      .done(function (resp) {
        if (resp.ok && resp.data) {
          const prod = resp.data;
          catalogo.push(prod);
          catalogo.sort((a, b) => String(a.nombre).localeCompare(String(b.nombre), "es"));

          $("#tabla-lineas-compra tbody select.linea-prod").each(function () {
            const $sel = $(this);
            const valorPrevio = $sel.val();
            $sel.html(opcionesProductos());
            $sel.val(valorPrevio);
          });

          let $filaDestino = $("#tabla-lineas-compra tbody tr")
            .filter(function () {
              return !$(this).find(".linea-prod").val();
            })
            .last();
          if (!$filaDestino.length) {
            agregarLineaCompra();
            $filaDestino = $("#tabla-lineas-compra tbody tr").last();
          }
          $filaDestino.find(".linea-prod").val(String(prod.id));
          if (prod.precio_compra && Number(prod.precio_compra) > 0) {
            $filaDestino.find(".linea-costo").val(prod.precio_compra);
          }
          recalcularCompra();

          if (modalNuevoProducto) {
            modalNuevoProducto.hide();
          }
          Contable.mensaje("success", resp.mensaje || "Producto creado y agregado.");
        }
      })
      .fail(function (xhr) {
        const datos = (xhr && xhr.responseJSON) || {};
        const lista = Object.values(datos.errores || {}).flat();
        const mensaje = lista.length
          ? lista.join(" ")
          : datos.mensaje || "No fue posible registrar el producto.";
        $errores.text(mensaje).removeClass("d-none");
      })
      .always(function () {
        $btn.prop("disabled", false);
      });
  });
  $("#tabla-lineas-compra").on("click", ".btn-quitar-linea", function () {
    $(this).closest("tr").remove();
    recalcularCompra();
  });
  $("#tabla-lineas-compra").on("change", ".linea-prod", function () {
    const costo = $(this).find("option:selected").data("costo");
    if (costo && Number(costo) > 0) {
      $(this).closest("tr").find(".linea-costo").val(costo);
    }
    recalcularCompra();
  });
  $("#tabla-lineas-compra").on("input", ".linea-cant, .linea-costo", recalcularCompra);
  $("#compra-con-factura").on("change", recalcularCompra);

  $("#form-compra").on("submit", function (e) {
    e.preventDefault();
    const detalles = [];
    $("#tabla-lineas-compra tbody tr").each(function () {
      const pid = $(this).find(".linea-prod").val();
      if (!pid) {
        return;
      }
      detalles.push({
        producto_id: Number(pid),
        cantidad: $(this).find(".linea-cant").val(),
        costo_unitario: $(this).find(".linea-costo").val(),
        fecha_caducidad: $(this).find(".linea-cad").val() || null,
      });
    });
    const payload = {
      proveedor_id: $("#compra-proveedor").val(),
      fecha: $("#compra-fecha").val(),
      numero_factura: $("#compra-factura").val(),
      condicion_pago: $("#compra-condicion").val(),
      metodo_pago: $("#compra-metodo").val(),
      fecha_vencimiento: $("#compra-vencimiento").val() || null,
      con_factura: $("#compra-con-factura").is(":checked"),
      recibir_inmediato: $("#compra-recibir-ahora").is(":checked"),
      observaciones: $("#compra-observaciones").val(),
      detalles: detalles,
    };
    Contable.enviarJSON(urlCrear, payload).done(function (resp) {
      if (resp.ok) {
        modalCompra.hide();
        Contable.mensaje("success", resp.mensaje);
        cargarResumen();
        dtCompras.ajax.reload(null, false);
      }
    });
  });

  $("#tabla-compras").on("click", ".btn-ver-compra", function () {
    const id = $(this).data("id");
    Contable.ajax({ url: urlPorId(urlDetalleTpl, id) }).done(function (resp) {
      if (!resp.ok) {
        return;
      }
      const d = resp.data;
      $("#detalle-compra-titulo").text("Compra " + d.numero + " (" + d.estado_label + ")");
      const filasDet = d.detalles
        .map(
          (i) =>
            "<tr><td>" + esc(i.producto_codigo + " – " + i.producto_nombre) + "</td>" +
            '<td class="text-end">' + esc(i.cantidad) + "</td>" +
            '<td class="text-end">' + moneda(i.costo_unitario) + "</td>" +
            '<td class="text-end">' + moneda(i.costo_neto_unitario) + "</td>" +
            '<td class="text-end fw-semibold">' + moneda(i.subtotal) + "</td></tr>"
        )
        .join("");
      const filasLotes = d.lotes.length
        ? d.lotes
            .map(
              (l) =>
                "<tr><td>" + esc(l.numero_lote) + "</td><td>" + esc(l.producto_codigo) + "</td>" +
                '<td class="text-end">' + esc(l.cantidad_actual) + " / " + esc(l.cantidad_inicial) + "</td>" +
                '<td class="text-end">' + moneda(l.costo_unitario) + "</td><td>" + esc(l.estado_label) + "</td></tr>"
            )
            .join("")
        : '<tr><td colspan="5" class="text-muted text-center">Sin lotes generados aún.</td></tr>';

      const html =
        '<div class="row g-2 small mb-3">' +
        '<div class="col-md-4"><strong>Proveedor:</strong> ' + esc(d.proveedor) + "</div>" +
        '<div class="col-md-4"><strong>Fecha:</strong> ' + esc(d.fecha) + "</div>" +
        '<div class="col-md-4"><strong>Factura:</strong> ' + esc(d.numero_factura || "Sin factura") + "</div>" +
        '<div class="col-md-4"><strong>Condición:</strong> ' + esc(d.condicion_pago) + " (" + esc(d.metodo_pago) + ")</div>" +
        '<div class="col-md-4"><strong>Comprobante:</strong> ' + esc(d.comprobante_numero || "—") + "</div>" +
        '<div class="col-md-4"><strong>Cuenta CxP:</strong> ' + esc(d.cartera_numero || "—") + "</div>" +
        "</div>" +
        '<h3 class="h6">Productos</h3>' +
        '<div class="table-responsive mb-3"><table class="table table-sm table-bordered"><thead><tr><th>Producto</th><th class="text-end">Cant.</th><th class="text-end">Costo Bruto</th><th class="text-end">Costo Neto</th><th class="text-end">Subtotal</th></tr></thead><tbody>' +
        filasDet +
        "</tbody></table></div>" +
        '<div class="text-end small mb-3">Neto: <strong>' + moneda(d.subtotal_neto) + "</strong> | IVA 13%: <strong>" + moneda(d.credito_fiscal_iva) + "</strong> | Total: <strong>" + moneda(d.total) + "</strong></div>" +
        '<h3 class="h6">Lotes PEPS generados</h3>' +
        '<div class="table-responsive"><table class="table table-sm table-bordered"><thead><tr><th>Lote</th><th>Producto</th><th class="text-end">Saldo / Ini.</th><th class="text-end">Costo Neto</th><th>Estado</th></tr></thead><tbody>' +
        filasLotes +
        "</tbody></table></div>";
      $("#detalle-compra-body").html(html);
      modalDetalle.show();
    });
  });

  $("#tabla-compras").on("click", ".btn-recibir-compra", function () {
    const id = $(this).data("id");
    Contable.enviarJSON(urlPorId(urlRecibirTpl, id), {}).done(function (resp) {
      if (resp.ok) {
        Contable.mensaje("success", resp.mensaje);
        cargarResumen();
        dtCompras.ajax.reload(null, false);
      }
    });
  });

  $("#tabla-compras").on("click", ".btn-anular-compra", function () {
    $("#anular-compra-id").val($(this).data("id"));
    $("#anular-compra-label").text($(this).data("numero"));
    $("#anular-compra-motivo").val("");
    modalAnular.show();
  });

  $("#form-anular-compra").on("submit", function (e) {
    e.preventDefault();
    const id = $("#anular-compra-id").val();
    Contable.enviarJSON(urlPorId(urlAnularTpl, id), {
      motivo: $("#anular-compra-motivo").val(),
    }).done(function (resp) {
      if (resp.ok) {
        modalAnular.hide();
        Contable.mensaje("success", resp.mensaje);
        cargarResumen();
        dtCompras.ajax.reload(null, false);
      }
    });
  });

  cargarResumen();
})(jQuery);
