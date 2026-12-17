from odoo import fields, models


class RepairOrder(models.Model):
    _inherit = "repair.order"

    x_passport_id = fields.Many2one(
        "revive.passport", string="Passeport", related="lot_id.x_passport_id")

    def action_open_passport(self):
        """Bouton intelligent « Passeport » de l'ordre de réparation."""
        self.ensure_one()
        return self.lot_id.action_open_passport()

    def action_repair_done(self):
        # Le bouton « Terminer » appelle action_repair_end, qui vérifie l'ordre puis appelle
        # action_repair_done : c'est ici que la réparation est vraiment clôturée.
        res = super().action_repair_done()
        for repair in self.filtered(lambda r: r.lot_id.x_passport_id):
            passport = repair.lot_id.x_passport_id.sudo()
            parts = repair.move_ids.filtered(
                lambda m: m.repair_line_type == "add" and m.state == "done").product_id
            if parts:
                description = "Pièces remplacées : " + ", ".join(parts.mapped("name"))
            else:
                description = "Réparation sans changement de pièce"
            passport._add_event(
                "repair", description, parts=parts,
                partner=repair.partner_id if repair.x_intervention_type == "client" else None)

            values = {}
            if repair.x_grade:
                values["grade"] = repair.x_grade
            if repair.x_battery_health:
                values["battery_health"] = repair.x_battery_health
            if repair.x_irreparable:
                values["state"] = "donor"
            elif repair.x_intervention_type == "client":
                # L'appareil d'un client est réparé puis rendu (docs/passport.md §6)
                values["state"] = "returned"
            passport.write(values)
        return res
