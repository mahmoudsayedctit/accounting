# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class dynamic_qrcode_dimensions(models.Model):
#     _name = 'dynamic_qrcode_dimensions.dynamic_qrcode_dimensions'
#     _description = 'dynamic_qrcode_dimensions.dynamic_qrcode_dimensions'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

