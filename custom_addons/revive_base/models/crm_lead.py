from odoo import fields, models

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    x_ai_diagnosis = fields.Text(string="Diagnostic IA")
    x_device_model_id = fields.Many2one('product.template', string="Modèle d'appareil")
    x_accept_token = fields.Char(string="Jeton d'acceptation", copy=False)
    x_device_age = fields.Selection([
        ('lt1', "Moins d'1 an"),
        ('1_2', "1 à 2 ans"),
        ('3_4', "3 à 4 ans"),
        ('5p', "5 ans et plus"),
    ], string="Âge de l'appareil")
    x_device_age = fields.Selection([
        ('lt1', "Moins d'1 an"),
        ('1_2', "1 à 2 ans"),
        ('3_4', "3 à 4 ans"),
        ('5p', "5 ans et plus"),
    ], string="Âge de l'appareil")