from odoo import http
from odoo.http import request


class PassportController(http.Controller):

    @http.route("/passport/<string:token>", type="http", auth="public",
                website=True, sitemap=False)
    def passport_page(self, token, **kw):
        # sudo : le visiteur n'est pas connecté. Le template ne reçoit que
        # _get_public_data(), qui ne contient aucune donnée personnelle.
        passport = request.env["revive.passport"].sudo().search(
            [("token", "=", token)], limit=1)
        if not passport:
            return request.not_found()
        response = request.render("revive_passport.passport_public_page", {
            "passport": passport._get_public_data(),
        })
        # La page s'ouvre avec le QR code, pas depuis un moteur de recherche
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response
