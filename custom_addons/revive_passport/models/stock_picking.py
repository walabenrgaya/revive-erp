from odoo import models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def _action_done(self):
        # Une réception déjà terminée n'est pas traitée une 2e fois (pas de doublon)
        todo = self.filtered(lambda p: p.state != "done")
        res = super()._action_done()
        # Rachat : réception d'un bon d'achat contenant un appareil avec numéro de série
        for picking in todo.filtered(
                lambda p: p.purchase_id and p.picking_type_code == "incoming"):
            seller = picking.purchase_id.partner_id
            for line in picking.move_line_ids.filtered(
                    lambda ml: ml.lot_id and ml.product_id.tracking == "serial"):
                passport = line.lot_id.sudo().x_passport_id
                if not passport:
                    continue
                passport._add_event(
                    "buyback",
                    f"Appareil racheté par ReVive (bon {picking.purchase_id.name})",
                    partner=seller)
                # Appareil déjà vendu ou rendu puis racheté : il revient en atelier
                passport.state = "in_repair"
                self.env["repair.order"].sudo().create({
                    "product_id": line.product_id.id,
                    "lot_id": line.lot_id.id,
                    "product_qty": 1,
                    "x_intervention_type": "refurbish",
                    "internal_notes": f"Reconditionnement après le rachat {picking.purchase_id.name}",
                })
        # Vente : un appareil remis en vente est livré au client, il passe à « Vendu »
        for picking in todo.filtered(
                lambda p: p.state == "done" and p.picking_type_code == "outgoing"):
            passports = picking.move_line_ids.lot_id.sudo().x_passport_id
            passports.filtered(lambda p: p.state == "for_sale").state = "sold"
        return res
