from odoo import fields, models, api


class PaymentCommission(models.Model):
    _name = 'payment.commission'
    _description = 'Payment Commission'
    _rec_name = 'invoice_id'

    invoice_id = fields.Many2one('account.move',string='Invoice No.', compute='_get_invoice_id')
    bill_id = fields.Many2one('account.move',string='Created Bill', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Partner', readonly=True)
    payment_id = fields.Many2one('account.payment',string='Payment No.', readonly=True)
    journal_id = fields.Many2one('account.journal',string='Journal', readonly=True)
    payment_method_id = fields.Many2one(
        string='Payment Method',
        comodel_name='account.payment.method', readonly=True
    )
    payment_type = fields.Selection([
        ('outbound', 'Send'),
        ('inbound', 'Receive'),
    ], string='Payment Type', default='inbound', readonly=True)
    state = fields.Selection([
        ('invoiced', 'Invoiced'),
        ('not_invoiced', 'Not Invoiced'),
    ], string='Status', default='not_invoiced', readonly=True)
    commission_percent = fields.Float('Commission Percent', readonly=True)
    payment_amount =fields.Float('Payment Amount', readonly=True)
    payment_date =fields.Date('Payment Date', readonly=True)
    amount =fields.Float('Amount', readonly=True)


    @api.depends('payment_id')
    def _get_invoice_id(self):
        for rec in self:
            if rec.payment_id and rec.payment_id.invoice_id:
                rec.invoice_id = rec.payment_id.invoice_id.id
            else:
                rec.invoice_id = False
