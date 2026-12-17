from odoo import api, fields, models
from odoo.exceptions import UserError

TIER_MULTIPLIER = {"bronze": 1.0, "silver": 1.2, "gold": 1.5}


class ReviveLoyaltyAccount(models.Model):
    _name = "revive.loyalty.account"
    _description = "Compte de fidélité ReVive"
    _rec_name = "partner_id"

    partner_id = fields.Many2one(
        "res.partner", string="Client", required=True, ondelete="cascade", index=True)
    card_id = fields.Many2one("loyalty.card", string="Carte de fidélité")
    balance = fields.Float(related="card_id.points", string="Solde")
    transaction_ids = fields.One2many(
        "revive.loyalty.transaction", "account_id", string="Transactions")
    total_earned = fields.Integer(
        compute="_compute_total_earned", store=True, string="Total gagné")
    tier = fields.Selection(
        [("bronze", "Bronze"), ("silver", "Argent"), ("gold", "Or")],
        compute="_compute_total_earned", store=True, string="Niveau")

    _partner_uniq = models.Constraint(
        "unique(partner_id)", "Ce client a déjà un compte de fidélité.")

    @api.depends("transaction_ids.points")
    def _compute_total_earned(self):
        for account in self:
            earned = sum(p for p in account.transaction_ids.mapped("points") if p > 0)
            account.total_earned = earned
            if earned >= 1500:
                account.tier = "gold"
            elif earned >= 500:
                account.tier = "silver"
            else:
                account.tier = "bronze"

    @api.model
    def _get_program(self):
        return self.env.ref("revive_loyalty.program_points_revive")

    @api.model
    def _get_or_create_account(self, partner):
        account = self.search([("partner_id", "=", partner.id)], limit=1)
        if not account:
            account = self.create({"partner_id": partner.id})
        if not account.card_id:
            program = self._get_program()
            # Droits système : credit_points est la seule méthode qui distribue
            # des points, et l'utilisateur n8n ne peut pas créer de carte.
            card = self.env["loyalty.card"].sudo().search([
                ("partner_id", "=", partner.id),
                ("program_id", "=", program.id),
            ], limit=1)
            if not card:
                card = self.env["loyalty.card"].sudo().create({
                    "program_id": program.id,
                    "partner_id": partner.id,
                    "points": 0,
                })
            account.card_id = card
        return account

    @api.model
    def credit_points(self, partner_id, points, origin, ref=False, passport_id=False):
        """Méthode unique d'attribution, appelée par Python et par n8n."""
        partner = self.env["res.partner"].browse(partner_id).exists()
        if not partner:
            raise UserError("Client introuvable : %s" % partner_id)
        account = self._get_or_create_account(partner)
        final_points = round(points * TIER_MULTIPLIER[account.tier])

        # 1) Ajoute les points sur la carte native → utilisables dans le panier
        account.card_id.sudo().points += final_points
        # 2) Historique natif (comme l'assistant « Mise à jour du solde »)
        self.env["loyalty.history"].sudo().create({
            "card_id": account.card_id.id,
            "description": "ReVive : %s %s" % (origin, ref or ""),
            "issued": final_points,
            "used": 0,
        })
        # 3) Historique ReVive
        self.env["revive.loyalty.transaction"].create({
            "account_id": account.id,
            "points": final_points,
            "origin": origin,
            "ref": ref,
            "passport_id": passport_id,
        })
        return {
            "credited": final_points,
            "balance": account.card_id.points,
            "tier": account.tier,
        }

    @api.model
    def credit_for_origin(self, partner_id, origin, ref=False, passport_id=False):
        """Crédite le nombre de points configuré pour cette origine
        (repair / buyback / recycling) dans Paramètres système."""
        if origin not in ("repair", "buyback", "recycling"):
            raise UserError("Origine non autorisée : %s" % origin)
        key = "revive_loyalty.points_%s" % origin
        points = int(self.env["ir.config_parameter"].sudo().get_param(key, 0))
        return self.credit_points(partner_id, points, origin, ref, passport_id)