# -*- coding: utf-8 -*-
# from odoo import http


# class CtitGlobalDiscount(http.Controller):
#     @http.route('/ctit_global_discount/ctit_global_discount', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/ctit_global_discount/ctit_global_discount/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('ctit_global_discount.listing', {
#             'root': '/ctit_global_discount/ctit_global_discount',
#             'objects': http.request.env['ctit_global_discount.ctit_global_discount'].search([]),
#         })

#     @http.route('/ctit_global_discount/ctit_global_discount/objects/<model("ctit_global_discount.ctit_global_discount"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('ctit_global_discount.object', {
#             'object': obj
#         })
