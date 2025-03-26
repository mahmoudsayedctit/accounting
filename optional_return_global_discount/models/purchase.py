from odoo import fields, models, api
import ast


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'



    return_global_discount_dict = fields.Char(
        string='return_global_discount_dict',
        default='{}',copy=False)




    def _prepare_invoice(self):
        print('_prepare_invoice ctx',self._context)
        res = super(PurchaseOrder, self)._prepare_invoice()
        return_global_discount_dict = ast.literal_eval(self.return_global_discount_dict)
        return_global_discount = True
        if bool(return_global_discount_dict) and isinstance(return_global_discount_dict,dict):
            key,return_global_discount = list(return_global_discount_dict.items())[-1]
        print('return_global_discountreturn_global_discount',return_global_discount)
        res.update({
            'return_global_discount': return_global_discount,
        })
        return res

