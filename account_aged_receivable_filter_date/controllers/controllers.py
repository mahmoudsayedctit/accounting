# -*- coding: utf-8 -*-
# from odoo import http


# class AccountCalendar(http.Controller):
#     @http.route('/account_calendar/account_calendar', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/account_calendar/account_calendar/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('account_calendar.listing', {
#             'root': '/account_calendar/account_calendar',
#             'objects': http.request.env['account_calendar.account_calendar'].search([]),
#         })

#     @http.route('/account_calendar/account_calendar/objects/<model("account_calendar.account_calendar"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('account_calendar.object', {
#             'object': obj
#         })

