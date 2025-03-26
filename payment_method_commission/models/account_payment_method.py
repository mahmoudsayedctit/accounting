
from odoo import api, Command, fields, models, _


class AccountPaymentMethod(models.Model):
    _inherit = "account.payment.method"

    commission_percent = fields.Float('Commission Percent')
    line_ids = fields.One2many(
        comodel_name='account.payment.method.line',
        inverse_name='payment_method_id',
        string='Line_ids',
        required=False)

    @api.model
    def _get_payment_method_information(self):
        """
        Contains details about how to initialize a payment method with the code x.
        The contained info are:
            mode: Either unique if we only want one of them at a single time (payment providers for example)
                   or multi if we want the method on each journal fitting the domain.
            domain: The domain defining the eligible journals.
            currency_id: The id of the currency necessary on the journal (or company) for it to be eligible.
            country_id: The id of the country needed on the company for it to be eligible.
            hidden: If set to true, the method will not be automatically added to the journal,
                    and will not be selectable by the user.
        """
        codes = self.env['account.payment.method'].search([]).mapped('code')
        values = {}
        for code in set(codes):
            values.update({code: {'mode': 'multi', 'domain': [('type', 'in', ('bank', 'cash'))]}})
        return values



class AccountPaymentMethodLine(models.Model):
    _inherit = "account.payment.method.line"

    commission_percent = fields.Float('Commission Percent',related='payment_method_id.commission_percent')
    create_record = fields.Boolean('Create Commission Record')

    @api.onchange('payment_method_id')
    def _onchange_payment_method_id(self):
        for rec in self:
            rec.name = rec.payment_method_id.name



class AccountJournal(models.Model):
    _inherit = "account.journal"


    @api.model
    def _get_reusable_payment_methods(self):
        codes = self.env['account.payment.method'].search([]).mapped('code')
        return set(codes)
