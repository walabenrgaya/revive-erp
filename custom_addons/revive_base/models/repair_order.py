from odoo import fields, models

class RepairOrder(models.Model):
    _inherit = "repair.order"

    x_intervention_type = fields.Selection(
        [("client", "Réparation client"), ("refurbish", "Reconditionnement")],
        string="Type d'intervention", default="client", required=True)
    x_irreparable = fields.Boolean("Appareil irréparable")
    x_grade = fields.Selection([("A", "A"), ("B", "B"), ("C", "C")], string="Grade")
    x_battery_health = fields.Integer("État de la batterie (%)")