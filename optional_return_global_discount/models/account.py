from odoo import fields, models, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    return_global_discount = fields.Boolean(
        string='Return Global Discount',
        required=False,default=True)



    @api.model
    def create(self, values):
        # Add code here
        ctx = self._context
        print('create_acc_move ctx',ctx)
        res = super(AccountMove, self).create(values)
        print('res',res)
        print(res.global_discount_percent, res.global_discount_amount)
        # return_global_discount = True if res.move_type in ['entry','out_invoice','in_invoice'] else res.return_global_discount
        return_global_discount = res.return_global_discount
        print('move_type',res.move_type)
        print('return_global_discount',return_global_discount)
        if not return_global_discount:
            print('LLLLLLLLL>>>>>>')
        # if not ctx.get('return_global_discount'):
            print('KKKKKKKKKKKKK>>>>>>')

            res.with_context(check_move_validity=False).write({'global_discount_percent':0,'global_discount_amount':0})
            discount_product = self.env.ref('ctit_global_discount.ctit_global_discount_product')[0]
            discount_line = res.invoice_line_ids.filtered(lambda l: l.product_id.id == discount_product.id)
            res.with_context(check_move_validity=False).update_global_discount_line()
            print(res.global_discount_percent,res.global_discount_amount)
            res.with_context(check_move_validity=False).write({'invoice_line_ids':[(2,l.id) for l in discount_line]})
        res.with_context(check_move_validity=False).update_global_discount_line()
        return res