from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    show_insurance_button = fields.Boolean(string="Show Insurance Button", default=False)
    insurance_count = fields.Integer(string="Insurance Count", compute="_compute_insurance_count")

    def _compute_insurance_count(self):
        for record in self:
            record.insurance_count = self.env['account.insurance'].search_count([('move_id', '=', record.id)])

    def create_insurance(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('account_insurance.account_insurance_action')
        action['context'] = {'default_move_id': self.id,
                             'default_name': self.name or '',
                             'default_partner_id': self.partner_id.id if self.partner_id else False,
                             'default_address': self.delivery_location_id.name,
                             'default_inv_date': self.invoice_date,
                             }
        action['view_mode'] = 'form'
        self.show_insurance_button = True
        return action

    def action_open_insurance(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('account_insurance.account_insurance_action')
        action['context'] = {'default_move_id': self.id,
                             'default_name': self.name or '',
                             'default_partner_id': self.partner_id.id if self.partner_id else False,
                             'default_address': self.delivery_location_id.name,
                             'default_inv_date': self.invoice_date,
                             }
        action['domain'] = [('move_id', '=', self.id)]
        action['view_mode'] = 'tree,form'
        return action
        # return {
        #     'type': 'ir.actions.act_window',
        #     'name': 'Insurance Records',
        #     'res_model': 'account.insurance',
        #     'domain': [('move_id', '=', self.id)],
        #     'view_mode': 'tree,form',
        #     'target': 'current',
        # }
