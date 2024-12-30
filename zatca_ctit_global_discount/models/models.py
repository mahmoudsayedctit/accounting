# -*- coding: utf-8 -*-

from odoo import models, fields, api


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'


    def _is_global_discount_line(self):
        res = super(AccountMoveLine,self)._is_global_discount_line()
        print('zzzaaatt>>>>>',self.product_id.name,res)

        discount_product = self.env.ref('ctit_global_discount.ctit_global_discount_product')[0]
        if self.product_id.id == discount_product.id:
            print(9999999999999999999)
            return True
        print(77777777777777)
        return res

class AccountMove(models.Model):
    _inherit = 'account.move'

    def test_is_global_discount(self):
        for l in self.invoice_line_ids :
            print('l >>>>>>>>>>>> ',l.product_id.name)
            print('_is_global_discount_line >>>>>>>>>>>> ',l._is_global_discount_line())
