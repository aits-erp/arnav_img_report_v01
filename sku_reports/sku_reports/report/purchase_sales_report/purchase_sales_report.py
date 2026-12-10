# import frappe
# from frappe import _
# from frappe.utils import flt

# PURCHASE = "Purchase"
# TOTAL_SALE = "Total Sale"

# POS_DOCTYPE = "POS"
# SKU_DOCTYPE = "SKU"


# # ---------------------------------------------------------------
# # Field names are found automatically by their LABEL, so custom
# # fields like "custom_metal" work without changing the code.
# # ---------------------------------------------------------------
# def find_field(doctype, labels, fieldtypes=None, required=True):
#     meta = frappe.get_meta(doctype)
#     labels = [l.lower() for l in labels]
#     for label in labels:
#         for df in meta.fields:
#             if (df.label or "").strip().lower() == label and (
#                 not fieldtypes or df.fieldtype in fieldtypes
#             ):
#                 return df
#     # fallback: match on fieldname
#     for label in labels:
#         name = label.replace(" ", "_")
#         for df in meta.fields:
#             if df.fieldname in (name, "custom_" + name) and (
#                 not fieldtypes or df.fieldtype in fieldtypes
#             ):
#                 return df
#     if required:
#         frappe.throw(_("Field {0} not found in {1}").format(" / ".join(labels), doctype))
#     return None


# def get_config():
#     pos_table = find_field(POS_DOCTYPE, ["Product Details"], ["Table"])
#     child = pos_table.options

#     pos_date = find_field(
#         POS_DOCTYPE, ["Posting Date", "Date", "Bill Date", "Invoice Date"],
#         ["Date", "Datetime"], required=False,
#     )

#     return frappe._dict({
#         "item_metal": find_field("Item", ["Metal"]).fieldname,
#         "pos_child": child,
#         "pos_date": pos_date.fieldname if pos_date else "creation",
#         "pos_branch": find_field(POS_DOCTYPE, ["Branch"]).fieldname,
#         "child_sku": find_field(child, ["SKU"]).fieldname,
#         "child_qty": find_field(child, ["Qty", "Quantity"]).fieldname,
#         "sku_supplier": find_field(SKU_DOCTYPE, ["Supplier"]).fieldname,
#         "sku_metal": find_field(SKU_DOCTYPE, ["Metal"]).fieldname,
#         "sku_value": find_field(SKU_DOCTYPE, ["Selling Price"]).fieldname,
#     })


# def execute(filters=None):
#     filters = frappe._dict(filters or {})
#     return get_columns(), get_data(filters)


# def get_columns():
#     return [
#         {"label": _("S.No"), "fieldname": "sno", "fieldtype": "Data", "width": 60},
#         {"label": _("Vendor Name"), "fieldname": "vendor", "fieldtype": "Data", "width": 300},
#         {"label": _("Qty"), "fieldname": "qty", "fieldtype": "Float", "width": 90},
#         {"label": _("Value"), "fieldname": "value", "fieldtype": "Currency", "width": 150},
#         {"label": _("%"), "fieldname": "percent", "fieldtype": "Percent", "width": 90},
#     ]


# def get_data(filters):
#     cfg = get_config()
#     report_for = filters.get("report_for") or PURCHASE

#     if report_for == PURCHASE:
#         rows = get_purchase_rows(filters, cfg)
#     elif report_for == TOTAL_SALE:
#         rows = get_sale_rows(filters, cfg)              # all warehouses together
#     else:
#         rows = get_sale_rows(filters, cfg, branch=report_for)  # one warehouse

#     total_value = sum(flt(r.value) for r in rows)

#     data = []
#     for i, r in enumerate(rows, start=1):
#         data.append({
#             "sno": str(i),
#             "vendor": r.vendor,
#             "qty": flt(r.qty),
#             "value": flt(r.value),
#             "percent": (flt(r.value) / total_value * 100) if total_value else 0,
#         })
#     return data


# def get_purchase_rows(filters, cfg):
#     """Purchase Invoice -> Items -> Item metal"""
#     return frappe.db.sql(f"""
#         SELECT
#             pi.supplier_name AS vendor,
#             SUM(pii.qty) AS qty,
#             SUM(pii.base_net_amount) AS value
#         FROM `tabPurchase Invoice Item` pii
#         INNER JOIN `tabPurchase Invoice` pi ON pi.name = pii.parent
#         INNER JOIN `tabItem` it ON it.name = pii.item_code
#         WHERE pi.docstatus = 1
#           AND pi.is_return = 0
#           AND pi.posting_date BETWEEN %(from_date)s AND %(to_date)s
#           AND it.`{cfg.item_metal}` = %(metal)s
#         GROUP BY pi.supplier_name
#         ORDER BY value DESC
#     """, filters, as_dict=True)


# def get_sale_rows(filters, cfg, branch=None):
#     """POS -> Product Details -> SKU (supplier, metal, selling price)"""
#     values = dict(filters)
#     branch_condition = ""
#     if branch:
#         branch_condition = f"AND pos.`{cfg.pos_branch}` = %(branch)s"
#         values["branch"] = branch

#     return frappe.db.sql(f"""
#         SELECT
#             COALESCE(sup.supplier_name, sku.`{cfg.sku_supplier}`) AS vendor,
#             SUM(pd.`{cfg.child_qty}`) AS qty,
#             SUM(sku.`{cfg.sku_value}`) AS value
#         FROM `tab{cfg.pos_child}` pd
#         INNER JOIN `tab{POS_DOCTYPE}` pos
#             ON pos.name = pd.parent AND pd.parenttype = '{POS_DOCTYPE}'
#         INNER JOIN `tab{SKU_DOCTYPE}` sku ON sku.name = pd.`{cfg.child_sku}`
#         LEFT JOIN `tabSupplier` sup ON sup.name = sku.`{cfg.sku_supplier}`
#         WHERE pos.docstatus = 1
#           AND DATE(pos.`{cfg.pos_date}`) BETWEEN %(from_date)s AND %(to_date)s
#           AND sku.`{cfg.sku_metal}` = %(metal)s
#           {branch_condition}
#         GROUP BY vendor
#         ORDER BY value DESC
#     """, values, as_dict=True)


# @frappe.whitelist()
# def get_report_options():
#     """Purchase, Total Sale + every warehouse/branch used in POS"""
#     cfg = get_config()
#     branches = frappe.db.sql_list(f"""
#         SELECT DISTINCT `{cfg.pos_branch}`
#         FROM `tab{POS_DOCTYPE}`
#         WHERE docstatus = 1 AND IFNULL(`{cfg.pos_branch}`, '') != ''
#         ORDER BY `{cfg.pos_branch}`
#     """)
#     return [PURCHASE, TOTAL_SALE] + branches



import frappe
from frappe import _
from frappe.utils import flt

PURCHASE = "Purchase"
TOTAL_SALE = "Total Sale"

POS_DOCTYPE = "POS"
SKU_DOCTYPE = "SKU"


# ---------------------------------------------------------------
# Field names are found automatically by their LABEL, so custom
# fields like "custom_metal" work without changing the code.
# ---------------------------------------------------------------
def find_field(doctype, labels, fieldtypes=None, required=True):
    meta = frappe.get_meta(doctype)
    labels = [l.lower() for l in labels]
    for label in labels:
        for df in meta.fields:
            if (df.label or "").strip().lower() == label and (
                not fieldtypes or df.fieldtype in fieldtypes
            ):
                return df
    # fallback: match on fieldname
    for label in labels:
        name = label.replace(" ", "_")
        for df in meta.fields:
            if df.fieldname in (name, "custom_" + name) and (
                not fieldtypes or df.fieldtype in fieldtypes
            ):
                return df
    if required:
        frappe.throw(_("Field {0} not found in {1}").format(" / ".join(labels), doctype))
    return None


def get_config():
    pos_table = find_field(POS_DOCTYPE, ["Product Details"], ["Table"])
    child = pos_table.options

    pos_date = find_field(
        POS_DOCTYPE, ["Posting Date", "Date", "Bill Date", "Invoice Date"],
        ["Date", "Datetime"], required=False,
    )

    return frappe._dict({
        "item_metal": find_field("Item", ["Metal"]).fieldname,
        "pos_child": child,
        "pos_date": pos_date.fieldname if pos_date else "creation",
        "pos_branch": find_field(POS_DOCTYPE, ["Branch"]).fieldname,
        "child_sku": find_field(child, ["SKU"]).fieldname,
        "child_qty": find_field(child, ["Qty", "Quantity"]).fieldname,
        "sku_supplier": find_field(SKU_DOCTYPE, ["Supplier"]).fieldname,
        "sku_metal": find_field(SKU_DOCTYPE, ["Metal"]).fieldname,
        "sku_value": find_field(SKU_DOCTYPE, ["Selling Price"]).fieldname,
    })


def execute(filters=None):
    filters = frappe._dict(filters or {})
    return get_columns(filters), get_data(filters)


def get_columns(filters):
    return [
        {"label": _("Vendor Name"), "fieldname": "vendor", "fieldtype": "Data", "width": 300},
        {"label": _("Qty"), "fieldname": "qty", "fieldtype": "Float",
         "precision": 0, "width": 80},
        {"label": _("Value"), "fieldname": "value", "fieldtype": "Currency",
         "precision": 2, "width": 160},
        # Float (not Percent) so the Total row adds up to 100.00
        # "%" sign is added by the formatter in the .js file
        {"label": _("%"), "fieldname": "percent", "fieldtype": "Float",
         "precision": 2, "width": 90},
    ]


def get_data(filters):
    cfg = get_config()
    report_for = filters.get("report_for") or PURCHASE

    if report_for == PURCHASE:
        rows = get_purchase_rows(filters, cfg)
    elif report_for == TOTAL_SALE:
        rows = get_sale_rows(filters, cfg)              # all warehouses together
    else:
        rows = get_sale_rows(filters, cfg, branch=report_for)  # one warehouse

    total_value = sum(flt(r.value) for r in rows)

    data = []
    for r in rows:
        data.append({
            "vendor": r.vendor,
            "qty": flt(r.qty),
            "value": flt(r.value),
            "percent": (flt(r.value) / total_value * 100) if total_value else 0,
        })
    return data


def get_purchase_rows(filters, cfg):
    """Purchase Invoice -> Items -> Item metal"""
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
          AND it.`{cfg.item_metal}` = %(metal)s
        GROUP BY pi.supplier_name
        ORDER BY value DESC
    """, filters, as_dict=True)


def get_sale_rows(filters, cfg, branch=None):
    """POS -> Product Details -> SKU (supplier, metal, selling price)"""
    values = dict(filters)
    branch_condition = ""
    if branch:
        branch_condition = f"AND pos.`{cfg.pos_branch}` = %(branch)s"
        values["branch"] = branch

    return frappe.db.sql(f"""
        SELECT
            COALESCE(sup.supplier_name, sku.`{cfg.sku_supplier}`) AS vendor,
            SUM(pd.`{cfg.child_qty}`) AS qty,
            SUM(sku.`{cfg.sku_value}`) AS value
        FROM `tab{cfg.pos_child}` pd
        INNER JOIN `tab{POS_DOCTYPE}` pos
            ON pos.name = pd.parent AND pd.parenttype = '{POS_DOCTYPE}'
        INNER JOIN `tab{SKU_DOCTYPE}` sku ON sku.name = pd.`{cfg.child_sku}`
        LEFT JOIN `tabSupplier` sup ON sup.name = sku.`{cfg.sku_supplier}`
        WHERE pos.docstatus = 1
          AND DATE(pos.`{cfg.pos_date}`) BETWEEN %(from_date)s AND %(to_date)s
          AND sku.`{cfg.sku_metal}` = %(metal)s
          {branch_condition}
        GROUP BY vendor
        ORDER BY value DESC
    """, values, as_dict=True)


@frappe.whitelist()
def get_report_options():
    """Purchase, Total Sale + every warehouse/branch used in POS"""
    cfg = get_config()
    branches = frappe.db.sql_list(f"""
        SELECT DISTINCT `{cfg.pos_branch}`
        FROM `tab{POS_DOCTYPE}`
        WHERE docstatus = 1 AND IFNULL(`{cfg.pos_branch}`, '') != ''
        ORDER BY `{cfg.pos_branch}`
    """)
    return [PURCHASE, TOTAL_SALE] + branches