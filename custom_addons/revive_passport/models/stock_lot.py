from odoo import fields, models


class StockLot(models.Model):
    _inherit = "stock.lot"

    x_passport_id = fields.Many2one(
        "revive.passport", string="Passeport", copy=False, index=True)

    def action_open_passport(self):
        """Bouton intelligent « Passeport » de la fiche numéro de série."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Passeport",
            "res_model": "revive.passport",
            "res_id": self.x_passport_id.id,
            "view_mode": "form",
        }
