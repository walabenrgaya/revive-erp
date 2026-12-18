from odoo import http
from odoo.http import request


def french_number(value):
    """527.1 -> 527,1 et 12.0 -> 12"""
    return f"{value:,.1f}".replace(",", " ").replace(".", ",").removesuffix(",0")


class ReviveHome(http.Controller):

    @http.route("/credits-photos", type="http", auth="public", website=True, sitemap=False)
    def photo_credits(self, **kw):
        return request.render("revive_website.photo_credits")

    @http.route("/accueil", type="http", auth="public", website=True, sitemap=False)
    def home(self, **kw):
        impact = request.env["revive.passport"].get_impact_totals()
        products = request.env["product.template"].search(
            request.website.sale_product_domain(), order="website_sequence, id desc", limit=4)
        params = request.env["ir.config_parameter"].sudo()
        return request.render("revive_website.home", {
            "impact": {
                "devices": impact["devices"],
                "co2": french_number(impact["co2_kg"]),
                "waste": french_number(impact["waste_kg"]),
            },
            "products": products,
            "prices": products._get_sales_prices(request.website),
            "points": {
                key: params.get_param(f"revive_loyalty.points_{key}", "0")
                for key in ("repair", "buyback", "recycling")
            },
        })
