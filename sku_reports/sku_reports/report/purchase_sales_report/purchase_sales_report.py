# Copyright (c) 2026, Sukku and contributors
# For license information, please see license.txt

# import frappe

import frappe
from frappe import _
from frappe.utils import flt

# ---------------------------------------------------------------
# CHECK THESE NAMES IN SYSTEM CONSOLE (see console script) and
# change them here if they are different in your system.
# ---------------------------------------------------------------
POS_DOCTYPE = "POS"                    # main POS doctype
POS_CHILD_DOCTYPE = "POS Product Details"  # child table "Product Details"
POS_DATE_FIELD = "posting_date"        # date field on POS
POS_BRANCH_FIELD = "branch"            # Branch field on POS (warehouse)
POS_CHILD_SKU_FIELD = "sku"            # SKU field in Product Details row
POS_CHILD_QTY_FIELD = "qty"            # Qty field in Product Details row

SKU_DOCTYPE = "SKU"
SKU_SUPPLIER_FIELD = "supplier"
SKU_METAL_FIELD = "metal"
SKU_VALUE_FIELD = "selling_price"

ITEM_METAL_FIELD = "metal"             # Metal field on Item

PURCHASE = "Purchase"
TOTAL_SALE = "Total Sale"


def execute(filters=None):
    filters = frappe._dict(filters or {})
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"label": _("S.No"), "fieldname": "sno", "fieldtype": "Data", "width": 60},
        {"label": _("Vendor Name"), "fieldname": "vendor", "fieldtype": "Data", "width": 300},
        {"label": _("Qty"), "fieldname": "qty", "fieldtype": "Float", "width": 90},
        {"label": _("Value"), "fieldname": "value", "fieldtype": "Currency", "width": 150},
        {"label": _("%"), "fieldname": "percent", "fieldtype": "Percent", "width": 90},
    ]


def get_data(filters):
    report_for = filters.get("report_for") or PURCHASE

    if report_for == PURCHASE:
        rows = get_purchase_rows(filters)
    elif report_for == TOTAL_SALE:
        rows = get_sale_rows(filters)
    else:
        # any other option = a warehouse / branch name
        rows = get_sale_rows(filters, branch=report_for)

    total_value = sum(flt(r.value) for r in rows)

    data = []
    for i, r in enumerate(rows, start=1):
        data.append({
            "sno": str(i),
            "vendor": r.vendor,
            "qty": flt(r.qty),
            "value": flt(r.value),
            "percent": (flt(r.value) / total_value * 100) if total_value else 0,
        })
    return data


def get_purchase_rows(filters):
    """Purchase Invoice -> Items -> Item.metal"""
    return frappe.db.sql(f"""
        SELECT
            pi.supplier_name AS vendor,
            SUM(pii.qty) AS qty,
            SUM(pii.base_net_amount) AS value
        FROM `tabPurchase Invoice Item` pii
        INNER JOIN `tabPurchase Invoice` pi ON pi.name = pii.parent
        INNER JOIN `tabItem` it ON it.name = pii.item_code
        WHERE pi.docstatus = 1
          AND pi.is_return = 0
          AND pi.posting_date BETWEEN %(from_date)s AND %(to_date)s
          AND it.`{ITEM_METAL_FIELD}` = %(metal)s
        GROUP BY pi.supplier_name
        ORDER BY value DESC
    """, filters, as_dict=True)


def get_sale_rows(filters, branch=None):
    """POS -> Product Details -> SKU (supplier, metal, selling_price)"""
    values = dict(filters)
    branch_condition = ""
    if branch:
        branch_condition = f"AND pos.`{POS_BRANCH_FIELD}` = %(branch)s"
        values["branch"] = branch

    return frappe.db.sql(f"""
        SELECT
            COALESCE(sup.supplier_name, sku.`{SKU_SUPPLIER_FIELD}`) AS vendor,
            SUM(pd.`{POS_CHILD_QTY_FIELD}`) AS qty,
            SUM(sku.`{SKU_VALUE_FIELD}`) AS value
        FROM `tab{POS_CHILD_DOCTYPE}` pd
        INNER JOIN `tab{POS_DOCTYPE}` pos
            ON pos.name = pd.parent AND pd.parenttype = '{POS_DOCTYPE}'
        INNER JOIN `tab{SKU_DOCTYPE}` sku ON sku.name = pd.`{POS_CHILD_SKU_FIELD}`
        LEFT JOIN `tabSupplier` sup ON sup.name = sku.`{SKU_SUPPLIER_FIELD}`
        WHERE pos.docstatus = 1
          AND pos.`{POS_DATE_FIELD}` BETWEEN %(from_date)s AND %(to_date)s
          AND sku.`{SKU_METAL_FIELD}` = %(metal)s
          {branch_condition}
        GROUP BY vendor
        ORDER BY value DESC
    """, values, as_dict=True)


@frappe.whitelist()
def get_report_options():
    """Purchase, Total Sale + every branch/warehouse used in POS"""
    branches = frappe.db.sql_list(f"""
        SELECT DISTINCT `{POS_BRANCH_FIELD}`
        FROM `tab{POS_DOCTYPE}`
        WHERE docstatus = 1 AND IFNULL(`{POS_BRANCH_FIELD}`, '') != ''
        ORDER BY `{POS_BRANCH_FIELD}`
    """)
    return [PURCHASE, TOTAL_SALE] + branches