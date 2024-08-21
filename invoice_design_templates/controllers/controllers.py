# -*- coding: utf-8 -*-
# from odoo import http


# class CustomInvoiceReports(http.Controller):
#     @http.route('/invoice_design_templates/invoice_design_templates', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/invoice_design_templates/invoice_design_templates/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('invoice_design_templates.listing', {
#             'root': '/invoice_design_templates/invoice_design_templates',
#             'objects': http.request.env['invoice_design_templates.invoice_design_templates'].search([]),
#         })

#     @http.route('/invoice_design_templates/invoice_design_templates/objects/<model("invoice_design_templates.invoice_design_templates"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('invoice_design_templates.object', {
#             'object': obj
#         })

