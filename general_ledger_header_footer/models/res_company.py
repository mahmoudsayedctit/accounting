from odoo import api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    # header_style = fields.Selection(
    #     [('image', 'Image'), ('design', 'Design Header')],
    #     string="Header Style",
    #     default='image'
    # )

    acc_image_header = fields.Binary("Header Image", help='Powered By Ctit')
    acc_image_header_width = fields.Integer("Header Image Width (%)" ,default=100, help='Powered By Ctit')
    acc_image_header_height = fields.Integer("Header Image Height (PX)",default=100, help='Powered By Ctit')

    image_design_header = fields.Selection(
        [('center', 'Center'), ('left_right', 'Left-Right')],
        string="Design Header Style"
    , help='Powered By Ctit')

    center_acc_image_header = fields.Binary("Center Header Image", help='Powered By Ctit')
    left_acc_image_header = fields.Binary("Left Header Image", help='Powered By Ctit')
    right_acc_image_header = fields.Binary("Right Header Image", help='Powered By Ctit')

    # footer_style = fields.Selection(
    #     [('image', 'Image'), ('design', 'Design Footer')],
    #     string="Footer Style",
    #     default='image'
    # )

    acc_image_footer = fields.Binary("Footer Image", help='Powered By Ctit')
    acc_image_footer_width = fields.Integer("Footer Image Width", default=100, help='Powered By Ctit')
    acc_image_footer_height = fields.Integer("Footer Image Height", default=100, help='Powered By Ctit')
