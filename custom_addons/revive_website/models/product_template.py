from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    x_photo_url = fields.Char(
        string="Photo en ligne",
        help="Adresse d'une photo affichée dans la boutique à la place de l'image du produit. "
             "Si elle ne répond pas, l'image du produit est affichée.",
    )
