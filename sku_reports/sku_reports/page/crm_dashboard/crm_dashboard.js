
// /* CRM executive dashboard — uses the existing get_dashboard_data API. */
// frappe.pages["crm-dashboard"].on_page_load = function (wrapper) {
//     const page = frappe.ui.make_app_page({
//         parent: wrapper,
//         title: __("Lead, Opportunity & POS Funnel"),
//         single_column: true,
//     });
//     new CRMDashboard(page);
// };

// class CRMDashboard {
//     constructor(page) {
//         this.page = page;
//         this.report = "CRM Report For LEAD OPPO & POS";
//         const app = (frappe.boot.module_app || {})["sku_reports"] || "sku_reports";
//         this.method = `${app}.sku_reports.page.crm_dashboard.crm_dashboard.get_dashboard_data`;
//         this.requestId = 0;
//         this.sort = { key: null, direction: 1 };
//         this.metric = "revenue";
//         this.columns = [
//             ["source", "Source Name"], ["leads", "Leads Count"],
//             ["opps", "Opportunities Count"], ["pos", "Unique POS"],
//             ["revenue", "Total Revenue (GST)"], ["net", "Net Revenue"],
//             ["aov", "Average Order Value"], ["share", "% Revenue Share"],
//             ["pos_opp", "POS / Opp (%)"],
//         ];
//         this.metrics = [
//             ["revenue", "Revenue (with GST)"], ["net", "Net Revenue"],
//             ["leads", "Total Leads"], ["opps", "Total Opportunities"],
//             ["pos", "Unique POS Sales"], ["aov", "Average Order Value"],
//             ["share", "Revenue Share (%)"], ["pos_opp", "POS / Opportunity (%)"],
//         ];
//         const today = frappe.datetime.get_today();
//         this.from = page.add_field({
//             fieldname: "from_date", label: __("From Date"), fieldtype: "Date",
//             default: frappe.datetime.add_months(today, -1), change: () => this.refresh(),
//         });
//         this.to = page.add_field({
//             fieldname: "to_date", label: __("To Date"), fieldtype: "Date",
//             default: today, change: () => this.refresh(),
//         });
//         page.set_primary_action(__("Refresh"), () => this.refresh(), "refresh");
//         this.$body = $('<div class="crmd-exec"></div>').appendTo(page.main);
//         this.add_style();
//         this.bind_events();
//         this.refresh();
//     }

//     esc(value) { return frappe.utils.escape_html(String(value == null ? "" : value)); }
//     num(value) { const n = Number(value); return Number.isFinite(n) ? n : 0; }
//     count(value) { return this.num(value).toLocaleString("en-IN", { maximumFractionDigits: 0 }); }
//     pct(value) { return `${this.num(value).toFixed(2)}%`; }
//     full_money(value) {
//         return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2, minimumFractionDigits: 2 }).format(this.num(value));
//     }
//     money(value) {
//         const n = this.num(value), a = Math.abs(n), sign = n < 0 ? "−" : "";
//         if (a >= 1e6) return `${sign}₹${(a / 1e6).toFixed(2)}M`;
//         if (a >= 1e3) return `${sign}₹${(a / 1e3).toFixed(2)}K`;
//         return `${sign}₹${a.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;
//     }
//     width(value) { return Math.min(100, Math.max(0, this.num(value))); }
//     status(value) { return Array.isArray(value) ? value : [0, 0]; }
//     format(key, value, compact = false) {
//         if (["revenue", "net", "aov"].includes(key)) return compact ? this.money(value) : this.full_money(value);
//         if (["share", "pos_opp"].includes(key)) return this.pct(value);
//         if (key === "source") return String(value || "");
//         return this.count(value);
//     }

//     refresh() {
//         if (!this.$body || !this.from || !this.to) return;
//         const from_date = this.from.get_value(), to_date = this.to.get_value();
//         const id = ++this.requestId;
//         this.data = null;
//         this.loadedDates = null;
//         if (!from_date || !to_date) {
//             this.$body.attr("aria-busy", "false").html(`<div class="crmd-message">${this.esc(__("Please select both dates."))}</div>`);
//             return;
//         }
//         if (from_date > to_date) {
//             this.$body.attr("aria-busy", "false").html(`<div class="crmd-message crmd-error">${this.esc(__("From Date cannot be after To Date."))}</div>`);
//             return;
//         }
//         this.$body.attr("aria-busy", "true").html(`<div class="crmd-message"><span class="crmd-spinner"></span>${this.esc(__("Loading dashboard…"))}</div>`);
//         const fail = () => {
//             if (id !== this.requestId) return;
//             this.$body.attr("aria-busy", "false").html(`<div class="crmd-message crmd-error">${this.esc(__("Could not load the dashboard. Please refresh or check the error log."))}</div>`);
//         };
//         frappe.call({
//             method: this.method,
//             args: { from_date, to_date },
//             callback: (r) => {
//                 if (id !== this.requestId) return;
//                 if (!r || r.exc || !r.message || !r.message.kpi) return fail();
//                 this.loadedDates = { from_date, to_date };
//                 this.render(r.message);
//                 this.$body.attr("aria-busy", "false");
//             },
//             error: fail,
//         });
//     }

//     open_report(document_type) {
//         const dates = this.loadedDates || { from_date: this.from.get_value(), to_date: this.to.get_value() };
//         frappe.set_route("query-report", this.report, { ...dates, document_type });
//     }

//     icon(name) {
//         const paths = {
//             leads: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M16 3.1a4 4 0 0 1 0 7.8M22 21v-2a4 4 0 0 0-3-3.9"/><circle cx="9" cy="7" r="4"/>',
//             opps: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
//             pos: '<path d="M4 7h16l1 14H3L4 7Z"/><path d="M8 8V6a4 4 0 0 1 8 0v2"/>',
//             revenue: '<path d="M6 4h12M6 8h12M7 4c8 0 8 10 0 10H6l9 7"/>',
//             conversion: '<path d="M3 3v18h18M7 15l5-5 4 3 5-7M16 6h5v5"/>',
//         };
//         return `<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name] || paths.conversion}</svg>`;
//     }
//     card({ label, value, note, icon, doc, tone = "blue", tip = "" }) {
//         return `<button type="button" class="crmd-kpi crmd-${tone}" data-doc="${this.esc(doc)}" title="${this.esc(tip || __("Open related CRM report"))}">
//             <span class="crmd-kpi-top"><span class="crmd-icon">${this.icon(icon)}</span><span class="crmd-arrow" aria-hidden="true">↗</span></span>
//             <span class="crmd-kpi-label">${this.esc(label)}</span>
//             <strong class="crmd-kpi-value">${this.esc(value)}</strong>
//             <span class="crmd-kpi-note">${this.esc(note)}</span>
//         </button>`;
//     }
//     conversion(label, value, matched, total, description) {
//         return `<div class="crmd-conversion" title="${this.esc(description)}">
//             <div class="crmd-conversion-head"><span>${this.esc(label)}</span><strong>${this.pct(value)}</strong></div>
//             <div class="crmd-progress" role="progressbar" aria-label="${this.esc(label)}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${this.width(value)}"><span style="width:${this.width(value)}%"></span></div>
//             <div class="crmd-sub">${this.count(matched)} ${this.esc(__("matched"))} / ${this.count(total)} ${this.esc(__("total"))}</div>
//         </div>`;
//     }
//     status_card(label, values, tone) {
//         return `<button type="button" class="crmd-status crmd-${tone}" data-doc="POS" title="${this.esc(this.full_money(values[1]))}">
//             <span class="crmd-status-label"><i></i>${this.esc(label)}</span>
//             <strong>${this.count(values[0])}</strong>
//             <span class="crmd-sub">${this.esc(this.money(values[1]))}</span>
//         </button>`;
//     }
//     heading(index, title, right = "") {
//         return `<div class="crmd-section-head"><div><span class="crmd-section-no">${index}</span><h3>${this.esc(title)}</h3></div>${right}</div>`;
//     }

//     render(d) {
//         this.data = d;
//         const k = d.kpi, t = d.totals || {};
//         const submitted = this.status(k.submitted), draft = this.status(k.draft), cancelled = this.status(k.cancelled);
//         const all = k.all_bills == null ? this.num(submitted[0]) + this.num(draft[0]) + this.num(cancelled[0]) : this.num(k.all_bills);
//         const cards = [
//             { label: __("Total Leads"), value: this.count(k.leads), note: __("Unique Lead IDs"), icon: "leads", doc: "Lead" },
//             { label: __("Total Opportunities"), value: this.count(k.opps), note: `${this.pct(k.lead_to_opp)} ${__("Lead to Opportunity")}`, icon: "opps", doc: "Opportunity" },
//             { label: __("Unique POS Sales"), value: this.count(k.pos), note: `${this.count(submitted[0])} ${__("Submitted")} · ${this.count(draft[0])} ${__("Draft")}`, icon: "pos", doc: "POS", tip: __("Non-cancelled unique POS bills") },
//             { label: __("Total Revenue (with GST)"), value: this.money(k.revenue), note: `${__("Net Revenue")}: ${this.money(k.net_revenue)}`, icon: "revenue", doc: "Calculation Data", tone: "green", tip: `${__("Total Revenue")}: ${this.full_money(k.revenue)} | ${__("Net Revenue")}: ${this.full_money(k.net_revenue)}` },
//             { label: __("Lead-to-POS Conversion"), value: this.pct(k.lead_to_pos), note: `${this.count(k.lead_to_pos_count)} ${__("Converted Leads")}`, icon: "conversion", doc: "Calculation Data" },
//         ];
//         const dates = this.loadedDates || { from_date: this.from.get_value(), to_date: this.to.get_value() };
//         const period = [dates.from_date, dates.to_date].map(x => frappe.datetime.str_to_user(x)).join(" – ");
//         this.$body.html(`
//             <header class="crmd-banner">
//                 <div><div class="crmd-eyebrow">${this.esc(__("CRM / EXECUTIVE REPORT"))}</div>
//                     <h2>${this.esc(__("Lead, Opportunity & POS Funnel"))}</h2>
//                     <p>${this.esc(__("Funnel conversion, sales performance & channel revenue attribution"))}</p>
//                 </div>
//                 <div class="crmd-banner-actions">
//                     <span class="crmd-period">${this.esc(period)}</span>
//                     <button type="button" class="crmd-view-report" data-doc="Lead">${this.esc(__("View CRM Report"))}</button>
//                 </div>
//             </header>
//             <div class="crmd-kpis">${cards.map(c => this.card(c)).join("")}</div>
//             <section class="crmd-section">
//                 ${this.heading("01", __("Funnel Conversion & Data Structure"))}
//                 <div class="crmd-section-body">
//                     <div class="crmd-conversions">
//                         ${this.conversion(__("Lead to Opportunity"), k.lead_to_opp, k.lead_to_opp_count, k.leads, __("Matched using Lead ID or phone number"))}
//                         ${this.conversion(__("Opportunity to POS"), k.opp_to_pos, k.opp_to_pos_count, k.opps, __("Matched using opportunity, customer, phone or name"))}
//                         ${this.conversion(__("Lead to POS"), k.lead_to_pos, k.lead_to_pos_count, k.leads, __("Direct or indirect matched leads"))}
//                     </div>
//                     <div class="crmd-overview">
//                         <div class="crmd-panel">
//                             <div class="crmd-panel-head"><div><h4>${this.esc(__("Funnel Stage Volume"))}</h4><p>${this.esc(__("Unique records by stage"))}</p></div><span class="crmd-legend"><i></i>${this.esc(__("Record Count"))}</span></div>
//                             <div class="crmd-volume">${this.volume_chart(k)}</div>
//                         </div>
//                         <div class="crmd-panel">
//                             <div class="crmd-panel-head"><div><h4>${this.esc(__("POS Document Status"))}</h4><p>${this.count(all)} ${this.esc(__("Unique Bills · All Statuses"))}</p></div></div>
//                             <div class="crmd-status-grid">
//                                 ${this.status_card(__("Submitted"), submitted, "green")}
//                                 ${this.status_card(__("Draft"), draft, "amber")}
//                                 ${this.status_card(__("Cancelled"), cancelled, "red")}
//                                 <div class="crmd-status crmd-blue"><span class="crmd-status-label"><i></i>${this.esc(__("Total SKU Rows"))}</span><strong>${this.count(k.sku_rows)}</strong><span class="crmd-sub">${this.esc(__("Item-level records"))}</span></div>
//                             </div>
//                             <div class="crmd-stack" aria-label="${this.esc(__("POS document status distribution"))}">
//                                 ${[[submitted, "green", __("Submitted")], [draft, "amber", __("Draft")], [cancelled, "red", __("Cancelled")]].map(([v,c,l]) => `<span class="crmd-stack-${c}" style="width:${all ? this.width(this.num(v[0])*100/all) : 0}%" title="${this.esc(l)}: ${this.count(v[0])}"></span>`).join("")}
//                             </div>
//                         </div>
//                     </div>
//                     <div class="crmd-footnote">${this.esc(__("Revenue includes submitted and draft POS bills, excludes cancelled bills, and counts each unique bill only once."))}</div>
//                 </div>
//             </section>
//             <section class="crmd-section">
//                 ${this.heading("02", __("Revenue Breakdown by Source"), `<button type="button" class="crmd-outline" data-doc="Calculation Data">${this.esc(__("View Calculation Data"))} ↗</button>`)}
//                 <div class="crmd-section-body">
//                     <div class="crmd-table-toolbar"><span>${this.count((d.sources || []).length)} ${this.esc(__("Source Channels"))}</span><button type="button" class="crmd-outline crmd-reset-sort">${this.esc(__("Reset Sort"))}</button></div>
//                     <div class="crmd-table-wrap"><table class="crmd-table"><thead></thead><tbody></tbody><tfoot></tfoot></table></div>
//                     <div class="crmd-footnote">${this.esc(__("POS / Opp is a bill-count to opportunity-count ratio, not a matched conversion rate. Source attribution is based on the existing API."))}</div>
//                 </div>
//             </section>
//             <section class="crmd-section">
//                 ${this.heading("03", __("Revenue by Source Channel"))}
//                 <div class="crmd-section-body">
//                     <div class="crmd-panel crmd-source-panel">
//                         <div class="crmd-panel-head crmd-source-head"><div><h4 class="crmd-metric-title"></h4><p>${this.esc(__("Compare performance across all source channels"))}</p></div>
//                             <label class="crmd-select-label">${this.esc(__("Metric"))}<select class="crmd-metric" aria-label="${this.esc(__("Select chart metric"))}">${this.metrics.map(([key,label]) => `<option value="${key}" ${key === this.metric ? "selected" : ""}>${this.esc(__(label))}</option>`).join("")}</select></label>
//                         </div>
//                         <div class="crmd-source-chart"></div>
//                     </div>
//                 </div>
//             </section>
//         `);
//         this.render_table();
//         this.render_source_chart();
//     }

//     volume_chart(k) {
//         const stages = [[__("Total Leads"), k.leads, "Lead"], [__("Total Opportunities"), k.opps, "Opportunity"], [__("Unique POS Sales"), k.pos, "POS"]];
//         const max = Math.max(1, ...stages.map(s => this.num(s[1])));
//         const raw = max / 4, power = Math.pow(10, Math.floor(Math.log10(raw)));
//         const step = Math.max(1, [1, 2, 2.5, 5, 10].map(x => x * power).find(x => x >= raw) || power * 10);
//         const ceiling = step * 4;
//         return `<div class="crmd-volume-axis" aria-hidden="true">${[4,3,2,1,0].map(i => `<span>${this.count(i*step)}</span>`).join("")}</div>
//             <div class="crmd-volume-main"><div class="crmd-volume-plot"><div class="crmd-gridlines" aria-hidden="true">${[0,25,50,75,100].map(x => `<i style="bottom:${x}%"></i>`).join("")}</div>
//             ${stages.map(([label,value,doc]) => `<button type="button" class="crmd-volume-column" data-doc="${doc}" title="${this.esc(label)}: ${this.count(value)}" aria-label="${this.esc(label)}: ${this.count(value)}"><span class="crmd-volume-bar" style="height:${this.width(this.num(value)*100/ceiling)}%"><b>${this.count(value)}</b></span></button>`).join("")}
//             </div><div class="crmd-volume-labels">${stages.map(([label]) => `<span>${this.esc(label)}</span>`).join("")}</div></div>`;
//     }

//     render_table() {
//         if (!this.data) return;
//         const rows = [...(this.data.sources || [])], t = this.data.totals || {};
//         const { key, direction } = this.sort;
//         if (key) rows.sort((a,b) => direction * (key === "source" ? String(a.source || "").localeCompare(String(b.source || "")) : this.num(a[key]) - this.num(b[key])));
//         const $table = this.$body.find(".crmd-table");
//         $table.find("thead").html(`<tr>${this.columns.map(([field,label]) => `<th scope="col" aria-sort="${key === field ? (direction === 1 ? "ascending" : "descending") : "none"}"><button type="button" data-sort="${field}">${this.esc(__(label))}<span class="crmd-sort-icon" aria-hidden="true">${key === field ? (direction === 1 ? "↑" : "↓") : "↕"}</span></button></th>`).join("")}</tr>`);
//         $table.find("tbody").html(rows.length ? rows.map(s => `<tr>${this.columns.map(([field]) => {
//             const text = this.esc(this.format(field, s[field]));
//             if (field === "share") return `<td><div class="crmd-share"><span>${text}</span><span class="crmd-share-track"><i style="width:${this.width(s.share)}%"></i></span></div></td>`;
//             return `<td class="${field === "source" ? "crmd-source-name" : field === "revenue" ? "crmd-revenue-cell" : ""}">${text}</td>`;
//         }).join("")}</tr>`).join("") : `<tr><td colspan="9" class="crmd-empty">${this.esc(__("No source records"))}</td></tr>`);
//         $table.find("tfoot").html(`<tr>${this.columns.map(([field]) => `<td>${this.esc(field === "source" ? __("Total") : this.format(field, field === "share" ? (this.num(t.revenue) !== 0 ? 100 : 0) : t[field]))}</td>`).join("")}</tr>`);
//     }

//     render_source_chart() {
//         if (!this.data) return;
//         const metric = this.metric, match = this.metrics.find(m => m[0] === metric);
//         const rows = [...(this.data.sources || [])].sort((a,b) => this.num(b[metric]) - this.num(a[metric]));
//         this.$body.find(".crmd-metric-title").text(__(match ? match[1] : "Revenue (with GST)"));
//         const vals = rows.map(r => this.num(r[metric]));
//         const max = Math.max(0, ...vals), min = Math.min(0, ...vals), span = max - min || 1;
//         const zero = -min * 100 / span;
//         this.$body.find(".crmd-source-chart").html(rows.length ? rows.map(r => {
//             const v = this.num(r[metric]), length = this.width(Math.abs(v)*100/span), left = v < 0 ? zero-length : zero;
//             return `<div class="crmd-source-row" title="${this.esc(r.source)}: ${this.esc(this.format(metric,v))}">
//                 <span class="crmd-source-label">${this.esc(r.source)}</span>
//                 <div class="crmd-source-track" aria-hidden="true"><i class="crmd-zero" style="left:${zero}%"></i><span class="${v < 0 ? "crmd-negative" : ""}" style="left:${left}%;width:${length}%"></span></div>
//                 <strong>${this.esc(this.format(metric,v,true))}</strong></div>`;
//         }).join("") + (vals.every(v => v === 0) ? `<div class="crmd-chart-empty">${this.esc(__("No values for the selected metric in this date range."))}</div>` : "") : `<div class="crmd-chart-empty">${this.esc(__("No source records in this date range."))}</div>`);
//     }

//     bind_events() {
//         this.$body.on("click", "[data-doc]", e => this.open_report($(e.currentTarget).attr("data-doc")));
//         this.$body.on("click", "[data-sort]", e => {
//             const key = $(e.currentTarget).attr("data-sort");
//             if (!this.columns.some(c => c[0] === key)) return;
//             this.sort = { key, direction: this.sort.key === key ? -this.sort.direction : key === "source" ? 1 : -1 };
//             this.render_table();
//             this.$body.find(`[data-sort="${key}"]`).trigger("focus");
//         });
//         this.$body.on("click", ".crmd-reset-sort", () => { this.sort = { key: null, direction: 1 }; this.render_table(); });
//         this.$body.on("change", ".crmd-metric", e => {
//             const value = e.currentTarget.value;
//             if (this.metrics.some(m => m[0] === value)) { this.metric = value; this.render_source_chart(); }
//         });
//     }

//     add_style() {
//         if (document.getElementById("crmd-exec-style")) return;
//         $( `<style id="crmd-exec-style">
//         .crmd-exec { --navy:#365781; --navy-dark:#244365; --blue:#365781; --green:#18734f; --amber:#a66b16; --red:#b43b46; --bg:#f4f7fb; --surface:#fff; --soft:#f2f5fa; --line:#dce4ef; --text:#24364b; --muted:#65758a; --head:#e1eafa; --track:#e9eef5; font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; font-size:13px; color:var(--text); background:var(--bg); padding:18px; border-radius:10px; margin:8px 0 30px; font-variant-numeric:tabular-nums; }
//         [data-theme="dark"] .crmd-exec { --navy:#365781; --navy-dark:#253f60; --blue:#a9c9f5; --green:#7ad8ac; --amber:#f0c275; --red:#ff9ca5; --bg:#141b26; --surface:#1b2533; --soft:#202d40; --line:#35445a; --text:#e7eef9; --muted:#a8b8cc; --head:#283c58; --track:#34445b; }
//         .crmd-exec *, .crmd-exec *::before,.crmd-exec *::after { box-sizing:border-box; }
//         .crmd-exec h2,.crmd-exec h3,.crmd-exec h4,.crmd-exec p { margin:0; }
//         .crmd-exec button,.crmd-exec select { font:inherit; }
//         .crmd-exec button { cursor:pointer; }
//         .crmd-exec button:focus-visible,.crmd-exec select:focus-visible { outline:3px solid #6a9cdb; outline-offset:2px; }
//         .crmd-banner { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:14px; padding:22px 24px; border-radius:8px; background:linear-gradient(110deg,#29486f,#416792); color:#fff; }
//         .crmd-eyebrow { color:#d2e1f3; letter-spacing:1.6px; font-size:10px; font-weight:700; margin-bottom:7px; }
//         .crmd-banner h2 { color:#fff; font-size:clamp(19px,2vw,27px); font-weight:700; letter-spacing:-.45px; line-height:1.25; }
//         .crmd-banner p { color:#e0e9f6; font-size:12px; margin-top:7px; }
//         .crmd-banner-actions { display:flex; flex-wrap:wrap; align-items:center; justify-content:flex-end; gap:10px; }
//         .crmd-exec .crmd-view-report { background:#f3f4f6; color:#273447; border:1px solid #e5e7eb; border-radius:6px; padding:8px 13px; font-size:12px; font-weight:600; white-space:nowrap; transition:background .15s; }
//         .crmd-exec .crmd-view-report:hover { background:#e2e8f0; }
//         .crmd-period { padding:8px 12px; border:1px solid #ffffff45; border-radius:6px; font-size:12px; font-weight:500; white-space:nowrap; }
//         .crmd-kpis { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:12px; margin:16px 0 20px; }
//         .crmd-kpi { --accent:var(--blue); display:flex; flex-direction:column; text-align:left; min-width:0; gap:6px; border:1px solid var(--line); border-top:3px solid var(--accent); border-radius:8px; padding:14px; background:var(--surface); color:var(--text); box-shadow:0 2px 5px #162e4c08; transition:transform .15s,box-shadow .15s,border-color .15s; }
//         .crmd-kpi:hover { transform:translateY(-3px); border-color:var(--accent); box-shadow:0 6px 18px #152b4b16; }
//         .crmd-green { --accent:var(--green); }.crmd-amber { --accent:var(--amber); }.crmd-red { --accent:var(--red); }.crmd-blue { --accent:var(--blue); }
//         .crmd-kpi-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:5px; }
//         .crmd-icon { display:grid; place-items:center; background:var(--soft); color:var(--accent); width:38px; height:38px; border-radius:8px; }
//         .crmd-arrow { color:var(--muted); font-size:17px; }
//         .crmd-kpi-label { font-weight:600; font-size:12px; line-height:1.4; min-height:34px; }
//         .crmd-kpi-value { font-size:clamp(21px,2.25vw,31px); letter-spacing:-.8px; font-weight:750; line-height:1.2; color:var(--accent); overflow-wrap:anywhere; }
//         .crmd-kpi-note,.crmd-sub { color:var(--muted); font-size:11px; line-height:1.5; }
//         .crmd-kpi-note { margin-top:auto; }
//         .crmd-section { border:1px solid var(--line); border-radius:8px; background:var(--surface); margin:0 0 17px; overflow:hidden; }
//         .crmd-section-head { background:var(--head); border-bottom:2px solid var(--navy); display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; padding:11px 16px; }
//         .crmd-section-head>div { display:flex; gap:9px; align-items:center; }
//         .crmd-section-no { background:var(--navy); color:#fff; border-radius:4px; padding:3px 6px; font-size:10px; font-weight:700; }
//         .crmd-section-head h3 { color:var(--blue); font-size:13px; font-weight:750; text-transform:uppercase; letter-spacing:.45px; }
//         .crmd-section-body { padding:16px; }
//         .crmd-conversions { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; margin-bottom:16px; }
//         .crmd-conversion { border:1px solid var(--line); background:var(--soft); border-radius:7px; padding:13px; min-width:0; }
//         .crmd-conversion-head { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:12px; }
//         .crmd-conversion-head span { font-size:12px; font-weight:600; }.crmd-conversion-head strong { color:var(--blue); font-size:22px; letter-spacing:-.5px; }
//         .crmd-progress { height:7px; border-radius:10px; background:var(--track); overflow:hidden; margin-bottom:9px; }.crmd-progress span { display:block; height:100%; border-radius:10px; background:#4d78aa; }
//         .crmd-overview { display:grid; grid-template-columns:minmax(0,1.2fr) minmax(0,1fr); gap:14px; }
//         .crmd-panel { border:1px solid var(--line); background:var(--surface); border-radius:7px; padding:16px; min-width:0; }
//         .crmd-panel-head { display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap; margin-bottom:20px; }
//         .crmd-panel-head h4 { font-size:14px; font-weight:700; color:var(--text); }.crmd-panel-head p { margin-top:5px; font-size:11px; color:var(--muted); }
//         .crmd-legend { display:inline-flex; align-items:center; gap:5px; color:var(--muted); font-size:10px; white-space:nowrap; }.crmd-legend i { width:8px; height:8px; border-radius:2px; background:#365781; }
//         .crmd-volume { display:grid; grid-template-columns:42px minmax(0,1fr); padding-top:20px; }
//         .crmd-volume-axis { height:165px; display:flex; flex-direction:column; justify-content:space-between; text-align:right; padding-right:8px; font-size:10px; color:var(--muted); transform:translateY(-5px); }
//         .crmd-volume-plot { height:165px; display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); position:relative; align-items:end; }
//         .crmd-gridlines { position:absolute; inset:0; pointer-events:none; }.crmd-gridlines i { position:absolute; left:0; right:0; border-top:1px solid var(--line); }
//         .crmd-volume-column { display:flex; justify-content:center; align-items:flex-end; position:relative; z-index:1; height:100%; width:100%; background:none; border:0; padding:0; color:var(--text); }
//         .crmd-volume-bar { position:relative; width:52%; max-width:76px; background:#365781; border-radius:4px 4px 0 0; transition:background .15s; }.crmd-volume-column:hover .crmd-volume-bar { background:#648bc0; }.crmd-volume-bar b { position:absolute; bottom:100%; left:50%; transform:translate(-50%,-5px); font-size:12px; color:var(--text); white-space:nowrap; }
//         .crmd-volume-labels { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); text-align:center; gap:4px; padding-top:10px; font-size:10px; font-weight:600; color:var(--muted); }
//         .crmd-status-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }
//         .crmd-status { display:flex; flex-direction:column; align-items:flex-start; gap:5px; padding:12px; background:var(--soft); border:1px solid var(--line); border-radius:6px; color:var(--text); text-align:left; min-width:0; }
//         button.crmd-status:hover { border-color:var(--accent); }.crmd-status-label { display:flex; align-items:center; gap:6px; font-size:11px; font-weight:600; }.crmd-status-label i { width:7px; height:7px; border-radius:50%; background:var(--accent); flex:none; }.crmd-status strong { color:var(--accent); font-size:25px; line-height:1.2; }
//         .crmd-stack { display:flex; overflow:hidden; height:7px; border-radius:20px; background:var(--track); margin-top:14px; }.crmd-stack-green { background:#25966c; }.crmd-stack-amber { background:#dba53f; }.crmd-stack-red { background:#ce6670; }
//         .crmd-footnote { color:var(--muted); font-size:11px; line-height:1.55; margin-top:12px; }
//         .crmd-outline { border:1px solid var(--line); background:var(--surface); color:var(--blue); border-radius:5px; font-size:11px!important; font-weight:600!important; padding:6px 9px; }.crmd-outline:hover { border-color:var(--blue); }
//         .crmd-table-toolbar { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:10px; color:var(--muted); font-size:11px; }
//         .crmd-table-wrap { overflow:auto; border:1px solid var(--line); border-radius:6px; }
//         .crmd-table { border-collapse:collapse; width:100%; min-width:1050px; font-size:12px; }
//         .crmd-table th { background:#365781; color:#fff; padding:0; text-align:right; vertical-align:middle; }.crmd-table th button { width:100%; display:flex; align-items:center; justify-content:flex-end; gap:6px; text-align:right; padding:11px 10px; border:0; background:transparent; color:#fff; font-size:11px; font-weight:600; line-height:1.4; }.crmd-table th button:hover { background:#ffffff18; }.crmd-table th button:focus-visible { outline-offset:-3px; }.crmd-sort-icon { opacity:.65; font-size:12px; }
//         .crmd-table td { text-align:right; border-bottom:1px solid var(--line); padding:11px 10px; white-space:nowrap; }.crmd-table th:first-child button { justify-content:flex-start; text-align:left; }.crmd-table td:first-child { text-align:left; white-space:normal; min-width:175px; }.crmd-source-name { font-weight:600; }.crmd-revenue-cell { font-weight:650; color:var(--green); }
//         .crmd-table tbody tr:nth-child(even) { background:var(--soft); }.crmd-table tbody tr:hover { background:var(--head); }.crmd-table tfoot td { border-top:2px solid var(--navy); border-bottom:0; background:var(--head); font-weight:750; color:var(--text); }.crmd-empty { text-align:center!important; color:var(--muted); }
//         .crmd-share { display:flex; align-items:flex-end; flex-direction:column; gap:4px; }.crmd-share-track { display:block; width:52px; height:4px; background:var(--track); border-radius:4px; overflow:hidden; }.crmd-share-track i { display:block; height:100%; background:#648bc0; }
//         .crmd-select-label { display:flex; align-items:center; gap:8px; color:var(--muted); font-size:11px; }.crmd-metric { background:var(--surface); color:var(--text); border:1px solid var(--line); border-radius:5px; padding:7px 9px; max-width:100%; }
//         .crmd-source-chart { display:grid; gap:13px; }.crmd-source-row { display:grid; grid-template-columns:minmax(135px,245px) minmax(40px,1fr) minmax(70px,105px); gap:12px; align-items:center; padding:4px 0; }.crmd-source-row:hover { background:var(--soft); }.crmd-source-label { color:var(--text); font-size:12px; font-weight:500; overflow-wrap:anywhere; }.crmd-source-row strong { text-align:right; color:var(--text); font-size:12px; white-space:nowrap; }.crmd-source-track { height:18px; border-radius:3px; background:var(--track); position:relative; }.crmd-source-track>span { position:absolute; height:100%; border-radius:3px; background:#365781; }.crmd-source-track>span.crmd-negative { background:#c6656b; }.crmd-zero { position:absolute; top:0; bottom:0; border-left:1px solid var(--muted); opacity:.35; }.crmd-chart-empty { color:var(--muted); text-align:center; padding:12px; font-size:12px; }
//         .crmd-message { display:flex; align-items:center; justify-content:center; gap:10px; min-height:140px; background:var(--surface); border:1px solid var(--line); border-radius:8px; color:var(--muted); }.crmd-error { color:var(--red); }.crmd-spinner { display:block; width:19px; height:19px; border:2px solid var(--line); border-top-color:var(--blue); border-radius:50%; animation:crmd-spin .7s linear infinite; }@keyframes crmd-spin { to { transform:rotate(360deg); } }
//         @media(max-width:1200px) { .crmd-kpis { grid-template-columns:repeat(3,minmax(0,1fr)); }.crmd-kpi-label { min-height:0; } }
//         @media(max-width:850px) { .crmd-overview { grid-template-columns:1fr; }.crmd-conversions { grid-template-columns:1fr; }.crmd-exec { padding:10px; }.crmd-section-body { padding:12px; } }
//         @media(max-width:560px) { .crmd-kpis { grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }.crmd-kpi { padding:11px; }.crmd-banner { padding:16px; }.crmd-kpi:last-child { grid-column:1/-1; }.crmd-source-row { grid-template-columns:minmax(0,1fr) auto; gap:5px; }.crmd-source-track { grid-row:2; grid-column:1/-1; }.crmd-source-row strong { grid-row:1; grid-column:2; }.crmd-panel { padding:12px; }.crmd-status-grid { gap:7px; }.crmd-section-head { padding:10px; } }
//         @media(prefers-reduced-motion:reduce) { .crmd-exec *, .crmd-exec *::before,.crmd-exec *::after { transition:none!important; animation:none!important; } }
//         </style>`).appendTo("head");
//     }
// }





/* CRM executive dashboard — uses the existing get_dashboard_data API. */
frappe.pages["crm-dashboard"].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __("Lead, Opportunity & POS Funnel"),
        single_column: true,
    });
    new CRMDashboard(page);
};

class CRMDashboard {
    constructor(page) {
        this.page = page;
        this.report = "CRM Report For LEAD OPPO & POS";
        const app = (frappe.boot.module_app || {})["sku_reports"] || "sku_reports";
        this.method = `${app}.sku_reports.page.crm_dashboard.crm_dashboard.get_dashboard_data`;
        this.requestId = 0;
        this.sort = { key: null, direction: 1 };
        this.metric = "revenue";
        this.columns = [
            ["source", "Source Name"], ["leads", "Leads Count"],
            ["opps", "Opportunities Count"], ["pos", "Unique POS"],
            ["revenue", "Total Revenue (GST)"], ["net", "Net Revenue"],
            ["aov", "Average Order Value"], ["share", "% Revenue Share"],
            ["pos_opp", "POS / Opp (%)"],
        ];
        this.metrics = [
            ["revenue", "Revenue (with GST)"], ["net", "Net Revenue"],
            ["leads", "Total Leads"], ["opps", "Total Opportunities"],
            ["pos", "Unique POS Sales"], ["aov", "Average Order Value"],
            ["share", "Revenue Share (%)"], ["pos_opp", "POS / Opportunity (%)"],
        ];
        const today = frappe.datetime.get_today();
        this.from = page.add_field({
            fieldname: "from_date", label: __("From Date"), fieldtype: "Date",
            default: frappe.datetime.add_months(today, -1), change: () => this.refresh(),
        });
        this.to = page.add_field({
            fieldname: "to_date", label: __("To Date"), fieldtype: "Date",
            default: today, change: () => this.refresh(),
        });
        page.set_primary_action(__("Refresh"), () => this.refresh(), "refresh");
        this.$body = $('<div class="crmd-exec"></div>').appendTo(page.main);
        this.add_style();
        this.bind_events();
        this.refresh();
    }

    esc(value) { return frappe.utils.escape_html(String(value == null ? "" : value)); }
    num(value) { const n = Number(value); return Number.isFinite(n) ? n : 0; }
    count(value) { return this.num(value).toLocaleString("en-IN", { maximumFractionDigits: 0 }); }
    pct(value) { return `${this.num(value).toFixed(2)}%`; }
    full_money(value) {
        return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2, minimumFractionDigits: 2 }).format(this.num(value));
    }
    money(value) {
        const n = this.num(value), a = Math.abs(n), sign = n < 0 ? "−" : "";
        if (a >= 1e6) return `${sign}₹${(a / 1e6).toFixed(2)}M`;
        if (a >= 1e3) return `${sign}₹${(a / 1e3).toFixed(2)}K`;
        return `${sign}₹${a.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;
    }
    width(value) { return Math.min(100, Math.max(0, this.num(value))); }
    status(value) { return Array.isArray(value) ? value : [0, 0]; }
    format(key, value, compact = false) {
        if (["revenue", "net", "aov"].includes(key)) return compact ? this.money(value) : this.full_money(value);
        if (["share", "pos_opp"].includes(key)) return this.pct(value);
        if (key === "source") return String(value || "");
        return this.count(value);
    }

    refresh() {
        if (!this.$body || !this.from || !this.to) return;
        const from_date = this.from.get_value(), to_date = this.to.get_value();
        const id = ++this.requestId;
        this.data = null;
        this.loadedDates = null;
        if (!from_date || !to_date) {
            this.$body.attr("aria-busy", "false").html(`<div class="crmd-message">${this.esc(__("Please select both dates."))}</div>`);
            return;
        }
        if (from_date > to_date) {
            this.$body.attr("aria-busy", "false").html(`<div class="crmd-message crmd-error">${this.esc(__("From Date cannot be after To Date."))}</div>`);
            return;
        }
        this.$body.attr("aria-busy", "true").html(`<div class="crmd-message"><span class="crmd-spinner"></span>${this.esc(__("Loading dashboard…"))}</div>`);
        const fail = () => {
            if (id !== this.requestId) return;
            this.$body.attr("aria-busy", "false").html(`<div class="crmd-message crmd-error">${this.esc(__("Could not load the dashboard. Please refresh or check the error log."))}</div>`);
        };
        frappe.call({
            method: this.method,
            args: { from_date, to_date },
            callback: (r) => {
                if (id !== this.requestId) return;
                if (!r || r.exc || !r.message || !r.message.kpi) return fail();
                this.loadedDates = { from_date, to_date };
                this.render(r.message);
                this.$body.attr("aria-busy", "false");
            },
            error: fail,
        });
    }

    open_report(document_type) {
        const dates = this.loadedDates || { from_date: this.from.get_value(), to_date: this.to.get_value() };
        frappe.set_route("query-report", this.report, { ...dates, document_type });
    }

    icon(name) {
        const paths = {
            leads: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M16 3.1a4 4 0 0 1 0 7.8M22 21v-2a4 4 0 0 0-3-3.9"/><circle cx="9" cy="7" r="4"/>',
            opps: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
            pos: '<path d="M4 7h16l1 14H3L4 7Z"/><path d="M8 8V6a4 4 0 0 1 8 0v2"/>',
            revenue: '<path d="M6 4h12M6 8h12M7 4c8 0 8 10 0 10H6l9 7"/>',
            conversion: '<path d="M3 3v18h18M7 15l5-5 4 3 5-7M16 6h5v5"/>',
            metal: '<path d="M6 3h12l4 6-10 12L2 9l4-6Z"/><path d="M2 9h20M12 21 8 9l3-6M12 21l4-12-3-6"/>',
        };
        return `<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name] || paths.conversion}</svg>`;
    }
    card({ label, value, note, icon, doc, tone = "blue", tip = "" }) {
        return `<button type="button" class="crmd-kpi crmd-${tone}" data-doc="${this.esc(doc)}" title="${this.esc(tip || __("Open related CRM report"))}">
            <span class="crmd-kpi-top"><span class="crmd-icon">${this.icon(icon)}</span><span class="crmd-arrow" aria-hidden="true">↗</span></span>
            <span class="crmd-kpi-label">${this.esc(label)}</span>
            <strong class="crmd-kpi-value">${this.esc(value)}</strong>
            <span class="crmd-kpi-note">${this.esc(note)}</span>
        </button>`;
    }
    conversion(label, value, matched, total, description) {
        return `<div class="crmd-conversion" title="${this.esc(description)}">
            <div class="crmd-conversion-head"><span>${this.esc(label)}</span><strong>${this.pct(value)}</strong></div>
            <div class="crmd-progress" role="progressbar" aria-label="${this.esc(label)}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${this.width(value)}"><span style="width:${this.width(value)}%"></span></div>
            <div class="crmd-sub">${this.count(matched)} ${this.esc(__("matched"))} / ${this.count(total)} ${this.esc(__("total"))}</div>
        </div>`;
    }
    status_card(label, values, tone) {
        return `<button type="button" class="crmd-status crmd-${tone}" data-doc="POS" title="${this.esc(this.full_money(values[1]))}">
            <span class="crmd-status-label"><i></i>${this.esc(label)}</span>
            <strong>${this.count(values[0])}</strong>
            <span class="crmd-sub">${this.esc(this.money(values[1]))}</span>
        </button>`;
    }
    heading(index, title, right = "") {
        return `<div class="crmd-section-head"><div><span class="crmd-section-no">${index}</span><h3>${this.esc(title)}</h3></div>${right}</div>`;
    }

    render(d) {
        this.data = d;
        const k = d.kpi, t = d.totals || {};
        const submitted = this.status(k.submitted), draft = this.status(k.draft), cancelled = this.status(k.cancelled);
        const all = k.all_bills == null ? this.num(submitted[0]) + this.num(draft[0]) + this.num(cancelled[0]) : this.num(k.all_bills);
        const gold = k.gold || { pos: 0, revenue: 0, net: 0 }, silver = k.silver || { pos: 0, revenue: 0, net: 0 };
        const cards = [
            { label: __("Total Leads"), value: this.count(k.leads), note: __("Unique Lead IDs"), icon: "leads", doc: "Lead" },
            { label: __("Total Opportunities"), value: this.count(k.opps), note: `${this.pct(k.lead_to_opp)} ${__("Lead to Opportunity")}`, icon: "opps", doc: "Opportunity" },
            { label: __("Unique POS Sales"), value: this.count(k.pos), note: `${this.count(submitted[0])} ${__("Submitted")} · ${this.count(draft[0])} ${__("Draft")}`, icon: "pos", doc: "POS", tip: __("Non-cancelled unique POS bills") },
            { label: __("Total Revenue (with GST)"), value: this.money(k.revenue), note: `${__("Net Revenue")}: ${this.money(k.net_revenue)}`, icon: "revenue", doc: "Calculation Data", tone: "green", tip: `${__("Total Revenue")}: ${this.full_money(k.revenue)} | ${__("Net Revenue")}: ${this.full_money(k.net_revenue)}` },
            { label: __("Lead-to-POS Conversion"), value: this.pct(k.lead_to_pos), note: `${this.count(k.lead_to_pos_count)} ${__("Converted Leads")}`, icon: "conversion", doc: "Calculation Data" },
            { label: __("Gold Revenue"), value: this.money(gold.revenue), note: `${this.count(gold.pos)} ${__("Bills")} · ${__("Net")} ${this.money(gold.net)}`, icon: "metal", doc: "POS", tone: "amber", tip: `${__("Gold Revenue")}: ${this.full_money(gold.revenue)}` },
            { label: __("Silver Revenue"), value: this.money(silver.revenue), note: `${this.count(silver.pos)} ${__("Bills")} · ${__("Net")} ${this.money(silver.net)}`, icon: "metal", doc: "POS", tone: "silver", tip: `${__("Silver Revenue")}: ${this.full_money(silver.revenue)}` },
        ];
        const dates = this.loadedDates || { from_date: this.from.get_value(), to_date: this.to.get_value() };
        const period = [dates.from_date, dates.to_date].map(x => frappe.datetime.str_to_user(x)).join(" – ");
        this.$body.html(`
            <header class="crmd-banner">
                <div><div class="crmd-eyebrow">${this.esc(__("CRM / EXECUTIVE REPORT"))}</div>
                    <h2>${this.esc(__("Lead, Opportunity & POS Funnel"))}</h2>
                    <p>${this.esc(__("Funnel conversion, sales performance & channel revenue attribution"))}</p>
                </div>
                <div class="crmd-banner-actions">
                    <span class="crmd-period">${this.esc(period)}</span>
                    <button type="button" class="crmd-view-report" data-doc="Lead">${this.esc(__("View CRM Report"))}</button>
                </div>
            </header>
            <div class="crmd-kpis">${cards.map(c => this.card(c)).join("")}</div>
            <section class="crmd-section">
                ${this.heading("01", __("Funnel Conversion & Data Structure"))}
                <div class="crmd-section-body">
                    <div class="crmd-conversions">
                        ${this.conversion(__("Lead to Opportunity"), k.lead_to_opp, k.lead_to_opp_count, k.leads, __("Matched using Lead ID or phone number"))}
                        ${this.conversion(__("Opportunity to POS"), k.opp_to_pos, k.opp_to_pos_count, k.opps, __("Matched using opportunity, customer, phone or name"))}
                        ${this.conversion(__("Lead to POS"), k.lead_to_pos, k.lead_to_pos_count, k.leads, __("Direct or indirect matched leads"))}
                    </div>
                    <div class="crmd-overview">
                        <div class="crmd-panel">
                            <div class="crmd-panel-head"><div><h4>${this.esc(__("Funnel Stage Volume"))}</h4><p>${this.esc(__("Unique records by stage"))}</p></div><span class="crmd-legend"><i></i>${this.esc(__("Record Count"))}</span></div>
                            <div class="crmd-volume">${this.volume_chart(k)}</div>
                        </div>
                        <div class="crmd-panel">
                            <div class="crmd-panel-head"><div><h4>${this.esc(__("POS Document Status"))}</h4><p>${this.count(all)} ${this.esc(__("Unique Bills · All Statuses"))}</p></div></div>
                            <div class="crmd-status-grid">
                                ${this.status_card(__("Submitted"), submitted, "green")}
                                ${this.status_card(__("Draft"), draft, "amber")}
                                ${this.status_card(__("Cancelled"), cancelled, "red")}
                                <div class="crmd-status crmd-blue"><span class="crmd-status-label"><i></i>${this.esc(__("Total SKU Rows"))}</span><strong>${this.count(k.sku_rows)}</strong><span class="crmd-sub">${this.esc(__("Item-level records"))}</span></div>
                            </div>
                            <div class="crmd-stack" aria-label="${this.esc(__("POS document status distribution"))}">
                                ${[[submitted, "green", __("Submitted")], [draft, "amber", __("Draft")], [cancelled, "red", __("Cancelled")]].map(([v,c,l]) => `<span class="crmd-stack-${c}" style="width:${all ? this.width(this.num(v[0])*100/all) : 0}%" title="${this.esc(l)}: ${this.count(v[0])}"></span>`).join("")}
                            </div>
                        </div>
                    </div>
                    <div class="crmd-footnote">${this.esc(__("Revenue includes submitted and draft POS bills, excludes cancelled bills, and counts each unique bill only once."))}</div>
                </div>
            </section>
            <section class="crmd-section">
                ${this.heading("02", __("Revenue Breakdown by Source"), `<button type="button" class="crmd-outline" data-doc="Calculation Data">${this.esc(__("View Calculation Data"))} ↗</button>`)}
                <div class="crmd-section-body">
                    <div class="crmd-table-toolbar"><span>${this.count((d.sources || []).length)} ${this.esc(__("Source Channels"))}</span><button type="button" class="crmd-outline crmd-reset-sort">${this.esc(__("Reset Sort"))}</button></div>
                    <div class="crmd-table-wrap"><table class="crmd-table"><thead></thead><tbody></tbody><tfoot></tfoot></table></div>
                    <div class="crmd-footnote">${this.esc(__("POS / Opp is a bill-count to opportunity-count ratio, not a matched conversion rate. Source attribution is based on the existing API."))}</div>
                </div>
            </section>
            <section class="crmd-section">
                ${this.heading("03", __("Revenue by Source Channel"))}
                <div class="crmd-section-body">
                    <div class="crmd-panel crmd-source-panel">
                        <div class="crmd-panel-head crmd-source-head"><div><h4 class="crmd-metric-title"></h4><p>${this.esc(__("Compare performance across all source channels"))}</p></div>
                            <label class="crmd-select-label">${this.esc(__("Metric"))}<select class="crmd-metric" aria-label="${this.esc(__("Select chart metric"))}">${this.metrics.map(([key,label]) => `<option value="${key}" ${key === this.metric ? "selected" : ""}>${this.esc(__(label))}</option>`).join("")}</select></label>
                        </div>
                        <div class="crmd-source-chart"></div>
                    </div>
                </div>
            </section>
        `);
        this.render_table();
        this.render_source_chart();
    }

    volume_chart(k) {
        const stages = [[__("Total Leads"), k.leads, "Lead"], [__("Total Opportunities"), k.opps, "Opportunity"], [__("Unique POS Sales"), k.pos, "POS"]];
        const max = Math.max(1, ...stages.map(s => this.num(s[1])));
        const raw = max / 4, power = Math.pow(10, Math.floor(Math.log10(raw)));
        const step = Math.max(1, [1, 2, 2.5, 5, 10].map(x => x * power).find(x => x >= raw) || power * 10);
        const ceiling = step * 4;
        return `<div class="crmd-volume-axis" aria-hidden="true">${[4,3,2,1,0].map(i => `<span>${this.count(i*step)}</span>`).join("")}</div>
            <div class="crmd-volume-main"><div class="crmd-volume-plot"><div class="crmd-gridlines" aria-hidden="true">${[0,25,50,75,100].map(x => `<i style="bottom:${x}%"></i>`).join("")}</div>
            ${stages.map(([label,value,doc]) => `<button type="button" class="crmd-volume-column" data-doc="${doc}" title="${this.esc(label)}: ${this.count(value)}" aria-label="${this.esc(label)}: ${this.count(value)}"><span class="crmd-volume-bar" style="height:${this.width(this.num(value)*100/ceiling)}%"><b>${this.count(value)}</b></span></button>`).join("")}
            </div><div class="crmd-volume-labels">${stages.map(([label]) => `<span>${this.esc(label)}</span>`).join("")}</div></div>`;
    }

    render_table() {
        if (!this.data) return;
        const rows = [...(this.data.sources || [])], t = this.data.totals || {};
        const { key, direction } = this.sort;
        if (key) rows.sort((a,b) => direction * (key === "source" ? String(a.source || "").localeCompare(String(b.source || "")) : this.num(a[key]) - this.num(b[key])));
        const $table = this.$body.find(".crmd-table");
        $table.find("thead").html(`<tr>${this.columns.map(([field,label]) => `<th scope="col" aria-sort="${key === field ? (direction === 1 ? "ascending" : "descending") : "none"}"><button type="button" data-sort="${field}">${this.esc(__(label))}<span class="crmd-sort-icon" aria-hidden="true">${key === field ? (direction === 1 ? "↑" : "↓") : "↕"}</span></button></th>`).join("")}</tr>`);
        $table.find("tbody").html(rows.length ? rows.map(s => `<tr>${this.columns.map(([field]) => {
            const text = this.esc(this.format(field, s[field]));
            if (field === "share") return `<td><div class="crmd-share"><span>${text}</span><span class="crmd-share-track"><i style="width:${this.width(s.share)}%"></i></span></div></td>`;
            return `<td class="${field === "source" ? "crmd-source-name" : field === "revenue" ? "crmd-revenue-cell" : ""}">${text}</td>`;
        }).join("")}</tr>`).join("") : `<tr><td colspan="9" class="crmd-empty">${this.esc(__("No source records"))}</td></tr>`);
        $table.find("tfoot").html(`<tr>${this.columns.map(([field]) => `<td>${this.esc(field === "source" ? __("Total") : this.format(field, field === "share" ? (this.num(t.revenue) !== 0 ? 100 : 0) : t[field]))}</td>`).join("")}</tr>`);
    }

    render_source_chart() {
        if (!this.data) return;
        const metric = this.metric, match = this.metrics.find(m => m[0] === metric);
        const rows = [...(this.data.sources || [])].sort((a,b) => this.num(b[metric]) - this.num(a[metric]));
        this.$body.find(".crmd-metric-title").text(__(match ? match[1] : "Revenue (with GST)"));
        const vals = rows.map(r => this.num(r[metric]));
        const max = Math.max(0, ...vals), min = Math.min(0, ...vals), span = max - min || 1;
        const zero = -min * 100 / span;
        this.$body.find(".crmd-source-chart").html(rows.length ? rows.map(r => {
            const v = this.num(r[metric]), length = this.width(Math.abs(v)*100/span), left = v < 0 ? zero-length : zero;
            return `<div class="crmd-source-row" title="${this.esc(r.source)}: ${this.esc(this.format(metric,v))}">
                <span class="crmd-source-label">${this.esc(r.source)}</span>
                <div class="crmd-source-track" aria-hidden="true"><i class="crmd-zero" style="left:${zero}%"></i><span class="${v < 0 ? "crmd-negative" : ""}" style="left:${left}%;width:${length}%"></span></div>
                <strong>${this.esc(this.format(metric,v,true))}</strong></div>`;
        }).join("") + (vals.every(v => v === 0) ? `<div class="crmd-chart-empty">${this.esc(__("No values for the selected metric in this date range."))}</div>` : "") : `<div class="crmd-chart-empty">${this.esc(__("No source records in this date range."))}</div>`);
    }

    bind_events() {
        this.$body.on("click", "[data-doc]", e => this.open_report($(e.currentTarget).attr("data-doc")));
        this.$body.on("click", "[data-sort]", e => {
            const key = $(e.currentTarget).attr("data-sort");
            if (!this.columns.some(c => c[0] === key)) return;
            this.sort = { key, direction: this.sort.key === key ? -this.sort.direction : key === "source" ? 1 : -1 };
            this.render_table();
            this.$body.find(`[data-sort="${key}"]`).trigger("focus");
        });
        this.$body.on("click", ".crmd-reset-sort", () => { this.sort = { key: null, direction: 1 }; this.render_table(); });
        this.$body.on("change", ".crmd-metric", e => {
            const value = e.currentTarget.value;
            if (this.metrics.some(m => m[0] === value)) { this.metric = value; this.render_source_chart(); }
        });
    }

    add_style() {
        if (document.getElementById("crmd-exec-style")) return;
        $( `<style id="crmd-exec-style">
        .crmd-exec { --navy:#365781; --navy-dark:#244365; --blue:#365781; --green:#18734f; --amber:#a66b16; --red:#b43b46; --bg:#f4f7fb; --surface:#fff; --soft:#f2f5fa; --line:#dce4ef; --text:#24364b; --muted:#65758a; --head:#e1eafa; --track:#e9eef5; font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; font-size:13px; color:var(--text); background:var(--bg); padding:18px; border-radius:10px; margin:8px 0 30px; font-variant-numeric:tabular-nums; }
        [data-theme="dark"] .crmd-exec { --navy:#365781; --navy-dark:#253f60; --blue:#a9c9f5; --green:#7ad8ac; --amber:#f0c275; --red:#ff9ca5; --bg:#141b26; --surface:#1b2533; --soft:#202d40; --line:#35445a; --text:#e7eef9; --muted:#a8b8cc; --head:#283c58; --track:#34445b; }
        .crmd-exec *, .crmd-exec *::before,.crmd-exec *::after { box-sizing:border-box; }
        .crmd-exec h2,.crmd-exec h3,.crmd-exec h4,.crmd-exec p { margin:0; }
        .crmd-exec button,.crmd-exec select { font:inherit; }
        .crmd-exec button { cursor:pointer; }
        .crmd-exec button:focus-visible,.crmd-exec select:focus-visible { outline:3px solid #6a9cdb; outline-offset:2px; }
        .crmd-banner { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:14px; padding:22px 24px; border-radius:8px; background:linear-gradient(110deg,#29486f,#416792); color:#fff; }
        .crmd-eyebrow { color:#d2e1f3; letter-spacing:1.6px; font-size:10px; font-weight:700; margin-bottom:7px; }
        .crmd-banner h2 { color:#fff; font-size:clamp(19px,2vw,27px); font-weight:700; letter-spacing:-.45px; line-height:1.25; }
        .crmd-banner p { color:#e0e9f6; font-size:12px; margin-top:7px; }
        .crmd-banner-actions { display:flex; flex-wrap:wrap; align-items:center; justify-content:flex-end; gap:10px; }
        .crmd-exec .crmd-view-report { background:#f3f4f6; color:#273447; border:1px solid #e5e7eb; border-radius:6px; padding:8px 13px; font-size:12px; font-weight:600; white-space:nowrap; transition:background .15s; }
        .crmd-exec .crmd-view-report:hover { background:#e2e8f0; }
        .crmd-period { padding:8px 12px; border:1px solid #ffffff45; border-radius:6px; font-size:12px; font-weight:500; white-space:nowrap; }
        .crmd-kpis { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin:16px 0 20px; }
        .crmd-kpi { --accent:var(--blue); display:flex; flex-direction:column; text-align:left; min-width:0; gap:6px; border:1px solid var(--line); border-top:3px solid var(--accent); border-radius:8px; padding:14px; background:var(--surface); color:var(--text); box-shadow:0 2px 5px #162e4c08; transition:transform .15s,box-shadow .15s,border-color .15s; }
        .crmd-kpi:hover { transform:translateY(-3px); border-color:var(--accent); box-shadow:0 6px 18px #152b4b16; }
        .crmd-green { --accent:var(--green); }.crmd-amber { --accent:var(--amber); }.crmd-red { --accent:var(--red); }.crmd-blue { --accent:var(--blue); }
        .crmd-silver { --accent:#6b7a8d; }
        [data-theme="dark"] .crmd-silver { --accent:#c3cedc; }
        .crmd-kpi-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:5px; }
        .crmd-icon { display:grid; place-items:center; background:var(--soft); color:var(--accent); width:38px; height:38px; border-radius:8px; }
        .crmd-arrow { color:var(--muted); font-size:17px; }
        .crmd-kpi-label { font-weight:600; font-size:12px; line-height:1.4; min-height:34px; }
        .crmd-kpi-value { font-size:clamp(21px,2.25vw,31px); letter-spacing:-.8px; font-weight:750; line-height:1.2; color:var(--accent); overflow-wrap:anywhere; }
        .crmd-kpi-note,.crmd-sub { color:var(--muted); font-size:11px; line-height:1.5; }
        .crmd-kpi-note { margin-top:auto; }
        .crmd-section { border:1px solid var(--line); border-radius:8px; background:var(--surface); margin:0 0 17px; overflow:hidden; }
        .crmd-section-head { background:var(--head); border-bottom:2px solid var(--navy); display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; padding:11px 16px; }
        .crmd-section-head>div { display:flex; gap:9px; align-items:center; }
        .crmd-section-no { background:var(--navy); color:#fff; border-radius:4px; padding:3px 6px; font-size:10px; font-weight:700; }
        .crmd-section-head h3 { color:var(--blue); font-size:13px; font-weight:750; text-transform:uppercase; letter-spacing:.45px; }
        .crmd-section-body { padding:16px; }
        .crmd-conversions { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; margin-bottom:16px; }
        .crmd-conversion { border:1px solid var(--line); background:var(--soft); border-radius:7px; padding:13px; min-width:0; }
        .crmd-conversion-head { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:12px; }
        .crmd-conversion-head span { font-size:12px; font-weight:600; }.crmd-conversion-head strong { color:var(--blue); font-size:22px; letter-spacing:-.5px; }
        .crmd-progress { height:7px; border-radius:10px; background:var(--track); overflow:hidden; margin-bottom:9px; }.crmd-progress span { display:block; height:100%; border-radius:10px; background:#4d78aa; }
        .crmd-overview { display:grid; grid-template-columns:minmax(0,1.2fr) minmax(0,1fr); gap:14px; }
        .crmd-panel { border:1px solid var(--line); background:var(--surface); border-radius:7px; padding:16px; min-width:0; }
        .crmd-panel-head { display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap; margin-bottom:20px; }
        .crmd-panel-head h4 { font-size:14px; font-weight:700; color:var(--text); }.crmd-panel-head p { margin-top:5px; font-size:11px; color:var(--muted); }
        .crmd-legend { display:inline-flex; align-items:center; gap:5px; color:var(--muted); font-size:10px; white-space:nowrap; }.crmd-legend i { width:8px; height:8px; border-radius:2px; background:#365781; }
        .crmd-volume { display:grid; grid-template-columns:42px minmax(0,1fr); padding-top:20px; }
        .crmd-volume-axis { height:165px; display:flex; flex-direction:column; justify-content:space-between; text-align:right; padding-right:8px; font-size:10px; color:var(--muted); transform:translateY(-5px); }
        .crmd-volume-plot { height:165px; display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); position:relative; align-items:end; }
        .crmd-gridlines { position:absolute; inset:0; pointer-events:none; }.crmd-gridlines i { position:absolute; left:0; right:0; border-top:1px solid var(--line); }
        .crmd-volume-column { display:flex; justify-content:center; align-items:flex-end; position:relative; z-index:1; height:100%; width:100%; background:none; border:0; padding:0; color:var(--text); }
        .crmd-volume-bar { position:relative; width:52%; max-width:76px; background:#365781; border-radius:4px 4px 0 0; transition:background .15s; }.crmd-volume-column:hover .crmd-volume-bar { background:#648bc0; }.crmd-volume-bar b { position:absolute; bottom:100%; left:50%; transform:translate(-50%,-5px); font-size:12px; color:var(--text); white-space:nowrap; }
        .crmd-volume-labels { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); text-align:center; gap:4px; padding-top:10px; font-size:10px; font-weight:600; color:var(--muted); }
        .crmd-status-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }
        .crmd-status { display:flex; flex-direction:column; align-items:flex-start; gap:5px; padding:12px; background:var(--soft); border:1px solid var(--line); border-radius:6px; color:var(--text); text-align:left; min-width:0; }
        button.crmd-status:hover { border-color:var(--accent); }.crmd-status-label { display:flex; align-items:center; gap:6px; font-size:11px; font-weight:600; }.crmd-status-label i { width:7px; height:7px; border-radius:50%; background:var(--accent); flex:none; }.crmd-status strong { color:var(--accent); font-size:25px; line-height:1.2; }
        .crmd-stack { display:flex; overflow:hidden; height:7px; border-radius:20px; background:var(--track); margin-top:14px; }.crmd-stack-green { background:#25966c; }.crmd-stack-amber { background:#dba53f; }.crmd-stack-red { background:#ce6670; }
        .crmd-footnote { color:var(--muted); font-size:11px; line-height:1.55; margin-top:12px; }
        .crmd-outline { border:1px solid var(--line); background:var(--surface); color:var(--blue); border-radius:5px; font-size:11px!important; font-weight:600!important; padding:6px 9px; }.crmd-outline:hover { border-color:var(--blue); }
        .crmd-table-toolbar { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:10px; color:var(--muted); font-size:11px; }
        .crmd-table-wrap { overflow:auto; border:1px solid var(--line); border-radius:6px; }
        .crmd-table { border-collapse:collapse; width:100%; min-width:1050px; font-size:12px; }
        .crmd-table th { background:#365781; color:#fff; padding:0; text-align:right; vertical-align:middle; }.crmd-table th button { width:100%; display:flex; align-items:center; justify-content:flex-end; gap:6px; text-align:right; padding:11px 10px; border:0; background:transparent; color:#fff; font-size:11px; font-weight:600; line-height:1.4; }.crmd-table th button:hover { background:#ffffff18; }.crmd-table th button:focus-visible { outline-offset:-3px; }.crmd-sort-icon { opacity:.65; font-size:12px; }
        .crmd-table td { text-align:right; border-bottom:1px solid var(--line); padding:11px 10px; white-space:nowrap; }.crmd-table th:first-child button { justify-content:flex-start; text-align:left; }.crmd-table td:first-child { text-align:left; white-space:normal; min-width:175px; }.crmd-source-name { font-weight:600; }.crmd-revenue-cell { font-weight:650; color:var(--green); }
        .crmd-table tbody tr:nth-child(even) { background:var(--soft); }.crmd-table tbody tr:hover { background:var(--head); }.crmd-table tfoot td { border-top:2px solid var(--navy); border-bottom:0; background:var(--head); font-weight:750; color:var(--text); }.crmd-empty { text-align:center!important; color:var(--muted); }
        .crmd-share { display:flex; align-items:flex-end; flex-direction:column; gap:4px; }.crmd-share-track { display:block; width:52px; height:4px; background:var(--track); border-radius:4px; overflow:hidden; }.crmd-share-track i { display:block; height:100%; background:#648bc0; }
        .crmd-select-label { display:flex; align-items:center; gap:8px; color:var(--muted); font-size:11px; }.crmd-metric { background:var(--surface); color:var(--text); border:1px solid var(--line); border-radius:5px; padding:7px 9px; max-width:100%; }
        .crmd-source-chart { display:grid; gap:13px; }.crmd-source-row { display:grid; grid-template-columns:minmax(135px,245px) minmax(40px,1fr) minmax(70px,105px); gap:12px; align-items:center; padding:4px 0; }.crmd-source-row:hover { background:var(--soft); }.crmd-source-label { color:var(--text); font-size:12px; font-weight:500; overflow-wrap:anywhere; }.crmd-source-row strong { text-align:right; color:var(--text); font-size:12px; white-space:nowrap; }.crmd-source-track { height:18px; border-radius:3px; background:var(--track); position:relative; }.crmd-source-track>span { position:absolute; height:100%; border-radius:3px; background:#365781; }.crmd-source-track>span.crmd-negative { background:#c6656b; }.crmd-zero { position:absolute; top:0; bottom:0; border-left:1px solid var(--muted); opacity:.35; }.crmd-chart-empty { color:var(--muted); text-align:center; padding:12px; font-size:12px; }
        .crmd-message { display:flex; align-items:center; justify-content:center; gap:10px; min-height:140px; background:var(--surface); border:1px solid var(--line); border-radius:8px; color:var(--muted); }.crmd-error { color:var(--red); }.crmd-spinner { display:block; width:19px; height:19px; border:2px solid var(--line); border-top-color:var(--blue); border-radius:50%; animation:crmd-spin .7s linear infinite; }@keyframes crmd-spin { to { transform:rotate(360deg); } }
        @media(min-width:1500px) { .crmd-kpis { grid-template-columns:repeat(7,minmax(0,1fr)); } }
        @media(max-width:1200px) { .crmd-kpis { grid-template-columns:repeat(3,minmax(0,1fr)); }.crmd-kpi-label { min-height:0; } }
        @media(max-width:850px) { .crmd-overview { grid-template-columns:1fr; }.crmd-conversions { grid-template-columns:1fr; }.crmd-exec { padding:10px; }.crmd-section-body { padding:12px; } }
        @media(max-width:560px) { .crmd-kpis { grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }.crmd-kpi { padding:11px; }.crmd-banner { padding:16px; }.crmd-kpi:last-child { grid-column:1/-1; }.crmd-source-row { grid-template-columns:minmax(0,1fr) auto; gap:5px; }.crmd-source-track { grid-row:2; grid-column:1/-1; }.crmd-source-row strong { grid-row:1; grid-column:2; }.crmd-panel { padding:12px; }.crmd-status-grid { gap:7px; }.crmd-section-head { padding:10px; } }
        @media(prefers-reduced-motion:reduce) { .crmd-exec *, .crmd-exec *::before,.crmd-exec *::after { transition:none!important; animation:none!important; } }
        </style>`).appendTo("head");
    }
}