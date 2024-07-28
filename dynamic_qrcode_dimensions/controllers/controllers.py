# -*- coding: utf-8 -*-
# from odoo import http


# class DynamicQrcodeDimensions(http.Controller):
#     @http.route('/dynamic_qrcode_dimensions/dynamic_qrcode_dimensions', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/dynamic_qrcode_dimensions/dynamic_qrcode_dimensions/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('dynamic_qrcode_dimensions.listing', {
#             'root': '/dynamic_qrcode_dimensions/dynamic_qrcode_dimensions',
#             'objects': http.request.env['dynamic_qrcode_dimensions.dynamic_qrcode_dimensions'].search([]),
#         })

#     @http.route('/dynamic_qrcode_dimensions/dynamic_qrcode_dimensions/objects/<model("dynamic_qrcode_dimensions.dynamic_qrcode_dimensions"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('dynamic_qrcode_dimensions.object', {
#             'object': obj
#         })

