# -*- coding: utf-8 -*-
# from odoo import http


# class HideGlobalDiscount(http.Controller):
#     @http.route('/hide_global_discount/hide_global_discount', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/hide_global_discount/hide_global_discount/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('hide_global_discount.listing', {
#             'root': '/hide_global_discount/hide_global_discount',
#             'objects': http.request.env['hide_global_discount.hide_global_discount'].search([]),
#         })

#     @http.route('/hide_global_discount/hide_global_discount/objects/<model("hide_global_discount.hide_global_discount"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('hide_global_discount.object', {
#             'object': obj
#         })

