from odoo import fields, models, api, _
from odoo.exceptions import UserError, ValidationError


class BankCommissionBill(models.TransientModel):
    _name = 'bank.commission.bill'
    _description = 'Bank Commission Bill'

    partner_id = fields.Many2one('res.partner', string='Vendor', required=True)
    date_from = fields.Date(string='Date From')
    date_to = fields.Date(string='Date To')
    journal_id = fields.Many2one('account.journal', string='Journal', domain="[('type', 'in', ('bank', 'cash'))]",
                                 required=True)
    payment_method_line_id = fields.Many2one(comodel_name='account.payment.method.line', string='Payment Method',
                                             domain="[('journal_id','=',journal_id),('create_record','=',True),]",
                                             required=True)

    def create_commission_vendor_bill(self):
        for rec in self:
            domain = [
                ('journal_id', '=', rec.journal_id.id),
                ('payment_method_id', '=', rec.payment_method_line_id.payment_method_id.id),
                ('state', '=', 'not_invoiced'),
            ]
            if rec.date_from:
                domain += [('payment_date', '>=', rec.date_from)]
            if rec.date_to:
                domain += [('payment_date', '<=', rec.date_to)]

            payment_commissions = self.env['payment.commission'].search(domain)
            if payment_commissions:
                amount = sum(pay.amount for pay in payment_commissions)
                vals = {
                    'partner_id': rec.partner_id.id,
                    'payment_journal_id': rec.journal_id.id,
                    'move_type': 'in_invoice',
                    'invoice_date': fields.Date.today(),
                    'invoice_line_ids': [(0, 0, {
                        'name': _(f'Total Commissions Of {rec.journal_id.name} By {rec.payment_method_line_id.name} Payment Method'),
                        'quantity': 1,
                        'price_unit': amount,
                    })]

                }
                bill_id = self.env['account.move'].create(vals)
                for commission in payment_commissions:
                    commission.update({'bill_id': bill_id.id,'state': 'invoiced'})
            else:
                raise ValidationError(_("There Is No Payment Commissions Found For This Journal And Payment Method."))