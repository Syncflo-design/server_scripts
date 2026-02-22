app_name = "server_scripts"
app_title = "Server Scripts"
app_publisher = "Paul Christian Mata"
app_description = "External Libraries to import in server script"
app_email = "matapaulchristian@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "server_scripts",
# 		"logo": "/assets/server_scripts/logo.png",
# 		"title": "Server Scripts",
# 		"route": "/server_scripts",
# 		"has_permission": "server_scripts.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/server_scripts/css/server_scripts.css"
# app_include_js = "/assets/server_scripts/js/server_scripts.js"

# include js, css files in header of web template
# web_include_css = "/assets/server_scripts/css/server_scripts.css"
# web_include_js = "/assets/server_scripts/js/server_scripts.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "server_scripts/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
page_js = {"point-of-sale" : "public/js/pos.js"}

# include js in doctype views
doctype_js = {
    "Data Export" : "public/js/export.js",
    "Item": "public/js/item.js"
    }
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "server_scripts/public/icons.svg"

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
# jinja = {
# 	"methods": "server_scripts.utils.jinja_methods",
# 	"filters": "server_scripts.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "server_scripts.install.before_install"
# after_install = "server_scripts.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "server_scripts.uninstall.before_uninstall"
# after_uninstall = "server_scripts.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "server_scripts.utils.before_app_install"
# after_app_install = "server_scripts.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "server_scripts.utils.before_app_uninstall"
# after_app_uninstall = "server_scripts.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "server_scripts.notifications.get_notification_config"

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
# 	'DataExporter': "server_scripts.public.py.exporter.CustomDataExporter"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Item Attribute": {
		"on_update": "server_scripts.server_scripts.read_excel.item_attribute_update",
	}
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	# "all": [
# 	# 	"server_scripts.tasks.all"
# 	# ],
# 	# "daily": [
# 	# 	"server_scripts.tasks.daily"
# 	# ],
# 	# "hourly": [
# 	# 	"server_scripts.tasks.hourly"
# 	# ],
# 	# "weekly": [
# 	# 	"server_scripts.tasks.weekly"
# 	# ],
# 	# "monthly": [
# 	# 	"server_scripts.tasks.monthly"
# 	# ],
#     "cron": {
#         "* * * * *": [
#             "server_scripts.server_scripts.read_excel.read_excel"
#         ]
#     }
# }

# Testing
# -------

# before_tests = "server_scripts.install.before_tests"

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
	"frappe.core.doctype.data_export.exporter.export_data": "server_scripts.public.py.exporter.export_data_custom"
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "server_scripts.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["server_scripts.utils.before_request"]
# after_request = ["server_scripts.utils.after_request"]

# Job Events
# ----------
# before_job = ["server_scripts.utils.before_job"]
# after_job = ["server_scripts.utils.after_job"]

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
# 	"server_scripts.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

fixtures = [
    {
        "doctype": "Workflow State",
        "filters": [
            ["name", "in", ["Cancelled","Received","Issued"]]
        ]
    },{
        "doctype": "Workflow",
        "filters": [
            ["name", "in", ["Stock Transfer Workflow"]]
        ]
    }
]