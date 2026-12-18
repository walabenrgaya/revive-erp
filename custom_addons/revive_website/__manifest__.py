{
    "name": "ReVive Website",
    "summary": "Habillage du site : couleurs, accueil, en-tête, pied de page et boutique",
    "version": "19.0.1.0.0",
    "category": "Website",
    "author": "Groupe 5 - ISG Sousse",
    "depends": ["revive_base", "revive_passport", "revive_loyalty", "website_sale"],
    "data": [
        "views/layout.xml",
        "views/home.xml",
        "views/pages.xml",
        "views/shop.xml",
        "views/credits.xml",
        "data/website_setup.xml",
    ],
    "demo": ["demo/shop_products.xml"],
    "assets": {
        "web._assets_primary_variables": [
            "revive_website/static/src/scss/primary_variables.scss",
        ],
        "web.assets_frontend": [
            "revive_website/static/src/scss/revive.scss",
        ],
    },
    "license": "LGPL-3",
    "installable": True,
}
