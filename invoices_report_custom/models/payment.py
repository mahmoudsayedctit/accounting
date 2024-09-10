# Copyright 2017 ForgeFlow S.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class Payment(models.Model):
    _inherit = "account.payment"

    partner_balance = fields.Float('Partner Balance',compute='get_partner_balance')

    @api.depends('partner_id')
    def get_partner_balance(self):
        for rec in self:
            rec.partner_balance = 0
            if rec.partner_id:
                rec.partner_balance = (rec.partner_id.debit - rec.partner_id.credit) * -1

