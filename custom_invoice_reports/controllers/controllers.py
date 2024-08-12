# -*- coding: utf-8 -*-
# from odoo import http


# class CustomInvoiceReports(http.Controller):
#     @http.route('/custom_invoice_reports/custom_invoice_reports', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/custom_invoice_reports/custom_invoice_reports/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('custom_invoice_reports.listing', {
#             'root': '/custom_invoice_reports/custom_invoice_reports',
#             'objects': http.request.env['custom_invoice_reports.custom_invoice_reports'].search([]),
#         })

#     @http.route('/custom_invoice_reports/custom_invoice_reports/objects/<model("custom_invoice_reports.custom_invoice_reports"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('custom_invoice_reports.object', {
#             'object': obj
#         })

