from odoo import fields, models


class DeviceCategory(models.Model):
    _name = "revive.device.category"
    _description = "Catégorie d'appareil"
    _order = "name"

    name = fields.Char("Nom", required=True)
    co2_saved_kg = fields.Float("CO₂ économisé par appareil (kg)")
    waste_saved_kg = fields.Float("Déchets évités par appareil (kg)")
    source = fields.Char("Source du chiffre")
