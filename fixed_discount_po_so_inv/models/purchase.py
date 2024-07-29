# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models
import json

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    discount_fixed = fields.Float(
        string="Discount (Fixed)",

        help="Fixed amount discount.",
    )

    def _prepare_account_move_line(self, move=False):
        res = super(PurchaseOrderLine, self)._prepare_account_move_line(move)
        res.update({
            'discount_fixed': self.discount_fixed,
        })
        return res


    @api.onchange('price_unit')
    def price_unit_changed(self):
        if self.price_unit:
            self.discount_fixed=0.0
            self.discount=0.0


    @api.onchange('discount')
    def _onchange_discount_perc(self):
        if self.price_unit:
                self.discount_fixed = ( self.price_unit) * (self.discount / 100)

    @api.onchange('discount_fixed')
    def _onchange_discount_fixed(self):

        if self.price_unit:
                self.discount = (self.discount_fixed * 100) / (self.price_unit)




class PurchOrder(models.Model):
    _inherit = 'purchase.order'




    discount_total = fields.Monetary("Discount Total", compute='total_discount')
    total_before_discount = fields.Monetary("Total Before Discount", compute='total_discount')

    @api.depends('order_line.product_uom_qty', 'order_line.price_unit', 'order_line.discount')
    def total_discount(self):
            for order in self:
                final_discount_amount = 0
                total_before_discount = 0.0
                if order:
                    for line in order.order_line:
                        if line:
                            total_price = line.product_qty * line.price_unit
                            total_before_discount += total_price
                            if total_price:
                                discount_amount = total_price - line.price_subtotal
                                if discount_amount:
                                    final_discount_amount += discount_amount
                    order.update({'discount_total': final_discount_amount,'total_before_discount':total_before_discount})




