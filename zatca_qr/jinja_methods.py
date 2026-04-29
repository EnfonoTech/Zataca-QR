"""
Jinja helpers for ZATCA print (Phase 2 SIAF QR + legacy Phase-1-style TLV after migration).

Depends on ``ksa_compliance`` for ``generate_decoded_string``, ``generate_qrcode``, and Phase 1 ``get_qr_inputs``. ``format_date`` is inlined to support older ``ksa_compliance`` versions where it isn't exported.

Example print HTML: ``zatca_qr/print_format_snippet.html``.
"""

from __future__ import annotations

import datetime
from typing import Optional, cast

import frappe
from erpnext.accounts.doctype.pos_invoice.pos_invoice import POSInvoice
from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice
from frappe.model.document import Document
from frappe.utils.data import get_time, getdate

from ksa_compliance.jinja import (
	generate_decoded_string,
	generate_qrcode,
	get_qr_inputs,
)
from ksa_compliance.ksa_compliance.doctype.zatca_business_settings.zatca_business_settings import (
	ZATCABusinessSettings,
)


def format_date(date: str, time: str) -> str:
	"""ZATCA TLV timestamp: ``YYYY-MM-DDTHH:MM:SSZ`` (UTC). Inlined so older ``ksa_compliance`` builds that don't export this helper still work."""
	posting_date = getdate(date)
	t = get_time(time)
	combined = datetime.datetime.combine(posting_date, t)
	return combined.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get_sales_or_pos_invoice(invoice_name: str) -> SalesInvoice | POSInvoice | None:
	if frappe.db.exists("POS Invoice", invoice_name):
		return cast(POSInvoice, frappe.get_doc("POS Invoice", invoice_name))
	if frappe.db.exists("Sales Invoice", invoice_name):
		return cast(SalesInvoice, frappe.get_doc("Sales Invoice", invoice_name))
	return None


def _get_zatca_business_settings_for_tlv(company: str) -> ZATCABusinessSettings | None:
	"""Any usable ZATCA Business Settings row for TLV (print). Does not require ``enable_zatca_integration``."""
	name = frappe.db.get_value(
		"ZATCA Business Settings",
		{"company": company, "status": "Active"},
		"name",
		order_by="modified desc",
	)
	if not name:
		name = frappe.db.get_value(
			"ZATCA Business Settings",
			{"company": company},
			"name",
			order_by="modified desc",
		)
	if not name:
		return None
	return cast(ZATCABusinessSettings, frappe.get_doc("ZATCA Business Settings", name))


def get_qr_inputs_phase_2_tlv_fallback(invoice_name: str) -> list | None:
	"""
	Build Phase-1-style TLV inputs using **ZATCA Business Settings** (Phase 2 seller/VAT).

	Used when ``get_qr_inputs`` returns None: Phase 1 row missing or status is Disabled.
	Print-only: does **not** require ``enable_zatca_integration`` so QR still renders when that
	box is unchecked but master data (VAT, seller name) exists.
	"""
	invoice_doc = _get_sales_or_pos_invoice(invoice_name)
	if not invoice_doc:
		return None

	company = invoice_doc.company

	phase_1_name = frappe.db.get_value("ZATCA Phase 1 Business Settings", {"company": company}, "name")
	if phase_1_name:
		phase_1_status = frappe.db.get_value(
			"ZATCA Phase 1 Business Settings", phase_1_name, "status"
		)
		if phase_1_status != "Disabled":
			return None

	settings = _get_zatca_business_settings_for_tlv(company)
	if not settings:
		return None

	seller_name = settings.seller_name or company
	seller_vat_reg_no = settings.vat_registration_number
	if not seller_vat_reg_no:
		return None

	time = invoice_doc.posting_time
	timestamp = format_date(invoice_doc.posting_date, time)
	return [
		seller_name,
		seller_vat_reg_no,
		timestamp,
		invoice_doc.grand_total,
		invoice_doc.total_taxes_and_charges,
	]


def get_qr_inputs_phase_1_disabled_no_phase2_fallback(invoice_name: str) -> list | None:
	"""
	TLV using **VAT from ZATCA Phase 1 Business Settings** when status is **Disabled**.

	Used when there is **no ZATCA Business Settings** (Phase 2) for the company —
	``get_qr_inputs`` already returned None because Phase 1 is disabled, and Phase 2 TLV has
	no seller/VAT source. Matches ``ksa_compliance`` Phase 1 encoding (seller name = company link).
	"""
	invoice_doc = _get_sales_or_pos_invoice(invoice_name)
	if not invoice_doc:
		return None

	company = invoice_doc.company

	if _get_zatca_business_settings_for_tlv(company):
		return None

	phase_1_name = frappe.db.get_value(
		"ZATCA Phase 1 Business Settings", {"company": company}, "name"
	)
	if not phase_1_name:
		return None

	p1 = frappe.get_doc("ZATCA Phase 1 Business Settings", phase_1_name)
	if p1.status != "Disabled":
		return None

	vat = p1.vat_registration_number
	if not vat:
		return None

	seller_name = company
	time = invoice_doc.posting_time
	timestamp = format_date(invoice_doc.posting_date, time)
	return [
		seller_name,
		vat,
		timestamp,
		invoice_doc.grand_total,
		invoice_doc.total_taxes_and_charges,
	]


def get_zatca_tlv_qr_for_invoice(invoice_name: str) -> str | None:
	"""
	Phase-1-style ZATCA TLV QR as PNG **base64** (same shape as ``get_zatca_phase_1_qr_for_invoice``).

	1. Active Phase 1 via ``ksa_compliance.get_qr_inputs``.
	2. Phase 2 seller/VAT when Phase 1 is Disabled and Phase 2 settings exist.
	3. Disabled Phase 1 VAT when **no** Phase 2 Business Settings row exists (legacy print).
	"""
	values = get_qr_inputs(invoice_name)
	if values is None:
		values = get_qr_inputs_phase_2_tlv_fallback(invoice_name)
	if values is None:
		values = get_qr_inputs_phase_1_disabled_no_phase2_fallback(invoice_name)
	if values is None:
		return None
	decoded_string = generate_decoded_string(values)
	return generate_qrcode(decoded_string)


def get_phase_2_print_details_if_siaf(doc: SalesInvoice | POSInvoice) -> Optional[dict]:
	"""
	Like ``ksa_compliance.jinja.get_phase_2_print_format_details`` but:

	- Returns ``None`` if there is no **Sales Invoice Additional Fields** row (no crash).
	- If full Phase 2 details are unavailable (e.g. ``enable_zatca_integration`` unchecked),
	  still returns ``{"siaf": doc}`` so ``siaf.qr_image_src`` works when QR data exists on SIAF.
	"""
	from ksa_compliance.jinja import get_phase_2_print_format_details

	if not frappe.db.exists("Sales Invoice Additional Fields", {"sales_invoice": doc.name}):
		return None

	details = get_phase_2_print_format_details(doc)
	if details:
		return details

	siaf_name = frappe.db.get_value(
		"Sales Invoice Additional Fields",
		{"sales_invoice": doc.name},
		"name",
		order_by="modified desc",
	)
	if not siaf_name:
		return None

	siaf = frappe.get_doc("Sales Invoice Additional Fields", siaf_name)
	return frappe._dict(
		settings=None,
		address={},
		seller_other_id=None,
		seller_other_id_name=None,
		buyer_other_id=None,
		buyer_other_id_name=None,
		siaf=siaf,
	)


def get_zatca_print_qr_img_src(doc: Document) -> str | None:
	"""
	Single **src** value for ``<img src="...">``: Phase 2 generated QR from SIAF if present,
	else TLV PNG (base64 data URI). Works for Sales Invoice and POS Invoice.
	"""
	if doc.doctype not in ("Sales Invoice", "POS Invoice"):
		return None

	inv = cast(SalesInvoice | POSInvoice, doc)
	details = get_phase_2_print_details_if_siaf(inv)
	if details and details.siaf:
		src = getattr(details.siaf, "qr_image_src", None)
		if src:
			return src

	tlv_b64 = get_zatca_tlv_qr_for_invoice(doc.name)
	if tlv_b64:
		return f"data:image/png;base64,{tlv_b64}"
	return None
