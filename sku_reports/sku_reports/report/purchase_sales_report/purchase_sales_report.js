// const PSR_METHOD =
//     "sku_reports.sku_reports.report.purchase_sales_report.purchase_sales_report.get_report_options";

// frappe.query_reports["Purchase Sales Report"] = {
//     filters: [
//         {
//             fieldname: "from_date",
//             label: __("From Date"),
//             fieldtype: "Date",
//             default: frappe.datetime.month_start(),
//             reqd: 1
//         },
//         {
//             fieldname: "to_date",
//             label: __("To Date"),
//             fieldtype: "Date",
//             default: frappe.datetime.get_today(),
//             reqd: 1
//         },
//         {
//             fieldname: "metal",
//             label: __("Metal"),
//             fieldtype: "Link",
//             options: "Metal Master",
//             default: "Gold",
//             reqd: 1
//         },
//         {
//             fieldname: "report_for",
//             label: __("Report For"),
//             fieldtype: "Select",
//             options: "Purchase\nTotal Sale",
//             default: "Purchase",
//             reqd: 1
//         }
//     ],

//     onload: function (report) {
//         // Load Purchase, Total Sale + all branches (Jayanagar, Lavelle Road, Arnav Studio...)
//         frappe.call({
//             method: PSR_METHOD,
//             callback: function (r) {
//                 if (!r.message) return;
//                 const f = report.get_filter("report_for");
//                 f.df.options = r.message.join("\n");
//                 f.refresh();
//                 f.set_input(f.get_value() || "Purchase");
//             }
//         });
//     }
// };


const PSR_METHOD =
    "sku_reports.sku_reports.report.purchase_sales_report.purchase_sales_report.get_report_options";

frappe.query_reports["Purchase Sales Report"] = {
    filters: [
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
            default: frappe.datetime.month_start(),
            reqd: 1
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
            default: frappe.datetime.get_today(),
            reqd: 1
        },
        {
            fieldname: "metal",
            label: __("Metal"),
            fieldtype: "Link",
            options: "Metal Master",
            default: "Gold",
            reqd: 1
        },
        {
            fieldname: "report_for",
            label: __("Report For"),
            fieldtype: "Select",
            options: "Purchase\nTotal Sale",
            default: "Purchase",
            reqd: 1
        }
    ],

    formatter: function (value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);
        if (column.fieldname === "percent" && data && data.percent != null) {
            value = value.replace(/(\d[\d,]*\.?\d*)/, "$1%");
        }
        return value;
    },

    onload: function (report) {
        // Load Purchase, Total Sale + all branches (Jayanagar, Lavelle Road, Arnav Studio...)
        frappe.call({
            method: PSR_METHOD,
            callback: function (r) {
                if (!r.message) return;
                const f = report.get_filter("report_for");
                f.df.options = r.message.join("\n");
                f.refresh();
                f.set_input(f.get_value() || "Purchase");
            }
        });
    }
};