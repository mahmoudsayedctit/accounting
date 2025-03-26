from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.model
    def _cron_resend_invoices(self):
        invoices_to_send = self.env['account.move'].sudo().search([
            ('edi_state', '=', 'to_send'),
            ('move_type', 'in', ('out_invoice', 'out_refund'))
        ])
        if invoices_to_send:
            for invoice in invoices_to_send:
                invoice.action_retry_edi_documents_error()
