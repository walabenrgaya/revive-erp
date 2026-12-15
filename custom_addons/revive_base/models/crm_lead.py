from odoo import fields, models

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    x_ai_diagnosis = fields.Text(string="Diagnostic IA")
    x_device_model_id = fields.Many2one('product.template', string="Modèle d'appareil")
    x_accept_token = fields.Char(string="Jeton d'acceptation", copy=False)