from odoo import api, models

TIER_LABELS = {"bronze": "Bronze", "silver": "Argent", "gold": "Or"}
# Seuil du niveau suivant, selon le total de points gagnés (tâche 22)
NEXT_TIER = {"bronze": ("Argent", 500), "silver": ("Or", 1500)}


class LoyaltyAccountChatbot(models.Model):
    _inherit = "revive.loyalty.account"

    @api.model
    def chatbot_points(self, email, reference):
        """Solde et niveau d'un client, pour l'outil « solde_points » du chatbot (tâche 27).

        Le contrôle est fait ici, dans Odoo, et pas par l'IA : la référence (réparation
        ou commande) doit appartenir au client dont l'e-mail est donné. Sinon la réponse
        est la même que pour une référence inconnue : {"found": False}.
        """
        email = (email or "").strip().lower()
        reference = (reference or "").strip()
        if not email or "@" not in email or not reference:
            return {"found": False}

        # =ilike ignore les majuscules, mais lit % et _ comme des jokers : on les neutralise
        # pour qu'une référence comme « WH/RO/% » ne corresponde à aucune réparation.
        pattern = reference.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        records = (
            self.env["repair.order"].sudo().search([("name", "=ilike", pattern)], limit=1)
            or self.env["sale.order"].sudo().search([("name", "=ilike", pattern)], limit=1)
        )
        partner = records.partner_id
        if not partner or (partner.email or "").strip().lower() != email:
            return {"found": False}

        account = self.sudo().search(
            [("partner_id", "in", (partner | partner.commercial_partner_id).ids)], limit=1)
        tier = account.tier or "bronze"
        result = {
            "found": True,
            "balance": int(account.balance or 0),
            "tier": TIER_LABELS[tier],
            "total_earned": account.total_earned or 0,
        }
        if tier in NEXT_TIER:
            next_label, threshold = NEXT_TIER[tier]
            result["next_tier"] = next_label
            result["missing_points"] = threshold - result["total_earned"]
        return result
