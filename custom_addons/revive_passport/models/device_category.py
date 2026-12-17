from odoo import api, fields, models


class DeviceCategory(models.Model):
    _name = "revive.device.category"
    _description = "Catégorie d'appareil"
    _order = "name"

    name = fields.Char("Nom", required=True)
    co2_saved_kg = fields.Float("CO₂ économisé par appareil (kg)")
    waste_saved_kg = fields.Float("Déchets évités par appareil (kg)")
    source = fields.Char("Source du chiffre")

    @api.model
    def _set_serial_tracking(self):
        """Suivre par numéro de série les appareils de ces catégories (pas les pièces).

        Appelée à chaque installation ou mise à jour du module : chaque appareil reçu
        a ainsi son propre numéro de série, donc son passeport.
        """
        devices = self.env["product.template"].search([
            ("categ_id.name", "in", self.search([]).mapped("name")),
            ("is_storable", "=", True),
            ("tracking", "!=", "serial"),
        ])
        devices.tracking = "serial"
        return True
