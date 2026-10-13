# Copyright (c) 2026, Sukku and contributors
# For license information, please see license.txt

# import frappe

import frappe
from frappe import _
from frappe.utils import flt, fmt_money, getdate

# ---------- CONFIG ----------
POS_DOCTYPE = "POS"
POS_OPP_FIELD = "opportunity"
POS_AMOUNT_FIELD = "total_amount_with_gst"
POS_DATE_FIELD = "pos_date"        # use "creation" to filter by created date instead

INVOICE_POS_FIELD = "custom_pos"   # field on Sales Invoice linking to POS
# ----------------------------

NONE = ["__none__"]  # placeholder so an empty "in" filter returns nothing


def execute(filters=None):
    filters = frappe._dict(filters or {})
    if getdate(filters.from_date) > getdate(filters.to_date):
        frappe.throw(_("From Date cannot be after To Date"))

    validate_config()
    date_range = ["Between", [filters.from_date, filters.to_date]]
    parties = get_parties(filters)  # None = no lead/customer/opportunity restriction

    # ---------- Lead ----------
    lead_f = {"creation": date_range}
    if parties is not None:
        lead_f["name"] = ["in", parties or NONE]
    lead_count = frappe.db.count("Lead", lead_f)

    # ---------- Opportunity ----------
    opp_base = {}
    if parties is not None:
        opp_base["party_name"] = ["in", parties or NONE]
    if filters.opportunity:
        opp_base["name"] = filters.opportunity

    opp_route = {"creation": date_range, **opp_base}
    opps = frappe.get_all(
        "Opportunity",
        filters=opp_route,
        fields=["name", "status", "party_name", "opportunity_from"],
        limit_page_length=0,
    )

    def by_status(s):
        return len([o for o in opps if o.status == s])

    leads_converted = len({o.party_name for o in opps if o.opportunity_from == "Lead"})

    # ---------- POS ----------
    pos_f = {POS_DATE_FIELD: date_range}
    if frappe.get_meta(POS_DOCTYPE).is_submittable:
        pos_f["docstatus"] = 1
    else:
        pos_f["docstatus"] = ["!=", 2]

    if opp_base:
        opp_names = frappe.get_all("Opportunity", filters=opp_base, pluck="name", limit_page_length=0)
        pos_f[POS_OPP_FIELD] = ["in", opp_names or NONE]
    else:
        pos_f[POS_OPP_FIELD] = ["is", "set"]

    pos_rows = frappe.get_all(
        POS_DOCTYPE,
        filters=pos_f,
        fields=["name", POS_OPP_FIELD, POS_AMOUNT_FIELD],
        limit_page_length=0,
    )

    opp_to_pos = len({p[POS_OPP_FIELD] for p in pos_rows})
    sales_amount = sum(flt(p[POS_AMOUNT_FIELD]) for p in pos_rows)

    # ---------- Sales Invoices created from those POS ----------
    pos_names = [p.name for p in pos_rows]
    invoice_names = frappe.get_all(
        "Sales Invoice",
        filters={INVOICE_POS_FIELD: ["in", pos_names or NONE], "docstatus": 1},
        pluck="name",
        limit_page_length=0,
    )

    # ---------- Rows (client order) ----------
    def row(label, value, doctype, route_filters):
        return {
            "metric": label,
            "value": value,
            "route_doctype": doctype,
            "route_filters": route_filters,
        }

    data = [
        row("Total Leads Generated", lead_count, "Lead", lead_f),
        row("Total Leads Converted to Opportunity", leads_converted, "Opportunity",
            {**opp_route, "opportunity_from": "Lead"}),
        row("Total Opportunities", len(opps), "Opportunity", opp_route),
        row("Open Opportunities", by_status("Open"), "Opportunity",
            {**opp_route, "status": "Open"}),
        row("Closed Opportunities", by_status("Closed"), "Opportunity",
            {**opp_route, "status": "Closed"}),
        row("Converted Opportunities", by_status("Converted"), "Opportunity",
            {**opp_route, "status": "Converted"}),
        row("Converted to POS (Opportunities)", opp_to_pos, POS_DOCTYPE, pos_f),
        row("Invoices Generated (from POS)", len(invoice_names), "Sales Invoice",
            {"name": ["in", invoice_names or NONE]}),
        row("Total Sales Amount", fmt_money(sales_amount, currency="INR"), POS_DOCTYPE, pos_f),
    ]

    columns = [
        {"label": _("Metric"), "fieldname": "metric", "fieldtype": "Data", "width": 320},
        {"label": _("Value"), "fieldname": "value", "fieldtype": "Data", "width": 160},
    ]
    return columns, data


def validate_config():
    pos_meta = frappe.get_meta(POS_DOCTYPE)
    for fn in (POS_OPP_FIELD, POS_AMOUNT_FIELD):
        if not pos_meta.has_field(fn):
            frappe.throw(_("Field {0} not found in {1}").format(fn, POS_DOCTYPE))
    if POS_DATE_FIELD != "creation" and not pos_meta.has_field(POS_DATE_FIELD):
        frappe.throw(_("Field {0} not found in {1}").format(POS_DATE_FIELD, POS_DOCTYPE))
    if not frappe.get_meta("Sales Invoice").has_field(INVOICE_POS_FIELD):
        frappe.throw(_("Field {0} not found in Sales Invoice").format(INVOICE_POS_FIELD))


def get_parties(filters):
    """Combine lead / customer / opportunity filters into a list of party_name values.
    Returns None when none of the three filters is set."""
    parties = None

    def narrow(current, new):
        return new if current is None else [p for p in current if p in new]

    if filters.lead:
        parties = narrow(parties, [filters.lead])

    if filters.customer:
        cust = [filters.customer]
        lead_name = frappe.db.get_value("Customer", filters.customer, "lead_name")
        if lead_name:
            cust.append(lead_name)  # opportunity may have been made on the original Lead
        parties = narrow(parties, cust)

    if filters.opportunity:
        p = frappe.db.get_value("Opportunity", filters.opportunity, "party_name")
        parties = narrow(parties, [p] if p else [])

    return parties