# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class fixed_discount_po_so_inv(models.Model):
#     _name = 'fixed_discount_po_so_inv.fixed_discount_po_so_inv'
#     _description = 'fixed_discount_po_so_inv.fixed_discount_po_so_inv'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

