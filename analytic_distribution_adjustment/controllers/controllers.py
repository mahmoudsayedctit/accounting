# -*- coding: utf-8 -*-
# from odoo import http


# class CreateMaintenanceFromInvoice(http.Controller):
#     @http.route('/create_maintenance_from_invoice/create_maintenance_from_invoice', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/create_maintenance_from_invoice/create_maintenance_from_invoice/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('create_maintenance_from_invoice.listing', {
#             'root': '/create_maintenance_from_invoice/create_maintenance_from_invoice',
#             'objects': http.request.env['create_maintenance_from_invoice.create_maintenance_from_invoice'].search([]),
#         })

#     @http.route('/create_maintenance_from_invoice/create_maintenance_from_invoice/objects/<model("create_maintenance_from_invoice.create_maintenance_from_invoice"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('create_maintenance_from_invoice.object', {
#             'object': obj
#         })

