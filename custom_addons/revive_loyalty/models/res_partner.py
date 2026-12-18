from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    x_loyalty_tier = fields.Selection(
        [("bronze", "Bronze"), ("silver", "Argent"), ("gold", "Or")],
        string="Niveau ReVive", compute="_compute_x_loyalty_tier")

    def _compute_x_loyalty_tier(self):
        # Lu depuis revive.loyalty.account (sudo : tout utilisateur qui voit
        # la fiche client peut voir son niveau, sans droits sur la fidélité)
        accounts = self.env["revive.loyalty.account"].sudo().search(
            [("partner_id", "in", self._origin.ids)])
        tiers = {a.partner_id.id: a.tier for a in accounts}
        for partner in self:
            partner.x_loyalty_tier = tiers.get(partner._origin.id, False)