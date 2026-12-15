from odoo import fields, models

class RepairOrder(models.Model):
    _inherit = 'repair.order'

    x_intervention_type = fields.Selection(
        [('repair', 'Réparation'), ('refurbish', 'Reconditionnement')],
        string="Type d'intervention")
    x_irreparable = fields.Boolean(string="Irréparable")
    x_grade = fields.Selection([('a', 'A'), ('b', 'B'), ('c', 'C')], string="Grade")
    x_battery_health = fields.Integer(string="Batterie (%)")