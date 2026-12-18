from odoo import models
from odoo.exceptions import UserError


class PassportWorkflow2(models.Model):
    """Méthode de stock du workflow 2 (tâche 14), appelée par n8n."""

    _inherit = "revive.passport"

    def wf2_add_parts(self, part_ids):
        """Branche « donneur » : ajoute 1 exemplaire de chaque pièce récupérable au stock.

        Un ajustement d'inventaire par pièce, comme dans l'appli Inventaire : le
        mouvement est tracé. Tout est fait dans une seule transaction.
        """
        self.ensure_one()
        self.check_access("write")
        warehouse = self.env["stock.warehouse"].sudo().search(
            [("company_id", "=", self.env.company.id)], limit=1)
        if not warehouse:
            raise UserError("Aucun entrepôt pour la société")
        location = warehouse.lot_stock_id
        parts = self.env["product.product"].sudo().browse(
            [int(p) for p in part_ids or []]).exists().filtered(
            lambda p: p.is_storable and p.tracking == "none")
        for part in parts:
            on_hand = part.with_context(location=location.id).qty_available
            self.env["stock.quant"].sudo().with_context(inventory_mode=True).create({
                "product_id": part.id,
                "location_id": location.id,
                "inventory_quantity": on_hand + 1,
            }).action_apply_inventory()
        return {"parts": parts.mapped("name"), "count": len(parts)}
