(() => {
  const state = {
    pagina: 1,
    porPagina: 20,
    totalPaginas: 1,
    termino: "",
    estado: "TODOS",
    carrito: [], // { id_producto, nombre, precio, stock, cantidad }
    posSeleccionado: null,
  };

  // Utilidades de formato
  const fmtBs = (n) => `Bs. ${Number(n || 0).toFixed(2)}`;
  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  // Wrapper fetch con medición real RNF-02 (< 2000 ms)
  async function apiFetch(url, options = {}) {
    const t0 = performance.now();
    const res = await fetch(url, options);
    const headerMs = res.headers.get("X-Response-Time-Ms");
    const elapsedMs = headerMs ? parseFloat(headerMs) : performance.now() - t0;
    actualizarIndicadorRendimiento(elapsedMs);

    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data, ms: elapsedMs };
  }

  function actualizarIndicadorRendimiento(ms) {
    const pill = document.getElementById("perf-pill");
    const msEl = document.getElementById("perf-ms");
    const tagEl = document.getElementById("perf-tag");
    msEl.textContent = `${ms.toFixed(2)} ms`;
    if (ms < 2000) {
      pill.classList.remove("slow");
      tagEl.textContent = "< 2s OK";
    } else {
      pill.classList.add("slow");
      tagEl.textContent = ">= 2s LENTO";
    }
  }

  function showToast(msg, isError = false) {
    const box = document.getElementById("toast-container");
    const el = document.createElement("div");
    el.className = `toast ${isError ? "error" : ""}`;
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(() => el.remove(), 4000);
  }

  function badgeEstado(estado) {
    if (estado === "AGOTADO") return '<span class="badge badge-agotado">AGOTADO</span>';
    if (estado === "STOCK_BAJO") return '<span class="badge badge-bajo">STOCK BAJO</span>';
    return '<span class="badge badge-normal">NORMAL</span>';
  }

  // -------------------- CARGA DE KPI Y CATÁLOGO --------------------
  async function cargarResumen() {
    const res = await apiFetch("/api/resumen");
    if (!res.ok) return;
    document.getElementById("kpi-total").textContent = res.data.total_productos;
    document.getElementById("kpi-normal").textContent = res.data.stock_normal;
    document.getElementById("kpi-bajo").textContent = res.data.stock_bajo;
    document.getElementById("kpi-agotado").textContent = res.data.agotados;
    document.getElementById("kpi-ventas").textContent = res.data.total_ventas;
    document.getElementById("kpi-monto-ventas").textContent = `Acumulado: ${fmtBs(res.data.monto_total_ventas)}`;
  }

  async function cargarCatalogo() {
    const params = new URLSearchParams({
      q: state.termino,
      estado: state.estado,
      pagina: state.pagina,
      por_pagina: state.porPagina,
    });
    const res = await apiFetch(`/api/productos?${params.toString()}`);
    const tbody = document.getElementById("tbody-productos");

    if (!res.ok) {
      tbody.innerHTML = `<tr><td colspan="6" class="empty-cell">${esc(res.data.error || "Error al consultar productos")}</td></tr>`;
      return;
    }

    const { productos, total, pagina, total_paginas } = res.data;
    state.totalPaginas = total_paginas;

    const inicio = total === 0 ? 0 : (pagina - 1) * state.porPagina + 1;
    const fin = Math.min(total, pagina * state.porPagina);
    document.getElementById("info-resultados").textContent = `Mostrando ${inicio}–${fin} de ${total} productos`;
    document.getElementById("info-pagina").textContent = `Página ${pagina} de ${total_paginas}`;
    document.getElementById("btn-prev").disabled = pagina <= 1;
    document.getElementById("btn-next").disabled = pagina >= total_paginas;

    if (productos.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" class="empty-cell">No se encontraron productos con el criterio ingresado.</td></tr>';
      return;
    }

    tbody.innerHTML = productos
      .map(
        (p) => `
        <tr>
          <td>#${p.id_producto}</td>
          <td><strong>${esc(p.nombre)}</strong></td>
          <td>${fmtBs(p.precio)}</td>
          <td><strong>${p.stock} u.</strong></td>
          <td>${badgeEstado(p.estado_stock)}</td>
          <td>
            <button class="btn btn-sm btn-outline btn-quick-add"
              data-id="${p.id_producto}"
              data-nombre="${esc(p.nombre)}"
              data-precio="${p.precio}"
              data-stock="${p.stock}">
              + Agregar a Venta
            </button>
          </td>
        </tr>`
      )
      .join("");

    tbody.querySelectorAll(".btn-quick-add").forEach((btn) => {
      btn.addEventListener("click", () => {
        agregarAlCarrito({
          id_producto: parseInt(btn.dataset.id, 10),
          nombre: btn.dataset.nombre,
          precio: parseFloat(btn.dataset.precio),
          stock: parseInt(btn.dataset.stock, 10),
        }, 1);
        showToast(`'${btn.dataset.nombre}' agregado al carrito.`);
      });
    });
  }

  // -------------------- REGISTRAR PRODUCTO (CU-01) --------------------
  const modalProd = document.getElementById("modal-producto");
  const formProd = document.getElementById("form-producto");
  const modalProdErr = document.getElementById("modal-prod-error");

  document.getElementById("btn-abrir-modal-producto").addEventListener("click", () => {
    formProd.reset();
    modalProdErr.classList.add("hidden");
    modalProd.classList.remove("hidden");
    document.getElementById("prod-nombre").focus();
  });

  formProd.addEventListener("submit", async (e) => {
    e.preventDefault();
    modalProdErr.classList.add("hidden");

    const payload = {
      nombre: document.getElementById("prod-nombre").value,
      precio: document.getElementById("prod-precio").value,
      stock: document.getElementById("prod-stock").value,
    };

    const res = await apiFetch("/api/productos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      modalProdErr.textContent = res.data.error || "No se pudo registrar el producto.";
      modalProdErr.classList.remove("hidden");
      return;
    }

    modalProd.classList.add("hidden");
    showToast(res.data.mensaje || "Producto registrado.");
    state.pagina = 1;
    await Promise.all([cargarResumen(), cargarCatalogo(), buscarPosProductos()]);
  });

  // -------------------- POS / REGISTRAR VENTA (CU-03 / CU-04 / CU-05) --------------------
  async function buscarPosProductos() {
    const q = document.getElementById("pos-buscar").value.trim();
    const res = await apiFetch(`/api/productos?q=${encodeURIComponent(q)}&por_pagina=15`);
    const listEl = document.getElementById("pos-lista-resultados");
    if (!res.ok) return;

    if (res.data.productos.length === 0) {
      listEl.innerHTML = '<div class="empty-cell">No se encontraron productos.</div>';
      return;
    }

    listEl.innerHTML = res.data.productos
      .map(
        (p) => `
        <div class="pos-item" data-id="${p.id_producto}" data-nombre="${esc(p.nombre)}" data-precio="${p.precio}" data-stock="${p.stock}">
          <div>
            <strong>${esc(p.nombre)}</strong>
            <div class="muted" style="margin:0;">Stock disponible: ${p.stock} u.</div>
          </div>
          <strong>${fmtBs(p.precio)}</strong>
        </div>`
      )
      .join("");

    listEl.querySelectorAll(".pos-item").forEach((el) => {
      el.addEventListener("click", () => {
        listEl.querySelectorAll(".pos-item").forEach((x) => x.classList.remove("selected"));
        el.classList.add("selected");
        state.posSeleccionado = {
          id_producto: parseInt(el.dataset.id, 10),
          nombre: el.dataset.nombre,
          precio: parseFloat(el.dataset.precio),
          stock: parseInt(el.dataset.stock, 10),
        };
        document.getElementById("pos-producto-id").value = state.posSeleccionado.id_producto;
        document.getElementById("pos-producto-seleccionado").value =
          `${state.posSeleccionado.nombre} (${fmtBs(state.posSeleccionado.precio)} · Stock: ${state.posSeleccionado.stock})`;
      });
    });
  }

  function agregarAlCarrito(prod, cantidad) {
    const existente = state.carrito.find((c) => c.id_producto === prod.id_producto);
    if (existente) {
      existente.cantidad += cantidad;
    } else {
      state.carrito.push({ ...prod, cantidad });
    }
    renderCarrito();
  }

  function renderCarrito() {
    const tbody = document.getElementById("tbody-carrito");
    document.getElementById("badge-carrito").textContent = state.carrito.length;

    if (state.carrito.length === 0) {
      tbody.innerHTML = '<tr><td colspan="5" class="empty-cell">El carrito está vacío.</td></tr>';
      document.getElementById("pos-total-unidades").textContent = "0 u.";
      document.getElementById("pos-subtotal").textContent = fmtBs(0);
      document.getElementById("pos-desc-pct").textContent = "(0%)";
      document.getElementById("pos-descuento").textContent = `- ${fmtBs(0)}`;
      document.getElementById("pos-total").textContent = fmtBs(0);
      return;
    }

    let subtotal = 0;
    let unidades = 0;

    tbody.innerHTML = state.carrito
      .map((item, idx) => {
        const sub = item.cantidad * item.precio;
        subtotal += sub;
        unidades += item.cantidad;
        return `
          <tr>
            <td><strong>${esc(item.nombre)}</strong><div class="muted" style="margin:0;">Disp: ${item.stock} u.</div></td>
            <td>${fmtBs(item.precio)}</td>
            <td>
              <input type="number" class="cart-qty-input" data-idx="${idx}" value="${item.cantidad}" style="width:70px;padding:5px;" />
            </td>
            <td><strong>${fmtBs(sub)}</strong></td>
            <td><button class="btn-danger-sm btn-del-cart" data-idx="${idx}" type="button">&times;</button></td>
          </tr>`;
      })
      .join("");

    const pct = subtotal >= 100 ? 10 : 0;
    const desc = +(subtotal * (pct / 100)).toFixed(2);
    const total = +(subtotal - desc).toFixed(2);

    document.getElementById("pos-total-unidades").textContent = `${unidades} u.`;
    document.getElementById("pos-subtotal").textContent = fmtBs(subtotal);
    document.getElementById("pos-desc-pct").textContent = `(${pct}%)`;
    document.getElementById("pos-descuento").textContent = `- ${fmtBs(desc)}`;
    document.getElementById("pos-total").textContent = fmtBs(total);

    tbody.querySelectorAll(".cart-qty-input").forEach((inp) => {
      inp.addEventListener("change", () => {
        const i = parseInt(inp.dataset.idx, 10);
        state.carrito[i].cantidad = parseInt(inp.value, 10) || 0;
        renderCarrito();
      });
    });

    tbody.querySelectorAll(".btn-del-cart").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.carrito.splice(parseInt(btn.dataset.idx, 10), 1);
        renderCarrito();
      });
    });
  }

  document.getElementById("btn-agregar-carrito").addEventListener("click", () => {
    const errBox = document.getElementById("pos-error-box");
    errBox.classList.add("hidden");
    if (!state.posSeleccionado) {
      errBox.textContent = "Selecciona primero un producto de la lista.";
      errBox.classList.remove("hidden");
      return;
    }
    const cant = parseInt(document.getElementById("pos-cantidad").value, 10);
    agregarAlCarrito(state.posSeleccionado, isNaN(cant) ? 0 : cant);
    document.getElementById("pos-cantidad").value = "1";
  });

  document.getElementById("btn-vaciar-carrito").addEventListener("click", () => {
    state.carrito = [];
    document.getElementById("pos-error-box").classList.add("hidden");
    renderCarrito();
  });

  document.getElementById("btn-confirmar-venta").addEventListener("click", async () => {
    const errBox = document.getElementById("pos-error-box");
    errBox.classList.add("hidden");

    const payload = {
      items: state.carrito.map((c) => ({
        id_producto: c.id_producto,
        cantidad: c.cantidad,
      })),
    };

    const res = await apiFetch("/api/ventas", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      errBox.textContent = res.data.error || "No se pudo confirmar la venta.";
      errBox.classList.remove("hidden");
      showToast("Venta rechazada. Se preservó la integridad del stock.", true);
      return;
    }

    const v = res.data.venta;
    const alertas = res.data.alertas_stock || [];
    state.carrito = [];
    renderCarrito();

    document.getElementById("comp-titulo").textContent = `Venta #${v.id_venta} Confirmada`;
    document.getElementById("comp-subtitulo").textContent = `${res.data.mensaje} · ${v.fecha}`;

    let html = `
      <table class="data-table" style="margin-bottom:12px;">
        <thead><tr><th>Producto</th><th>Cant.</th><th>P. Unit.</th><th>Subtotal</th></tr></thead>
        <tbody>
          ${v.detalles
            .map(
              (d) =>
                `<tr><td>${esc(d.nombre_producto)}</td><td>${d.cantidad}</td><td>${fmtBs(d.precio_unitario)}</td><td>${fmtBs(d.subtotal)}</td></tr>`
            )
            .join("")}
        </tbody>
      </table>
      <div class="totals-box">
        <div class="total-line"><span>Subtotal:</span><strong>${fmtBs(v.subtotal)}</strong></div>
        <div class="total-line discount"><span>Descuento (${v.porcentaje_descuento}%):</span><strong>- ${fmtBs(v.descuento)}</strong></div>
        <div class="total-line grand"><span>TOTAL COBRADO:</span><strong>${fmtBs(v.total)}</strong></div>
      </div>`;

    if (alertas.length > 0) {
      html += `<div class="alert alert-warn" style="margin-top:12px;">
        <strong>Alertas de stock tras la venta:</strong><br/>
        ${alertas.map((a) => `• ${esc(a.producto)}: ${esc(a.estado)} (${a.stock_nuevo} u.)`).join("<br/>")}
      </div>`;
    }

    document.getElementById("comp-body").innerHTML = html;
    document.getElementById("modal-comprobante").classList.remove("hidden");
    showToast(`Venta #${v.id_venta} registrada por ${fmtBs(v.total)}.`);

    await Promise.all([cargarResumen(), cargarCatalogo(), buscarPosProductos(), cargarHistorialVentas()]);
  });

  // -------------------- HISTORIAL DE VENTAS --------------------
  async function cargarHistorialVentas() {
    const res = await apiFetch("/api/ventas?limite=50");
    const tbody = document.getElementById("tbody-ventas");
    if (!res.ok) return;

    if (res.data.ventas.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7" class="empty-cell">Aún no existen ventas registradas.</td></tr>';
      return;
    }

    tbody.innerHTML = res.data.ventas
      .map(
        (v) => `
        <tr>
          <td><strong>#${v.id_venta}</strong></td>
          <td>${esc(v.fecha)}</td>
          <td>${v.detalles.map((d) => `${esc(d.nombre_producto)} (x${d.cantidad})`).join(", ")}</td>
          <td>${v.total_unidades} u.</td>
          <td>${fmtBs(v.subtotal)}</td>
          <td>${v.porcentaje_descuento > 0 ? `- ${fmtBs(v.descuento)} (${v.porcentaje_descuento}%)` : "Bs. 0.00"}</td>
          <td><strong>${fmtBs(v.total)}</strong></td>
        </tr>`
      )
      .join("");
  }

  // -------------------- EVENTOS UI GENERALES --------------------
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-content").forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
      if (btn.dataset.tab === "venta") buscarPosProductos();
      if (btn.dataset.tab === "historial") cargarHistorialVentas();
    });
  });

  document.querySelectorAll("[data-close]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById(btn.dataset.close).classList.add("hidden");
    });
  });

  let searchTimer = null;
  document.getElementById("input-buscar").addEventListener("input", (e) => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      state.termino = e.target.value;
      state.pagina = 1;
      cargarCatalogo();
    }, 180);
  });

  document.getElementById("select-estado").addEventListener("change", (e) => {
    state.estado = e.target.value;
    state.pagina = 1;
    cargarCatalogo();
  });

  document.getElementById("btn-limpiar-filtros").addEventListener("click", () => {
    document.getElementById("input-buscar").value = "";
    document.getElementById("select-estado").value = "TODOS";
    state.termino = "";
    state.estado = "TODOS";
    state.pagina = 1;
    cargarCatalogo();
  });

  document.getElementById("btn-prev").addEventListener("click", () => {
    if (state.pagina > 1) {
      state.pagina -= 1;
      cargarCatalogo();
    }
  });

  document.getElementById("btn-next").addEventListener("click", () => {
    if (state.pagina < state.totalPaginas) {
      state.pagina += 1;
      cargarCatalogo();
    }
  });

  let posTimer = null;
  document.getElementById("pos-buscar").addEventListener("input", () => {
    clearTimeout(posTimer);
    posTimer = setTimeout(buscarPosProductos, 180);
  });

  document.getElementById("btn-sincronizar").addEventListener("click", async () => {
    await Promise.all([cargarResumen(), cargarCatalogo(), cargarHistorialVentas()]);
    showToast("Datos sincronizados con PostgreSQL.");
  });

  // Inicialización
  Promise.all([cargarResumen(), cargarCatalogo(), buscarPosProductos(), cargarHistorialVentas()]);
})();
