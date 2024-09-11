from odoo import fields, models, api
from translate import Translator

class Sales(models.Model):
    _inherit = 'sale.order'

    po_no = fields.Char('PO No')

    def _prepare_invoice(self):
        res = super(Sales, self)._prepare_invoice()
        res.update({
            'quotation_type': self.quotation_type,
            'warehouse_id': self.warehouse_id.id,
            'po_no': self.po_no,
        })
        return res


class AccountMove(models.Model):
    _inherit = 'account.move'

    quotation_type = fields.Char('Inv type')
    warehouse_id = fields.Many2one('stock.warehouse', string='Warehouse', domain="[('branch_id', '=',branch_id)]", )
    po_no = fields.Char('PO No')

    def translate_to_arabic(self,string):
        translator = Translator(to_lang='ar')
        try:
            translation = translator.translate(string)
        except Exception as e:
            translation = string
        return translation
