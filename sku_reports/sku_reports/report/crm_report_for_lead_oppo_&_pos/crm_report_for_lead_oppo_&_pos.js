// // CRM Report For LEAD OPPO & POS - Lead / Opportunity / POS in one report

// frappe.query_reports["CRM Report For LEAD OPPO & POS"] = {
// 	filters: [
// 		{
// 			fieldname: "from_date",
// 			label: __("From Date"),
// 			fieldtype: "Date",
// 			default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
// 			reqd: 1,
// 		},
// 		{
// 			fieldname: "to_date",
// 			label: __("To Date"),
// 			fieldtype: "Date",
// 			default: frappe.datetime.get_today(),
// 			reqd: 1,
// 		},
// 		{
// 			fieldname: "document_type",
// 			label: __("Document Type"),
// 			fieldtype: "Select",
// 			options: ["Lead", "Opportunity", "POS"].join("\n"),
// 			default: "Lead",
// 			reqd: 1,
// 		},
// 	],
// };



// CRM Report For LEAD OPPO & POS - Lead / Opportunity / POS / Calculation Data in one report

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
			options: ["Lead", "Opportunity", "POS", "Calculation Data"].join("\n"),
			default: "Lead",
			reqd: 1,
		},
	],

	// Section headings and the Total row in Calculation Data are shown in bold
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (data && data.bold) {
			value = `<b>${value}</b>`;
		}
		return value;
	},
};