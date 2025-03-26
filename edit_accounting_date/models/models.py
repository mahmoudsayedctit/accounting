# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class edit_accounting_date(models.Model):
#     _name = 'edit_accounting_date.edit_accounting_date'
#     _description = 'edit_accounting_date.edit_accounting_date'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

