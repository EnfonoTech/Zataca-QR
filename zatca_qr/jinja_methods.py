"""
Jinja helpers for ZATCA print (Phase 2 SIAF QR + legacy Phase-1-style TLV).

Self-contained: no Python imports from ``ksa_compliance``. Only DocType + field names
are reused (``ZATCA Phase 1 Business Settings``, ``ZATCA Business Settings``,
``Sales Invoice Additional Fields``). TLV encoding mirrors the upstream Phase 1 helper.

Example print HTML: ``zatca_qr/print_format_snippet.html``.
"""

from __future__ import annotations

import base64
import datetime
from base64 import b64encode
from io import BytesIO
from typing import Optional, cast

import frappe
import pyqrcode
from erpnext.accounts.doctype.pos_invoice.pos_invoice import POSInvoice
from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice
from frappe.model.document import Document
from frappe.utils.data import get_time, getdate


def format_date(date: str, time: str) -> str:
	"""ZATCA TLV timestamp: ``YYYY-MM-DDTHH:MM:SSZ`` (UTC)."""
	posting_date = getdate(date)
	t = get_time(time)
	combined = datetime.datetime.combine(posting_date, t)
	return combined.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def encode_input(value, tag) -> str:
	"""TLV field: tag byte + length byte + UTF-8 value, all hex. Matches upstream Phase 1 encoding (``tag`` is passed as ``[int]``)."""
	encoded_tag = bytes(tag).hex()
	if isinstance(value, str):
		encoded_value_bytes = value.encode("utf-8")
	else:
		encoded_value_bytes = str(value).encode("utf-8")
	encoded_length = bytes([len(encoded_value_bytes)]).hex()
	return encoded_tag + encoded_length + encoded_value_bytes.hex()


def generate_decoded_string(values: list) -> str:
	"""Concatenate TLV fields and base64-encode — ZATCA Phase 1 QR payload."""
	encoded_text = ""
	for tag, value in enumerate(values, 1):
		encoded_text += encode_input(value, [tag])
	return b64encode(bytes.fromhex(encoded_text)).decode()


def generate_qrcode(data: str) -> str | None:
	"""PNG (base64) of ``data`` rendered as QR. ``None`` for empty input."""
	if not data:
		return None
	qr = pyqrcode.create(data)
	with BytesIO() as buffer:
		qr.png(buffer, scale=7)
		buffer.seek(0)
		return base64.b64encode(buffer.getvalue()).decode("utf-8")


def _get_sales_or_pos_invoice(invoice_name: str) -> SalesInvoice | POSInvoice | None:
	if frappe.db.exists("POS Invoice", invoice_name):
		return cast(POSInvoice, frappe.get_doc("POS Invoice", invoice_name))
	if frappe.db.exists("Sales Invoice", invoice_name):
		return cast(SalesInvoice, frappe.get_doc("Sales Invoice", invoice_name))
	return None


def _get_zatca_business_settings_for_tlv(company: str):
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
	return frappe.get_doc("ZATCA Business Settings", name)


def get_qr_inputs_phase_1_active(invoice_name: str) -> list | None:
	"""TLV inputs from an **Active** Phase 1 settings row. Mirrors upstream ``get_qr_inputs``."""
	invoice_doc = _get_sales_or_pos_invoice(invoice_name)
	if not invoice_doc:
		return None

	seller_name = invoice_doc.company
	phase_1_name = frappe.db.get_value(
		"ZATCA Phase 1 Business Settings", {"company": seller_name}, "name"
	)
	if not phase_1_name:
		return None

	p1 = frappe.get_doc("ZATCA Phase 1 Business Settings", phase_1_name)
	if p1.status == "Disabled":
		return None

	seller_vat_reg_no = p1.vat_registration_number
	if not seller_vat_reg_no:
		return None

	timestamp = format_date(invoice_doc.posting_date, invoice_doc.posting_time)
	return [
		seller_name,
		seller_vat_reg_no,
		timestamp,
		invoice_doc.grand_total,
		invoice_doc.total_taxes_and_charges,
	]


def get_qr_inputs_phase_2_tlv_fallback(invoice_name: str) -> list | None:
	"""
	Build Phase-1-style TLV inputs using **ZATCA Business Settings** (Phase 2 seller/VAT).

	Used when the active-Phase-1 path returns None: Phase 1 row missing or status Disabled.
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

	timestamp = format_date(invoice_doc.posting_date, invoice_doc.posting_time)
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
	the active-Phase-1 path already returned None because Phase 1 is disabled, and Phase 2 TLV has
	no seller/VAT source. Seller name = company link (Phase 1 encoding).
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

	timestamp = format_date(invoice_doc.posting_date, invoice_doc.posting_time)
	return [
		company,
		vat,
		timestamp,
		invoice_doc.grand_total,
		invoice_doc.total_taxes_and_charges,
	]


def get_zatca_tlv_qr_for_invoice(invoice_name: str) -> str | None:
	"""
	Phase-1-style ZATCA TLV QR as PNG **base64**.

	1. Active Phase 1 row.
	2. Phase 2 seller/VAT when Phase 1 is Disabled and Phase 2 settings exist.
	3. Disabled Phase 1 VAT when **no** Phase 2 Business Settings row exists (legacy print).
	"""
	values = get_qr_inputs_phase_1_active(invoice_name)
	if values is None:
		values = get_qr_inputs_phase_2_tlv_fallback(invoice_name)
	if values is None:
		values = get_qr_inputs_phase_1_disabled_no_phase2_fallback(invoice_name)
	if values is None:
		return None
	return generate_qrcode(generate_decoded_string(values))


def get_phase_2_print_details_if_siaf(doc: SalesInvoice | POSInvoice) -> Optional[dict]:
	"""
	Returns ``{"siaf": <SIAF doc>, ...}`` when a **Sales Invoice Additional Fields** row exists,
	so templates can use ``siaf.qr_image_src`` (Phase 2). Returns ``None`` otherwise.
	"""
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
