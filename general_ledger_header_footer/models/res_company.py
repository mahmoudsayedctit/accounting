from odoo import api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    # header_style = fields.Selection(
    #     [('image', 'Image'), ('design', 'Design Header')],
    #     string="Header Style",
    #     default='image'
    # )

    acc_image_header = fields.Binary("Header Image")
    acc_image_header_width = fields.Integer("Header Image Width (%)" ,default=100)
    acc_image_header_height = fields.Integer("Header Image Height (PX)",default=100)

    image_design_header = fields.Selection(
        [('center', 'Center'), ('left_right', 'Left-Right')],
        string="Design Header Style"
    )

    center_acc_image_header = fields.Binary("Center Header Image")
    left_acc_image_header = fields.Binary("Left Header Image")
    right_acc_image_header = fields.Binary("Right Header Image")

    # footer_style = fields.Selection(
    #     [('image', 'Image'), ('design', 'Design Footer')],
    #     string="Footer Style",
    #     default='image'
    # )

    acc_image_footer = fields.Binary("Footer Image")
    acc_image_footer_width = fields.Integer("Footer Image Width", default=100)
    acc_image_footer_height = fields.Integer("Footer Image Height", default=100)
