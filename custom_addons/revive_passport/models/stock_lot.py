from odoo import fields, models


class StockLot(models.Model):
    _inherit = "stock.lot"

    x_passport_id = fields.Many2one(
        "revive.passport", string="Passeport", copy=False, index=True)
