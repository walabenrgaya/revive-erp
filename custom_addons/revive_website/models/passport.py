from odoo import models


class Passport(models.Model):
    _inherit = "revive.passport"

    def wf2_publish(self, product_tmpl_id):
        """Le produit publié par le workflow 2 reçoit une photo et ne se vend qu'une fois."""
        model = self.product_id.product_tmpl_id
        result = super().wf2_publish(product_tmpl_id)
        template = self.env["product.template"].sudo().browse(int(product_tmpl_id))
        template._revive_set_shop_photo(model, self.category_id.name)
        # Appareil unique : pas de commande possible quand le stock est à 0
        if "allow_out_of_stock_order" in template._fields:
            template.allow_out_of_stock_order = False
        return result
