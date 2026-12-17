{
    "name": "ReVive Loyalty",
    "summary": "Points circulaires : réparation, revente, recyclage",
    "version": "19.0.1.0.0",
    "category": "Sales",
    "author": "Groupe 5 - ISG Sousse",
    "depends": ["revive_base", "revive_passport", "website_sale_loyalty", "portal"],
    "data": [
        "security/ir.model.access.csv",
        "data/loyalty_program.xml",
        "views/loyalty_views.xml",
    ],
    "license": "LGPL-3",
    "installable": True,
}
