"""Build the self-contained interactive churn console (plotly.js is embedded, no network needed).

Run from the project folder:  python -I src/build_dashboard.py

Layout: a dark operations console with faceted filters in a sidebar (each option shows
how many customers it would select), a figures band, and six ranked charts. Segments
that churn above the current selection average are drawn in the accent blue; the rest
recede to grey, so the eye goes straight to where churn is concentrated.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
from plotly.offline import get_plotlyjs

from common import DASHBOARD_HTML, SCORED_CSV, TENURE_BANDS

COLUMNS = {
    "contract": "ct",
    "internet_service": "is",
    "payment_method": "pm",
    "tenure_band": "tb",
    "addon_services": "ad",
    "senior_citizen": "sc",
    "risk_tier": "rt",
    "churn_flag": "ch",
    "monthly_charges": "mc",
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Customer Churn Console</title>
<style>
  :root {
    --page: #0d0d0d; --rail: #121211; --panel: #1a1a19; --raised: #232321;
    --ink: #f0efec; --ink2: #c3c2b7; --muted: #898781; --hair: rgba(255,255,255,0.08);
    --accent: #3987e5; --accent-wash: rgba(57,135,229,0.16); --track: #184f95;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
  }
  * { box-sizing: border-box; }
  i, em { font-style: normal; }
  html, body { margin: 0; background: var(--page); color: var(--ink); font-family: var(--sans);
               -webkit-font-smoothing: antialiased; }
  .app { display: grid; grid-template-columns: 284px minmax(0, 1fr); min-height: 100vh; }

  aside { background: var(--rail); border-right: 1px solid var(--hair); padding: 28px 18px 28px 22px;
          position: sticky; top: 0; height: 100vh; overflow-y: auto; }
  aside h1 { font-size: 19px; font-weight: 600; letter-spacing: -0.01em; margin: 0; }
  aside .about { font-size: 13px; color: var(--ink2); margin: 6px 0 26px; line-height: 1.45; }
  .facet { margin-bottom: 22px; }
  .facet h3 { font-size: 13px; font-weight: 600; color: var(--ink); margin: 0 0 8px; }
  .opt { display: flex; justify-content: space-between; align-items: center; width: 100%;
         padding: 7px 10px; margin: 1px 0; background: transparent; border: 0; border-radius: 7px;
         color: var(--ink2); font: 13px/1.3 var(--sans); cursor: pointer; text-align: left; }
  .opt:hover { background: var(--raised); color: var(--ink); }
  .opt .n { font-variant-numeric: tabular-nums; color: var(--muted); font-size: 12px; }
  .opt.on { background: var(--accent-wash); color: var(--ink); font-weight: 600; }
  .opt.on .n { color: var(--ink2); }
  .opt.empty { opacity: 0.38; }
  .clear { margin-top: 4px; background: none; border: 1px solid var(--hair); color: var(--ink2);
           font: 13px var(--sans); padding: 8px 12px; border-radius: 7px; cursor: pointer; width: 100%; }
  .clear:hover { color: var(--ink); border-color: rgba(255,255,255,0.2); }

  main { padding: 32px 36px 44px; }
  .top { display: flex; justify-content: space-between; align-items: baseline; gap: 24px; margin-bottom: 26px; }
  .top h2 { font-size: 26px; font-weight: 600; letter-spacing: -0.015em; margin: 0; }
  .scope { font-size: 14px; color: var(--ink2); text-align: right; }

  .band { display: grid; grid-template-columns: 1.25fr 1fr 1fr 1fr; padding: 4px 0 28px;
          border-bottom: 1px solid var(--hair); margin-bottom: 28px; }
  .fig { padding: 0 28px; border-left: 1px solid var(--hair); }
  .fig:first-child { padding-left: 0; border-left: 0; }
  .fig .v { font-size: 34px; font-weight: 600; letter-spacing: -0.02em; line-height: 1.05; }
  .fig.hero .v { font-size: 60px; letter-spacing: -0.035em; }
  .fig .l { font-size: 14px; color: var(--ink); margin-top: 10px; }
  .fig .s { font-size: 13px; color: var(--ink2); margin-top: 4px; line-height: 1.45; }
  .meter { height: 6px; border-radius: 3px; background: var(--track); margin-top: 14px; overflow: hidden; }
  .meter i { display: block; height: 100%; background: var(--accent); border-radius: 3px; }

  .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; }
  .panel { background: var(--panel); border-radius: 14px; padding: 22px 22px 10px; }
  .panel h4 { font-size: 15px; font-weight: 600; margin: 0; }
  .panel p { font-size: 13px; color: var(--ink2); margin: 5px 0 6px; line-height: 1.45; }

  @media (max-width: 1100px) {
    .app { grid-template-columns: 1fr; }
    aside { position: static; height: auto; }
    .band { grid-template-columns: 1fr 1fr; row-gap: 24px; }
    .fig:nth-child(3) { padding-left: 0; border-left: 0; }
    .grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<div class="app">
  <aside>
    <h1>Customer Churn</h1>
    <p class="about">Telco customer base, __TOTAL__ customers. Select options to filter every figure and chart.</p>
    <div id="facets"></div>
    <button class="clear" id="clear">Clear all filters</button>
  </aside>
  <main>
    <div class="top"><h2>Who is leaving, and what it costs</h2><div class="scope" id="scope"></div></div>
    <section class="band" id="band"></section>
    <section class="grid">
      <div class="panel"><h4>Churn by contract type</h4><p id="p_contract"></p><div id="c_contract"></div></div>
      <div class="panel"><h4>Churn by tenure</h4><p id="p_tenure"></p><div id="c_tenure"></div></div>
      <div class="panel"><h4>Churn by payment method</h4><p id="p_payment"></p><div id="c_payment"></div></div>
      <div class="panel"><h4>Churn by internet service</h4><p id="p_internet"></p><div id="c_internet"></div></div>
      <div class="panel"><h4>Churn by number of add-on services</h4><p id="p_addon"></p><div id="c_addon"></div></div>
      <div class="panel"><h4>Actual churn by predicted risk tier</h4><p id="p_tier"></p><div id="c_tier"></div></div>
    </section>
  </main>
</div>
<script>__PLOTLY__</script>
<script>
const DATA = __DATA__;
const C = { panel: "#1a1a19", ink: "#f0efec", ink2: "#c3c2b7", muted: "#898781", grid: "#2c2c2a",
            axis: "#383835", accent: "#3987e5", quiet: "#4a4945",
            tier: { Low: "#1c5cab", Medium: "#3987e5", High: "#86b6ef" } };
const FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif';
const FACETS = [
  { key: "ct", name: "Contract", order: ["Month-to-month", "One year", "Two year"] },
  { key: "is", name: "Internet service", order: ["Fiber optic", "DSL", "No"], label: v => v === "No" ? "No internet" : v },
  { key: "pm", name: "Payment method", order: ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"] },
  { key: "tb", name: "Tenure", order: __TENURE__ },
  { key: "sc", name: "Customer type", order: [0, 1], label: v => v === 1 ? "Senior citizen" : "Under 65" },
  { key: "rt", name: "Predicted risk tier", order: ["High", "Medium", "Low"] }
];
const state = Object.fromEntries(FACETS.map(f => [f.key, null]));

const money = v => v >= 1e6 ? "$" + (v / 1e6).toFixed(2) + "M" : v >= 1e4 ? "$" + (v / 1e3).toFixed(1) + "K" : "$" + Math.round(v).toLocaleString("en-US");
const int = v => v.toLocaleString("en-US");
const pct = (v, d = 1) => (v * 100).toFixed(d) + "%";
const lab = (f, v) => f.label ? f.label(v) : String(v);

function rowsFor(skipKey) {
  return DATA.filter(r => FACETS.every(f => f.key === skipKey || state[f.key] === null || r[f.key] === state[f.key]));
}

function renderFacets() {
  const box = document.getElementById("facets");
  box.innerHTML = "";
  FACETS.forEach(f => {
    const base = rowsFor(f.key);
    const counts = new Map(f.order.map(o => [o, 0]));
    base.forEach(r => counts.set(r[f.key], (counts.get(r[f.key]) || 0) + 1));
    const wrap = document.createElement("div");
    wrap.className = "facet";
    wrap.innerHTML = "<h3>" + f.name + "</h3>";
    f.order.forEach(o => {
      const b = document.createElement("button");
      const n = counts.get(o) || 0;
      b.className = "opt" + (state[f.key] === o ? " on" : "") + (n === 0 ? " empty" : "");
      b.setAttribute("aria-pressed", state[f.key] === o ? "true" : "false");
      b.innerHTML = "<span>" + lab(f, o) + "</span><span class='n'>" + int(n) + "</span>";
      b.onclick = () => { state[f.key] = state[f.key] === o ? null : o; render(); };
      wrap.appendChild(b);
    });
    box.appendChild(wrap);
  });
}

function stats(rows) {
  const n = rows.length, churned = rows.reduce((a, r) => a + r.ch, 0);
  const mrr = rows.reduce((a, r) => a + r.mc, 0), lost = rows.reduce((a, r) => a + r.mc * r.ch, 0);
  const risk = rows.filter(r => r.rt === "High" && r.ch === 0);
  return { n, churned, mrr, lost, rate: n ? churned / n : null, riskN: risk.length, riskMrr: risk.reduce((a, r) => a + r.mc, 0) };
}

function renderBand(s) {
  const share = s.mrr ? s.lost / s.mrr : 0;
  document.getElementById("band").innerHTML =
    '<div class="fig hero"><div class="v">' + (s.rate === null ? "No data" : pct(s.rate)) + '</div>' +
    '<div class="l">Churn rate</div><div class="s">' + int(s.churned) + " of " + int(s.n) + " customers left in the last month</div></div>" +
    '<div class="fig"><div class="v">' + money(s.mrr) + '</div><div class="l">Monthly recurring revenue</div>' +
    '<div class="s">Sum of monthly charges in the selection</div></div>' +
    '<div class="fig"><div class="v">' + money(s.lost) + '</div><div class="l">Revenue lost to churn</div>' +
    '<div class="s">' + pct(share) + " of monthly recurring revenue</div>" +
    '<div class="meter" role="img" aria-label="' + pct(share) + ' of revenue lost"><i style="width:' + (share * 100).toFixed(1) + '%"></i></div></div>' +
    '<div class="fig"><div class="v">' + money(s.riskMrr) + '</div><div class="l">Revenue at risk</div>' +
    '<div class="s">' + int(s.riskN) + " active customers in the High risk tier</div></div>";
}

function scopeText() {
  const parts = FACETS.filter(f => state[f.key] !== null).map(f => lab(f, state[f.key]));
  return parts.length ? parts.join(", ") : "All customers";
}

function groupRates(rows, key, order) {
  const m = new Map(order.map(o => [o, { n: 0, c: 0, lost: 0 }]));
  rows.forEach(r => { const g = m.get(r[key]); if (g) { g.n++; g.c += r.ch; g.lost += r.mc * r.ch; } });
  return order.map(o => ({ k: o, ...m.get(o), rate: m.get(o).n ? m.get(o).c / m.get(o).n : null }));
}

function chart(id, rows, key, order, opts) {
  const g = groupRates(rows, key, order);
  const avg = opts.avg;
  const names = order.map(o => opts.label ? opts.label(o) : String(o));
  const rates = g.map(d => d.rate === null ? null : d.rate * 100);
  const colors = g.map(d => opts.tier ? C.tier[d.k] : (d.rate !== null && avg !== null && d.rate > avg ? C.accent : C.quiet));
  const horizontal = !!opts.horizontal;
  const n = order.length;
  const HEIGHT = 302;
  const slot = horizontal ? (HEIGHT - 56) / n : null;
  const trace = {
    type: "bar", orientation: horizontal ? "h" : "v",
    x: horizontal ? rates : names, y: horizontal ? names : rates,
    marker: { color: colors, cornerradius: 4 },
    text: g.map(d => d.rate === null ? "" : pct(d.rate)), textposition: "outside", cliponaxis: false,
    textfont: { color: C.ink, size: 13, family: FONT },
    customdata: g.map(d => [d.n, d.c, d.lost]),
    hovertemplate: "<b>%{" + (horizontal ? "y" : "x") + "}</b><br>Churn rate %{" + (horizontal ? "x" : "y") + ":.1f}%" +
      "<br>Customers %{customdata[0]:,}<br>Churned %{customdata[1]:,}<br>Revenue lost $%{customdata[2]:,.0f}<extra></extra>"
  };
  const vmax = Math.max(10, ...rates.filter(v => v !== null), avg === null ? 0 : avg * 100) * 1.22;
  const shapes = [], ann = [];
  if (avg !== null && !opts.tier) {
    if (horizontal) {
      shapes.push({ type: "line", x0: avg * 100, x1: avg * 100, yref: "paper", y0: 0, y1: 1, line: { color: C.ink2, width: 1 }, opacity: 0.55, layer: "below" });
      ann.push({ x: avg * 100, yref: "paper", y: 1, yanchor: "bottom", text: "Average " + pct(avg), showarrow: false, font: { color: C.ink2, size: 12 } });
    } else {
      shapes.push({ type: "line", y0: avg * 100, y1: avg * 100, xref: "paper", x0: 0, x1: 1, line: { color: C.ink2, width: 1 }, opacity: 0.55, layer: "below" });
    }
  }
  const valueAxis = { range: [0, vmax], ticksuffix: "%", gridcolor: C.grid, zeroline: false, showline: false,
                      tickfont: { color: C.muted, size: 11 }, nticks: 5 };
  const catAxis = { type: "category", showgrid: false, linecolor: C.axis, ticks: "", tickfont: { color: C.ink2, size: 12 },
                    automargin: true, title: { text: opts.catTitle || "", font: { color: C.muted, size: 12 }, standoff: 10 } };
  const layout = {
    height: HEIGHT, margin: { l: horizontal ? 8 : 40, r: 18, t: 26, b: horizontal ? 30 : 48 },
    paper_bgcolor: C.panel, plot_bgcolor: C.panel, font: { family: FONT, color: C.ink2 },
    bargap: horizontal ? Math.max(0.1, 1 - 22 / slot) : (n > 5 ? 0.42 : 0.5),
    showlegend: false, shapes: shapes, annotations: ann,
    hoverlabel: { bgcolor: "#262624", bordercolor: C.axis, font: { family: FONT, color: C.ink, size: 13 } },
    xaxis: horizontal ? valueAxis : catAxis,
    yaxis: horizontal ? Object.assign({}, catAxis, { autorange: "reversed" }) : valueAxis
  };
  Plotly.react(id, [trace], layout, { displayModeBar: false, responsive: true });
}

function render() {
  renderFacets();
  const rows = rowsFor(null);
  const s = stats(rows);
  renderBand(s);
  document.getElementById("scope").textContent = scopeText();
  const avgText = s.rate === null ? "" : "Blue marks segments above the current average of " + pct(s.rate) + ", drawn as the thin line.";
  const opts = { avg: s.rate };
  document.getElementById("p_contract").textContent = "Share of customers who churned. " + avgText;
  document.getElementById("p_tenure").textContent = "Months of service. " + avgText;
  document.getElementById("p_payment").textContent = "Share of customers who churned. " + avgText;
  document.getElementById("p_internet").textContent = "Share of customers who churned. " + avgText;
  document.getElementById("p_addon").textContent = "Security, backup, protection, support and streaming services. " + avgText;
  document.getElementById("p_tier").textContent = "Tiers from cross-validated model scores: Low below 0.35, Medium 0.35 to 0.65, High 0.65 and above.";
  chart("c_contract", rows, "ct", FACETS[0].order, Object.assign({ horizontal: true }, opts));
  chart("c_tenure", rows, "tb", FACETS[3].order, Object.assign({ label: v => v.replace(" months", ""), catTitle: "Months of service" }, opts));
  chart("c_payment", rows, "pm", FACETS[2].order, Object.assign({ horizontal: true }, opts));
  chart("c_internet", rows, "is", FACETS[1].order, Object.assign({ horizontal: true, label: FACETS[1].label }, opts));
  chart("c_addon", rows, "ad", [0, 1, 2, 3, 4, 5, 6], Object.assign({ catTitle: "Add-on services subscribed" }, opts));
  chart("c_tier", rows, "rt", ["Low", "Medium", "High"], Object.assign({ tier: true, catTitle: "Predicted risk tier" }, opts));
}

document.getElementById("clear").onclick = () => { FACETS.forEach(f => state[f.key] = null); render(); };
render();
</script>
</body>
</html>
"""


def main() -> None:
    df = pd.read_csv(SCORED_CSV)
    records = [
        {short: (round(float(v), 2) if col == "monthly_charges" else (v.item() if hasattr(v, "item") else v))
         for (col, short), v in zip(COLUMNS.items(), row)}
        for row in df[list(COLUMNS)].itertuples(index=False, name=None)
    ]
    html = (
        TEMPLATE.replace("__PLOTLY__", get_plotlyjs())
        .replace("__DATA__", json.dumps(records, separators=(",", ":")))
        .replace("__TENURE__", json.dumps(TENURE_BANDS))
        .replace("__TOTAL__", f"{len(df):,}")
    )
    DASHBOARD_HTML.parent.mkdir(parents=True, exist_ok=True)
    DASHBOARD_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {DASHBOARD_HTML.relative_to(DASHBOARD_HTML.parents[1])} ({len(html) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
