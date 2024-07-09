# -*- coding: utf-8 -*-
# from odoo import http


# class InventoryAdjustmentBranch(http.Controller):
#     @http.route('/inventory_adjustment_branch/inventory_adjustment_branch', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/inventory_adjustment_branch/inventory_adjustment_branch/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('inventory_adjustment_branch.listing', {
#             'root': '/inventory_adjustment_branch/inventory_adjustment_branch',
#             'objects': http.request.env['inventory_adjustment_branch.inventory_adjustment_branch'].search([]),
#         })

#     @http.route('/inventory_adjustment_branch/inventory_adjustment_branch/objects/<model("inventory_adjustment_branch.inventory_adjustment_branch"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('inventory_adjustment_branch.object', {
#             'object': obj
#         })

