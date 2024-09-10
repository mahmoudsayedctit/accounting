from odoo import fields, models, api
from num2words import num2words


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    move_line_ids = fields.One2many('account.move.line', 'payment_id', readonly=True, copy=False, ondelete='restrict')


    def test(self):
        def test2(x):
            print(x)
        test2('Done123456')


    def get_ar_word(self,amount,lang):
        return num2words(amount,lang=lang)


