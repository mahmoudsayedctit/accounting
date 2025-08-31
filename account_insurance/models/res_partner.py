from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    location_count = fields.Integer(string="Location Count", compute='_compute_location_count')

    def _compute_location_count(self):
        for rec in self:
            rec.location_count = self.env['delivery.location'].search_count([('partner_id', '=', rec.id)])

    def action_open_locations(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Locations',
            'res_model': 'delivery.location',
            'domain': [('partner_id', '=', self.id)],
            'view_mode': 'tree,form',
            'target': 'current',
        }