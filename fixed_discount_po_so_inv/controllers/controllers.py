# -*- coding: utf-8 -*-
# from odoo import http


# class FixedDiscountPoSoInv(http.Controller):
#     @http.route('/fixed_discount_po_so_inv/fixed_discount_po_so_inv', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/fixed_discount_po_so_inv/fixed_discount_po_so_inv/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('fixed_discount_po_so_inv.listing', {
#             'root': '/fixed_discount_po_so_inv/fixed_discount_po_so_inv',
#             'objects': http.request.env['fixed_discount_po_so_inv.fixed_discount_po_so_inv'].search([]),
#         })

#     @http.route('/fixed_discount_po_so_inv/fixed_discount_po_so_inv/objects/<model("fixed_discount_po_so_inv.fixed_discount_po_so_inv"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('fixed_discount_po_so_inv.object', {
#             'object': obj
#         })

