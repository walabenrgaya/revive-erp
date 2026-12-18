from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    x_reference_value = fields.Monetary(
        string="Valeur de référence"
    )

    x_passport_public_url = fields.Char(
        string="Lien public du passeport"
    )

    x_passport_qr_url = fields.Char(
        string="QR code du passeport"
    )