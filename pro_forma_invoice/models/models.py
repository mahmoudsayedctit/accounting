# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class pro_forma_invoice(models.Model):
#     _name = 'pro_forma_invoice.pro_forma_invoice'
#     _description = 'pro_forma_invoice.pro_forma_invoice'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

