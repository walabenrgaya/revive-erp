import base64

from odoo import fields, models
from odoo.tools import file_open

# Illustration affichée quand aucune photo n'existe pour le modèle
ILLUSTRATIONS = {
    "Smartphone": "phone_hole.png",
    "Ordinateur portable": "laptop.png",
    "Tablette": "tablet.png",
}


class ProductTemplate(models.Model):
    _inherit = "product.template"

    x_photo_url = fields.Char(
        string="Photo en ligne",
        help="Adresse d'une photo affichée dans la boutique à la place de l'image du produit. "
             "Si elle ne répond pas, l'image du produit est affichée.",
    )

    def _revive_set_shop_photo(self, model, category_name):
        """Photo du modèle, sinon celle d'un appareil du même modèle déjà en boutique,
        sinon l'illustration de la catégorie. Une photo déjà choisie est gardée.
        """
        self.ensure_one()
        if self.x_photo_url or self.image_1920:
            return
        source = model
        if not (model.x_photo_url or model.image_1920):
            source = self.search([
                ("id", "!=", self.id),
                ("x_photo_url", "!=", False),
                ("name", "=like", f"{model.name} reconditionné%"),
            ], limit=1)
        image = source.image_1920
        if not image and category_name in ILLUSTRATIONS:
            path = f"revive_website/static/src/img/{ILLUSTRATIONS[category_name]}"
            with file_open(path, "rb") as illustration:
                image = base64.b64encode(illustration.read())
        self.write({"x_photo_url": source.x_photo_url, "image_1920": image})
