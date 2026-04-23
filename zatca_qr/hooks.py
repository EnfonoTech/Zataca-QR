app_name = "zatca_qr"
app_title = "Zatca Qr"
app_publisher = "ramees"
app_description = "Phase 1 QR on print for old invoices"
app_email = "ramees@enfono.com"
app_license = "mit"

# Apps
# ------------------

# Leave empty: ``bench install-app`` validates each ``required_apps`` entry by calling
# GitHub (api.github.com). That breaks offline installs and bad DNS — even for
# ``erpnext``. Ensure **erpnext** + **ksa_compliance** are installed on the site manually.
required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "zatca_qr",
# 		"logo": "/assets/zatca_qr/logo.png",
# 		"title": "Zatca Qr",
# 		"route": "/zatca_qr",
# 		"has_permission": "zatca_qr.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/zatca_qr/css/zatca_qr.css"
# app_include_js = "/assets/zatca_qr/js/zatca_qr.js"

# include js, css files in header of web template
# web_include_css = "/assets/zatca_qr/css/zatca_qr.css"
# web_include_js = "/assets/zatca_qr/js/zatca_qr.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "zatca_qr/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "zatca_qr/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
jinja = {
	"methods": [
		"zatca_qr.jinja_methods.get_zatca_tlv_qr_for_invoice",
		"zatca_qr.jinja_methods.get_phase_2_print_details_if_siaf",
		"zatca_qr.jinja_methods.get_zatca_print_qr_img_src",
	],
}

# Installation
# ------------

# before_install = "zatca_qr.install.before_install"
# after_install = "zatca_qr.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "zatca_qr.uninstall.before_uninstall"
# after_uninstall = "zatca_qr.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "zatca_qr.utils.before_app_install"
# after_app_install = "zatca_qr.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "zatca_qr.utils.before_app_uninstall"
# after_app_uninstall = "zatca_qr.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "zatca_qr.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"zatca_qr.tasks.all"
# 	],
# 	"daily": [
# 		"zatca_qr.tasks.daily"
# 	],
# 	"hourly": [
# 		"zatca_qr.tasks.hourly"
# 	],
# 	"weekly": [
# 		"zatca_qr.tasks.weekly"
# 	],
# 	"monthly": [
# 		"zatca_qr.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "zatca_qr.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "zatca_qr.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "zatca_qr.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["zatca_qr.utils.before_request"]
# after_request = ["zatca_qr.utils.after_request"]

# Job Events
# ----------
# before_job = ["zatca_qr.utils.before_job"]
# after_job = ["zatca_qr.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"zatca_qr.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

