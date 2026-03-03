/**
 * ParcelPulse — Frontend Application v2.0
 *
 * Full SPA with:
 *   - Dashboard with order stats & revenue
 *   - Shipping Calculator with detailed breakdown
 *   - Nearest Warehouse Finder
 *   - Standard vs Express Cost Comparison
 *   - Place Order (auto warehouse + shipping + GST invoice)
 *   - My Orders (list, status badges, status update)
 *   - Entity browsers (Customers, Sellers, Products, Warehouses)
 *
 * Connects to FastAPI backend on the same origin.
 */

const API = '';

// ── In-memory data caches ──
let sellersCache = [];
let customersCache = [];
let productsCache = [];
let warehousesCache = [];

// ════════════════════════════════════════
//  NAVIGATION
// ════════════════════════════════════════

function navigateTo(page) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    const target = document.getElementById(`page-${page}`);
    if (target) target.classList.add('active');
    const nav = document.querySelector(`.nav-item[data-page="${page}"]`);
    if (nav) nav.classList.add('active');
    onPageLoad(page);
}

document.querySelectorAll('.nav-item').forEach(item =>
    item.addEventListener('click', () => navigateTo(item.dataset.page))
);

function onPageLoad(page) {
    const loaders = {
        dashboard: loadDashboard,
        calculator: loadCalculatorDropdowns,
        warehouse: loadWarehouseDropdowns,
        comparison: loadComparisonDropdowns,
        placeorder: loadPlaceOrderDropdowns,
        orders: loadOrders,
        customers: loadCustomersPage,
        sellers: loadSellersPage,
        products: loadProductsPage,
        warehouses: loadWarehousesPage,
    };
    if (loaders[page]) loaders[page]();
}

// ════════════════════════════════════════
//  API HELPERS
// ════════════════════════════════════════

async function apiFetch(url, options = {}) {
    try {
        const resp = await fetch(`${API}${url}`, options);
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.detail || data.error || `HTTP ${resp.status}`);
        return data;
    } catch (err) {
        showToast(err.message, 'error');
        throw err;
    }
}

function showToast(msg, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const icons = { success: '✓', error: '✕', info: 'ℹ' };
    toast.innerHTML = `<span style="font-weight:700;">${icons[type] || 'ℹ'}</span> ${msg}`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(30px)';
        toast.style.transition = '0.25s ease';
        setTimeout(() => toast.remove(), 250);
    }, 3500);
}

function formatCurrency(val) {
    return '₹' + Number(val).toLocaleString('en-IN', { minimumFractionDigits: 2 });
}

// ════════════════════════════════════════
//  DASHBOARD
// ════════════════════════════════════════

async function loadDashboard() {
    try {
        const [customers, sellers, products, warehouses, health, orderStats] = await Promise.all([
            apiFetch('/api/v1/customers'),
            apiFetch('/api/v1/sellers'),
            apiFetch('/api/v1/products'),
            apiFetch('/api/v1/warehouses'),
            apiFetch('/health'),
            apiFetch('/api/v1/orders/stats').catch(() => ({ totalOrders: 0, totalRevenue: 0 })),
        ]);

        customersCache = customers;
        sellersCache = sellers;
        productsCache = products;
        warehousesCache = warehouses;

        document.getElementById('stat-customers').textContent = customers.length;
        document.getElementById('stat-sellers').textContent = sellers.length;
        document.getElementById('stat-products').textContent = products.length;
        document.getElementById('stat-warehouses').textContent = warehouses.length;
        document.getElementById('stat-orders').textContent = orderStats.totalOrders;
        document.getElementById('stat-revenue').textContent = orderStats.totalRevenue > 0
            ? formatCurrency(orderStats.totalRevenue) : '₹0';

        // Recent products table
        document.getElementById('dashboardProductsTable').innerHTML = products.slice(0, 6).map(p => {
            const seller = sellers.find(s => s.id === p.seller_id);
            return `<tr>
                <td>${p.name}</td>
                <td>${seller ? seller.name : '—'}</td>
                <td>${formatCurrency(p.selling_price)}</td>
                <td>${p.weight_kg} kg</td>
                <td><span class="badge badge-info">${p.category || '—'}</span></td>
                <td>${p.is_fragile
                    ? '<span class="badge badge-warning">Fragile</span>'
                    : '<span class="badge badge-success">Standard</span>'}</td>
            </tr>`;
        }).join('');
    } catch (e) { console.error('Dashboard load error:', e); }
}

// ════════════════════════════════════════
//  DROPDOWN HELPERS
// ════════════════════════════════════════

async function ensureData() {
    if (!sellersCache.length) sellersCache = await apiFetch('/api/v1/sellers');
    if (!customersCache.length) customersCache = await apiFetch('/api/v1/customers');
    if (!productsCache.length) productsCache = await apiFetch('/api/v1/products');
    if (!warehousesCache.length) warehousesCache = await apiFetch('/api/v1/warehouses');
}

function populateSelect(id, items, labelFn) {
    const sel = document.getElementById(id);
    const first = sel.options[0];
    sel.innerHTML = '';
    sel.appendChild(first);
    items.forEach(item => {
        const opt = document.createElement('option');
        opt.value = item.id;
        opt.textContent = labelFn(item);
        sel.appendChild(opt);
    });
}

async function loadCalculatorDropdowns() {
    await ensureData();
    populateSelect('calc-seller', sellersCache, s => `${s.name} — ${s.city || 'India'}`);
    populateSelect('calc-customer', customersCache, c => `${c.name} — ${c.city || 'India'}`);
    populateSelect('calc-product', productsCache, p => `${p.name} (${p.weight_kg}kg, ${formatCurrency(p.selling_price)})`);
}

async function loadWarehouseDropdowns() {
    await ensureData();
    populateSelect('wh-seller', sellersCache, s => `${s.name} — ${s.city || 'India'}`);
    populateSelect('wh-product', productsCache, p => `${p.name} (${p.weight_kg}kg)`);
    document.getElementById('whAllTable').innerHTML = warehousesCache.map(w => `<tr>
        <td>${w.name}</td><td>${w.city || '—'}</td>
        <td>${w.latitude.toFixed(4)}</td><td>${w.longitude.toFixed(4)}</td>
    </tr>`).join('');
}

async function loadComparisonDropdowns() {
    await ensureData();
    populateSelect('cmp-seller', sellersCache, s => `${s.name} — ${s.city || 'India'}`);
    populateSelect('cmp-customer', customersCache, c => `${c.name} — ${c.city || 'India'}`);
    populateSelect('cmp-product', productsCache, p => `${p.name} (${p.weight_kg}kg)`);
}

async function loadPlaceOrderDropdowns() {
    await ensureData();
    populateSelect('order-seller', sellersCache, s => `${s.name} — ${s.city || 'India'}`);
    populateSelect('order-customer', customersCache, c => `${c.name} — ${c.city || 'India'}`);
    populateSelect('order-product', productsCache, p => `${p.name} (${p.weight_kg}kg, ${formatCurrency(p.selling_price)})`);
}

// ════════════════════════════════════════
//  SHIPPING CALCULATOR
// ════════════════════════════════════════

async function calculateShipping() {
    const sellerId = document.getElementById('calc-seller').value;
    const customerId = document.getElementById('calc-customer').value;
    const productId = document.getElementById('calc-product').value;
    const speed = document.getElementById('calc-speed').value;
    const qty = parseInt(document.getElementById('calc-qty').value) || 1;

    if (!sellerId || !customerId) {
        showToast('Please select both seller and customer', 'error');
        return;
    }

    const btn = document.getElementById('calcBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Calculating...';

    try {
        const body = { sellerId: +sellerId, customerId: +customerId, deliverySpeed: speed, quantity: qty };
        if (productId) body.productId = +productId;

        const data = await apiFetch('/api/v1/shipping-charge/calculate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });

        renderCalcResult(data);
        showToast('Shipping charge calculated!', 'success');
    } catch (e) {
        document.getElementById('calcResult').innerHTML = `
            <div class="result-panel error">
                <div class="result-title">Error</div>
                <p style="color:var(--error);">${e.message}</p>
            </div>`;
    } finally {
        btn.disabled = false;
        btn.textContent = 'Calculate Shipping Charge';
    }
}

function renderCalcResult(data) {
    const bd = data.breakdown;
    const nw = data.nearestWarehouse;
    document.getElementById('calcResult').innerHTML = `
        <div class="result-panel">
            <div class="result-title">Estimated Shipping Charge</div>
            <div class="result-amount">${formatCurrency(data.shippingCharge)}</div>
            <div class="warehouse-result" style="margin-top:0;margin-bottom:16px;">
                <div class="warehouse-pin">🏭</div>
                <div class="warehouse-info">
                    <h4>${nw.warehouseName}</h4>
                    <p>📍 ${nw.warehouseLocation.lat.toFixed(4)}, ${nw.warehouseLocation.long.toFixed(4)} • ${nw.distanceFromSellerKm} km from seller</p>
                </div>
            </div>
            <div class="result-title" style="margin-top:16px;">Charge Breakdown</div>
            <div class="result-breakdown">
                <div class="breakdown-item"><span class="label">Distance</span><span class="value">${bd.distanceKm} km</span></div>
                <div class="breakdown-item"><span class="label">Transport</span><span class="value">${bd.transportMode}</span></div>
                <div class="breakdown-item"><span class="label">Rate</span><span class="value">${formatCurrency(bd.ratePerKmPerKg)}/km/kg</span></div>
                <div class="breakdown-item"><span class="label">Weight</span><span class="value">${bd.totalWeightKg} kg</span></div>
                <div class="breakdown-item"><span class="label">Base Cost</span><span class="value">${formatCurrency(bd.baseCost)}</span></div>
                <div class="breakdown-item"><span class="label">Speed (${bd.deliverySpeed})</span><span class="value">${formatCurrency(bd.speedSurcharge)}</span></div>
                <div class="breakdown-item"><span class="label">Fragile</span><span class="value">${formatCurrency(bd.fragileSurcharge)}</span></div>
                <div class="breakdown-item highlight"><span class="label">Total</span><span class="value">${formatCurrency(bd.totalCharge)}</span></div>
            </div>
        </div>`;
}

// ════════════════════════════════════════
//  NEAREST WAREHOUSE
// ════════════════════════════════════════

async function findNearestWarehouse() {
    const sellerId = document.getElementById('wh-seller').value;
    const productId = document.getElementById('wh-product').value;
    if (!sellerId || !productId) { showToast('Please select both seller and product', 'error'); return; }

    const btn = document.getElementById('whBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Searching...';

    try {
        const data = await apiFetch(`/api/v1/warehouse/nearest?sellerId=${sellerId}&productId=${productId}`);
        document.getElementById('whResult').innerHTML = `
            <div class="warehouse-result">
                <div class="warehouse-pin">📍</div>
                <div class="warehouse-info">
                    <h4>${data.warehouseName}</h4>
                    <p>ID: ${data.warehouseId} • ${data.distanceKm} km away</p>
                    <p>📍 ${data.warehouseLocation.lat.toFixed(5)}, ${data.warehouseLocation.long.toFixed(5)}</p>
                </div>
            </div>`;
        showToast('Nearest warehouse found!', 'success');
    } catch (e) {
        document.getElementById('whResult').innerHTML = `
            <div class="result-panel error" style="margin-top:16px;"><p style="color:var(--error);">${e.message}</p></div>`;
    } finally {
        btn.disabled = false;
        btn.textContent = 'Find Nearest Warehouse';
    }
}

// ════════════════════════════════════════
//  COST COMPARISON
// ════════════════════════════════════════

async function compareShipping() {
    const sellerId = document.getElementById('cmp-seller').value;
    const customerId = document.getElementById('cmp-customer').value;
    const productId = document.getElementById('cmp-product').value;
    const qty = parseInt(document.getElementById('cmp-qty').value) || 1;
    if (!sellerId || !customerId) { showToast('Please select seller and customer', 'error'); return; }

    const btn = document.getElementById('cmpBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Comparing...';

    try {
        const body = { sellerId: +sellerId, customerId: +customerId, quantity: qty };
        if (productId) body.productId = +productId;

        const [standard, express] = await Promise.all([
            apiFetch('/api/v1/shipping-charge/calculate', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ...body, deliverySpeed: 'standard' }),
            }),
            apiFetch('/api/v1/shipping-charge/calculate', {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ ...body, deliverySpeed: 'express' }),
            }),
        ]);

        const savings = (express.shippingCharge - standard.shippingCharge).toFixed(2);
        const pctMore = ((express.shippingCharge / standard.shippingCharge - 1) * 100).toFixed(1);

        document.getElementById('cmpResult').innerHTML = `
            <div class="comparison-grid">
                <div class="comparison-card recommended">
                    <div class="speed-label">🚚 Standard Delivery</div>
                    <div class="speed-price" style="color:var(--success);">${formatCurrency(standard.shippingCharge)}</div>
                    <div class="speed-detail">
                        Flat ₹10 courier + shipping<br>
                        ${standard.breakdown.transportMode} • ${standard.breakdown.distanceKm} km
                    </div>
                    <span class="badge badge-success" style="margin-top:14px;">💰 Best Value</span>
                </div>
                <div class="comparison-card">
                    <div class="speed-label">⚡ Express Delivery</div>
                    <div class="speed-price" style="color:var(--accent);">${formatCurrency(express.shippingCharge)}</div>
                    <div class="speed-detail">
                        ₹10 + ₹1.2/kg surcharge<br>
                        ${express.breakdown.transportMode} • ${express.breakdown.distanceKm} km
                    </div>
                    <span class="badge badge-purple" style="margin-top:14px;">🚀 Faster</span>
                </div>
            </div>
            <div class="card" style="margin-top:16px;text-align:center;">
                <p style="color:var(--text-secondary);font-size:0.88rem;">
                    Express costs <strong style="color:var(--warning);">${formatCurrency(savings)} more</strong> (+${pctMore}%)
                    • Warehouse: <strong>${standard.nearestWarehouse.warehouseName}</strong>
                </p>
            </div>`;
        showToast('Comparison ready!', 'success');
    } catch (e) {
        document.getElementById('cmpResult').innerHTML = `
            <div class="result-panel error" style="margin-top:16px;"><p style="color:var(--error);">${e.message}</p></div>`;
    } finally {
        btn.disabled = false;
        btn.textContent = 'Compare Both Options';
    }
}

// ════════════════════════════════════════
//  PLACE ORDER
// ════════════════════════════════════════

async function placeOrder() {
    const sellerId = document.getElementById('order-seller').value;
    const customerId = document.getElementById('order-customer').value;
    const productId = document.getElementById('order-product').value;
    const quantity = parseInt(document.getElementById('order-qty').value) || 1;
    const speed = document.getElementById('order-speed').value;
    const payment = document.getElementById('order-payment').value;
    const notes = document.getElementById('order-notes').value;

    if (!sellerId || !customerId || !productId) {
        showToast('Please fill in seller, customer, and product', 'error');
        return;
    }

    const btn = document.getElementById('orderBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Placing Order...';

    try {
        const body = {
            sellerId: +sellerId,
            customerId: +customerId,
            productId: +productId,
            quantity: quantity,
            deliverySpeed: speed,
            paymentMethod: payment,
        };
        if (notes) body.deliveryNotes = notes;

        const data = await apiFetch('/api/v1/orders', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });

        const o = data.order;
        const estDate = o.estimatedDeliveryDate
            ? new Date(o.estimatedDeliveryDate).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
            : '—';

        document.getElementById('orderResult').innerHTML = `
            <div class="result-panel">
                <div class="result-title">🎉 Order Placed Successfully!</div>
                <div class="result-amount">${formatCurrency(o.totalAmount)}</div>
                <div class="result-breakdown">
                    <div class="breakdown-item"><span class="label">Order #</span><span class="value">${o.orderNumber}</span></div>
                    <div class="breakdown-item"><span class="label">GST Invoice</span><span class="value">${o.gstInvoiceNumber || '—'}</span></div>
                    <div class="breakdown-item"><span class="label">Product</span><span class="value">${o.productName}</span></div>
                    <div class="breakdown-item"><span class="label">Qty</span><span class="value">${o.quantity}</span></div>
                    <div class="breakdown-item"><span class="label">Product Cost</span><span class="value">${formatCurrency(o.totalProductCost)}</span></div>
                    <div class="breakdown-item"><span class="label">Shipping</span><span class="value">${formatCurrency(o.shippingCharge)}</span></div>
                    <div class="breakdown-item"><span class="label">Transport</span><span class="value">${o.transportMode} (${o.distanceKm}km)</span></div>
                    <div class="breakdown-item"><span class="label">Speed</span><span class="value">${o.deliverySpeed}</span></div>
                    <div class="breakdown-item"><span class="label">Warehouse</span><span class="value">${o.warehouseName}</span></div>
                    <div class="breakdown-item"><span class="label">Payment</span><span class="value">${o.paymentStatus.toUpperCase()}</span></div>
                    <div class="breakdown-item"><span class="label">Est. Delivery</span><span class="value">${estDate}</span></div>
                    <div class="breakdown-item highlight"><span class="label">Total</span><span class="value">${formatCurrency(o.totalAmount)}</span></div>
                </div>
                ${o.deliveryNotes ? `<p style="margin-top:12px;color:var(--text-secondary);font-size:0.82rem;">📝 ${o.deliveryNotes}</p>` : ''}
            </div>`;
        showToast(data.message, 'success');
    } catch (e) {
        document.getElementById('orderResult').innerHTML = `
            <div class="result-panel error"><div class="result-title">Error</div><p style="color:var(--error);">${e.message}</p></div>`;
    } finally {
        btn.disabled = false;
        btn.innerHTML = '🛒 Place Order';
    }
}

// ════════════════════════════════════════
//  MY ORDERS
// ════════════════════════════════════════

async function loadOrders() {
    try {
        const orders = await apiFetch('/api/v1/orders');
        if (!orders.length) {
            document.getElementById('ordersList').innerHTML = `
                <div class="card"><div class="empty-state"><div class="empty-icon">📋</div>
                <p>No orders yet. Place your first order to get started!</p></div></div>`;
            return;
        }

        document.getElementById('ordersList').innerHTML = orders.map(o => {
            const date = new Date(o.createdAt).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
            const statusClass = `status-${o.status}`;
            return `<div class="order-card">
                <div>
                    <div class="order-id">${o.orderNumber}</div>
                    <div class="order-meta">${date} • ${o.productName} × ${o.quantity}</div>
                </div>
                <div>
                    <div style="font-size:0.82rem;color:var(--text-secondary);">${o.customerName}</div>
                    <div style="font-size:0.78rem;color:var(--text-muted);">from ${o.sellerName}</div>
                </div>
                <div>
                    <div class="order-amount">${formatCurrency(o.totalAmount)}</div>
                    <div style="font-size:0.72rem;color:var(--text-muted);margin-top:2px;">Ship: ${formatCurrency(o.shippingCharge)}</div>
                </div>
                <div>
                    <span class="badge ${statusClass}">${o.status.replace(/_/g, ' ')}</span>
                    <div style="font-size:0.68rem;color:var(--text-muted);margin-top:4px;">${o.deliverySpeed}</div>
                </div>
            </div>`;
        }).join('');
    } catch (e) {
        document.getElementById('ordersList').innerHTML = `
            <div class="result-panel error"><p style="color:var(--error);">${e.message}</p></div>`;
    }
}

// ════════════════════════════════════════
//  ENTITY PAGES
// ════════════════════════════════════════

async function loadCustomersPage() {
    try {
        const data = await apiFetch('/api/v1/customers');
        customersCache = data;
        document.getElementById('customersTable').innerHTML = data.map(c => `<tr>
            <td>#${c.id}</td><td>${c.name}</td><td>${c.phone}</td><td>${c.city || '—'}</td>
            <td><span class="badge badge-info">${c.gst_number || 'N/A'}</span></td>
            <td>${formatCurrency(c.credit_balance || 0)}</td>
            <td>${c.latitude.toFixed(3)}, ${c.longitude.toFixed(3)}</td>
        </tr>`).join('');
    } catch (e) { }
}

async function loadSellersPage() {
    try {
        const data = await apiFetch('/api/v1/sellers');
        sellersCache = data;
        document.getElementById('sellersTable').innerHTML = data.map(s => `<tr>
            <td>#${s.id}</td><td>${s.name}</td><td>${s.phone}</td><td>${s.city || '—'}</td>
            <td>⭐ ${s.rating.toFixed(1)}</td>
            <td>${s.is_verified ? '<span class="badge badge-success">Verified</span>' : '<span class="badge badge-warning">Pending</span>'}</td>
            <td>${s.latitude.toFixed(3)}, ${s.longitude.toFixed(3)}</td>
        </tr>`).join('');
    } catch (e) { }
}

async function loadProductsPage() {
    try {
        await ensureData();
        document.getElementById('productsTable').innerHTML = productsCache.map(p => {
            const seller = sellersCache.find(s => s.id === p.seller_id);
            return `<tr>
                <td>#${p.id}</td><td>${p.name}</td><td>${seller ? seller.name : '#' + p.seller_id}</td>
                <td>${formatCurrency(p.selling_price)}</td><td>${p.weight_kg} kg</td>
                <td><span class="badge badge-info">${p.category || '—'}</span></td>
                <td>${p.is_fragile ? '<span class="badge badge-warning">⚠️ Yes</span>' : '—'}</td>
                <td>${p.min_order_qty}</td>
            </tr>`;
        }).join('');
    } catch (e) { }
}

async function loadWarehousesPage() {
    try {
        const data = await apiFetch('/api/v1/warehouses');
        warehousesCache = data;
        document.getElementById('warehousesTable').innerHTML = data.map(w => {
            const pct = w.max_capacity_kg > 0 ? ((w.current_load_kg / w.max_capacity_kg) * 100).toFixed(0) : 0;
            return `<tr>
                <td>#${w.id}</td><td>${w.name}</td><td>${w.city || '—'}</td><td>${w.state || '—'}</td>
                <td>${w.max_capacity_kg.toLocaleString()}</td>
                <td><span class="badge ${pct > 80 ? 'badge-error' : pct > 50 ? 'badge-warning' : 'badge-success'}">
                    ${w.current_load_kg.toLocaleString()} kg (${pct}%)
                </span></td>
                <td>${w.latitude.toFixed(4)}, ${w.longitude.toFixed(4)}</td>
            </tr>`;
        }).join('');
    } catch (e) { }
}

// ════════════════════════════════════════
//  MODAL — Entity Creation
// ════════════════════════════════════════

let currentModalType = '';

function openModal(type) {
    currentModalType = type;
    const titles = { customer: 'Add Customer', seller: 'Add Seller', product: 'Add Product', warehouse: 'Add Warehouse' };
    document.getElementById('modalTitle').textContent = titles[type] || 'Add New';
    document.getElementById('modalBody').innerHTML = getFormHTML(type);
    document.getElementById('modalOverlay').classList.add('open');
    document.getElementById('modalPanel').classList.add('open');
}

function closeModal() {
    document.getElementById('modalOverlay').classList.remove('open');
    document.getElementById('modalPanel').classList.remove('open');
    currentModalType = '';
}

function getFormHTML(type) {
    if (type === 'customer') return `
        <div class="form-group"><label class="form-label">Store Name *</label>
            <input class="form-input" id="m-name" placeholder="e.g. Shree Kirana Store"></div>
        <div class="form-group"><label class="form-label">Phone *</label>
            <input class="form-input" id="m-phone" placeholder="e.g. 9876543210"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">City</label>
                <input class="form-input" id="m-city" placeholder="e.g. Mumbai"></div>
            <div class="form-group"><label class="form-label">State</label>
                <input class="form-input" id="m-state" placeholder="e.g. Maharashtra"></div>
        </div>
        <div class="form-group"><label class="form-label">Address</label>
            <input class="form-input" id="m-address" placeholder="Full address"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Pincode</label>
                <input class="form-input" id="m-pincode" placeholder="e.g. 400001"></div>
            <div class="form-group"><label class="form-label">Email</label>
                <input class="form-input" id="m-email" placeholder="Optional"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">GST Number</label>
                <input class="form-input" id="m-gst" placeholder="e.g. 29AABCS1234H1Z5"></div>
            <div class="form-group"><label class="form-label">Credit Balance</label>
                <input class="form-input" type="number" id="m-credit" value="0" min="0"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Latitude *</label>
                <input class="form-input" type="number" id="m-lat" step="0.001" placeholder="e.g. 19.076"></div>
            <div class="form-group"><label class="form-label">Longitude *</label>
                <input class="form-input" type="number" id="m-lng" step="0.001" placeholder="e.g. 72.877"></div>
        </div>`;

    if (type === 'seller') return `
        <div class="form-group"><label class="form-label">Seller Name *</label>
            <input class="form-input" id="m-name" placeholder="e.g. Nestle India"></div>
        <div class="form-group"><label class="form-label">Phone *</label>
            <input class="form-input" id="m-phone" placeholder="e.g. 9876543210"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">City</label>
                <input class="form-input" id="m-city" placeholder="e.g. Delhi"></div>
            <div class="form-group"><label class="form-label">State</label>
                <input class="form-input" id="m-state" placeholder="e.g. Delhi"></div>
        </div>
        <div class="form-group"><label class="form-label">Address</label>
            <input class="form-input" id="m-address" placeholder="Full address"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Email</label>
                <input class="form-input" id="m-email" placeholder="Optional"></div>
            <div class="form-group"><label class="form-label">GST Number</label>
                <input class="form-input" id="m-gst" placeholder="Optional"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Rating (0-5)</label>
                <input class="form-input" type="number" id="m-rating" value="4.0" min="0" max="5" step="0.1"></div>
            <div class="form-group"><label class="form-label">Verified</label>
                <select class="form-select" id="m-verified"><option value="false">No</option><option value="true">Yes</option></select></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Latitude *</label>
                <input class="form-input" type="number" id="m-lat" step="0.001" placeholder="e.g. 28.614"></div>
            <div class="form-group"><label class="form-label">Longitude *</label>
                <input class="form-input" type="number" id="m-lng" step="0.001" placeholder="e.g. 77.209"></div>
        </div>`;

    if (type === 'product') {
        const selOpts = sellersCache.map(s => `<option value="${s.id}">${s.name}</option>`).join('');
        return `
        <div class="form-group"><label class="form-label">Seller *</label>
            <select class="form-select" id="m-seller"><option value="">Select...</option>${selOpts}</select></div>
        <div class="form-group"><label class="form-label">Product Name *</label>
            <input class="form-input" id="m-name" placeholder="e.g. Parle G 100g"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Price *</label>
                <input class="form-input" type="number" id="m-price" step="0.01" min="0.01" placeholder="e.g. 10"></div>
            <div class="form-group"><label class="form-label">Weight (kg) *</label>
                <input class="form-input" type="number" id="m-weight" step="0.01" min="0.01" placeholder="e.g. 0.1"></div>
        </div>
        <div class="form-group"><label class="form-label">Category</label>
            <input class="form-input" id="m-category" placeholder="e.g. Biscuits, Dairy, Snacks"></div>
        <div class="form-row-3">
            <div class="form-group"><label class="form-label">L (cm)</label>
                <input class="form-input" type="number" id="m-lcm" value="0" min="0"></div>
            <div class="form-group"><label class="form-label">W (cm)</label>
                <input class="form-input" type="number" id="m-wcm" value="0" min="0"></div>
            <div class="form-group"><label class="form-label">H (cm)</label>
                <input class="form-input" type="number" id="m-hcm" value="0" min="0"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">MOQ</label>
                <input class="form-input" type="number" id="m-moq" value="1" min="1"></div>
            <div class="form-group" style="padding-top:22px;">
                <label class="form-check"><input type="checkbox" id="m-fragile"> Fragile</label>
                <label class="form-check" style="margin-top:6px;"><input type="checkbox" id="m-returnable" checked> Returnable</label>
            </div>
        </div>`;
    }

    if (type === 'warehouse') return `
        <div class="form-group"><label class="form-label">Warehouse Name *</label>
            <input class="form-input" id="m-name" placeholder="e.g. Mumbai Hub"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">City</label>
                <input class="form-input" id="m-city" placeholder="e.g. Mumbai"></div>
            <div class="form-group"><label class="form-label">State</label>
                <input class="form-input" id="m-state" placeholder="e.g. Maharashtra"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Latitude *</label>
                <input class="form-input" type="number" id="m-lat" step="0.001" placeholder="e.g. 19.076"></div>
            <div class="form-group"><label class="form-label">Longitude *</label>
                <input class="form-input" type="number" id="m-lng" step="0.001" placeholder="e.g. 72.877"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Max Capacity (kg)</label>
                <input class="form-input" type="number" id="m-capacity" value="100000" min="1"></div>
            <div class="form-group"><label class="form-label">Current Load (kg)</label>
                <input class="form-input" type="number" id="m-load" value="0" min="0"></div>
        </div>`;

    return '<p style="color:var(--text-3)">Unknown entity type.</p>';
}

function gv(id) { const el = document.getElementById(id); return el ? el.value.trim() : ''; }
function gn(id) { return parseFloat(gv(id)) || 0; }
function gc(id) { const el = document.getElementById(id); return el ? el.checked : false; }

async function submitModal() {
    const btn = document.getElementById('modalSubmitBtn');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span> Saving...';

    try {
        let body, url;

        if (currentModalType === 'customer') {
            if (!gv('m-name') || !gv('m-phone') || !gv('m-lat') || !gv('m-lng')) { showToast('Name, Phone, Lat/Lng are required', 'error'); return; }
            url = '/api/v1/customers';
            body = {
                name: gv('m-name'), phone: gv('m-phone'),
                latitude: gn('m-lat'), longitude: gn('m-lng'),
                city: gv('m-city') || null, state: gv('m-state') || null,
                address: gv('m-address') || null, pincode: gv('m-pincode') || null,
                email: gv('m-email') || null, gst_number: gv('m-gst') || null,
                credit_balance: gn('m-credit')
            };
        } else if (currentModalType === 'seller') {
            if (!gv('m-name') || !gv('m-phone') || !gv('m-lat') || !gv('m-lng')) { showToast('Name, Phone, Lat/Lng are required', 'error'); return; }
            url = '/api/v1/sellers';
            body = {
                name: gv('m-name'), phone: gv('m-phone'),
                latitude: gn('m-lat'), longitude: gn('m-lng'),
                city: gv('m-city') || null, state: gv('m-state') || null,
                address: gv('m-address') || null,
                email: gv('m-email') || null, gst_number: gv('m-gst') || null,
                rating: gn('m-rating'), is_verified: gv('m-verified') === 'true'
            };
        } else if (currentModalType === 'product') {
            if (!gv('m-seller') || !gv('m-name') || !gv('m-price') || !gv('m-weight')) { showToast('Seller, Name, Price and Weight are required', 'error'); return; }
            url = '/api/v1/products';
            body = {
                seller_id: parseInt(gv('m-seller')),
                name: gv('m-name'), selling_price: gn('m-price'),
                weight_kg: gn('m-weight'), category: gv('m-category') || null,
                length_cm: gn('m-lcm'), width_cm: gn('m-wcm'), height_cm: gn('m-hcm'),
                min_order_qty: parseInt(gv('m-moq')) || 1,
                is_fragile: gc('m-fragile'), is_returnable: gc('m-returnable')
            };
        } else if (currentModalType === 'warehouse') {
            if (!gv('m-name') || !gv('m-lat') || !gv('m-lng')) { showToast('Name and Lat/Lng are required', 'error'); return; }
            url = '/api/v1/warehouses';
            body = {
                name: gv('m-name'), latitude: gn('m-lat'), longitude: gn('m-lng'),
                city: gv('m-city') || null, state: gv('m-state') || null,
                max_capacity_kg: gn('m-capacity') || 100000, current_load_kg: gn('m-load')
            };
        }

        await apiFetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
        showToast(`${currentModalType.charAt(0).toUpperCase() + currentModalType.slice(1)} created!`, 'success');

        // Clear caches so dropdowns reload with fresh data
        sellersCache = []; customersCache = []; productsCache = []; warehousesCache = [];
        const type = currentModalType;
        closeModal();
        const refreshMap = { customer: 'customers', seller: 'sellers', product: 'products', warehouse: 'warehouses' };
        if (refreshMap[type]) onPageLoad(refreshMap[type]);
    } catch (e) {
        showToast(e.message, 'error');
    } finally {
        btn.disabled = false;
        btn.textContent = 'Save';
    }
}

// ════════════════════════════════════════
//  INIT
// ════════════════════════════════════════
document.addEventListener('DOMContentLoaded', loadDashboard);
