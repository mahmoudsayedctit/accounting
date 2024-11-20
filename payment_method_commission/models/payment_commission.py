from odoo import fields, models, api


class PaymentCommission(models.Model):
    _name = 'payment.commission'
    _description = 'Payment Commission'

    name = fields.Char('Invoice No.')
    partner_id = fields.Many2one('res.partner', string='Partner')
    payment_ref = fields.Char('Payment No.')
    payment_method_id = fields.Many2one(
        string='Payment Method',
        comodel_name='account.payment.method',
    )
    payment_type = fields.Selection([
        ('outbound', 'Send'),
        ('inbound', 'Receive'),
    ], string='Payment Type', default='inbound')
    commission_percent = fields.Float('Commission Percent')
    payment_amount =fields.Float('Payment Amount')
    amount =fields.Float('Amount')


