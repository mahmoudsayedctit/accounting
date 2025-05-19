from odoo import fields, models, api


class AccountMove(models.Model):
    _inherit = 'account.move'


    # def button_draft(self):
    #     self = self.with_context(delete_payment=True)
    #     res = super(AccountMove, self).button_draft()
    #     self = self.sudo()
    #     for rec in self:
    #         payments = self.env['account.payment'].search([('invoice_id','=',rec.id)])
    #         if payments:
    #             for payment in payments:
    #                 print('payment',payment.name)
    #                 print('state',payment.move_id.state)
    #                 payment.sudo().with_context(delete_payment=False).action_draft()
    #                 payment.sudo().unlink()
    #                 break
    #     return res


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
