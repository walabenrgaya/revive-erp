from odoo import fields, models


class RepairOrder(models.Model):
    _inherit = "repair.order"

    x_passport_id = fields.Many2one(
        "revive.passport", string="Passeport", related="lot_id.x_passport_id")

    def action_open_passport(self):
        """Bouton intelligent « Passeport » de l'ordre de réparation."""
        self.ensure_one()
        return self.lot_id.action_open_passport()
