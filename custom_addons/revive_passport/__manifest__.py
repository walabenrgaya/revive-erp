{
    "name": "ReVive Passport",
    "version": "19.0.1.0.0",
    "summary": "Passeport produit des appareils réparés et reconditionnés",
    "author": "Groupe 5 - ISG Sousse",
    "depends": ["revive_base", "website", "repair", "purchase_stock"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/device_categories.xml",
        "report/passport_label.xml",
        "views/passport_views.xml",
        "views/passport_public_page.xml",
        "views/impact_views.xml",
    ],
    "demo": ["demo/impact_demo.xml"],
    "application": True,
    "license": "LGPL-3",
}
