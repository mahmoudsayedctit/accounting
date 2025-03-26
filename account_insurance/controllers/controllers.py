# -*- coding: utf-8 -*-
# from odoo import http


# class AccountInsurance(http.Controller):
#     @http.route('/account_insurance/account_insurance', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/account_insurance/account_insurance/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('account_insurance.listing', {
#             'root': '/account_insurance/account_insurance',
#             'objects': http.request.env['account_insurance.account_insurance'].search([]),
#         })

#     @http.route('/account_insurance/account_insurance/objects/<model("account_insurance.account_insurance"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('account_insurance.object', {
#             'object': obj
#         })

