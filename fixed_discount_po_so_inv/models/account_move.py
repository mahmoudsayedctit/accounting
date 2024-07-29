# Copyright 2017 ForgeFlow S.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class AccountMove(models.Model):
    _inherit = "account.move"
    
    discount_total = fields.Monetary("Discount Total", compute='total_discount')
    total_before_disc = fields.Monetary("Total Before Discount", compute='total_discount')


    # Count the total discount
    @api.depends('invoice_line_ids.quantity', 'invoice_line_ids.price_unit', 'invoice_line_ids.discount')
    def total_discount(self):
        for invoice in self:
            total_price = 0
            discount_amount = 0
            final_discount_amount = 0
            total_before_disc = 0
            if invoice:
                for line in invoice.invoice_line_ids:
                    if line:
                        total_price = line.quantity * line.price_unit
                        total_before_disc += total_price
                        if total_price:
                            discount_amount = total_price - line.price_subtotal
                            if discount_amount:
                                final_discount_amount = final_discount_amount + discount_amount
                invoice.update({'discount_total': final_discount_amount,
                                'total_before_disc': total_before_disc
                                })




class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    discount_fixed = fields.Float(string='Discount (Fixed)', digits=False, default=0.0)
    discount = fields.Float(string='Discount (%)', digits=False, default=0.0)





    @api.onchange('price_unit')
    def price_unit_changed(self):
        if self.price_unit:
            self.discount_fixed=0.0
            self.discount=0.0


    @api.onchange('discount')
    def _onchange_discount_perc(self):
        if self.discount:
            self.discount_fixed = (self.price_unit) * (self.discount / 100)

    @api.onchange('discount_fixed')
    def _onchange_discount_fixed(self):
        if self.discount_fixed:
            self.discount = (self.discount_fixed * 100) /(self.price_unit)


