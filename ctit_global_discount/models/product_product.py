from odoo import models, fields, api



class ProductTemplate(models.Model):
    _inherit = 'product.template'

    min_price_limit = fields.Float(String="Min Price Limit", help='Powered By Ctit')

