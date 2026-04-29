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

Install **erpnext** on the site first. **`ksa_compliance` is optional at the Python level** — `zatca_qr` no longer imports any function from it, so version drift between dev and prod won't break print. The app still reuses `ksa_compliance`'s DocTypes (`ZATCA Phase 1 Business Settings`, `ZATCA Business Settings`, `Sales Invoice Additional Fields`); install `ksa_compliance` if those DocTypes don't already exist on the site. `required_apps = []` in `hooks.py` keeps `bench install-app` from calling GitHub (`api.github.com`).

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
