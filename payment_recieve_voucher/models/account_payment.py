from odoo import fields, models, api
from num2words import num2words


class AccountPayment(models.Model):
    _inherit = 'account.payment'





    def get_ar_word(self,amount,lang):
        return num2words(amount,lang=lang)


