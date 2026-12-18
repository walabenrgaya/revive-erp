from odoo import api, fields, models


class PassportChatbot(models.Model):
    _inherit = "revive.passport"

    @api.model
    def chatbot_passport(self, serial):
        """Partie publique d'un passeport, pour l'outil « passeport » du chatbot (tâche 27).

        Recherche par numéro de série ou par jeton, en correspondance exacte.
        Ne renvoie que des données sans caractère personnel : jamais de propriétaire,
        de vendeur ni de description libre (qui pourrait contenir un nom).
        """
        serial = (serial or "").strip()
        if not serial:
            return {"found": False}
        passport = self.sudo().search(
            ["|", ("name", "=", serial), ("token", "=", serial)], limit=1)
        if not passport:
            return {"found": False}
        states = dict(self._fields["state"]._description_selection(self.env))
        event_types = dict(
            self.env["revive.passport.event"]._fields["event_type"]._description_selection(self.env))
        return {
            "found": True,
            "serial": passport.name,
            "model": passport.product_id.name or False,
            "category": passport.category_id.name or False,
            "state": states.get(passport.state),
            "grade": passport.grade or False,
            "battery": passport.battery_health or False,
            "co2_saved_kg": passport.co2_saved_kg,
            "waste_saved_kg": passport.waste_saved_kg,
            "events": [{
                "date": fields.Date.to_string(event.date.date()) if event.date else False,
                "type": event_types.get(event.event_type),
                "parts": event.part_ids.mapped("name"),
            } for event in passport.event_ids.sorted("date")],
            "public_url": passport.get_base_url() + f"/passport/{passport.token}",
        }
