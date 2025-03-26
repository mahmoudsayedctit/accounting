from odoo import fields, models, api


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    invoice_id = fields.Many2one('account.move',string='Invoice No.',store=True, compute='_get_invoice_id')

    @api.depends('reconciled_invoice_ids','reconciled_bill_ids')
    def _get_invoice_id(self):
        for rec in self:
            if rec.reconciled_invoice_ids:
                rec.invoice_id = rec.reconciled_invoice_ids[0].id
            elif rec.reconciled_bill_ids:
                rec.invoice_id = rec.reconciled_bill_ids[0].id
            elif rec.ref:
                invoice_id = self.env['account.move'].search([('payment_reference','=',rec.ref)], limit=1)
                rec.invoice_id = invoice_id and invoice_id.id
            else:
                rec.invoice_id = False


    def action_post(self):
        res = super(AccountPayment, self).action_post()
        for rec in self:
            if rec.payment_method_line_id.create_record:
                invoice_id = rec.invoice_id.id
                partner_id = rec.partner_id.id
                journal_id = rec.journal_id.id
                payment_id = rec.id
                payment_amount = rec.amount
                payment_method_id = rec.payment_method_line_id.payment_method_id
                payment_type = rec.payment_type
                payment_date = rec.date
                commission_percent = payment_method_id.commission_percent
                amount = (commission_percent / 100) * rec.amount
                vals = {
                    'invoice_id' : invoice_id,
                    'partner_id' : partner_id,
                    'journal_id' : journal_id,
                    'payment_id' : payment_id,
                    'payment_method_id' : payment_method_id.id,
                    'payment_type' : payment_type,
                    'payment_date' : payment_date,
                    'payment_amount' : payment_amount,
                    'commission_percent' : commission_percent,
                    'amount' : amount,
                }
                self.env['payment.commission'].create(vals)
        return res


    def action_draft(self):
        res = super(AccountPayment, self).action_draft()
        for rec in self:
            commission_id = self.env['payment.commission'].search([('payment_id','=',rec.id)])
            if commission_id:
                commission_id.unlink()
        return res