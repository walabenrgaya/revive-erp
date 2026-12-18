import secrets
from urllib.parse import quote

from odoo import api, fields, models

# États qui comptent dans l'impact (décision de réunion, docs/passport.md §6)
SAVED_STATES = ("for_sale", "sold", "returned")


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

    co2_saved_kg = fields.Float(
        "CO₂ économisé (kg)", compute="_compute_impact", store=True)
    waste_saved_kg = fields.Float(
        "Déchets évités (kg)", compute="_compute_impact", store=True)
    qr_url = fields.Char("Adresse du QR code", compute="_compute_qr_url")
    saved_date = fields.Datetime(
        "Sauvé le", compute="_compute_saved_date", store=True,
        help="Date de la remise en vente ou de la réparation qui a sauvé l'appareil "
             "(tableau de bord d'impact).")

    _token_uniq = models.Constraint("unique(token)", "Jeton déjà utilisé")

    @api.depends("category_id", "state",
                 "category_id.co2_saved_kg", "category_id.waste_saved_kg")
    def _compute_impact(self):
        for passport in self:
            saved = passport.state in SAVED_STATES
            passport.co2_saved_kg = passport.category_id.co2_saved_kg if saved else 0.0
            passport.waste_saved_kg = passport.category_id.waste_saved_kg if saved else 0.0

    @api.depends("state", "event_ids.date", "event_ids.event_type")
    def _compute_saved_date(self):
        for passport in self:
            events = passport.event_ids.filtered(
                lambda e: e.event_type in ("resale", "repair"))
            saved = passport.state in SAVED_STATES and events
            passport.saved_date = max(events.mapped("date")) if saved else False

    @api.model
    def get_impact_totals(self):
        """Totaux du tableau de bord et du bloc « Notre impact » du site."""
        saved = self.sudo().search([("state", "in", SAVED_STATES)])
        return {
            "devices": len(saved),
            "co2_kg": round(sum(saved.mapped("co2_saved_kg")), 1),
            "waste_kg": round(sum(saved.mapped("waste_saved_kg")), 1),
        }

    @api.depends("token")
    def _compute_qr_url(self):
        # Pas stocké : l'adresse du site (web.base.url) peut changer, par exemple pour le scan
        # depuis un téléphone (tâche 21).
        for passport in self:
            passport.qr_url = (
                "/report/barcode/?barcode_type=QR&width=200&height=200&value="
                + quote(passport._get_public_url(), safe=""))

    def _get_public_url(self):
        """Adresse complète de la page publique, celle que le QR code contient."""
        self.ensure_one()
        return f"{self.get_base_url()}/passport/{self.token}"

    def _get_public_data(self):
        """Les seules données envoyées à la page publique (docs/passport.md §7).

        Le template reçoit ce dictionnaire et jamais le passeport lui-même : un nom ou
        un e-mail ne peut donc pas s'afficher, même si le template est modifié.
        """
        self.ensure_one()
        states = dict(self._fields["state"].selection)
        event_types = dict(self.event_ids._fields["event_type"].selection)
        owners = {}
        events = []
        for event in self.event_ids.sorted(lambda e: (e.date, e.id)):
            owner = False
            if event.partner_id:
                number = owners.setdefault(event.partner_id.id, len(owners) + 1)
                owner = f"Propriétaire {number}"
            events.append({
                "date": event.date.strftime("%d/%m/%Y"),
                "type": event_types[event.event_type],
                "description": event.description or "",
                "parts": event.part_ids.mapped("name"),
                "owner": owner,
            })
        return {
            "serial": "••••" + (self.name[-4:] if len(self.name) > 4 else ""),
            "model": self.product_id.name,
            "category": self.category_id.name or "",
            "state": states[self.state],
            "grade": self.grade or "",
            "battery": self.battery_health,
            "co2_kg": self.co2_saved_kg,
            "waste_kg": self.waste_saved_kg,
            "qr_url": self.qr_url,
            "events": events,
        }

    @api.model
    def _category_for_product(self, product):
        """La catégorie d'appareil porte le même nom que la catégorie du produit."""
        return self.env["revive.device.category"].search(
            [("name", "=", product.categ_id.name)], limit=1)

    @api.model_create_multi
    def create(self, vals_list):
        passports = super().create(vals_list)
        for passport in passports.filtered(lambda p: not p.category_id):
            passport.category_id = self._category_for_product(passport.product_id)
        for passport in passports:
            passport.lot_id.x_passport_id = passport
        return passports

    def _add_event(self, event_type, description, parts=None, partner=None):
        events = self.env["revive.passport.event"]
        for passport in self:
            events |= events.create({
                "passport_id": passport.id,
                "event_type": event_type,
                "description": description,
                "part_ids": [(6, 0, parts.ids)] if parts else [],
                "partner_id": partner.id if partner else False,
            })
        return events

    # ------------------------------------------------------------------
    # Méthodes appelées par n8n (workflow 2) : elles renvoient des types simples.
    # ------------------------------------------------------------------

    def get_passport_data(self):
        self.ensure_one()
        buyback = self.event_ids.filtered(lambda e: e.event_type == "buyback")[-1:]
        return {
            "serial": self.name,
            "model": self.product_id.name or False,
            "category": self.category_id.name or False,
            "grade": self.grade or False,
            "battery": self.battery_health,
            "co2_saved_kg": self.co2_saved_kg,
            "waste_saved_kg": self.waste_saved_kg,
            "events": [{
                "date": fields.Datetime.to_string(event.date),
                "type": event.event_type,
                "description": event.description or "",
                "parts": event.part_ids.mapped("name"),
            } for event in self.event_ids],
            "public_url": f"/passport/{self.token}",
            "qr_url": self.qr_url,
            # Seulement pour créditer les points : jamais sur la page publique.
            "seller_partner_id": buyback.partner_id.id or False,
        }

    def mark_for_sale(self, product_tmpl_id):
        template = self.env["product.template"].browse(int(product_tmpl_id)).exists()
        for passport in self:
            passport.state = "for_sale"
            passport._add_event(
                "resale", f"Remis en vente : {template.name or 'produit reconditionné'}")
        return True

    def mark_as_donor(self):
        for passport in self:
            passport.state = "donor"
            passport._add_event(
                "donor", "Appareil irréparable : ses pièces servent à réparer d'autres appareils")
        return True
