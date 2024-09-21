# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class payment_design_templates(models.Model):
#     _name = 'payment_design_templates.payment_design_templates'
#     _description = 'payment_design_templates.payment_design_templates'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

