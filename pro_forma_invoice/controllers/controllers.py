# -*- coding: utf-8 -*-
# from odoo import http


# class ProFormaInvoice(http.Controller):
#     @http.route('/pro_forma_invoice/pro_forma_invoice', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pro_forma_invoice/pro_forma_invoice/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pro_forma_invoice.listing', {
#             'root': '/pro_forma_invoice/pro_forma_invoice',
#             'objects': http.request.env['pro_forma_invoice.pro_forma_invoice'].search([]),
#         })

#     @http.route('/pro_forma_invoice/pro_forma_invoice/objects/<model("pro_forma_invoice.pro_forma_invoice"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pro_forma_invoice.object', {
#             'object': obj
#         })

