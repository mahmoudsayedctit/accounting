# -*- coding: utf-8 -*-
# from odoo import http


# class AlsaiafReports(http.Controller):
#     @http.route('/alsaiaf_reports/alsaiaf_reports', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/alsaiaf_reports/alsaiaf_reports/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('alsaiaf_reports.listing', {
#             'root': '/alsaiaf_reports/alsaiaf_reports',
#             'objects': http.request.env['alsaiaf_reports.alsaiaf_reports'].search([]),
#         })

#     @http.route('/alsaiaf_reports/alsaiaf_reports/objects/<model("alsaiaf_reports.alsaiaf_reports"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('alsaiaf_reports.object', {
#             'object': obj
#         })

