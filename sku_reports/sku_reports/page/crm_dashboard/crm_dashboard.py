# # CRM Funnel Dashboard - Lead -> Opportunity -> POS, revenue by source
# import re

# import frappe
# from frappe import _
# from frappe.utils import flt, getdate

# SOURCES = [
# 	"Walk-in",
# 	"WhatsApp / WhatsApp DM",
# 	"Meta / Social Media / Instagram",
# 	"Existing Customer",
# 	"Customer Referral",
# 	"Store Referral",
# 	"Google / Google Ads",
# 	"Other",
# 	"Unattributed / Direct",
# ]


# def standard_source(*values):
# 	"""Map any raw source text to one of SOURCES (first non-empty value wins)."""
# 	raw = next((v for v in values if v and str(v).strip()), "")
# 	s = str(raw).lower()
# 	if not s:
# 		return "Unattributed / Direct"
# 	if "walk" in s:
# 		return "Walk-in"
# 	if "whatsapp" in s:
# 		return "WhatsApp / WhatsApp DM"
# 	if any(k in s for k in ("instagram", "facebook", "meta", "social")):
# 		return "Meta / Social Media / Instagram"
# 	if "existing" in s:
# 		return "Existing Customer"
# 	if "store" in s and ("referral" in s or "referal" in s):
# 		return "Store Referral"
# 	if "referral" in s or "referal" in s:
# 		return "Customer Referral"
# 	if "google" in s:
# 		return "Google / Google Ads"
# 	return "Other"


# def phone_key(value):
# 	digits = re.sub(r"\D", "", str(value or ""))
# 	return digits[-10:] if len(digits) >= 10 else None


# def name_key(value):
# 	s = re.sub(r"[^a-z ]", " ", str(value or "").lower())
# 	s = re.sub(r"^\s*(mrs|mr|ms|miss|dr)\s+", "", s)
# 	s = " ".join(s.split())
# 	return s or None


# @frappe.whitelist()
# def get_dashboard_data(from_date, to_date):
# 	if getdate(from_date) > getdate(to_date):
# 		frappe.throw(_("From Date cannot be after To Date"))
# 	for dt in ("Lead", "Opportunity", "POS"):
# 		if not frappe.has_permission(dt, "read"):
# 			frappe.throw(_("You do not have permission to read {0}").format(dt), frappe.PermissionError)

# 	leads = frappe.get_all(
# 		"Lead",
# 		filters={"creation": ["between", [f"{from_date} 00:00:00", f"{to_date} 23:59:59.999999"]]},
# 		fields=["name", "whatsapp_no", "mobile_no", "source", "custom_lead_source"],
# 		limit_page_length=0,
# 	)
# 	opps = frappe.get_all(
# 		"Opportunity",
# 		filters={"transaction_date": ["between", [from_date, to_date]]},
# 		fields=[
# 			"name", "opportunity_from", "party_name", "custom_customer", "customer_name",
# 			"contact_mobile", "whatsapp", "phone", "custom_lead_source",
# 			"custom_offline_lead_source", "custom_online_lead_source", "source",
# 		],
# 		limit_page_length=0,
# 	)
# 	pos_list = frappe.get_all(
# 		"POS",
# 		filters={"pos_date": ["between", [from_date, to_date]]},
# 		fields=[
# 			"name", "docstatus", "client_name", "custom_customer_name", "mobile_number",
# 			"total_amount_with_gst", "total_amount_wo_tax", "salestype",
# 			"custom_sales_source", "opportunity",
# 		],
# 		limit_page_length=0,
# 	)
# 	sku_rows = frappe.db.count("POS SKU Details", {"parent": ["in", [p.name for p in pos_list] or [""]]})

# 	# ---------- POS status breakdown (one row per bill, no SKU duplication)
# 	status = {0: [0, 0.0], 1: [0, 0.0], 2: [0, 0.0]}
# 	for p in pos_list:
# 		status[p.docstatus][0] += 1
# 		status[p.docstatus][1] += flt(p.total_amount_with_gst)
# 	live_pos = [p for p in pos_list if p.docstatus != 2]  # revenue excludes cancelled bills

# 	# ---------- Matching keys
# 	pos_by_opp, pos_by_cust, pos_by_phone, pos_by_name = set(), set(), set(), set()
# 	for p in live_pos:
# 		if p.opportunity:
# 			pos_by_opp.add(p.opportunity)
# 		if p.client_name:
# 			pos_by_cust.add(p.client_name)
# 		if phone_key(p.mobile_number):
# 			pos_by_phone.add(phone_key(p.mobile_number))
# 		if name_key(p.custom_customer_name):
# 			pos_by_name.add(name_key(p.custom_customer_name))

# 	opp_lead_ids, opp_phones, converted_opp_phones, converted_opp_leads = set(), set(), set(), set()
# 	opp_converted = 0
# 	for o in opps:
# 		phones = {phone_key(o.contact_mobile), phone_key(o.whatsapp), phone_key(o.phone)} - {None}
# 		is_lead = o.opportunity_from == "Lead" and o.party_name
# 		if is_lead:
# 			opp_lead_ids.add(o.party_name)
# 		opp_phones |= phones
# 		converted = (
# 			o.name in pos_by_opp
# 			or (o.custom_customer and o.custom_customer in pos_by_cust)
# 			or bool(phones & pos_by_phone)
# 			or (name_key(o.customer_name) in pos_by_name if name_key(o.customer_name) else False)
# 		)
# 		if converted:
# 			opp_converted += 1
# 			converted_opp_phones |= phones
# 			if is_lead:
# 				converted_opp_leads.add(o.party_name)

# 	lead_to_opp = lead_to_pos = 0
# 	for l in leads:
# 		phones = {phone_key(l.whatsapp_no), phone_key(l.mobile_no)} - {None}
# 		if l.name in opp_lead_ids or phones & opp_phones:
# 			lead_to_opp += 1
# 		if l.name in converted_opp_leads or phones & (pos_by_phone | converted_opp_phones):
# 			lead_to_pos += 1

# 	# ---------- Revenue by source
# 	rows = {s: {"source": s, "leads": 0, "opps": 0, "pos": 0, "revenue": 0.0, "net": 0.0} for s in SOURCES}
# 	for l in leads:
# 		rows[standard_source(l.source, l.custom_lead_source)]["leads"] += 1
# 	for o in opps:
# 		rows[standard_source(o.custom_lead_source, o.custom_offline_lead_source, o.custom_online_lead_source, o.source)]["opps"] += 1
# 	for p in live_pos:
# 		r = rows[standard_source(p.salestype, p.custom_sales_source)]
# 		r["pos"] += 1
# 		r["revenue"] += flt(p.total_amount_with_gst)
# 		r["net"] += flt(p.total_amount_wo_tax)

# 	total_rev = sum(r["revenue"] for r in rows.values())
# 	total_net = sum(r["net"] for r in rows.values())
# 	for r in rows.values():
# 		r["aov"] = r["revenue"] / r["pos"] if r["pos"] else 0
# 		r["share"] = r["revenue"] * 100 / total_rev if total_rev else 0
# 		r["pos_opp"] = r["pos"] * 100 / r["opps"] if r["opps"] else 0
# 	source_rows = list(rows.values())

# 	n_leads, n_opps, n_pos = len(leads), len(opps), len(live_pos)
# 	pct = lambda a, b: round(a * 100 / b, 2) if b else 0

# 	data = {
# 		"kpi": {
# 			"leads": n_leads,
# 			"opps": n_opps,
# 			"pos": n_pos,
# 			"revenue": total_rev,
# 			"net_revenue": total_net,
# 			"lead_to_opp": pct(lead_to_opp, n_leads),
# 			"lead_to_opp_count": lead_to_opp,
# 			"opp_to_pos": pct(opp_converted, n_opps),
# 			"opp_to_pos_count": opp_converted,
# 			"lead_to_pos": pct(lead_to_pos, n_leads),
# 			"lead_to_pos_count": lead_to_pos,
# 			"submitted": status[1],
# 			"draft": status[0],
# 			"cancelled": status[2],
# 			"sku_rows": sku_rows,
# 			"all_bills": len(pos_list),
# 		},
# 		"sources": source_rows,
# 		"totals": {
# 			"leads": n_leads, "opps": n_opps, "pos": n_pos, "revenue": total_rev, "net": total_net,
# 			"aov": total_rev / n_pos if n_pos else 0,
# 			"pos_opp": pct(n_pos, n_opps),
# 		},
# 	}
# 	data["insights"], data["actions"] = build_text(data)
# 	return data


# def money(v):
# 	v = flt(v)
# 	if v >= 1e7:
# 		return f"₹{v / 1e7:.2f} Cr"
# 	if v >= 1e5:
# 		return f"₹{v / 1e5:.2f} L"
# 	return f"₹{v:,.0f}"


# def build_text(d):
# 	k, src, insights, actions = d["kpi"], d["sources"], [], []
# 	sold = [s for s in src if s["pos"]]

# 	if sold:
# 		top = max(sold, key=lambda s: s["revenue"])
# 		insights.append(
# 			f"{top['source']} brings the most revenue ({top['share']:.2f}% share): {money(top['revenue'])} "
# 			f"from {top['pos']} bills, average {money(top['aov'])}, opportunity-to-POS {top['pos_opp']:.2f}%."
# 		)
# 	by_opps = max(src, key=lambda s: s["opps"])
# 	if by_opps["opps"]:
# 		insights.append(
# 			f"{by_opps['source']} creates the most opportunities ({by_opps['opps']}, "
# 			f"{by_opps['opps'] * 100 / max(k['opps'], 1):.2f}% of all) and {money(by_opps['revenue'])} "
# 			f"from {by_opps['pos']} sales; opportunity-to-POS is {by_opps['pos_opp']:.2f}%."
# 		)
# 		if by_opps["pos_opp"] < 10:
# 			actions.append(
# 				f"Improve follow-up on {by_opps['source']}: {by_opps['opps']} opportunities convert at only "
# 				f"{by_opps['pos_opp']:.2f}%. Set follow-up timelines and use the catalogue to close."
# 			)
# 	by_leads = max((s for s in src if s["source"] != "Unattributed / Direct"), key=lambda s: s["leads"])
# 	if by_leads["leads"]:
# 		insights.append(
# 			f"{by_leads['source']} brings the most tagged leads ({by_leads['leads']}, "
# 			f"{by_leads['leads'] * 100 / max(k['leads'], 1):.2f}% of all) but {by_leads['pos']} POS sales "
# 			f"({by_leads['share']:.2f}% of revenue, average {money(by_leads['aov'])})."
# 		)
# 	if len(sold) > 1:
# 		best = sorted(sold, key=lambda s: s["aov"], reverse=True)[:2]
# 		insights.append(
# 			"Highest average bill: " + " and ".join(f"{s['source']} ({money(s['aov'])})" for s in best) + "."
# 		)
# 		actions.append(
# 			"Grow the highest-value channels: " + " and ".join(f"{s['source']} ({money(s['aov'])} average)" for s in best)
# 			+ " bring the biggest bills, so consider a reward or incentive for them."
# 		)
# 	unat = next(s for s in src if s["source"] == "Unattributed / Direct")
# 	if unat["leads"]:
# 		share = unat["leads"] * 100 / max(k["leads"], 1)
# 		insights.append(f"{unat['leads']} leads ({share:.2f}%) have no source recorded, so their channel can't be measured.")
# 		actions.append(f"Make Source mandatory when creating a Lead: {unat['leads']} leads ({share:.2f}%) have none.")
# 	if k["draft"][0]:
# 		actions.insert(0, f"Review {k['draft'][0]} draft POS bills worth {money(k['draft'][1])}: submit them or cancel stale ones.")
# 	if not insights:
# 		insights.append("No leads, opportunities or POS bills in this date range.")
# 	return insights, actions


# CRM Funnel Dashboard - Lead -> Opportunity -> POS, revenue by source, gold and silver
import re

import frappe
from frappe import _
from frappe.utils import flt, getdate

# Sources come from this Lead field (Select options are read live from the site)
SOURCE_FIELD = "custom_lead_source"
FALLBACK_SOURCES = ["Walk-in", "Google", "Facebook", "Instagram", "WhatsApp", "Website", "Referral"]

# Gold / Silver revenue is decided by this POS field (BillType -> Metal Master).
# Exact names only, so "Silver with Gold" or "Gold Bullion" are not mixed into Gold or Silver.
METAL_FIELD = "billtype"
METAL_NAMES = {"gold": "gold", "silver": "silver"}


def get_source_options():
	"""Sources = the options of Lead > Lead Source (custom_lead_source)."""
	df = frappe.get_meta("Lead").get_field(SOURCE_FIELD)
	options = []
	if df and df.fieldtype == "Select":
		options = [o.strip() for o in (df.options or "").split("\n") if o.strip()]
	elif df and df.fieldtype == "Link" and df.options:
		options = frappe.get_all(df.options, pluck="name", order_by="name")
	return options or list(FALLBACK_SOURCES)


def match_source(lookup, *values):
	"""Return the official source for the first value that matches, else None."""
	for v in values:
		key = str(v or "").strip().lower()
		if key and key in lookup:
			return lookup[key]
	return None


def metal_of(value):
	return METAL_NAMES.get(str(value or "").strip().lower())


def phone_key(value):
	digits = re.sub(r"\D", "", str(value or ""))
	return digits[-10:] if len(digits) >= 10 else None


def name_key(value):
	s = re.sub(r"[^a-z ]", " ", str(value or "").lower())
	s = re.sub(r"^\s*(mrs|mr|ms|miss|dr)\s+", "", s)
	s = " ".join(s.split())
	return s or None


@frappe.whitelist()
def get_dashboard_data(from_date, to_date):
	if getdate(from_date) > getdate(to_date):
		frappe.throw(_("From Date cannot be after To Date"))
	for dt in ("Lead", "Opportunity", "POS"):
		if not frappe.has_permission(dt, "read"):
			frappe.throw(_("You do not have permission to read {0}").format(dt), frappe.PermissionError)

	leads = frappe.get_all(
		"Lead",
		filters={"creation": ["between", [f"{from_date} 00:00:00", f"{to_date} 23:59:59.999999"]]},
		fields=["name", "whatsapp_no", "mobile_no", SOURCE_FIELD],
		limit_page_length=0,
	)
	opps = frappe.get_all(
		"Opportunity",
		filters={"transaction_date": ["between", [from_date, to_date]]},
		fields=[
			"name", "opportunity_from", "party_name", "custom_customer", "customer_name",
			"contact_mobile", "whatsapp", "phone", "custom_lead_source",
		],
		limit_page_length=0,
	)
	pos_list = frappe.get_all(
		"POS",
		filters={"pos_date": ["between", [from_date, to_date]]},
		fields=[
			"name", "docstatus", "client_name", "custom_customer_name", "mobile_number",
			"total_amount_with_gst", "total_amount_wo_tax", "salestype",
			"custom_sales_source", "opportunity", METAL_FIELD,
		],
		limit_page_length=0,
	)
	sku_rows = frappe.db.count("POS SKU Details", {"parent": ["in", [p.name for p in pos_list] or [""]]})

	# ---------- POS status breakdown (one row per bill, no SKU duplication)
	status = {0: [0, 0.0], 1: [0, 0.0], 2: [0, 0.0]}
	for p in pos_list:
		status[p.docstatus][0] += 1
		status[p.docstatus][1] += flt(p.total_amount_with_gst)
	live_pos = [p for p in pos_list if p.docstatus != 2]  # revenue excludes cancelled bills

	# ---------- Gold / Silver revenue (each bill counted once)
	metals = {m: {"pos": 0, "revenue": 0.0, "net": 0.0} for m in ("gold", "silver")}
	for p in live_pos:
		m = metal_of(p.get(METAL_FIELD))
		if m:
			metals[m]["pos"] += 1
			metals[m]["revenue"] += flt(p.total_amount_with_gst)
			metals[m]["net"] += flt(p.total_amount_wo_tax)

	# ---------- Matching keys
	pos_by_opp, pos_by_cust, pos_by_phone, pos_by_name = set(), set(), set(), set()
	for p in live_pos:
		if p.opportunity:
			pos_by_opp.add(p.opportunity)
		if p.client_name:
			pos_by_cust.add(p.client_name)
		if phone_key(p.mobile_number):
			pos_by_phone.add(phone_key(p.mobile_number))
		if name_key(p.custom_customer_name):
			pos_by_name.add(name_key(p.custom_customer_name))

	opp_lead_ids, opp_phones, converted_opp_phones, converted_opp_leads = set(), set(), set(), set()
	opp_converted = 0
	for o in opps:
		phones = {phone_key(o.contact_mobile), phone_key(o.whatsapp), phone_key(o.phone)} - {None}
		is_lead = o.opportunity_from == "Lead" and o.party_name
		if is_lead:
			opp_lead_ids.add(o.party_name)
		opp_phones |= phones
		converted = (
			o.name in pos_by_opp
			or (o.custom_customer and o.custom_customer in pos_by_cust)
			or bool(phones & pos_by_phone)
			or (name_key(o.customer_name) in pos_by_name if name_key(o.customer_name) else False)
		)
		if converted:
			opp_converted += 1
			converted_opp_phones |= phones
			if is_lead:
				converted_opp_leads.add(o.party_name)

	lead_to_opp = lead_to_pos = 0
	for l in leads:
		phones = {phone_key(l.whatsapp_no), phone_key(l.mobile_no)} - {None}
		if l.name in opp_lead_ids or phones & opp_phones:
			lead_to_opp += 1
		if l.name in converted_opp_leads or phones & (pos_by_phone | converted_opp_phones):
			lead_to_pos += 1

	# ---------- Revenue by source (only the sources listed in Lead > Lead Source)
	sources = get_source_options()
	lookup = {s.lower(): s for s in sources}
	rows = {s: {"source": s, "leads": 0, "opps": 0, "pos": 0, "revenue": 0.0, "net": 0.0} for s in sources}
	untagged = {"leads": 0, "opps": 0, "pos": 0, "revenue": 0.0}

	for l in leads:
		src = match_source(lookup, l.get(SOURCE_FIELD))
		if src:
			rows[src]["leads"] += 1
		else:
			untagged["leads"] += 1
	for o in opps:
		src = match_source(lookup, o.custom_lead_source)
		if src:
			rows[src]["opps"] += 1
		else:
			untagged["opps"] += 1
	for p in live_pos:
		src = match_source(lookup, p.salestype, p.custom_sales_source)
		if src:
			r = rows[src]
			r["pos"] += 1
			r["revenue"] += flt(p.total_amount_with_gst)
			r["net"] += flt(p.total_amount_wo_tax)
		else:
			untagged["pos"] += 1
			untagged["revenue"] += flt(p.total_amount_with_gst)

	t_leads = sum(r["leads"] for r in rows.values())
	t_opps = sum(r["opps"] for r in rows.values())
	t_pos = sum(r["pos"] for r in rows.values())
	t_rev = sum(r["revenue"] for r in rows.values())
	t_net = sum(r["net"] for r in rows.values())
	for r in rows.values():
		r["aov"] = r["revenue"] / r["pos"] if r["pos"] else 0
		r["share"] = r["revenue"] * 100 / t_rev if t_rev else 0
		r["pos_opp"] = r["pos"] * 100 / r["opps"] if r["opps"] else 0
	source_rows = list(rows.values())

	# Headline numbers cover everything in the date range (all bills, all sources)
	n_leads, n_opps, n_pos = len(leads), len(opps), len(live_pos)
	total_rev = sum(flt(p.total_amount_with_gst) for p in live_pos)
	total_net = sum(flt(p.total_amount_wo_tax) for p in live_pos)
	pct = lambda a, b: round(a * 100 / b, 2) if b else 0

	data = {
		"kpi": {
			"leads": n_leads,
			"opps": n_opps,
			"pos": n_pos,
			"revenue": total_rev,
			"net_revenue": total_net,
			"gold": metals["gold"],
			"silver": metals["silver"],
			"lead_to_opp": pct(lead_to_opp, n_leads),
			"lead_to_opp_count": lead_to_opp,
			"opp_to_pos": pct(opp_converted, n_opps),
			"opp_to_pos_count": opp_converted,
			"lead_to_pos": pct(lead_to_pos, n_leads),
			"lead_to_pos_count": lead_to_pos,
			"submitted": status[1],
			"draft": status[0],
			"cancelled": status[2],
			"sku_rows": sku_rows,
			"all_bills": len(pos_list),
		},
		"sources": source_rows,
		# Source table total = sum of the listed sources only
		"totals": {
			"leads": t_leads, "opps": t_opps, "pos": t_pos, "revenue": t_rev, "net": t_net,
			"aov": t_rev / t_pos if t_pos else 0,
			"pos_opp": pct(t_pos, t_opps),
		},
		# Records whose source is empty or not one of the listed sources
		"untagged": untagged,
	}
	data["insights"], data["actions"] = build_text(data)
	return data


def money(v):
	v = flt(v)
	if v >= 1e7:
		return f"₹{v / 1e7:.2f} Cr"
	if v >= 1e5:
		return f"₹{v / 1e5:.2f} L"
	return f"₹{v:,.0f}"


def build_text(d):
	k, src, un, insights, actions = d["kpi"], d["sources"], d["untagged"], [], []
	sold = [s for s in src if s["pos"]]

	if sold:
		top = max(sold, key=lambda s: s["revenue"])
		insights.append(
			f"{top['source']} brings the most revenue ({top['share']:.2f}% share): {money(top['revenue'])} "
			f"from {top['pos']} bills, average {money(top['aov'])}, opportunity-to-POS {top['pos_opp']:.2f}%."
		)
	if src:
		by_opps = max(src, key=lambda s: s["opps"])
		if by_opps["opps"]:
			insights.append(
				f"{by_opps['source']} creates the most opportunities ({by_opps['opps']}, "
				f"{by_opps['opps'] * 100 / max(k['opps'], 1):.2f}% of all) and {money(by_opps['revenue'])} "
				f"from {by_opps['pos']} sales; opportunity-to-POS is {by_opps['pos_opp']:.2f}%."
			)
			if by_opps["pos_opp"] < 10:
				actions.append(
					f"Improve follow-up on {by_opps['source']}: {by_opps['opps']} opportunities convert at only "
					f"{by_opps['pos_opp']:.2f}%. Set follow-up timelines and use the catalogue to close."
				)
		by_leads = max(src, key=lambda s: s["leads"])
		if by_leads["leads"]:
			insights.append(
				f"{by_leads['source']} brings the most tagged leads ({by_leads['leads']}, "
				f"{by_leads['leads'] * 100 / max(k['leads'], 1):.2f}% of all) but {by_leads['pos']} POS sales "
				f"({by_leads['share']:.2f}% of revenue, average {money(by_leads['aov'])})."
			)
	if len(sold) > 1:
		best = sorted(sold, key=lambda s: s["aov"], reverse=True)[:2]
		insights.append("Highest average bill: " + " and ".join(f"{s['source']} ({money(s['aov'])})" for s in best) + ".")
		actions.append(
			"Grow the highest-value channels: " + " and ".join(f"{s['source']} ({money(s['aov'])} average)" for s in best)
			+ " bring the biggest bills, so consider a reward or incentive for them."
		)
	if un["leads"]:
		share = un["leads"] * 100 / max(k["leads"], 1)
		insights.append(f"{un['leads']} leads ({share:.2f}%) have no Lead Source, so their channel can't be measured.")
		actions.append(f"Make Lead Source mandatory when creating a Lead: {un['leads']} leads ({share:.2f}%) have none.")
	if k["draft"][0]:
		actions.insert(0, f"Review {k['draft'][0]} draft POS bills worth {money(k['draft'][1])}: submit them or cancel stale ones.")
	if not insights:
		insights.append("No leads, opportunities or POS bills in this date range.")
	return insights, actions