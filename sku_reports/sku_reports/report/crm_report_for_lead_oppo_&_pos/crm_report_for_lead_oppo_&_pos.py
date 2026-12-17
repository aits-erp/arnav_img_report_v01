# # Copyright (c) 2026, Sukku and contributors
# # For license information, please see license.txt

# # CRM Report For LEAD OPPO & POS - one Script Report that shows Lead, Opportunity or POS data
# # depending on the "Document Type" filter (Lead, Opportunity, POS or
# # Calculation Data). Columns change with the selection.

# import re

# import frappe
# from frappe import _
# from frappe.utils import fmt_money, getdate

# # ---------------------------------------------------------------------------
# # Change these two if your POS doctype / child table have different names
# # ---------------------------------------------------------------------------
# POS_DOCTYPE = "POS"
# POS_CHILD_DOCTYPE = "POS SKU Details"

# # Standard columns that exist on every doctype but are not in meta.fields
# STD_FIELDS = {"name", "owner", "creation", "modified", "modified_by", "docstatus", "idx"}

# SKIP_TYPES = {
# 	"Section Break", "Column Break", "Tab Break", "HTML", "Button",
# 	"Table", "Table MultiSelect", "Fold", "Heading", "Image",
# }
# PASS_TYPES = {
# 	"Data", "Link", "Int", "Float", "Currency", "Percent", "Date",
# 	"Datetime", "Check", "Duration", "Small Text", "Time",
# }

# # Spec format: (source_alias, column label, [fieldnames to try first], width)
# # If none of the fieldnames exist, the column label is matched against the
# # field labels of the doctype (spaces / symbols / case are ignored).

# LEAD_SPECS = [
# 	("p", "ID", ["name"], 170),
# 	("p", "Lead Created By", ["lead_owner"], 180),
# 	("p", "Metal Interest", ["custom_metal_interest"], 110),
# 	("p", "Assigned To (SA1)", ["custom_lead_owner_1"], 160),
# 	("p", "First Name", ["first_name"], 130),
# 	("p", "Last Name", ["last_name"], 120),
# 	("p", "WhatsApp", ["whatsapp_no"], 130),
# 	("p", "Creation", ["creation"], 160),
# 	("p", "Source", ["source"], 130),
# 	("p", "Owner", ["owner"], 180),
# 	("p", "Pin Code", ["custom_pin_code"], 90),
# 	("p", "Lead Source", ["custom_lead_source"], 140),
# ]

# OPPORTUNITY_SPECS = [
# 	("p", "ID", ["name"], 170),
# 	("p", "Series", ["naming_series"], 130),
# 	("p", "Opportunity From", ["opportunity_from"], 120),
# 	("p", "Party", ["party_name"], 170),
# 	("p", "Status", ["status"], 100),
# 	("p", "Company", ["company"], 150),
# 	("p", "Opportunity Date", ["transaction_date"], 110),
# 	("p", "Customer", ["custom_customer"], 110),
# 	("p", "Customer Name", ["customer_name"], 180),
# 	("p", "Opportunity Type", ["opportunity_type"], 110),
# 	("p", "Source", ["source"], 120),
# 	("p", "Opportunity Owner", ["opportunity_owner"], 170),
# 	("p", "Opportunity Status", ["custom_opportunity_status"], 120),
# 	("p", "Lead Source", ["custom_lead_source"], 120),
# 	("p", "Source Type", ["custom_source_type"], 110),
# 	("p", "Category Interest", ["custom_category_interest"], 130),
# 	("p", "Metal Interest", ["custom_metal_interest"], 110),
# 	("p", "Offline Lead Source", ["custom_offline_lead_source"], 130),
# 	("p", "Online Lead Source", ["custom_online_lead_source"], 130),
# 	("p", "Sales Stage", ["sales_stage"], 110),
# 	("p", "Expected Closing Date", ["expected_closing"], 120),
# 	("p", "Probability (%)", ["probability"], 90),
# 	("p", "Budget Range", ["custom_budget_range"], 120),
# 	("p", "Lead Owner_1", ["custom_lead_owner_1"], 140),
# 	("p", "Lead Owner_2", ["custom_lead_owner_2"], 140),
# 	("p", "No of Employees", ["no_of_employees"], 100),
# 	("p", "Annual Revenue", ["annual_revenue"], 110),
# 	("p", "Customer Group", ["customer_group"], 120),
# 	("p", "Industry", ["industry"], 110),
# 	("p", "Market Segment", ["market_segment"], 110),
# 	("p", "Website", ["website"], 130),
# 	("p", "City", ["city"], 100),
# 	("p", "State/Province", ["state"], 110),
# 	("p", "Country", ["country"], 90),
# 	("p", "Territory", ["territory"], 110),
# 	("p", "Currency", ["currency"], 70),
# 	("p", "Exchange Rate", ["conversion_rate"], 90),
# 	("p", "Opportunity Amount", ["opportunity_amount"], 120),
# 	("p", "Opportunity Amount (Company Currency)", ["base_opportunity_amount"], 140),
# 	("p", "Campaign", ["campaign"], 120),
# 	("p", "Print Language", ["language"], 90),
# 	("p", "Amended From", ["amended_from"], 130),
# 	("p", "Title", ["title"], 170),
# 	("p", "First Response Time", ["first_response_time"], 110),
# 	("p", "Detailed Reason", ["order_lost_reason"], 160),
# 	("p", "Contact Person", ["contact_person"], 150),
# 	("p", "Job Title", ["job_title"], 110),
# 	("p", "Contact Email", ["contact_email"], 160),
# 	("p", "Contact Mobile", ["contact_mobile"], 120),
# 	("p", "WhatsApp", ["whatsapp"], 120),
# 	("p", "Phone", ["phone"], 110),
# 	("p", "Phone Ext.", ["phone_ext"], 80),
# 	("p", "Customer / Lead Address", ["customer_address"], 160),
# 	("p", "Address", ["address_display"], 200),
# 	("p", "Pin Code", ["custom_pin_code"], 90),
# 	("p", "Custom Address", ["custom_address"], 160),
# 	("p", "Contact", ["contact_display"], 160),
# 	("p", "Total (Company Currency)", ["base_total"], 120),
# 	("p", "Total", ["total"], 110),
# 	# Child tables with many rows per opportunity are joined as comma lists
# 	("lr", "ID (Lost Reasons)", ["name"], 120),
# 	("lr", "Opportunity Lost Reason (Lost Reasons)", ["lost_reason"], 180),
# 	("cp", "ID (Competitors)", ["name"], 120),
# 	("cp", "Competitor (Competitors)", ["competitor"], 150),
# 	# Items are shown one row per item (same as your Excel export)
# 	("it", "ID (Items)", ["name"], 110),
# 	("it", "Amount (Items)", ["amount"], 110),
# 	("it", "Amount (Company Currency) (Items)", ["base_amount"], 130),
# 	("it", "Brand (Items)", ["brand"], 100),
# 	("it", "Description (Items)", ["description"], 200),
# 	("it", "Image (Items)", ["image"], 120),
# 	("it", "Item Code (Items)", ["item_code"], 130),
# 	("it", "Item Group (Items)", ["item_group"], 120),
# 	("it", "Item Name (Items)", ["item_name"], 160),
# 	("it", "Qty (Items)", ["qty"], 70),
# 	("it", "Rate (Items)", ["rate"], 100),
# 	("it", "Rate (Company Currency) (Items)", ["base_rate"], 120),
# 	("it", "UOM (Items)", ["uom"], 70),
# 	("nt", "ID (Notes)", ["name"], 110),
# 	("nt", "Added By (Notes)", ["added_by"], 140),
# 	("nt", "Added On (Notes)", ["added_on"], 150),
# 	("nt", "Note (Notes)", ["note"], 250),
# ]

# POS_SPECS = [
# 	("p", "ID", ["name"], 140),
# 	("p", "Doc Status", ["docstatus"], 100),
# 	("p", "POS Date", ["pos_date"], 100),
# 	("p", "Lead Owner_1", ["lead_owner_1"], 140),
# 	("p", "Client Name", ["client_name"], 110),
# 	("p", "Mobile Number", ["mobile_number"], 120),
# 	("p", "Total Amount with GST", ["total_amount_with_gst"], 140),
# 	("p", "SalesType", ["salestype"], 110),
# 	("p", "Total amount", ["total_amount_wo_tax"], 120),
# 	("c", "Product (POS SKU Details)", ["product"], 170),
# 	("c", "Price (POS SKU Details)", ["price"], 100),
# 	("c", "SKU (POS SKU Details)", ["sku"], 130),
# 	("p", "Naming Series", ["naming_series"], 130),
# 	("p", "Lead Owner_2", ["lead_owner_2"], 140),
# 	("p", "Customer Name", ["custom_customer_name"], 180),
# 	("c", "Name (POS SKU Details)", ["name"], 110),
# 	("p", "Owner", ["owner"], 170),
# ]


# # ---------------------------------------------------------------------------
# # Entry point
# # ---------------------------------------------------------------------------
# def execute(filters=None):
# 	filters = frappe._dict(filters or {})

# 	if not filters.from_date or not filters.to_date:
# 		frappe.throw(_("Please set From Date and To Date"))
# 	if getdate(filters.from_date) > getdate(filters.to_date):
# 		frappe.throw(_("From Date cannot be after To Date"))

# 	document_type = filters.document_type or "Lead"
# 	builders = {
# 		"Lead": get_lead_report,
# 		"Opportunity": get_opportunity_report,
# 		"POS": get_pos_report,
# 		"Calculation Data": get_calculation_report,
# 	}
# 	if document_type not in builders:
# 		frappe.throw(_("Please select Lead, Opportunity, POS or Calculation Data"))

# 	columns, data, missing = builders[document_type](filters)

# 	message = None
# 	if missing:
# 		message = _("These columns were not found on your site and are left blank: {0}").format(
# 			", ".join(missing)
# 		)
# 	# Calculation Data has its own Total row, so Frappe's automatic total row is skipped there
# 	skip_total_row = document_type == "Calculation Data"
# 	return columns, data, message, None, None, skip_total_row


# # ---------------------------------------------------------------------------
# # Lead
# # ---------------------------------------------------------------------------
# def get_lead_report(filters):
# 	check_read("Lead")
# 	sources = {"p": parent_source("Lead")}
# 	columns, selects, missing = build(LEAD_SPECS, sources)

# 	data = frappe.db.sql(
# 		f"""
# 		SELECT {", ".join(selects)}
# 		FROM `tabLead` p
# 		WHERE DATE(p.creation) BETWEEN %(from_date)s AND %(to_date)s
# 		ORDER BY p.creation DESC
# 		""",
# 		filters,
# 		as_dict=True,
# 	)
# 	return columns, data, missing


# # ---------------------------------------------------------------------------
# # Opportunity
# # ---------------------------------------------------------------------------
# def get_opportunity_report(filters):
# 	check_read("Opportunity")
# 	meta = frappe.get_meta("Opportunity")

# 	sources = {
# 		"p": parent_source("Opportunity"),
# 		"it": child_source(meta, "it", ["items"], "Opportunity Item", concat=False),
# 		"lr": child_source(meta, "lr", ["lost_reasons"], "Opportunity Lost Reason Detail"),
# 		"cp": child_source(meta, "cp", ["competitors"], "Competitor Detail"),
# 		"nt": child_source(meta, "nt", ["notes"], "CRM Note"),
# 	}
# 	columns, selects, missing = build(OPPORTUNITY_SPECS, sources)

# 	items_join = ""
# 	items_order = ""
# 	if sources["it"]:
# 		items_join = (
# 			f"LEFT JOIN `tab{sources['it']['doctype']}` it ON it.parent = p.name "
# 			f"AND it.parenttype = 'Opportunity' AND it.parentfield = '{sources['it']['parentfield']}'"
# 		)
# 		items_order = ", it.idx"

# 	data = frappe.db.sql(
# 		f"""
# 		SELECT {", ".join(selects)}
# 		FROM `tabOpportunity` p
# 		{items_join}
# 		WHERE p.transaction_date BETWEEN %(from_date)s AND %(to_date)s
# 		ORDER BY p.transaction_date DESC, p.name DESC{items_order}
# 		""",
# 		filters,
# 		as_dict=True,
# 	)
# 	return columns, data, missing


# # ---------------------------------------------------------------------------
# # POS
# # ---------------------------------------------------------------------------
# def get_pos_report(filters):
# 	if not frappe.db.exists("DocType", POS_DOCTYPE):
# 		frappe.throw(
# 			_("DocType {0} not found. Set POS_DOCTYPE at the top of crm_report.py").format(POS_DOCTYPE)
# 		)
# 	check_read(POS_DOCTYPE)
# 	meta = frappe.get_meta(POS_DOCTYPE)

# 	date_field, _df = find_field(meta, "POS Date", ["pos_date"])
# 	if not date_field:
# 		frappe.throw(_("Could not find the POS Date field on {0}").format(POS_DOCTYPE))

# 	sources = {
# 		"p": parent_source(POS_DOCTYPE),
# 		"c": child_source(meta, "c", ["sku_details"], POS_CHILD_DOCTYPE, concat=False, match_label=POS_CHILD_DOCTYPE),
# 	}
# 	columns, selects, missing = build(POS_SPECS, sources)

# 	child_join = ""
# 	child_order = ""
# 	if sources["c"]:
# 		child_join = (
# 			f"LEFT JOIN `tab{sources['c']['doctype']}` c ON c.parent = p.name "
# 			f"AND c.parenttype = %(parenttype)s AND c.parentfield = '{sources['c']['parentfield']}'"
# 		)
# 		child_order = ", c.idx"

# 	params = dict(filters, parenttype=POS_DOCTYPE)
# 	data = frappe.db.sql(
# 		f"""
# 		SELECT {", ".join(selects)}
# 		FROM `tab{POS_DOCTYPE}` p
# 		{child_join}
# 		WHERE p.`{date_field}` BETWEEN %(from_date)s AND %(to_date)s
# 		ORDER BY p.`{date_field}` DESC, p.name DESC{child_order}
# 		""",
# 		params,
# 		as_dict=True,
# 	)
# 	return columns, data, missing


# # ---------------------------------------------------------------------------
# # Calculation Data (same numbers as the CRM dashboard page)
# # ---------------------------------------------------------------------------
# DASHBOARD_MODULE = "sku_reports"


# def get_dashboard_numbers(filters):
# 	app = frappe.db.get_value("Module Def", DASHBOARD_MODULE, "app_name")
# 	path = f"{app}.{frappe.scrub(DASHBOARD_MODULE)}.page.crm_dashboard.crm_dashboard.get_dashboard_data"
# 	try:
# 		get_data = frappe.get_attr(path)
# 	except (ImportError, AttributeError):
# 		frappe.throw(_("Calculation Data needs the crm-dashboard page installed ({0})").format(path))
# 	return get_data(filters.from_date, filters.to_date)


# def get_calculation_report(filters):
# 	d = get_dashboard_numbers(filters)
# 	k, t = d["kpi"], d["totals"]
# 	count = lambda v: fmt_money(v, 0)
# 	money = lambda v: fmt_money(v, 2, "INR")

# 	columns = [
# 		{"label": _("Funnel Stage / Source Name"), "fieldname": "label", "fieldtype": "Data", "width": 240},
# 		{"label": _("Volume"), "fieldname": "volume", "fieldtype": "Data", "width": 150},
# 		{"label": _("Conversion Rate"), "fieldname": "conversion_rate", "fieldtype": "Percent", "width": 120},
# 		{"label": _("Notes"), "fieldname": "notes", "fieldtype": "Data", "width": 290},
# 		{"label": _("Leads Count"), "fieldname": "leads_count", "fieldtype": "Int", "width": 110},
# 		{"label": _("Opportunities Count"), "fieldname": "opportunities_count", "fieldtype": "Int", "width": 140},
# 		{"label": _("Unique POS Transactions"), "fieldname": "unique_pos", "fieldtype": "Int", "width": 160},
# 		{"label": _("Total Revenue"), "fieldname": "total_revenue", "fieldtype": "Currency", "width": 140},
# 		{"label": _("Net Revenue"), "fieldname": "net_revenue", "fieldtype": "Currency", "width": 140},
# 		{"label": _("Average Order"), "fieldname": "average_order", "fieldtype": "Currency", "width": 130},
# 		{"label": _("% Share of Revenue"), "fieldname": "share", "fieldtype": "Percent", "width": 140},
# 		{"label": _("POS / Opp"), "fieldname": "pos_opp", "fieldtype": "Percent", "width": 100},
# 	]

# 	data = [
# 		{"label": _("Funnel Stage"), "bold": 1},
# 		{
# 			"label": _("Total Leads"), "volume": count(k["leads"]),
# 			"conversion_rate": 100 if k["leads"] else 0, "notes": _("Unique Lead IDs"),
# 		},
# 		{
# 			"label": _("Total Opportunities"), "volume": count(k["opps"]),
# 			"conversion_rate": k["lead_to_opp"],
# 			"notes": _("{0}% Lead-to-Opp ({1} matched leads)").format(k["lead_to_opp"], k["lead_to_opp_count"]),
# 		},
# 		{
# 			"label": _("Unique POS Sales"), "volume": count(k["pos"]),
# 			"conversion_rate": k["lead_to_pos"],
# 			"notes": _("{0}% Lead-to-POS ({1} matched leads)").format(k["lead_to_pos"], k["lead_to_pos_count"]),
# 		},
# 		{
# 			"label": _("Total Revenue (with GST)"), "volume": money(k["revenue"]),
# 			"conversion_rate": k["opp_to_pos"],
# 			"notes": _("{0}% Opp-to-POS ({1} matched opps)").format(k["opp_to_pos"], k["opp_to_pos_count"]),
# 		},
# 		{},
# 		{"label": _("Source Name"), "bold": 1},
# 	]

# 	for s in d["sources"]:
# 		data.append({
# 			"label": _(s["source"]),
# 			"leads_count": s["leads"],
# 			"opportunities_count": s["opps"],
# 			"unique_pos": s["pos"],
# 			"total_revenue": s["revenue"],
# 			"net_revenue": s["net"],
# 			"average_order": s["aov"],
# 			"share": s["share"],
# 			"pos_opp": s["pos_opp"],
# 		})

# 	data.append({
# 		"label": _("Total"), "bold": 1,
# 		"leads_count": t["leads"],
# 		"opportunities_count": t["opps"],
# 		"unique_pos": t["pos"],
# 		"total_revenue": t["revenue"],
# 		"net_revenue": t["net"],
# 		"average_order": t["aov"],
# 		"share": 100 if t["revenue"] else 0,
# 		"pos_opp": t["pos_opp"],
# 	})
# 	return columns, data, []


# # ---------------------------------------------------------------------------
# # Helpers
# # ---------------------------------------------------------------------------
# def check_read(doctype):
# 	if not frappe.has_permission(doctype, "read"):
# 		frappe.throw(_("You do not have permission to read {0}").format(doctype), frappe.PermissionError)


# def norm(text):
# 	return re.sub(r"[^a-z0-9]", "", (text or "").lower())


# def key_of(label):
# 	return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


# def strip_suffix(label):
# 	"""'Amount (Items)' -> 'Amount' (used when matching child-table labels)."""
# 	return re.sub(r"\s*\([^)]*\)\s*$", "", label)


# def find_field(meta, label, fieldnames=(), strip=False):
# 	"""Return (fieldname, docfield). Tries fieldnames first, then label."""
# 	for fn in fieldnames:
# 		if fn in STD_FIELDS:
# 			return fn, None
# 		df = meta.get_field(fn)
# 		if df and df.fieldtype not in SKIP_TYPES:
# 			return fn, df

# 	targets = {norm(label)}
# 	if strip:
# 		targets.add(norm(strip_suffix(label)))
# 	for df in meta.fields:
# 		if df.fieldtype in SKIP_TYPES:
# 			continue
# 		if norm(df.label) in targets or norm(df.fieldname) in targets:
# 			return df.fieldname, df
# 	return None, None


# def parent_source(doctype):
# 	return {"alias": "p", "meta": frappe.get_meta(doctype), "doctype": doctype, "concat": False, "child": False}


# def child_source(parent_meta, alias, table_fieldnames, child_doctype, concat=True, match_label=None):
# 	"""Find the table field on the parent that points to the child doctype."""
# 	table_df = None
# 	for fn in table_fieldnames:
# 		df = parent_meta.get_field(fn)
# 		if df and df.fieldtype in ("Table", "Table MultiSelect"):
# 			table_df = df
# 			break
# 	if not table_df:
# 		for df in parent_meta.get_table_fields():
# 			if df.options == child_doctype or (match_label and norm(df.label) == norm(match_label)):
# 				table_df = df
# 				break
# 	if not table_df:
# 		return None

# 	return {
# 		"alias": alias,
# 		"meta": frappe.get_meta(table_df.options),
# 		"doctype": table_df.options,
# 		"parentfield": table_df.fieldname,
# 		"parenttype": parent_meta.name,
# 		"concat": concat,
# 		"child": True,
# 	}


# def make_column(label, key, fieldname, df, doctype, width, force_data=False):
# 	fieldtype, options = "Data", None
# 	if force_data or fieldname == "docstatus":
# 		pass
# 	elif fieldname == "name":
# 		fieldtype, options = "Link", doctype
# 	elif fieldname == "owner":
# 		fieldtype, options = "Link", "User"
# 	elif fieldname in ("creation", "modified"):
# 		fieldtype = "Datetime"
# 	elif df:
# 		if df.fieldtype == "Link":
# 			fieldtype, options = "Link", df.options
# 		elif df.fieldtype in PASS_TYPES:
# 			fieldtype = df.fieldtype

# 	col = {"label": _(label), "fieldname": key, "fieldtype": fieldtype, "width": width}
# 	if options:
# 		col["options"] = options
# 	return col


# def build(specs, sources):
# 	columns, selects, missing = [], [], []
# 	for alias, label, fieldnames, width in specs:
# 		key = key_of(label)
# 		src = sources.get(alias)
# 		fieldname, df = (None, None)
# 		if src:
# 			fieldname, df = find_field(src["meta"], label, fieldnames, strip=src["child"])

# 		doctype = src["doctype"] if src else None
# 		is_concat = bool(src and src["concat"])
# 		columns.append(make_column(label, key, fieldname, df, doctype, width, force_data=is_concat))

# 		if not fieldname:
# 			selects.append(f"NULL AS `{key}`")
# 			missing.append(label)
# 		elif fieldname == "docstatus":
# 			selects.append(
# 				f"CASE {alias}.docstatus WHEN 0 THEN 'Draft' WHEN 1 THEN 'Submitted' "
# 				f"WHEN 2 THEN 'Cancelled' END AS `{key}`"
# 			)
# 		elif is_concat:
# 			selects.append(
# 				f"(SELECT GROUP_CONCAT(x.`{fieldname}` ORDER BY x.idx SEPARATOR ', ') "
# 				f"FROM `tab{src['doctype']}` x WHERE x.parent = p.name "
# 				f"AND x.parenttype = '{src['parenttype']}' AND x.parentfield = '{src['parentfield']}') AS `{key}`"
# 			)
# 		else:
# 			selects.append(f"{alias}.`{fieldname}` AS `{key}`")
# 	return columns, selects, missing


# Copyright (c) 2026, Sukku and contributors
# For license information, please see license.txt

# CRM Report For LEAD OPPO & POS - one Script Report that shows Lead, Opportunity or POS data
# depending on the "Document Type" filter (Lead, Opportunity, POS or
# Calculation Data). Columns change with the selection.

import re

import frappe
from frappe import _
from frappe.utils import fmt_money, getdate

# ---------------------------------------------------------------------------
# Change these two if your POS doctype / child table have different names
# ---------------------------------------------------------------------------
POS_DOCTYPE = "POS"
POS_CHILD_DOCTYPE = "POS SKU Details"

# Standard columns that exist on every doctype but are not in meta.fields
STD_FIELDS = {"name", "owner", "creation", "modified", "modified_by", "docstatus", "idx"}

SKIP_TYPES = {
	"Section Break", "Column Break", "Tab Break", "HTML", "Button",
	"Table", "Table MultiSelect", "Fold", "Heading", "Image",
}
PASS_TYPES = {
	"Data", "Link", "Int", "Float", "Currency", "Percent", "Date",
	"Datetime", "Check", "Duration", "Small Text", "Time",
}

# Spec format: (source_alias, column label, [fieldnames to try first], width)
# If none of the fieldnames exist, the column label is matched against the
# field labels of the doctype (spaces / symbols / case are ignored).

LEAD_SPECS = [
	("p", "ID", ["name"], 170),
	("p", "Lead Created By", ["lead_owner"], 180),
	("p", "Metal Interest", ["custom_metal_interest"], 110),
	("p", "Assigned To (SA1)", ["custom_lead_owner_1"], 160),
	("p", "First Name", ["first_name"], 130),
	("p", "Last Name", ["last_name"], 120),
	("p", "WhatsApp", ["whatsapp_no"], 130),
	("p", "Creation", ["creation"], 160),
	("p", "Source", ["source"], 130),
	("p", "Owner", ["owner"], 180),
	("p", "Pin Code", ["custom_pin_code"], 90),
	("p", "Lead Source", ["custom_lead_source"], 140),
]

OPPORTUNITY_SPECS = [
	("p", "ID", ["name"], 170),
	("p", "Series", ["naming_series"], 130),
	("p", "Opportunity From", ["opportunity_from"], 120),
	("p", "Party", ["party_name"], 170),
	("p", "Status", ["status"], 100),
	("p", "Company", ["company"], 150),
	("p", "Opportunity Date", ["transaction_date"], 110),
	("p", "Customer", ["custom_customer"], 110),
	("p", "Customer Name", ["customer_name"], 180),
	("p", "Opportunity Type", ["opportunity_type"], 110),
	("p", "Source", ["source"], 120),
	("p", "Opportunity Owner", ["opportunity_owner"], 170),
	("p", "Opportunity Status", ["custom_opportunity_status"], 120),
	("p", "Lead Source", ["custom_lead_source"], 120),
	("p", "Source Type", ["custom_source_type"], 110),
	("p", "Category Interest", ["custom_category_interest"], 130),
	("p", "Metal Interest", ["custom_metal_interest"], 110),
	("p", "Offline Lead Source", ["custom_offline_lead_source"], 130),
	("p", "Online Lead Source", ["custom_online_lead_source"], 130),
	("p", "Sales Stage", ["sales_stage"], 110),
	("p", "Expected Closing Date", ["expected_closing"], 120),
	("p", "Probability (%)", ["probability"], 90),
	("p", "Budget Range", ["custom_budget_range"], 120),
	("p", "Lead Owner_1", ["custom_lead_owner_1"], 140),
	("p", "Lead Owner_2", ["custom_lead_owner_2"], 140),
	("p", "No of Employees", ["no_of_employees"], 100),
	("p", "Annual Revenue", ["annual_revenue"], 110),
	("p", "Customer Group", ["customer_group"], 120),
	("p", "Industry", ["industry"], 110),
	("p", "Market Segment", ["market_segment"], 110),
	("p", "Website", ["website"], 130),
	("p", "City", ["city"], 100),
	("p", "State/Province", ["state"], 110),
	("p", "Country", ["country"], 90),
	("p", "Territory", ["territory"], 110),
	("p", "Currency", ["currency"], 70),
	("p", "Exchange Rate", ["conversion_rate"], 90),
	("p", "Opportunity Amount", ["opportunity_amount"], 120),
	("p", "Opportunity Amount (Company Currency)", ["base_opportunity_amount"], 140),
	("p", "Campaign", ["campaign"], 120),
	("p", "Print Language", ["language"], 90),
	("p", "Amended From", ["amended_from"], 130),
	("p", "Title", ["title"], 170),
	("p", "First Response Time", ["first_response_time"], 110),
	("p", "Detailed Reason", ["order_lost_reason"], 160),
	("p", "Contact Person", ["contact_person"], 150),
	("p", "Job Title", ["job_title"], 110),
	("p", "Contact Email", ["contact_email"], 160),
	("p", "Contact Mobile", ["contact_mobile"], 120),
	("p", "WhatsApp", ["whatsapp"], 120),
	("p", "Phone", ["phone"], 110),
	("p", "Phone Ext.", ["phone_ext"], 80),
	("p", "Customer / Lead Address", ["customer_address"], 160),
	("p", "Address", ["address_display"], 200),
	("p", "Pin Code", ["custom_pin_code"], 90),
	("p", "Custom Address", ["custom_address"], 160),
	("p", "Contact", ["contact_display"], 160),
	("p", "Total (Company Currency)", ["base_total"], 120),
	("p", "Total", ["total"], 110),
	# Child tables with many rows per opportunity are joined as comma lists
	("lr", "ID (Lost Reasons)", ["name"], 120),
	("lr", "Opportunity Lost Reason (Lost Reasons)", ["lost_reason"], 180),
	("cp", "ID (Competitors)", ["name"], 120),
	("cp", "Competitor (Competitors)", ["competitor"], 150),
	# Items are shown one row per item (same as your Excel export)
	("it", "ID (Items)", ["name"], 110),
	("it", "Amount (Items)", ["amount"], 110),
	("it", "Amount (Company Currency) (Items)", ["base_amount"], 130),
	("it", "Brand (Items)", ["brand"], 100),
	("it", "Description (Items)", ["description"], 200),
	("it", "Image (Items)", ["image"], 120),
	("it", "Item Code (Items)", ["item_code"], 130),
	("it", "Item Group (Items)", ["item_group"], 120),
	("it", "Item Name (Items)", ["item_name"], 160),
	("it", "Qty (Items)", ["qty"], 70),
	("it", "Rate (Items)", ["rate"], 100),
	("it", "Rate (Company Currency) (Items)", ["base_rate"], 120),
	("it", "UOM (Items)", ["uom"], 70),
	("nt", "ID (Notes)", ["name"], 110),
	("nt", "Added By (Notes)", ["added_by"], 140),
	("nt", "Added On (Notes)", ["added_on"], 150),
	("nt", "Note (Notes)", ["note"], 250),
]

POS_SPECS = [
	("p", "ID", ["name"], 140),
	("p", "Doc Status", ["docstatus"], 100),
	("p", "POS Date", ["pos_date"], 100),
	("p", "Lead Owner_1", ["lead_owner_1"], 140),
	("p", "Client Name", ["client_name"], 110),
	("p", "Mobile Number", ["mobile_number"], 120),
	("p", "Total Amount with GST", ["total_amount_with_gst"], 140),
	("p", "SalesType", ["salestype"], 110),
	("p", "Total amount", ["total_amount_wo_tax"], 120),
	("c", "Product (POS SKU Details)", ["product"], 170),
	("c", "Price (POS SKU Details)", ["price"], 100),
	("c", "SKU (POS SKU Details)", ["sku"], 130),
	("p", "Naming Series", ["naming_series"], 130),
	("p", "Lead Owner_2", ["lead_owner_2"], 140),
	("p", "Customer Name", ["custom_customer_name"], 180),
	("c", "Name (POS SKU Details)", ["name"], 110),
	("p", "Owner", ["owner"], 170),
]


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def execute(filters=None):
	filters = frappe._dict(filters or {})

	if not filters.from_date or not filters.to_date:
		frappe.throw(_("Please set From Date and To Date"))
	if getdate(filters.from_date) > getdate(filters.to_date):
		frappe.throw(_("From Date cannot be after To Date"))

	document_type = filters.document_type or "Lead"
	builders = {
		"Lead": get_lead_report,
		"Opportunity": get_opportunity_report,
		"POS": get_pos_report,
		"Calculation Data": get_calculation_report,
	}
	if document_type not in builders:
		frappe.throw(_("Please select Lead, Opportunity, POS or Calculation Data"))

	columns, data, missing = builders[document_type](filters)

	message = None
	if missing:
		message = _("These columns were not found on your site and are left blank: {0}").format(
			", ".join(missing)
		)
	# Calculation Data has its own Total row, so Frappe's automatic total row is skipped there
	skip_total_row = document_type == "Calculation Data"
	return columns, data, message, None, None, skip_total_row


# ---------------------------------------------------------------------------
# Lead
# ---------------------------------------------------------------------------
def get_lead_report(filters):
	check_read("Lead")
	sources = {"p": parent_source("Lead")}
	columns, selects, missing = build(LEAD_SPECS, sources)

	data = frappe.db.sql(
		f"""
		SELECT {", ".join(selects)}
		FROM `tabLead` p
		WHERE DATE(p.creation) BETWEEN %(from_date)s AND %(to_date)s
		ORDER BY p.creation DESC
		""",
		filters,
		as_dict=True,
	)
	return columns, data, missing


# ---------------------------------------------------------------------------
# Opportunity
# ---------------------------------------------------------------------------
def get_opportunity_report(filters):
	check_read("Opportunity")
	meta = frappe.get_meta("Opportunity")

	sources = {
		"p": parent_source("Opportunity"),
		"it": child_source(meta, "it", ["items"], "Opportunity Item", concat=False),
		"lr": child_source(meta, "lr", ["lost_reasons"], "Opportunity Lost Reason Detail"),
		"cp": child_source(meta, "cp", ["competitors"], "Competitor Detail"),
		"nt": child_source(meta, "nt", ["notes"], "CRM Note"),
	}
	columns, selects, missing = build(OPPORTUNITY_SPECS, sources)

	items_join = ""
	items_order = ""
	if sources["it"]:
		items_join = (
			f"LEFT JOIN `tab{sources['it']['doctype']}` it ON it.parent = p.name "
			f"AND it.parenttype = 'Opportunity' AND it.parentfield = '{sources['it']['parentfield']}'"
		)
		items_order = ", it.idx"

	data = frappe.db.sql(
		f"""
		SELECT {", ".join(selects)}
		FROM `tabOpportunity` p
		{items_join}
		WHERE p.transaction_date BETWEEN %(from_date)s AND %(to_date)s
		ORDER BY p.transaction_date DESC, p.name DESC{items_order}
		""",
		filters,
		as_dict=True,
	)
	return columns, data, missing


# ---------------------------------------------------------------------------
# POS
# ---------------------------------------------------------------------------
def get_pos_report(filters):
	if not frappe.db.exists("DocType", POS_DOCTYPE):
		frappe.throw(
			_("DocType {0} not found. Set POS_DOCTYPE at the top of crm_report.py").format(POS_DOCTYPE)
		)
	check_read(POS_DOCTYPE)
	meta = frappe.get_meta(POS_DOCTYPE)

	date_field, _df = find_field(meta, "POS Date", ["pos_date"])
	if not date_field:
		frappe.throw(_("Could not find the POS Date field on {0}").format(POS_DOCTYPE))

	sources = {
		"p": parent_source(POS_DOCTYPE),
		"c": child_source(meta, "c", ["sku_details"], POS_CHILD_DOCTYPE, concat=False, match_label=POS_CHILD_DOCTYPE),
	}
	columns, selects, missing = build(POS_SPECS, sources)

	child_join = ""
	child_order = ""
	if sources["c"]:
		child_join = (
			f"LEFT JOIN `tab{sources['c']['doctype']}` c ON c.parent = p.name "
			f"AND c.parenttype = %(parenttype)s AND c.parentfield = '{sources['c']['parentfield']}'"
		)
		child_order = ", c.idx"

	params = dict(filters, parenttype=POS_DOCTYPE)
	data = frappe.db.sql(
		f"""
		SELECT {", ".join(selects)}
		FROM `tab{POS_DOCTYPE}` p
		{child_join}
		WHERE p.`{date_field}` BETWEEN %(from_date)s AND %(to_date)s
		ORDER BY p.`{date_field}` DESC, p.name DESC{child_order}
		""",
		params,
		as_dict=True,
	)
	return columns, data, missing


# ---------------------------------------------------------------------------
# Calculation Data (same numbers as the CRM dashboard page)
# ---------------------------------------------------------------------------
DASHBOARD_MODULE = "sku_reports"


def get_dashboard_numbers(filters):
	app = frappe.db.get_value("Module Def", DASHBOARD_MODULE, "app_name")
	path = f"{app}.{frappe.scrub(DASHBOARD_MODULE)}.page.crm_dashboard.crm_dashboard.get_dashboard_data"
	try:
		get_data = frappe.get_attr(path)
	except (ImportError, AttributeError):
		frappe.throw(_("Calculation Data needs the crm-dashboard page installed ({0})").format(path))
	return get_data(filters.from_date, filters.to_date)


def get_calculation_report(filters):
	d = get_dashboard_numbers(filters)
	k, t = d["kpi"], d["totals"]
	count = lambda v: fmt_money(v, 0)
	money = lambda v: fmt_money(v, 2, "INR")

	columns = [
		{"label": _("Funnel Stage / Source Name"), "fieldname": "label", "fieldtype": "Data", "width": 240},
		{"label": _("Volume"), "fieldname": "volume", "fieldtype": "Data", "width": 150},
		{"label": _("Conversion Rate"), "fieldname": "conversion_rate", "fieldtype": "Percent", "width": 120},
		{"label": _("Notes"), "fieldname": "notes", "fieldtype": "Data", "width": 290},
		{"label": _("Leads Count"), "fieldname": "leads_count", "fieldtype": "Int", "width": 110},
		{"label": _("Opportunities Count"), "fieldname": "opportunities_count", "fieldtype": "Int", "width": 140},
		{"label": _("Unique POS Transactions"), "fieldname": "unique_pos", "fieldtype": "Int", "width": 160},
		{"label": _("Total Revenue"), "fieldname": "total_revenue", "fieldtype": "Currency", "width": 140},
		{"label": _("Net Revenue"), "fieldname": "net_revenue", "fieldtype": "Currency", "width": 140},
		{"label": _("Average Order"), "fieldname": "average_order", "fieldtype": "Currency", "width": 130},
		{"label": _("% Share of Revenue"), "fieldname": "share", "fieldtype": "Percent", "width": 140},
		{"label": _("POS / Opp"), "fieldname": "pos_opp", "fieldtype": "Percent", "width": 100},
	]

	data = [
		{"label": _("Funnel Stage"), "bold": 1},
		{
			"label": _("Total Leads"), "volume": count(k["leads"]),
			"conversion_rate": 100 if k["leads"] else 0, "notes": _("Unique Lead IDs"),
		},
		{
			"label": _("Total Opportunities"), "volume": count(k["opps"]),
			"conversion_rate": k["lead_to_opp"],
			"notes": _("{0}% Lead-to-Opp ({1} matched leads)").format(k["lead_to_opp"], k["lead_to_opp_count"]),
		},
		{
			"label": _("Unique POS Sales"), "volume": count(k["pos"]),
			"conversion_rate": k["lead_to_pos"],
			"notes": _("{0}% Lead-to-POS ({1} matched leads)").format(k["lead_to_pos"], k["lead_to_pos_count"]),
		},
		{
			"label": _("Total Revenue (with GST)"), "volume": money(k["revenue"]),
			"conversion_rate": k["opp_to_pos"],
			"notes": _("{0}% Opp-to-POS ({1} matched opps)").format(k["opp_to_pos"], k["opp_to_pos_count"]),
		},
		{},
		{"label": _("Source Name"), "bold": 1},
	]

	for s in d["sources"]:
		data.append({
			"label": _(s["source"]),
			"leads_count": s["leads"],
			"opportunities_count": s["opps"],
			"unique_pos": s["pos"],
			"total_revenue": s["revenue"],
			"net_revenue": s["net"],
			"average_order": s["aov"],
			"share": s["share"],
			"pos_opp": s["pos_opp"],
		})

	data.append({
		"label": _("Total"), "bold": 1,
		"leads_count": t["leads"],
		"opportunities_count": t["opps"],
		"unique_pos": t["pos"],
		"total_revenue": t["revenue"],
		"net_revenue": t["net"],
		"average_order": t["aov"],
		"share": 100 if t["revenue"] else 0,
		"pos_opp": t["pos_opp"],
	})
	return columns, data, []


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def check_read(doctype):
	if not frappe.has_permission(doctype, "read"):
		frappe.throw(_("You do not have permission to read {0}").format(doctype), frappe.PermissionError)


def norm(text):
	return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def key_of(label):
	return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def strip_suffix(label):
	"""'Amount (Items)' -> 'Amount' (used when matching child-table labels)."""
	return re.sub(r"\s*\([^)]*\)\s*$", "", label)


def find_field(meta, label, fieldnames=(), strip=False):
	"""Return (fieldname, docfield). Tries fieldnames first, then label."""
	for fn in fieldnames:
		if fn in STD_FIELDS:
			return fn, None
		df = meta.get_field(fn)
		if df and df.fieldtype not in SKIP_TYPES:
			return fn, df

	targets = {norm(label)}
	if strip:
		targets.add(norm(strip_suffix(label)))
	for df in meta.fields:
		if df.fieldtype in SKIP_TYPES:
			continue
		if norm(df.label) in targets or norm(df.fieldname) in targets:
			return df.fieldname, df
	return None, None


def parent_source(doctype):
	return {"alias": "p", "meta": frappe.get_meta(doctype), "doctype": doctype, "concat": False, "child": False}


def child_source(parent_meta, alias, table_fieldnames, child_doctype, concat=True, match_label=None):
	"""Find the table field on the parent that points to the child doctype."""
	table_df = None
	for fn in table_fieldnames:
		df = parent_meta.get_field(fn)
		if df and df.fieldtype in ("Table", "Table MultiSelect"):
			table_df = df
			break
	if not table_df:
		for df in parent_meta.get_table_fields():
			if df.options == child_doctype or (match_label and norm(df.label) == norm(match_label)):
				table_df = df
				break
	if not table_df:
		return None

	return {
		"alias": alias,
		"meta": frappe.get_meta(table_df.options),
		"doctype": table_df.options,
		"parentfield": table_df.fieldname,
		"parenttype": parent_meta.name,
		"concat": concat,
		"child": True,
	}


def make_column(label, key, fieldname, df, doctype, width, force_data=False):
	fieldtype, options = "Data", None
	if force_data or fieldname == "docstatus":
		pass
	elif fieldname == "name":
		fieldtype, options = "Link", doctype
	elif fieldname == "owner":
		fieldtype, options = "Link", "User"
	elif fieldname in ("creation", "modified"):
		fieldtype = "Datetime"
	elif df:
		if df.fieldtype == "Link":
			fieldtype, options = "Link", df.options
		elif df.fieldtype in PASS_TYPES:
			fieldtype = df.fieldtype

	col = {"label": _(label), "fieldname": key, "fieldtype": fieldtype, "width": width}
	if options:
		col["options"] = options
	return col


def build(specs, sources):
	columns, selects, missing = [], [], []
	for alias, label, fieldnames, width in specs:
		key = key_of(label)
		src = sources.get(alias)
		fieldname, df = (None, None)
		if src:
			fieldname, df = find_field(src["meta"], label, fieldnames, strip=src["child"])

		doctype = src["doctype"] if src else None
		is_concat = bool(src and src["concat"])
		columns.append(make_column(label, key, fieldname, df, doctype, width, force_data=is_concat))

		if not fieldname:
			selects.append(f"NULL AS `{key}`")
			missing.append(label)
		elif fieldname == "docstatus":
			selects.append(
				f"CASE {alias}.docstatus WHEN 0 THEN 'Draft' WHEN 1 THEN 'Submitted' "
				f"WHEN 2 THEN 'Cancelled' END AS `{key}`"
			)
		elif is_concat:
			selects.append(
				f"(SELECT GROUP_CONCAT(x.`{fieldname}` ORDER BY x.idx SEPARATOR ', ') "
				f"FROM `tab{src['doctype']}` x WHERE x.parent = p.name "
				f"AND x.parenttype = '{src['parenttype']}' AND x.parentfield = '{src['parentfield']}') AS `{key}`"
			)
		else:
			selects.append(f"{alias}.`{fieldname}` AS `{key}`")
	return columns, selects, missing