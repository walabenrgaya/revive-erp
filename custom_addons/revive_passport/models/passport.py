import secrets

from odoo import fields, models


class Passport(models.Model):
    _name = "revive.passport"
    _description = "Passeport produit"
    _order = "id desc"

    name = fields.Char("Numéro de série", related="lot_id.name", store=True)
    lot_id = fields.Many2one(
        "stock.lot", string="Appareil", required=True, ondelete="cascade", index=True)
    product_id = fields.Many2one(
        "product.product", string="Modèle", related="lot_id.product_id", store=True)
    category_id = fields.Many2one("revive.device.category", string="Catégorie")
    token = fields.Char(
        "Jeton public", default=lambda self: secrets.token_urlsafe(16),
        required=True, readonly=True, copy=False, index=True)
    grade = fields.Selection([("A", "A"), ("B", "B"), ("C", "C")], string="Grade")
    battery_health = fields.Integer("État de la batterie (%)")
    state = fields.Selection(
        [
            ("in_repair", "En atelier"),
            ("for_sale", "En vente"),
            ("sold", "Vendu"),
            ("donor", "Donneur"),
            ("returned", "Rendu au client"),
        ],
        string="État", default="in_repair", required=True)
    event_ids = fields.One2many(
        "revive.passport.event", "passport_id", string="Historique")

    # Ces trois champs seront calculés à la tâche 18.
    co2_saved_kg = fields.Float("CO₂ économisé (kg)", readonly=True)
    waste_saved_kg = fields.Float("Déchets évités (kg)", readonly=True)
    qr_url = fields.Char("Adresse du QR code", readonly=True)

    _token_uniq = models.Constraint("unique(token)", "Jeton déjà utilisé")
