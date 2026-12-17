from odoo import fields, models


class ReviveLoyaltyTransaction(models.Model):
    _name = "revive.loyalty.transaction"
    _description = "Transaction de points ReVive"
    _order = "date desc, id desc"

    account_id = fields.Many2one(
        "revive.loyalty.account", string="Compte", required=True, ondelete="cascade")
    partner_id = fields.Many2one(
        related="account_id.partner_id", store=True, string="Client")
    date = fields.Datetime(default=fields.Datetime.now, required=True)
    points = fields.Integer(required=True)
    origin = fields.Selection([
        ("repair", "Réparation"),
        ("buyback", "Revente à ReVive"),
        ("recycling", "Recyclage"),
        ("purchase", "Achat"),
        ("redeem", "Utilisation"),
    ], required=True, string="Origine")
    ref = fields.Char(string="Référence")
    passport_id = fields.Many2one(
        "revive.passport", string="Passeport", ondelete="set null")