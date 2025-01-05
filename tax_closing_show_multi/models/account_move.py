from odoo import fields, models, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    tax_closing_show_multi_closing_warning = fields.Char()
