# -*- coding: utf-8 -*-
# from odoo import http


# class ZatcaCheckDelivered(http.Controller):
#     @http.route('/zatca_check_delivered/zatca_check_delivered', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/zatca_check_delivered/zatca_check_delivered/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('zatca_check_delivered.listing', {
#             'root': '/zatca_check_delivered/zatca_check_delivered',
#             'objects': http.request.env['zatca_check_delivered.zatca_check_delivered'].search([]),
#         })

#     @http.route('/zatca_check_delivered/zatca_check_delivered/objects/<model("zatca_check_delivered.zatca_check_delivered"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('zatca_check_delivered.object', {
#             'object': obj
#         })

