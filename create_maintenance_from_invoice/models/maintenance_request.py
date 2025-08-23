# -*- coding: utf-8 -*-

from odoo import models, fields, api


class MaintenanceRequest(models.Model):
    _inherit = 'maintenance.request'

    partner_id = fields.Many2one('res.partner', string='Customer')
    invoice_id = fields.Many2one('account.move', string='Invoice No.')
    product_id = fields.Many2one('product.product', string='Product', domain="[('id','in',product_ids)]")
    product_ids = fields.Many2many('product.product', string='Products',compute='_get_product_domain')
    show_partner = fields.Boolean(string='Show Partner',related='maintenance_team_id.show_partner')
    show_invoice = fields.Boolean(string='Show Invoice No.',related='maintenance_team_id.show_invoice')
    show_product = fields.Boolean(string='Show Product',related='maintenance_team_id.show_product')

    @api.depends('invoice_id')
    def _get_product_domain(self):
        for rec in self:
            products = self.env['product.product'].search([])
            if rec.invoice_id and rec.invoice_id.invoice_line_ids:
                products = rec.invoice_id.invoice_line_ids.mapped('product_id')
            rec.product_ids = products.ids



