# -*- coding: utf-8 -*-

from odoo import models, fields, api,_


class AccountMove(models.Model):
    _inherit = 'account.move'


    @api.model
    def create(self, values):
        res = super(AccountMove, self).create(values)
        if res.line_ids:
            for line in res.line_ids:
                if not line.analytic_distribution:
                    line._compute_analytic_distribution()
        return res



