from odoo import models, fields, api
from datetime import date


class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.model
    def create(self, vals):
        if vals.get('move_type') == 'in_invoice':
            if not vals.get('invoice_date'):
                vals['invoice_date'] = date.today()
            if not vals.get('date'):
                vals['date'] = vals['invoice_date']
        return super(AccountMove, self).create(vals)

    @api.onchange('invoice_date')
    def _onchange_invoice_date(self):
        if self.invoice_date:
            self.date = self.invoice_date

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    def action_create_invoice(self):
        res = super(PurchaseOrder, self).action_create_invoice()
        print('RES >>>>>>>', res)
        move = self.env['account.move'].browse(res.get('res_id', []))
        for m in move:
            if not m.invoice_date:
                m.invoice_date = date.today()
            if not m.date:
                m.date = m.invoice_date
        return res
