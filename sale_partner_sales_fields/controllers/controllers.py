# -*- coding: utf-8 -*-
# from odoo import http


# class SalePartnerSalesFields(http.Controller):
#     @http.route('/sale_partner_sales_fields/sale_partner_sales_fields', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/sale_partner_sales_fields/sale_partner_sales_fields/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('sale_partner_sales_fields.listing', {
#             'root': '/sale_partner_sales_fields/sale_partner_sales_fields',
#             'objects': http.request.env['sale_partner_sales_fields.sale_partner_sales_fields'].search([]),
#         })

#     @http.route('/sale_partner_sales_fields/sale_partner_sales_fields/objects/<model("sale_partner_sales_fields.sale_partner_sales_fields"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('sale_partner_sales_fields.object', {
#             'object': obj
#         })

