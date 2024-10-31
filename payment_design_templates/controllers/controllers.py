# -*- coding: utf-8 -*-
# from odoo import http


# class PaymentDesignTemplates(http.Controller):
#     @http.route('/payment_design_templates/payment_design_templates', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/payment_design_templates/payment_design_templates/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('payment_design_templates.listing', {
#             'root': '/payment_design_templates/payment_design_templates',
#             'objects': http.request.env['payment_design_templates.payment_design_templates'].search([]),
#         })

#     @http.route('/payment_design_templates/payment_design_templates/objects/<model("payment_design_templates.payment_design_templates"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('payment_design_templates.object', {
#             'object': obj
#         })

