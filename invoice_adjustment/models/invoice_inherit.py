from odoo import api, models, fields


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    amount_tax = fields.Monetary(compute='_compute_amount_tax', string="Amount Tax")

    @api.depends('price_subtotal', 'price_total')
    def _compute_amount_tax(self):
        for rec in self:
            rec.amount_tax = rec.price_total - rec.price_subtotal
