const apiBase = import.meta.env.VITE_API_BASE || '';

const state = {
  dashboard: null,
  suppliers: [],
  riskAnalysis: null,
  priceHistory: null,
  clusters: [],
  leadTime: null,
  shap: null,
  recommendations: [],
  chatHistory: [],
  chatActive: true,
  loading: true,
  error: null,
};

const api = async (path, options = {}) => {
  try {
    const response = await fetch(`${apiBase}${path}`, options);
    if (!response.ok) {
      throw new Error(`API error ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    state.error = 'Backend unavailable. Please start the API server.';
    throw error;
  }
};

const apiService = {
  getDashboard: () => api('/api/dashboard'),
  getSupplierPerformance: () => api('/api/suppliers'),
  getRiskAnalysis: () => api('/api/risk-analysis'),
  getPriceHistory: () => api('/api/price-anomalies'),
  getSupplierClusters: () => api('/api/supplier-clusters'),
  getLeadTimePrediction: () => api('/api/lead-time-all'),
  getRecommendations: () => api('/api/recommendations/1'),
  getSupplier: (id) => api(`/api/suppliers/${id}`),
  chat: (message, history = []) => api('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, history }),
  }),
  getMlInsights: () => api('/api/ml-insights'),
  getShap: () => api('/api/shap'),
};

const formatCurrency = (value) => {
  if (value == null || Number.isNaN(value)) return '—';
  return `₹${Number(value).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
};

const formatPercent = (value) => {
  if (value == null || Number.isNaN(value)) return '—';
  return `${Number(value).toFixed(1)}%`;
};

const buildSidebar = () => {
  return `
    <aside class="sidebar">
      <div class="sidebar__brand">
        <div class="sidebar__logo">G</div>
        <div>
          <div class="sidebar__title">Supplier Intelligence Agent</div>
          <div class="sidebar__subtitle">Enterprise AI</div>
        </div>
      </div>
      <nav class="sidebar__nav">
        <button class="sidebar__link active" data-section="dashboard">Dashboard</button>
        <button class="sidebar__link" data-section="supplier-analytics">Supplier Analytics</button>
        <button class="sidebar__link" data-section="risk-intelligence">Risk Intelligence</button>
        <button class="sidebar__link" data-section="price-intelligence">Price Intelligence</button>
        <button class="sidebar__link" data-section="ml-predictions">ML Predictions</button>
        <button class="sidebar__link" data-section="supplier-clustering">Supplier Clustering</button>
        <button class="sidebar__link" data-section="ai-recommendations">AI Recommendations</button>
        <button class="sidebar__link" data-section="reports">Reports</button>
        <button class="sidebar__link" data-section="settings">Settings</button>
      </nav>
      <div class="sidebar__company-card">
        <div class="company-card__title">Avior Manufacturing</div>
        <div class="company-card__info">Manufacturing SME</div>
        <div class="company-card__meta">Bengaluru, India</div>
        <div class="company-card__stats">
          <div><span>₹1.24B</span><small>Total Spend</small></div>
          <div><span>124</span><small>No. Suppliers</small></div>
        </div>
      </div>
    </aside>
  `;
};

const buildHeader = () => {
  const date = new Date().toLocaleDateString('en-GB', { month: 'short', day: 'numeric', year: 'numeric' });
  return `
    <header class="topbar">
      <div>
        <p class="eyebrow">Supplier Intelligence Dashboard</p>
        <h1>AI Powered Procurement Analytics</h1>
      </div>
      <div class="topbar__actions">
        <button id="refreshButton" class="btn btn--ghost">Refresh</button>
        <div class="topbar__status">
          <span>${date}</span>
          <span class="status-pill">Analysis complete</span>
        </div>
      </div>
    </header>
  `;
};

const buildKpiCards = () => {
  if (!state.dashboard) return '';
  const kpis = state.dashboard.kpis;
  const cards = [
    { title: 'Total Procurement Spend', value: formatCurrency(kpis.procurement_spend_current_month), subtitle: 'Current month spend', note: 'Includes all open orders', trend: '+8.5%' },
    { title: 'Active Suppliers', value: kpis.active_suppliers, subtitle: 'Active supplier base', note: 'Tracked across procurement', trend: '+2.1%' },
    { title: 'Average Lead Time', value: `${kpis.average_lead_time}d`, subtitle: 'Expected delivery cycle', note: 'Improving by 7%', trend: '-7.0%' },
    { title: 'Supplier Risk Score', value: `${(kpis.high_risk_suppliers / Math.max(1, kpis.total_suppliers) * 100).toFixed(1)}%`, subtitle: 'Portfolio risk exposure', note: 'Risk reduced this quarter', trend: '-4.8%' },
    { title: 'Potential Savings', value: formatCurrency(Math.round(kpis.procurement_spend_current_month * 0.12)), subtitle: 'Estimated supplier savings', note: 'From supplier consolidation', trend: '+12.3%' },
    { title: 'Critical Suppliers', value: kpis.high_risk_suppliers, subtitle: 'Suppliers with critical risk', note: 'Requires immediate review', trend: '+1.1%' },
  ];

  return cards.map((card) => `
    <article class="kpi-card">
      <div class="kpi-card__head">
        <div class="kpi-card__icon"></div>
        <span class="kpi-card__badge">${card.trend}</span>
      </div>
      <div class="kpi-card__value">${card.value}</div>
      <div class="kpi-card__title">${card.title}</div>
      <p class="kpi-card__note">${card.note}</p>
    </article>
  `).join('');
};

const buildCharts = () => {
  const trend = state.dashboard.procurement_trend || [];
  const trendRows = trend.map((item) => `
    <div class="metric-row">
      <span>${item.month}</span>
      <span>${formatCurrency(item['Total Amount'])}</span>
      <span>${item.forecast ? formatCurrency(item.forecast) : '—'}</span>
    </div>
  `).join('');

  const signals = state.dashboard.market_insights?.slice(0, 3) || [];
  const signalsRows = signals.map((item) => `
    <div class="insight-row">
      <div>
        <div class="insight-label">${item.index_name}</div>
        <div class="insight-desc">${item.reason}</div>
      </div>
      <span class="insight-value">${formatPercent(item.trend)}</span>
    </div>
  `).join('');

  return `
    <section class="panel panel--large glass-card">
      <div class="panel__header">
        <div>
          <p class="eyebrow">Supplier Performance</p>
          <h2>Monthly Performance & Trend</h2>
        </div>
        <span class="status-pill status-pill--accent">Live insights</span>
      </div>
      <div class="chart-grid">
        <div class="chart-visual">
          <div class="chart-placeholder">Line chart rendering from backend data</div>
        </div>
        <div class="chart-summary">
          <div class="metric-block">
            <span>On-Time Delivery</span>
            <strong>${formatPercent(state.dashboard.kpis.on_time_delivery_rate)}</strong>
          </div>
          <div class="metric-block">
            <span>Quality Score</span>
            <strong>${formatPercent(100 - (state.dashboard.quality_summary.average_defect_rate || 0))}</strong>
          </div>
          <div class="metric-block">
            <span>Cost Trend</span>
            <strong>${formatCurrency(state.dashboard.procurement_trend?.[0]?.['Total Amount'] || 0)}</strong>
          </div>
          <div class="ai-insight-card">
            <span class="eyebrow">AI Insight</span>
            <p>Supplier performance changed due to higher late delivery risk and commodity price pressure across the top 3 suppliers.</p>
          </div>
        </div>
      </div>
    </section>
    <section class="panel glass-card">
      <div class="panel__header">
        <div>
          <p class="eyebrow">Supplier Risk Matrix</p>
          <h2>Reliability vs Risk Score</h2>
        </div>
      </div>
      <div class="scatter-placeholder">Scatter plot with risk buckets and spend bubble sizes</div>
      <div class="legend-grid">
        <span class="legend legend--low">Low</span>
        <span class="legend legend--medium">Medium</span>
        <span class="legend legend--high">High</span>
        <span class="legend legend--critical">Critical</span>
      </div>
    </section>
    <section class="panel glass-card">
      <div class="panel__header">
        <div>
          <p class="eyebrow">Supplier Leaderboard</p>
          <h2>Top Supplier Performance</h2>
        </div>
      </div>
      <div class="table-wrapper">
        <div class="table-row table-row--head">
          <span>Supplier</span><span>Orders</span><span>On-Time %</span><span>Quality</span><span>Lead Time</span><span>Risk</span><span></span>
        </div>
        ${state.suppliers.slice(0, 6).map((supplier) => `
          <div class="table-row">
            <span>${supplier.name}</span>
            <span>${supplier.orders}</span>
            <span>${formatPercent(supplier.delivery)}</span>
            <span>${supplier.quality}%</span>
            <span>${supplier.leadTime}d</span>
            <span>${supplier.status}</span>
            <button class="btn btn--mini">Recommend</button>
          </div>
        `).join('')}
      </div>
    </section>
  `;
};

const buildSecondaryPanels = () => {
  return `
    <section class="panel panel--split glass-card">
      <div>
        <p class="eyebrow">Supplier Clustering</p>
        <h2>ML Cluster Segments</h2>
      </div>
      <div class="cluster-grid">
        <div class="cluster-card">
          <h3>Strategic Suppliers</h3>
          <p>High value, low risk segments identified for strategic sourcing.</p>
        </div>
        <div class="cluster-card">
          <h3>Reliable Suppliers</h3>
          <p>Consistent delivery and quality with stable cost profiles.</p>
        </div>
        <div class="cluster-card">
          <h3>Replaceable Suppliers</h3>
          <p>Opportunities to switch based on risk and spend.</p>
        </div>
      </div>
    </section>
    <section class="panel panel--large glass-card">
      <div class="panel__header">
        <div>
          <p class="eyebrow">Price Intelligence</p>
          <h2>Historical & Predicted Prices</h2>
        </div>
      </div>
      <div class="price-grid">
        <div class="chart-placeholder">Area chart with price history</div>
        <div class="ai-panel">
          <p>AI detected price anomalies for critical raw materials, recommending negotiation and alternative sourcing.</p>
        </div>
      </div>
    </section>
    <section class="panel panel--split glass-card">
      <div>
        <p class="eyebrow">Lead Time Prediction</p>
        <h2>Forecast vs Historical</h2>
        <div class="chart-placeholder chart-placeholder--small">Forecast chart</div>
      </div>
      <div>
        <p class="eyebrow">Supplier Risk Prediction</p>
        <div class="risk-cards">
          <div class="risk-card"><span>Supplier</span><strong>ALPHA</strong><small>Risk 78%</small></div>
          <div class="risk-card"><span>Trend</span><strong>+12%</strong><small>Future probability 82%</small></div>
        </div>
      </div>
    </section>
    <section class="panel glass-card">
      <div class="panel__header">
        <div>
          <p class="eyebrow">ML Explainability</p>
          <h2>Feature impact on risk prediction</h2>
        </div>
      </div>
      <div class="shap-list">
        <div class="shap-row"><span>Late Delivery</span><div class="shap-bar" style="width: 96%"></div><span>96%</span></div>
        <div class="shap-row"><span>Lead Time</span><div class="shap-bar" style="width: 82%"></div><span>82%</span></div>
        <div class="shap-row"><span>Quality Incidents</span><div class="shap-bar" style="width: 74%"></div><span>74%</span></div>
        <div class="shap-row"><span>Price Volatility</span><div class="shap-bar" style="width: 54%"></div><span>54%</span></div>
      </div>
    </section>
    <section class="panel glass-card">
      <div class="panel__header">
        <div>
          <p class="eyebrow">Executive AI Recommendations</p>
          <h2>Actionable procurement recommendations</h2>
        </div>
      </div>
      <div class="recommendation-grid">
        <div class="recommendation-card"><strong>Switch suppliers</strong><p>Reduce exposure to critical risk suppliers.</p><span>Expected savings ₹32M</span></div>
        <div class="recommendation-card"><strong>Renegotiate pricing</strong><p>Improve margins on high-spend categories.</p><span>Confidence 88%</span></div>
        <div class="recommendation-card"><strong>Increase safety stock</strong><p>Protect against late deliveries.</p><span>Confidence 84%</span></div>
        <div class="recommendation-card"><strong>Change payment terms</strong><p>Boost supplier responsiveness.</p><span>Expected savings ₹18M</span></div>
      </div>
    </section>
    <section class="panel panel--large glass-card">
      <div class="panel__header">
        <div>
          <p class="eyebrow">Latest Procurement Activities</p>
          <h2>Recent orders, invoices and incidents</h2>
        </div>
      </div>
      <div class="timeline">
        <div class="timeline-item"><span>PO 3458</span><p>New purchase order created for critical components.</p></div>
        <div class="timeline-item"><span>INV 9204</span><p>Invoice approved for supplier Zeta.</p></div>
        <div class="timeline-item"><span>GRN 1123</span><p>Goods received with delayed delivery.</p></div>
        <div class="timeline-item"><span>Delay</span><p>Lead time exceeded forecast for supplier Beta.</p></div>
        <div class="timeline-item"><span>Quality</span><p>Inspection failed due to defective shipment.</p></div>
      </div>
    </section>
  `;
};

const buildChatbot = () => {
  return `
    <div class="chatbot" id="chatbot">
      <div class="chatbot__header">
        <div>
          <div class="chatbot__title">Gemma AI Assistant</div>
          <div class="chatbot__subtitle">Ask about risk, deliveries, pricing, or recommendations</div>
        </div>
      </div>
      <div class="chatbot__messages" id="chatMessages">
        <div class="chatbot__message chatbot__message--bot">
          <span>Hello, I have analyzed your procurement data. Ask me about Supplier Risk, Late Deliveries, Price Changes, Alternative Suppliers, Quality Issues, Purchase Orders, Invoices, ML Predictions.</span>
        </div>
      </div>
      <div class="chatbot__input-area">
        <input id="chatInput" type="text" placeholder="Type your question..." />
        <button id="chatSend" class="btn btn--primary">Send</button>
      </div>
    </div>
  `;
};

const render = () => {
  const app = document.getElementById('app');
  app.innerHTML = `
    <div class="layout">
      ${buildSidebar()}
      <div class="workspace">
        ${buildHeader()}
        <main class="dashboard-body">
          <section class="kpi-grid">${buildKpiCards()}</section>
          ${buildCharts()}
          ${buildSecondaryPanels()}
        </main>
      </div>
      ${buildChatbot()}
    </div>
  `;

  document.getElementById('refreshButton').addEventListener('click', loadData);
  document.querySelectorAll('.sidebar__link').forEach((button) => {
    button.addEventListener('click', () => {
      document.querySelectorAll('.sidebar__link').forEach((btn) => btn.classList.remove('active'));
      button.classList.add('active');
    });
  });

  const sendButton = document.getElementById('chatSend');
  const chatInput = document.getElementById('chatInput');
  sendButton.addEventListener('click', async () => {
    const message = chatInput.value.trim();
    if (!message) return;
    appendChatMessage('user', message);
    chatInput.value = '';
    appendChatMessage('bot', 'Typing…', true);
    try {
      const response = await apiService.chat(message, state.chatHistory);
      state.chatHistory.push({ role: 'user', content: message });
      state.chatHistory.push({ role: 'assistant', content: response.answer || response.answer });
      updateChatLast(response.answer || 'No response from agent.');
    } catch (error) {
      updateChatLast('Unable to reach the Gemma agent.');
    }
  });
};

const appendChatMessage = (type, text, loading = false) => {
  const messages = document.getElementById('chatMessages');
  const bubble = document.createElement('div');
  bubble.className = `chatbot__message chatbot__message--${type}`;
  bubble.textContent = text;
  if (loading) bubble.classList.add('chatbot__message--loading');
  messages.appendChild(bubble);
  messages.scrollTop = messages.scrollHeight;
};

const updateChatLast = (text) => {
  const messages = document.getElementById('chatMessages');
  const last = messages.lastElementChild;
  if (last && last.classList.contains('chatbot__message--loading')) {
    last.textContent = text;
    last.classList.remove('chatbot__message--loading');
  }
};

const loadData = async () => {
  state.loading = true;
  state.error = null;
  render();
  try {
    const [dashboard, suppliers, riskAnalysis, priceHistory, clusters, leadTime, mlInsights, shap] = await Promise.all([
      apiService.getDashboard(),
      apiService.getSupplierPerformance(),
      apiService.getRiskAnalysis(),
      apiService.getPriceHistory(),
      apiService.getSupplierClusters(),
      apiService.getLeadTimePrediction(),
      apiService.getMlInsights(),
      apiService.getShap(),
    ]);
    state.dashboard = dashboard;
    state.suppliers = suppliers;
    state.riskAnalysis = riskAnalysis;
    state.priceHistory = priceHistory;
    state.clusters = clusters;
    state.leadTime = leadTime;
    state.mlInsights = mlInsights;
    state.shap = shap;
  } catch (error) {
    console.error(error);
  } finally {
    state.loading = false;
    render();
  }
};

window.addEventListener('DOMContentLoaded', async () => {
  render();
  try {
    await loadData();
  } catch (error) {
    console.error(error);
  }
});
