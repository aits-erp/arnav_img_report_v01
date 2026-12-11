frappe.pages["crm-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Lead, Opportunity & POS Funnel"),
		single_column: true,
	});
	new CRMDashboard(page, wrapper);
};

class CRMDashboard {
	constructor(page, wrapper) {
		this.page = page;
		this.report = "CRM Report For LEAD OPPO & POS";
		const app = (frappe.boot.module_app || {})["sku_reports"] || "sku_reports";
		this.method = `${app}.sku_reports.page.crm_dashboard.crm_dashboard.get_dashboard_data`;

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
		page.set_secondary_action(__("View CRM Report"), () => this.open_report("Lead"));

		this.$body = $(`<div class="crmd"></div>`).appendTo(page.main);
		this.add_style();
		this.refresh();
	}

	refresh() {
		const from_date = this.from.get_value(), to_date = this.to.get_value();
		if (!from_date || !to_date) return;
		this.$body.html(`<p class="crmd-muted">${__("Loading…")}</p>`);
		frappe.call({
			method: this.method,
			args: { from_date, to_date },
			callback: (r) => r.message && this.render(r.message),
			error: () => this.$body.html(`<p class="crmd-muted">${__("Could not load the dashboard. Check the error log.")}</p>`),
		});
	}

	open_report(document_type) {
		frappe.set_route("query-report", this.report, {
			from_date: this.from.get_value(),
			to_date: this.to.get_value(),
			document_type,
		});
	}

	money(v) {
		v = flt(v);
		if (v >= 1e7) return "₹" + (v / 1e7).toFixed(2) + " Cr";
		if (v >= 1e5) return "₹" + (v / 1e5).toFixed(2) + " L";
		return "₹" + Math.round(v).toLocaleString("en-IN");
	}

	render(d) {
		const k = d.kpi, n = (x) => flt(x).toLocaleString("en-IN");
		const stage = (label, value, note, width, doc) => `
			<div class="crmd-stage" role="button" tabindex="0" data-doc="${doc}"
				title="${__("Open {0} in CRM Report", [label])}" style="width:${width}%">
				<span class="crmd-stage-value">${n(value)}</span>
				<span class="crmd-stage-label">${label}</span>
				<span class="crmd-stage-note">${note}</span>
			</div>`;
		const step = (pct, txt) => `<div class="crmd-step">↓ ${pct}% <span>${txt}</span></div>`;
		const max = Math.max(k.leads, k.opps, k.pos, 1), w = (v) => Math.max(28, (v * 100) / max);

		const rows = d.sources.map((s) => `
			<tr><td>${s.source}</td><td>${n(s.leads)}</td><td>${n(s.opps)}</td><td>${n(s.pos)}</td>
			<td>${this.money(s.revenue)}</td><td>${this.money(s.net)}</td><td>${this.money(s.aov)}</td>
			<td>${s.share.toFixed(2)}%</td><td>${s.pos_opp.toFixed(2)}%</td></tr>`).join("");
		const t = d.totals;

		this.$body.html(`
			<section class="crmd-top">
				<div class="crmd-funnel">
					${stage(__("Leads"), k.leads, __("Unique lead IDs"), w(k.leads), "Lead")}
					${step(k.lead_to_opp, __("{0} leads became opportunities", [n(k.lead_to_opp_count)]))}
					${stage(__("Opportunities"), k.opps, __("In this date range"), w(k.opps), "Opportunity")}
					${step(k.opp_to_pos, __("{0} opportunities reached POS", [n(k.opp_to_pos_count)]))}
					${stage(__("POS sales"), k.pos, __("{0} submitted, {1} draft", [k.submitted[0], k.draft[0]]), w(k.pos), "POS")}
				</div>
				<div class="crmd-revenue">
					<div class="crmd-big">${this.money(k.revenue)}</div>
					<div>${__("Revenue with GST")}</div>
					<div class="crmd-muted">${__("Net {0}", [this.money(k.net_revenue)])}</div>
					<hr>
					<div class="crmd-big crmd-small">${k.lead_to_pos}%</div>
					<div>${__("Lead to POS")}</div>
					<div class="crmd-muted">${__("{0} leads bought", [n(k.lead_to_pos_count)])}</div>
				</div>
			</section>

			<p class="crmd-muted crmd-status">
				${__("POS bills: {0} submitted ({1}), {2} draft ({3}), {4} cancelled ({5}) across {6} SKU rows. Revenue counts each bill once and leaves out cancelled bills.",
					[k.submitted[0], this.money(k.submitted[1]), k.draft[0], this.money(k.draft[1]), k.cancelled[0], this.money(k.cancelled[1]), n(k.sku_rows)])}
			</p>

			<h4 class="crmd-h">${__("Revenue by source")}</h4>
			<div class="crmd-table-wrap"><table class="crmd-table">
				<thead><tr><th>${__("Source")}</th><th>${__("Leads")}</th><th>${__("Opportunities")}</th><th>${__("POS bills")}</th>
				<th>${__("Revenue (GST)")}</th><th>${__("Net revenue")}</th><th>${__("Average bill")}</th><th>${__("Share")}</th><th>${__("POS / Opp")}</th></tr></thead>
				<tbody>${rows}</tbody>
				<tfoot><tr><td>${__("Total")}</td><td>${n(t.leads)}</td><td>${n(t.opps)}</td><td>${n(t.pos)}</td>
				<td>${this.money(t.revenue)}</td><td>${this.money(t.net)}</td><td>${this.money(t.aov)}</td><td>100.00%</td><td>${t.pos_opp}%</td></tr></tfoot>
			</table></div>

			<div class="crmd-charts">
				<div><h4 class="crmd-h">${__("Funnel volume")}</h4><div class="crmd-chart-funnel"></div></div>
				<div><h4 class="crmd-h">${__("Revenue by source")}</h4><div class="crmd-chart-source"></div></div>
			</div>

			<div class="crmd-notes">
				<div><h4 class="crmd-h">${__("What the numbers show")}</h4><ul>${d.insights.map((x) => `<li>${frappe.utils.escape_html(x)}</li>`).join("")}</ul></div>
				<div><h4 class="crmd-h">${__("Recommended actions")}</h4><ol>${(d.actions.length ? d.actions : [__("No actions for this range.")]).map((x) => `<li>${frappe.utils.escape_html(x)}</li>`).join("")}</ol></div>
			</div>
		`);

		this.$body.find(".crmd-stage")
			.on("click", (e) => this.open_report($(e.currentTarget).data("doc")))
			.on("keydown", (e) => {
				if (e.key === "Enter" || e.key === " ") {
					e.preventDefault();
					this.open_report($(e.currentTarget).data("doc"));
				}
			});

		new frappe.Chart(this.$body.find(".crmd-chart-funnel")[0], {
			type: "bar", height: 260, colors: ["#2f4b7c"],
			data: { labels: [__("Leads"), __("Opportunities"), __("POS sales")], datasets: [{ name: __("Count"), values: [k.leads, k.opps, k.pos] }] },
			valuesOverPoints: 1,
		});
		const sold = d.sources.filter((s) => s.revenue > 0);
		const $src = this.$body.find(".crmd-chart-source");
		if (!sold.length) {
			$src.html(`<p class="crmd-muted">${__("No POS revenue in this date range.")}</p>`);
		} else {
			new frappe.Chart($src[0], {
				type: "bar", height: 260, colors: ["#c9a227"],
				data: { labels: sold.map((s) => s.source), datasets: [{ name: __("Revenue"), values: sold.map((s) => Math.round(s.revenue)) }] },
				tooltipOptions: { formatTooltipY: (v) => this.money(v) },
				axisOptions: { xAxisMode: "tick", xIsSeries: 0 },
			});
		}
	}

	add_style() {
		if (document.getElementById("crmd-style")) return;
		$(`<style id="crmd-style">
			.crmd { --navy:#2f4b7c; --gold:#c9a227; padding:8px 0 40px; color:var(--text-color); }
			.crmd-muted { color:var(--text-muted); font-size:12px; }
			.crmd-top { display:grid; grid-template-columns:minmax(0,3fr) minmax(200px,1fr); gap:24px; align-items:stretch; }
			.crmd-funnel { display:flex; flex-direction:column; align-items:center; }
			.crmd-stage { background:var(--navy); color:#fff; border-radius:6px; padding:14px 18px; display:grid;
				grid-template-columns:auto 1fr; grid-template-rows:auto auto; column-gap:16px; align-items:center; }
			.crmd-stage { cursor:pointer; transition:background .15s; }
			.crmd-stage:hover { background:#24406e; }
			.crmd-stage:focus-visible { outline:3px solid var(--gold); outline-offset:2px; }
			.crmd-stage-value { grid-row:span 2; font-size:28px; font-weight:700; font-variant-numeric:tabular-nums; }
			.crmd-stage-label { font-weight:600; }
			.crmd-stage-note { font-size:12px; opacity:.8; }
			.crmd-step { padding:6px 0; font-weight:600; color:var(--navy); font-variant-numeric:tabular-nums; }
			.crmd-step span { font-weight:400; color:var(--text-muted); margin-left:6px; }
			.crmd-revenue { border-left:4px solid var(--gold); padding:4px 0 4px 18px; }
			.crmd-revenue hr { margin:14px 0; border-color:var(--border-color); }
			.crmd-big { font-size:32px; font-weight:700; color:var(--navy); font-variant-numeric:tabular-nums; }
			.crmd-small { font-size:24px; }
			.crmd-status { margin:16px 0 8px; }
			.crmd-h { margin:28px 0 10px; font-size:15px; font-weight:600; }
			.crmd-table-wrap { overflow-x:auto; border:1px solid var(--border-color); border-radius:6px; }
			.crmd-table { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
			.crmd-table th { background:var(--navy); color:#fff; font-weight:600; padding:8px 10px; text-align:right; white-space:nowrap; }
			.crmd-table td { padding:7px 10px; text-align:right; border-top:1px solid var(--border-color); white-space:nowrap; }
			.crmd-table th:first-child, .crmd-table td:first-child { text-align:left; }
			.crmd-table tfoot td { font-weight:700; border-top:2px solid var(--navy); }
			.crmd-charts, .crmd-notes { display:grid; grid-template-columns:1fr 1fr; gap:24px; }
			.crmd-notes li { margin-bottom:8px; line-height:1.5; max-width:70ch; }
			@media (max-width:900px) {
				.crmd-top, .crmd-charts, .crmd-notes { grid-template-columns:1fr; }
				.crmd-stage { width:100% !important; }
				.crmd-revenue { border-left:none; border-top:4px solid var(--gold); padding:14px 0 0; }
			}
		</style>`).appendTo("head");
	}
}