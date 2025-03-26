# -*- coding: utf-8 -*-
# from odoo import http


# class ZatcaCtitGlobalDiscount(http.Controller):
#     @http.route('/zatca_ctit_global_discount/zatca_ctit_global_discount', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/zatca_ctit_global_discount/zatca_ctit_global_discount/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('zatca_ctit_global_discount.listing', {
#             'root': '/zatca_ctit_global_discount/zatca_ctit_global_discount',
#             'objects': http.request.env['zatca_ctit_global_discount.zatca_ctit_global_discount'].search([]),
#         })

#     @http.route('/zatca_ctit_global_discount/zatca_ctit_global_discount/objects/<model("zatca_ctit_global_discount.zatca_ctit_global_discount"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('zatca_ctit_global_discount.object', {
#             'object': obj
#         })

