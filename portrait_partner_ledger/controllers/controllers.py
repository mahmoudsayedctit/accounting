# -*- coding: utf-8 -*-
# from odoo import http


# class PortraitPartnerLedger(http.Controller):
#     @http.route('/portrait_partner_ledger/portrait_partner_ledger', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/portrait_partner_ledger/portrait_partner_ledger/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('portrait_partner_ledger.listing', {
#             'root': '/portrait_partner_ledger/portrait_partner_ledger',
#             'objects': http.request.env['portrait_partner_ledger.portrait_partner_ledger'].search([]),
#         })

#     @http.route('/portrait_partner_ledger/portrait_partner_ledger/objects/<model("portrait_partner_ledger.portrait_partner_ledger"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('portrait_partner_ledger.object', {
#             'object': obj
#         })

