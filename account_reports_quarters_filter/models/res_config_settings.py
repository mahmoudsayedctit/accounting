# -*- coding: utf-8 -*-

import os
import shutil

from odoo import api, fields, models, _


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    last_years_for_quarter_filter = fields.Integer('Quarter Filter Last Years ',default=4)

    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        IrDefault = self.env['ir.default'].sudo()
        res.update({
            'last_years_for_quarter_filter': IrDefault._get('res.config.settings', 'last_years_for_quarter_filter'),        })
        return res

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        IrDefault = self.env['ir.default'].sudo()
        IrDefault.set('res.config.settings', 'last_years_for_quarter_filter', self.last_years_for_quarter_filter)
        return True

