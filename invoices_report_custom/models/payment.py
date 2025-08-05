# Copyright 2017 ForgeFlow S.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class Payment(models.Model):
    _inherit = "account.payment"

    partner_balance = fields.Float('Partner Balance',compute='get_partner_balance')
    can_edit_date = fields.Boolean(compute='get_can_edit_date')


    @api.depends('company_id')
    def get_can_edit_date(self):
        for rec in self:
            rec.can_edit_date = False
            if self.env.user.has_group('invoices_report_custom.group_can_edit_payment_date'):
                if rec.state == 'draft':
                    rec.can_edit_date = True
                else:
                    rec.can_edit_date = False

    @api.depends('partner_id')
    def get_partner_balance(self):
        for rec in self:
            rec.partner_balance = 0
            if rec.partner_id:
                rec.partner_balance = (rec.partner_id.debit - rec.partner_id.credit) * -1

