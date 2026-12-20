import base64

from odoo import api, models
from odoo.tools import file_open

MENU_ORDER = {"/": 10, "/shop": 20, "/contactus": 30, "/diagnostic": 40}


class Website(models.Model):
    _inherit = "website"

    @api.model
    def _revive_setup(self):
        """Réglages du site, appliqués à chaque installation ou mise à jour du module."""
        with file_open("revive_website/static/src/img/favicon.png", "rb") as icon:
            favicon = base64.b64encode(icon.read())
        for website in self.search([]):
            website.homepage_url = "/accueil"
            website.favicon = favicon
            website.logo = favicon  # image utilisée quand le site est partagé
            if website.name.startswith("My Website"):
                website.name = website.name.replace("My Website", "ReVive")

        # Le diagnostic, service principal, vient en dernier : il est affiché en bouton
        for menu in self.env["website.menu"].search([("url", "in", list(MENU_ORDER))]):
            menu.sequence = MENU_ORDER[menu.url]

        # Faux numéro de téléphone et bouton « Contactez-nous » en double
        for key in ("website.header_text_element", "website.header_call_to_action"):
            self.env["ir.ui.view"].search([("key", "=", key)]).active = False

        self._revive_hide_odoo_demo_products()
        self._revive_archive_odoo_demo_pricelists()
        return True

    @api.model
    def _revive_hide_odoo_demo_products(self):
        """Retirer de la boutique les meubles de démonstration d'Odoo (sans les supprimer)."""
        xmlids = self.env["ir.model.data"].search([
            ("model", "in", ("product.template", "product.product")),
            ("module", "not like", "revive_"),
            ("module", "not in", ("__export__", "__import__")),
        ])
        templates = self.env["product.template"].browse(
            xmlids.filtered(lambda x: x.model == "product.template").mapped("res_id"))
        variants = self.env["product.product"].browse(
            xmlids.filtered(lambda x: x.model == "product.product").mapped("res_id"))
        products = (templates.exists() | variants.exists().product_tmpl_id).filtered("is_published")
        products.is_published = False

    @api.model
    def _revive_archive_odoo_demo_pricelists(self):
        """Archiver les listes de prix de démonstration d'Odoo (Noël, Benelux, EUR).

        Sans liste de prix propre au pays du visiteur, Odoo prend la première trouvée :
        « Benelux » enlevait 10 % à tous les prix de la boutique.
        """
        xmlids = self.env["ir.model.data"].search([
            ("model", "=", "product.pricelist"),
            ("module", "in", ("product", "website_sale")),
        ])
        self.env["product.pricelist"].browse(xmlids.mapped("res_id")).exists().active = False
