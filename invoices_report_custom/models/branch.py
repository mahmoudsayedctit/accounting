# Copyright 2017 ForgeFlow S.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class Partner(models.Model):
    _inherit = "res.partner"

    is_coa_installed = fields.Boolean(store=False, default=lambda partner: bool(partner.env.company.chart_template))


class Branch(models.Model):
    _inherit = "res.branch"

    mobile = fields.Char('Mobile EN',translate=True)
    ar_mobile = fields.Char('Mobile AR',translate=True)
    cr = fields.Char('CR.',translate=True)
    vat = fields.Char('Vat',translate=True)
    address = fields.Text('Address EN', translate=True)
    telephone = fields.Char(string='Telephone No' , translate=True)   
    company_report_ar = fields.Char(string='Company Report AR' , translate=True)  
    company_report_en = fields.Char(string='Company Report EN' , translate=True)
    ar_address = fields.Text(' Address AR', translate=True)

    def read(self, fields, load='_classic_read'):
        self = self.sudo()
        res = super(Branch, self).read(fields, load=load)
        return res


