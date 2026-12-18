{
    "name": "ReVive Loyalty",
    "summary": "Points circulaires : réparation, revente, recyclage",
    "version": "19.0.1.0.0",
    "category": "Sales",
    "author": "Groupe 5 - ISG Sousse",
    "depends": ["revive_base", "revive_passport", "website_sale_loyalty", "portal", "repair"],
    "data": [
        "security/ir.model.access.csv",
        "security/loyalty_security.xml",
        "data/loyalty_program.xml",
        "data/loyalty_params.xml",
        "views/loyalty_views.xml",
        "views/res_partner_views.xml",
        "views/portal_templates.xml",
    ],
    "license": "LGPL-3",
    "installable": True,
}