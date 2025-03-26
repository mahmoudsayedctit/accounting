# -*- coding: utf-8 -*-
# from odoo import http


# class HideAccountingDate(http.Controller):
#     @http.route('/edit_accounting_date/edit_accounting_date', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/edit_accounting_date/edit_accounting_date/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('edit_accounting_date.listing', {
#             'root': '/edit_accounting_date/edit_accounting_date',
#             'objects': http.request.env['edit_accounting_date.edit_accounting_date'].search([]),
#         })

#     @http.route('/edit_accounting_date/edit_accounting_date/objects/<model("edit_accounting_date.edit_accounting_date"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('edit_accounting_date.object', {
#             'object': obj
#         })

