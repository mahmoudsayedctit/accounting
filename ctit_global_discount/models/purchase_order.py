from unicodedata import digit

from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    global_discount_percent = fields.Float(
        string='Global Discount (%)',
        required=False, digits=(16, 4), help='Powered By Ctit')

    global_discount_amount = fields.Float(
        string='Global Discount Amount',
        required=False, digits=(16, 4), help='Powered By Ctit')

    global_discount_type = fields.Selection(
        string='Global Discount Type',
        selection=[('percent', 'Percent'),
                   ('amount', 'Amount'), ],
        required=False, default='amount', help='Powered By Ctit')

    def _prepare_invoice(self):
        res = super(PurchaseOrder, self)._prepare_invoice()
        res.update({
            'global_discount_type': self.global_discount_type,
            'global_discount_amount': self.global_discount_amount,
            'global_discount_percent': self.global_discount_percent,
        })
        return res

    @api.depends('order_line.product_uom_qty', 'order_line.price_unit', 'order_line.discount',
                 'global_discount_percent', 'global_discount_amount')
    def total_discount(self):
        for order in self:
            if order:
                discount_product = self.env.ref('ctit_global_discount.ctit_global_discount_product')[0]
                discount_line = self.order_line.filtered(lambda l: l.product_id.id == discount_product.id)
                real_lines = order.order_line.filtered(lambda l: l not in discount_line)
                final_discount_amount = abs(sum([line.product_qty * line.price_unit for line in discount_line]))
                total_before_discount = 0.0
                for line in real_lines:
                    if line:
                        total_price = line.product_qty * line.price_unit
                        total_before_discount += total_price
                        if total_price:
                            # discount_amount = total_price - line.price_subtotal
                            discount_amount = total_price * (line.discount / 100)
                            if discount_amount:
                                final_discount_amount += discount_amount
                order.update({'discount_total': final_discount_amount, 'total_before_discount': total_before_discount})

    @api.onchange('order_line')
    def onchange_order_line_for_global_discount(self):
        self.update_global_discount_line()

    @api.onchange('global_discount_type')
    def onchange_global_discount_type(self):
        self.global_discount_amount = self.global_discount_percent = 0

    @api.onchange('global_discount_percent', 'amount_untaxed')
    def onchange_global_discount_percent(self):
        if self.global_discount_percent > 100:
            raise ValidationError(_('Global Discount Percend Can Not Be > 100'))
        self.update_global_discount_line()

    @api.onchange('global_discount_amount')
    def onchange_global_discount_amount(self):
        if self.global_discount_amount > abs(self.amount_untaxed):
            raise ValidationError(_('Global Discount Percend Can Not Be > Total Untaxed Amount'))
        self.update_global_discount_line()

    def update_global_discount_line(self):
        self = self.sudo()
        discount_product = self.env.ref('ctit_global_discount.ctit_global_discount_product')[0]
        # amount_untaxed = self.amount_untaxed
        discount_line = self.order_line.filtered(lambda l: l.product_id.id == discount_product.id)
        non_disc_lines = self.order_line.filtered(lambda l: l.product_id.id != discount_product.id)
        amount_untaxed = abs(
            sum([l.product_uom_qty * (l.price_unit * (1 - (l.discount / 100))) for l in non_disc_lines]))
        # if discount_line:
        #     amount_untaxed = sum(self.order_line.filtered(lambda l:l.product_id.id != discount_product.id).mapped('price_subtotal'))

        global_discount_amount = 0
        global_discount_type = self.global_discount_type
        if global_discount_type == 'amount':
            global_discount_amount = self.global_discount_amount
        elif global_discount_type == 'percent':
            global_discount_amount = amount_untaxed * (self.global_discount_percent / 100)
        if discount_line:
            discount_line = discount_line[0]
            discount_line._compute_tax_id()
            discount_line.price_unit = -global_discount_amount
            # if global_discount_type == 'amount':
            #     discount_line.taxes_id = False
        else:
            if global_discount_amount:
                discount_line_vals = {
                    'product_id': discount_product.id,
                    'product_qty': 1,
                    'price_unit': -global_discount_amount,
                    'name': discount_product.name,
                    # 'product_uom':discount_product.uom_id,
                }
                self.order_line = [(0, 0, discount_line_vals)]
                discount_line = self.order_line.filtered(lambda l: l.product_id.id == discount_product.id)
                discount_line._compute_tax_id()
                for l in discount_line:
                    l.onchange_product_id()
                    # l.price_unit = -global_discount_amount
                    # if global_discount_type == 'amount':
                    #     l.taxes_id = False
                    # l.price_unit = -global_discount_amount
                    # print('l.price_unit',l.price_unit)
