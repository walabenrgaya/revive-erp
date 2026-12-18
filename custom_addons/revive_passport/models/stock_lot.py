from odoo import api, fields, models


class StockLot(models.Model):
    _inherit = "stock.lot"

    x_passport_id = fields.Many2one(
        "revive.passport", string="Passeport", copy=False, index=True)

    @api.model_create_multi
    def create(self, vals_list):
        lots = super().create(vals_list)
        # Numéro créé avec un passeport existant (workflow 2 : produit reconditionné) :
        # le passeport suit le nouveau numéro et garde tout son historique.
        for lot in lots.filtered("x_passport_id"):
            lot.x_passport_id.sudo().lot_id = lot
        # Sinon, un passeport par numéro de série d'appareil (les pièces n'en ont pas).
        # sudo : la réception peut être validée par un utilisateur du stock
        # qui n'est pas dans les groupes ReVive.
        devices = lots.filtered(
            lambda lot: not lot.x_passport_id and lot.product_id.tracking == "serial")
        if devices:
            self.env["revive.passport"].sudo().create(
                [{"lot_id": lot.id} for lot in devices])
        return lots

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
