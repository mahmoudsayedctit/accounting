# Copyright 2017 ForgeFlow S.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class Branch(models.Model):
    _inherit = "res.branch"

    mobile = fields.Char('Mobile No',translate=True)
    cr = fields.Char('CR.',translate=True)
    vat = fields.Char('Vat',translate=True)
    address = fields.Text('Address', translate=True)
    telephone = fields.Char(string='Telephone No' , translate=True)

    def read(self, fields, load='_classic_read'):
        self = self.sudo()
        res = super(Branch, self).read(fields, load=load)
        return res


