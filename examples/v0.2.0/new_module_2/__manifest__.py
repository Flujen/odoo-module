{
    "name": "New module 2",
    "summary": "New module 2",
    "category": "Uncategorized",
    "version": "19.0.1.0.0",
    "author": "Flujen",
    "website": "https://github.com/Flujen",
    "license": "LGPL-3",
    "depends": ["web"],
    "data": [
        "security/ir.model.access.csv",
        "data/ir_config_parameter_data.xml",
        "views/new_module_2_views.xml",
        "wizard/new_module_2_wizard_views.xml",
        "report/new_module_2_report.xml",
    ],
    "demo": ["demo/new_module_2_demo.xml"],
    "assets": {
        "web.assets_backend": [
            "new_module_2/static/src/js/*.js",
            "new_module_2/static/src/scss/*.scss",
        ],
    },
    "installable": True,
}
