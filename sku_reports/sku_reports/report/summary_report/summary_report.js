// Copyright (c) 2026, Sukku and contributors
// For license information, please see license.txt

frappe.query_reports["Summary Report"] = {
  filters: [
    { fieldname: "from_date", label: __("From Date"), fieldtype: "Date",
      default: frappe.datetime.month_start(), reqd: 1 },
    { fieldname: "to_date", label: __("To Date"), fieldtype: "Date",
      default: frappe.datetime.get_today(), reqd: 1 },
    { fieldname: "lead", label: __("Lead"), fieldtype: "Link", options: "Lead" },
    { fieldname: "opportunity", label: __("Opportunity"), fieldtype: "Link", options: "Opportunity" },
    { fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
  ],

  onload(report) {
    $(report.page.wrapper)
      .off("click.summary")
      .on("click.summary", "a.summary-link", function (e) {
        if (e.ctrlKey || e.metaKey) return; // let the browser open a new tab
        e.preventDefault();
        const doctype = $(this).attr("data-doctype");
        const filters = JSON.parse(decodeURIComponent($(this).attr("data-filters")));
        frappe.route_options = filters;
        frappe.set_route("List", doctype);
      });
  },

  formatter(value, row, column, data, default_formatter) {
    value = default_formatter(value, row, column, data);
    if (column.fieldname === "value" && data && data.route_doctype) {
      const filters = data.route_filters || {};
      const query = Object.entries(filters)
        .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(JSON.stringify(v))}`)
        .join("&");
      return `<a class="summary-link"
                 href="/app/${frappe.router.slug(data.route_doctype)}?${query}"
                 data-doctype="${data.route_doctype}"
                 data-filters="${encodeURIComponent(JSON.stringify(filters))}"
                 style="font-weight:600">${value}</a>`;
    }
    return value;
  },
};