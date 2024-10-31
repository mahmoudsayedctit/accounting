from odoo import fields, models, api


class ResCompany(models.Model):
    _inherit = 'res.company'

    qr_width = fields.Float('Qrcode Width(px)',default=200)
    qr_height = fields.Float('Qrcode Height(px)',default=200)


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    qr_width = fields.Float('Qrcode Width(px)',related='company_id.qr_width',readonly=False)
    qr_height = fields.Float('Qrcode Height(px)',related='company_id.qr_height',readonly=False)
