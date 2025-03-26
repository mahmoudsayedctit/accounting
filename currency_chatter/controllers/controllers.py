# -*- coding: utf-8 -*-
# from odoo import http


# class PartnerTypeDomain(http.Controller):
#     @http.route('/partner_type_domain/partner_type_domain', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/partner_type_domain/partner_type_domain/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('partner_type_domain.listing', {
#             'root': '/partner_type_domain/partner_type_domain',
#             'objects': http.request.env['partner_type_domain.partner_type_domain'].search([]),
#         })

#     @http.route('/partner_type_domain/partner_type_domain/objects/<model("partner_type_domain.partner_type_domain"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('partner_type_domain.object', {
#             'object': obj
#         })

