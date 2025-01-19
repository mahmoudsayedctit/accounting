# -*- coding: utf-8 -*-
# from odoo import http


# class OptionalReturnGlobalDiscount(http.Controller):
#     @http.route('/optional_return_global_discount/optional_return_global_discount', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/optional_return_global_discount/optional_return_global_discount/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('optional_return_global_discount.listing', {
#             'root': '/optional_return_global_discount/optional_return_global_discount',
#             'objects': http.request.env['optional_return_global_discount.optional_return_global_discount'].search([]),
#         })

#     @http.route('/optional_return_global_discount/optional_return_global_discount/objects/<model("optional_return_global_discount.optional_return_global_discount"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('optional_return_global_discount.object', {
#             'object': obj
#         })

