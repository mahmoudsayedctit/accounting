from odoo import fields, models, api


class ResCurrency(models.Model):
    _name = 'res.currency'
    _inherit = ['res.currency', 'mail.thread', 'mail.activity.mixin']

class CurrencyRate(models.Model):
    _inherit = "res.currency.rate"

    def write(self, vals):
        currency_id = self.currency_id
        if 'name' in vals:
            currency_id.message_post(subject='Updates', body=f'Date: From {self.name} To {vals["name"]}')
        if 'company_rate' in vals:
            currency_id.message_post(subject='Updates', body=f'Unit per SAR: From {self.company_rate} To {vals["company_rate"]}')
        if 'inverse_company_rate' in vals:
            currency_id.message_post(subject='Updates', body=f'SAR per Unit: From {self.inverse_company_rate} To {vals["inverse_company_rate"]}')
        if 'rate' in vals:
            currency_id.message_post(subject='Updates', body=f'Technical Rate: From {self.rate} To {vals["rate"]}')
        return super(CurrencyRate, self).write(vals)


    @api.model
    def create(self, vals_list):
        res = super(CurrencyRate, self).create(vals_list)
        currency_id = res.currency_id
        if 'name' in vals_list:
            currency_id.message_post(subject='Create', body=f'Date:{res.name}')
        if 'company_rate' in vals_list:
            currency_id.message_post(subject='Create', body=f'Unit per SAR: {res.company_rate}')
        if 'inverse_company_rate' in vals_list:
            currency_id.message_post(subject='Create', body=f'SAR per Unit: {res.inverse_company_rate}')
        if 'rate' in vals_list:
            currency_id.message_post(subject='Create', body=f'Technical Rate: {res.rate}')
        return res
