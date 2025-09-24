from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = 'res.partner'
    lang = fields.Selection(readonly=True)

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        res.update({
            'lang': "en_US",
        })
        print("res", res)
        return res

