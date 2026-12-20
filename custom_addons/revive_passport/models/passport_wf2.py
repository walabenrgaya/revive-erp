from markupsafe import Markup

from odoo import api, models
from odoo.exceptions import UserError


class PassportWorkflow2(models.Model):
    """Étapes de stock du workflow 2 (tâches 14 et 26), appelées par n8n.

    Chaque méthode fait toute son étape dans une seule transaction : si une
    opération échoue, rien n'est enregistré (pas de produit à moitié en stock).
    """

    _inherit = "revive.passport"

    @api.model
    def _wf2_stock_location(self):
        warehouse = self.env["stock.warehouse"].sudo().search(
            [("company_id", "=", self.env.company.id)], limit=1)
        if not warehouse:
            raise UserError("Aucun entrepôt pour la société")
        return warehouse.lot_stock_id

    @api.model
    def _wf2_set_quantity(self, product, location, quantity, lot=None):
        """Ajustement d'inventaire : le mouvement est tracé, comme dans l'appli Inventaire."""
        self.env["stock.quant"].sudo().with_context(inventory_mode=True).create({
            "product_id": product.id,
            "location_id": location.id,
            "lot_id": lot.id if lot else False,
            "inventory_quantity": quantity,
        }).action_apply_inventory()

    @api.model
    def _wf2_remove_from_stock(self, lot):
        for quant in self.env["stock.quant"].sudo().search([
            ("lot_id", "=", lot.id),
            ("location_id.usage", "=", "internal"),
            ("quantity", ">", 0),
        ]):
            self._wf2_set_quantity(quant.product_id, quant.location_id, 0, lot)

    def _wf2_check(self):
        """Refuse un appareil déjà traité depuis son dernier rachat : sinon, un webhook
        reçu deux fois ajouterait deux fois les pièces ou publierait deux produits.
        """
        self.ensure_one()
        self.check_access("write")
        steps = self.event_ids.filtered(
            lambda e: e.event_type in ("buyback", "resale", "donor")).sorted(
            lambda e: (e.date, e.id))
        if steps and steps[-1].event_type != "buyback":
            raise UserError(f"Passeport {self.name} : appareil déjà traité par le workflow 2")

    def _wf2_result(self, **values):
        buyback = self.event_ids.filtered(lambda e: e.event_type == "buyback")[-1:]
        return {
            "passport_id": self.id,
            # Seulement pour créditer les points : jamais affiché au public.
            "seller_partner_id": buyback.partner_id.id or False,
            **values,
        }

    def wf2_publish(self, product_tmpl_id):
        """Branche « reconditionné » : met en vente le produit créé par n8n.

        Dans Odoo, un numéro de série appartient à un seul produit. L'ancien numéro
        (produit « modèle ») sort donc du stock, et un nouveau numéro est créé pour le
        produit reconditionné, avec le même passeport et une quantité de 1.
        """
        self._wf2_check()
        template = self.env["product.template"].sudo().browse(int(product_tmpl_id)).exists()
        if not template:
            raise UserError(f"Produit reconditionné introuvable : {product_tmpl_id}")
        template.write({"is_storable": True, "tracking": "serial"})
        product = template.product_variant_id

        old_lot = self.lot_id
        self._wf2_remove_from_stock(old_lot)
        Lot = self.env["stock.lot"].sudo()
        number, name = 1, f"{old_lot.name}-R"
        while Lot.search_count([("name", "=", name)], limit=1):
            number += 1
            name = f"{old_lot.name}-R{number}"
        # stock.lot.create rattache le passeport au nouveau numéro (historique conservé)
        new_lot = Lot.create({"name": name, "product_id": product.id, "x_passport_id": self.id})
        self._wf2_set_quantity(product, self._wf2_stock_location(), 1, new_lot)

        template.write({
            "description_ecommerce": (template.description_ecommerce or Markup("")) + Markup(
                '<p>Passeport de l\'appareil : '
                '<a href="/passport/%s">voir son historique complet</a></p>'
                '<p><img src="%s" alt="QR code du passeport" width="150" height="150"/></p>'
            ) % (self.token, self.qr_url),
            "is_published": True,
        })
        self.mark_for_sale(template.id)
        return self._wf2_result(
            result="published", origin="buyback", serial=new_lot.name, product=template.name)

    def wf2_donate(self, part_ids):
        """Branche « donneur » : l'appareil sort du stock et ses pièces récupérables y entrent."""
        self._wf2_check()
        location = self._wf2_stock_location()
        parts = self.env["product.product"].sudo().browse(
            [int(p) for p in part_ids or []]).exists().filtered(
            lambda p: p.is_storable and p.tracking == "none")
        self._wf2_remove_from_stock(self.lot_id)
        for part in parts:
            on_hand = part.with_context(location=location.id).qty_available
            self._wf2_set_quantity(part, location, on_hand + 1)
        self.mark_as_donor()
        return self._wf2_result(
            result="donor", origin="recycling", parts=parts.mapped("name"), count=len(parts))
