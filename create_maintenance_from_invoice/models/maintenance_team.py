# -*- coding: utf-8 -*-

from odoo import models, fields, api


class MaintenanceTeam(models.Model):
    _inherit = 'maintenance.team'

    show_partner = fields.Boolean(string='Show Partner')
    show_invoice = fields.Boolean(string='Show Invoice No.')
    show_product = fields.Boolean(string='Show Product')
