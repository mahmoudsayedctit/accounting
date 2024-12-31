# -*- coding: utf-8 -*-

from odoo import models, fields, api


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'


    def _is_global_discount_line(self):
        res = super(AccountMoveLine,self)._is_global_discount_line()
        discount_product = self.env.ref('ctit_global_discount.ctit_global_discount_product')[0]
        if self.product_id.id == discount_product.id:
            return True
        return res


