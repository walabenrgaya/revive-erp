from odoo import models


class RepairOrder(models.Model):
    _inherit = "repair.order"

    def action_repair_done(self):
        # super() : la surcharge d'Amal (revive_passport) s'exécute aussi
        res = super().action_repair_done()
        Account = self.env["revive.loyalty.account"].sudo()
        Transaction = self.env["revive.loyalty.transaction"].sudo()
        for r in self.filtered(lambda r: r.x_intervention_type == "client"
                               and r.partner_id and r.state == "done"):
            # Une même réparation ne crédite jamais deux fois
            if Transaction.search_count([("origin", "=", "repair"), ("ref", "=", r.name)]):
                continue
            Account.credit_for_origin(
                r.partner_id.id, "repair", r.name, r.lot_id.x_passport_id.id or False)
        return res