from odoo import fields, models


class PassportEvent(models.Model):
    _name = "revive.passport.event"
    _description = "Événement du passeport"
    _order = "date, id"

    passport_id = fields.Many2one(
        "revive.passport", string="Passeport", required=True, ondelete="cascade", index=True)
    date = fields.Datetime("Date", default=fields.Datetime.now, required=True)
    event_type = fields.Selection(
        [
            ("diagnostic", "Diagnostic"),
            ("repair", "Réparation"),
            ("test", "Test"),
            ("resale", "Remise en vente"),
            ("buyback", "Rachat"),
            ("donor", "Classé donneur"),
        ],
        string="Type", required=True)
    description = fields.Text("Description")
    part_ids = fields.Many2many("product.product", string="Pièces utilisées")
    # Donnée personnelle : ne jamais l'afficher sur la page publique.
    partner_id = fields.Many2one("res.partner", string="Propriétaire")
