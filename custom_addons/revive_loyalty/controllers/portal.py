from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class ReviveLoyaltyPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if "points_count" in counters:
            values["points_count"] = request.env["revive.loyalty.transaction"].search_count(
                [("partner_id", "=", request.env.user.partner_id.id)])
        return values

    @http.route("/my/points", type="http", auth="user", website=True)
    def portal_my_points(self, **kw):
        partner = request.env.user.partner_id
        account = request.env["revive.loyalty.account"].sudo().search(
            [("partner_id", "=", partner.id)], limit=1)
        transactions = request.env["revive.loyalty.transaction"].search(
            [("partner_id", "=", partner.id)])
        values = self._prepare_portal_layout_values()
        values.update({
            "account": account,
            "transactions": transactions,
            "page_name": "points",
        })
        return request.render("revive_loyalty.portal_my_points", values)