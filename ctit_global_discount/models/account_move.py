from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class AccountMove(models.Model):
    _inherit = 'account.move'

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

    @api.model
    def create(self, values):
        # Add code here
        res = super(AccountMove, self).create(values)
        res.with_context(check_move_validity=False).update_global_discount_line()
        return res

    @api.depends('invoice_line_ids.quantity', 'invoice_line_ids.price_unit', 'invoice_line_ids.discount',
                 'global_discount_amount', 'global_discount_percent')
    def total_discount(self):
        for invoice in self:
            if invoice:
                discount_product = self.env.ref('ctit_global_discount.ctit_global_discount_product')[0]
                discount_line = invoice.invoice_line_ids.filtered(lambda l: l.product_id.id == discount_product.id)
                real_lines = invoice.invoice_line_ids.filtered(lambda l: l not in discount_line)
                final_discount_amount = abs(sum([line.quantity * line.price_unit for line in discount_line]))
                total_before_disc = 0
                for line in real_lines:
                    if line:
                        total_price = line.quantity * line.price_unit
                        total_before_disc += total_price
                        if total_price:
                            # discount_amount = total_price - line.price_subtotal
                            discount_amount = total_price * (line.discount / 100)
                            if discount_amount:
                                final_discount_amount = final_discount_amount + discount_amount
                invoice.update({'discount_total': final_discount_amount,
                                'total_before_disc': total_before_disc
                                })

    @api.onchange('global_discount_type')
    def onchange_global_discount_type(self):
        self.global_discount_amount = self.global_discount_percent = 0
        self.update_global_discount_line()

    @api.onchange('global_discount_percent', 'amount_untaxed')
    def onchange_global_discount_percent(self):
        if self.global_discount_percent > 100:
            raise ValidationError(_('Global Discount Percent Can Not Be > 100'))
        self.update_global_discount_line()

    @api.onchange('global_discount_amount')
    def onchange_global_discount_amount(self):
        if self.global_discount_amount > abs(self.amount_untaxed):
            raise ValidationError(_('Global Discount Percent Can Not Be > Total Untaxed Amount'))
        self.update_global_discount_line()

    @api.onchange('invoice_line_ids')
    def onchange_invoice_line_ids_for_global_discount(self):
        self.update_global_discount_line()

    def update_global_discount_line(self):
        self = self.sudo()
        if self.move_type in ['in_invoice', 'out_invoice']:
            discount_product = self.env.ref('ctit_global_discount.ctit_global_discount_product')[0]
            discount_line = self.invoice_line_ids.filtered(lambda l: l.product_id.id == discount_product.id)
            non_disc_lines = self.invoice_line_ids.filtered(lambda l: l.product_id.id != discount_product.id)
            amount_untaxed = abs(
                sum([l.quantity * (l.price_unit * (1 - (l.discount / 100))) for l in non_disc_lines]))
            # amount_untaxed = self.amount_untaxed
            # discount_line = self.invoice_line_ids.filtered(lambda l: l.product_id.id == discount_product.id)
            # if discount_line:
            #     amount_untaxed = sum(
            #         self.invoice_line_ids.filtered(lambda l: l.product_id.id != discount_product.id).mapped(
            #             'price_subtotal'))

            global_discount_amount = 0
            global_discount_type = self.global_discount_type
            if global_discount_type == 'amount':
                global_discount_amount = self.global_discount_amount
            elif global_discount_type == 'percent':
                global_discount_amount = amount_untaxed * (self.global_discount_percent / 100)
            if discount_line:
                print('lllllkkkkkkkkkkkkkkkkkkk')
                discount_line = discount_line[0]
                discount_line._compute_tax_ids()
                print('mmmmm', discount_line)
                discount_line.with_context(check_move_validity=False).write(
                    {'price_unit': -global_discount_amount, 'quantity': 1})
                print('ffffffffffffff')
                # if global_discount_type == 'amount':
                #     discount_line.with_context(check_move_validity=False).write({'tax_ids' : False})
                # discount_line.tax_ids = False

                # discount_line._onchange_price_subtotal()

            else:
                if global_discount_amount:
                    discount_line_vals = {
                        'product_id': discount_product.id,
                        'quantity': 1,
                        'name': discount_product.name,
                        'currency_id': self.currency_id.id,
                        'account_id': discount_product.property_account_income_id.id if self.move_type == 'out_invoice' else discount_product.property_account_expense_id.id,
                        'move_id': self._origin.id,
                        'price_unit': -global_discount_amount,
                        'tax_ids': discount_product.taxes_id.ids if self.move_type == 'out_invoice' else discount_product.supplier_taxes_id.ids,
                    }
                    # if global_discount_type == 'amount':
                    #     discount_line_vals.update(tax_ids=False)

                    inv_lines = self.invoice_line_ids
                    if inv_lines.ids:
                        inv_line = inv_lines[0]
                        discount_line = inv_line.copy(discount_line_vals)
                        print('discount_line', discount_line)
                        print('discount_line.move_id', discount_line.move_id)
                    # self.with_context(check_move_validity=False).invoice_line_ids = [(0,0,discount_line_vals)]
                    # discount_line = self.invoice_line_ids.filtered(lambda l: l.product_id.id == discount_product.id)
                    # for l in discount_line:
                    #     # l._onchange_product_id()
                    #     # l.with_context(check_move_validity=False).price_unit = -global_discount_amount
                    #     # l._onchange_price_subtotal()
                    #     l.with_context(check_move_validity=False)._compute_tax_ids()
                    #     l.with_context(check_move_validity=False).account_id = discount_product.property_account_income_id
            # self.with_context(check_move_validity=False)._sync_dynamic_lines(
            #     self)


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    # @api.model
    # def create(self, values):
    #     # Add code here
    #     res = super(AccountMoveLine, self).create(values)
    #     print('5555555555555555555555')
    #     is_global_discount = res.product_id.id == self.env.ref('ctit_global_discount.ctit_global_discount_product')[0].id
    #     if is_global_discount:
    #         print('666666666666666666',res.quantity)
    #         if res.quantity < 0:
    #             print('77777777777777777777')
    #             # res.with_context(check_move_validity=False).write({'quantity' : 1})
    #     return res

    @api.model_create_multi
    def create(self, vals_list):
        lines = super(AccountMoveLine, self).create(vals_list)
        for line in lines:
            if line.product_id == self.env.ref('ctit_global_discount.ctit_global_discount_product'):
                print('666666666666666666', line.quantity)
                if line.quantity < 0:
                    print('Detected negative quantity for discount product.')
                    line.with_context(check_move_validity=False).write({'quantity': 1})

        return lines

    def write(self, vals):
        if 'product_id' in vals:
            current_product = self.env['product.product'].sudo().browse(vals['product_id'])
        else:
            current_product = self.product_id
        if current_product == self.env.ref('ctit_global_discount.ctit_global_discount_product'):
            if vals.get('quantity') and vals.get('quantity') < 0:
                vals['quantity'] = abs(vals.get('quantity'))
        res = super(AccountMoveLine, self).write(vals)
