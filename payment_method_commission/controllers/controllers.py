# -*- coding: utf-8 -*-
# from odoo import http


# class PaymentMethodCommission(http.Controller):
#     @http.route('/payment_method_commission/payment_method_commission', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/payment_method_commission/payment_method_commission/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('payment_method_commission.listing', {
#             'root': '/payment_method_commission/payment_method_commission',
#             'objects': http.request.env['payment_method_commission.payment_method_commission'].search([]),
#         })

#     @http.route('/payment_method_commission/payment_method_commission/objects/<model("payment_method_commission.payment_method_commission"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('payment_method_commission.object', {
#             'object': obj
#         })
