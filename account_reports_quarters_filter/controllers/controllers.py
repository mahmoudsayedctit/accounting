# -*- coding: utf-8 -*-
# from odoo import http


# class AccountReportsQuartersFilter(http.Controller):
#     @http.route('/account_reports_quarters_filter/account_reports_quarters_filter', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/account_reports_quarters_filter/account_reports_quarters_filter/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('account_reports_quarters_filter.listing', {
#             'root': '/account_reports_quarters_filter/account_reports_quarters_filter',
#             'objects': http.request.env['account_reports_quarters_filter.account_reports_quarters_filter'].search([]),
#         })

#     @http.route('/account_reports_quarters_filter/account_reports_quarters_filter/objects/<model("account_reports_quarters_filter.account_reports_quarters_filter"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('account_reports_quarters_filter.object', {
#             'object': obj
#         })
