from odoo import fields, models, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    tax_closing_show_multi_closing_warning = fields.Boolean()


class Partner(models.Model):
    _inherit = "res.partner"

    is_coa_installed = fields.Boolean(store=False, default=lambda partner: bool(partner.env.company.chart_template))
    hide_peppol_fields = fields.Boolean()

