# Copyright 2017-20 ForgeFlow S.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    discount_fixed = fields.Float(string='Discount (Fixed)', default=0.0)
    discount = fields.Float(string='Discount (%)', digits=False, default=0.0)


    @api.onchange('price_unit')
    def price_unit_changed(self):
        if self.price_unit:
            self.discount_fixed = 0.0
            self.discount = 0.0

    @api.onchange('discount')
    def _onchange_discount_perc(self):
        if self.price_unit:
            # if self.env.user.has_group('sale_fixed_discount.super_discount_group'):
            self.discount_fixed = (self.price_unit) * (self.discount / 100)
        # else:
        #       raise models.ValidationError("Amount   Must Be Greater Than   Min Price")

    @api.onchange('discount_fixed')
    def _onchange_discount_fixed(self):

        if self.price_unit:
            # if self.env.user.has_group('sale_fixed_discount.super_discount_group'):
            self.discount = (self.discount_fixed * 100) / (self.price_unit)
            print('self.discount',self.discount)
        # else:
        #    raise models.ValidationError("Amount   Must Be Greater Than   Min Price")

    def _prepare_invoice_line(self, **optional_values):
        res = super(SaleOrderLine, self)._prepare_invoice_line(**optional_values)
        res.update({"discount_fixed": self.discount_fixed})
        return res



class SaleOrder(models.Model):
    _inherit = 'sale.order'

    discount_total = fields.Monetary("Discount Total", compute='total_discount')
    total_before_disc = fields.Monetary("Total Before Discount", compute='total_discount')

    @api.depends('order_line.product_uom_qty', 'order_line.price_unit', 'order_line.discount')
    def total_discount(self):
        for order in self:
            final_discount_amount = 0
            total_before_disc = 0
            if order:
                for line in order.order_line:
                    if line:
                        total_price = line.product_uom_qty * line.price_unit
                        total_before_disc += total_price
                        if total_price:
                            discount_amount = total_price - line.price_subtotal
                            if discount_amount:
                                final_discount_amount += discount_amount
                order.update({'discount_total': final_discount_amount,
                              'total_before_disc': total_before_disc
                              })
