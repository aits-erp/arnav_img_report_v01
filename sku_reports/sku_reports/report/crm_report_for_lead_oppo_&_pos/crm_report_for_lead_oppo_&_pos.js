// CRM Report For LEAD OPPO & POS - Lead / Opportunity / POS in one report

frappe.query_reports["CRM Report For LEAD OPPO & POS"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
			reqd: 1,
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
			reqd: 1,
		},
		{
			fieldname: "document_type",
			label: __("Document Type"),
			fieldtype: "Select",
			options: ["Lead", "Opportunity", "POS"].join("\n"),
			default: "Lead",
			reqd: 1,
		},
	],
};