### Zatca Qr

Phase 1 QR on print for old invoices

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench --site <yoursite> install-app zatca_qr
bench --site <yoursite> clear-cache
```

Install **erpnext** and **ksa_compliance** on the site first. This app intentionally sets `required_apps = []` in `hooks.py` so `bench install-app` does **not** call GitHub (`api.github.com`) — listing dependencies there causes failures offline or when DNS cannot resolve GitHub.

### Print format (Jinja)

Copy `zatca_qr/print_format_snippet.html` into your **Sales Invoice** or **POS Invoice** custom print format. Prefer **`get_zatca_print_qr_img_src(doc)`** (single `<img src>` value). After changing hooks, run **`bench clear-cache`**.

If QR is still blank: ensure **VAT** is set on **ZATCA Phase 1 Business Settings** (even when **Disabled**) or on **ZATCA Business Settings** (Phase 2). When Phase 1 is disabled and **no** Phase 2 settings exist, the app rebuilds the Phase-1 TLV QR using the **disabled** Phase 1 VAT + invoice totals.

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/zatca_qr
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
