from odoo import fields, models

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    x_reference_value = fields.Monetary(string="Valeur de référence")