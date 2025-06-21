# -*- coding: utf-8 -*-

from odoo import models, fields, api,_


class AccountMove(models.Model):
    _inherit = 'account.move'



    def action_create_maintenance_request(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Maintenance Request'),
            'res_model': 'maintenance.request',
            'view_mode': 'form',
            'target': 'current',
            'context': {'default_invoice_id': self.id,'default_partner_id': self.partner_id.id,},
            'views': [[False, 'form']]
        }

