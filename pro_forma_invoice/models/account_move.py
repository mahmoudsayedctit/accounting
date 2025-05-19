# -*- coding: utf-8 -*-
import qrcode
from io import BytesIO
import binascii
import base64

from odoo import api, fields, models, _
from odoo.exceptions import UserError
from odoo.tools import float_repr


class AccountMoveInherit(models.Model):
    _inherit = "account.move"

    # pro_forma_inv = fields.Selection([('sent', 'Sent'), ('not_sent', 'Not Sent'), ('paid', 'Paid')],
    #                                  string='Pro-forma Invoice')

    proforma_no = fields.Char(
        string='Pro-Forma Number', compute='_get_proforma_no')


    def _get_proforma_no(self):
        for r in self:
            r.proforma_no = 'Pro-Forma / ' + str(r.id)
