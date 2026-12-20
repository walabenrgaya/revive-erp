{
    "name": "ReVive Base",
    "summary": "Socle commun de ReVive : modules natifs, champs partagés, configuration et données de démo",
    "description": """
Module commun du projet ReVive (réparation, rachat et reconditionnement d'appareils).

Installer ce module installe d'un coup tous les modules natifs dont le projet a besoin :
Réparation, Inventaire, Achats, Ventes, Facturation, CRM, Site web, eCommerce,
Fidélité et Automatisations. Les autres modules ReVive (revive_passport, revive_loyalty)
dépendent de celui-ci.
""",
    "version": "19.0.1.0.0",
    "category": "Services",
    "author": "Groupe 5 — ISG Sousse",
    "license": "LGPL-3",
    "depends": [
        "repair",
        "stock",
        "purchase",
        "sale_management",
        "account",
        "crm",
        "website_crm",
        "website_sale",
        "loyalty",
        "website_sale_loyalty",
        "base_automation",
    ],
          "data": [
        "security/ir.model.access.csv",
        "views/repair_order_views.xml",
        "views/website_chat_widget.xml",
        "data/currency.xml",
        "data/company.xml",
        "data/crm_data.xml",
        "data/users_data.xml",
        "data/n8n_rights.xml",
        "data/product_data.xml",
        "data/automation_rules.xml",
        "views/diagnostic_page.xml",
        "views/diagnostic_data.xml",
         "views/crm_lead_views.xml",
    ],
    "demo": [
        "demo/devices.xml",
    ],
    "installable": True,
    "application": True,
}



