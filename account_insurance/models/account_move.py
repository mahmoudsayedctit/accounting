from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    # insurance_count = fields.Integer(string="Insurance Count", compute="_compute_insurance_count")
    #
    # def _compute_insurance_count(self):
    #     for record in self:
    #         record.insurance_count = self.env['account.insurance'].search_count([('move_id', '=', record.id)])
    #
    #
    # def action_open_insurance(self):
    #     insurance_id = self.env['account.insurance'].search([('move_id', '=', self.id)])
    #     print('insurance from smart >>', insurance_id)
    #     if insurance_id:
    #         return {
    #             'type': 'ir.actions.act_window',
    #             'name': 'Insurance',
    #             'domain': [('move_id', '=', self.id)],
    #             'res_model': 'account.insurance',
    #             'view_mode': 'tree,form',
    #             'target': 'current',
    #         }
    #     return None
