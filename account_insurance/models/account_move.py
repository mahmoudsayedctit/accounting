from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    show_insurance_button = fields.Boolean(string="Show Insurance Button", default=False)
    insurance_count = fields.Integer(string="Insurance Count", compute="_compute_insurance_count")

    def _compute_insurance_count(self):
        for record in self:
            record.insurance_count = self.env['account.insurance'].search_count([('move_id', '=', record.id)])

    def create_insurance(self):
        # self.ensure_one()
        for rec in self:
            vals = {
                'move_id': rec.id,
                'name': rec.name or '',
                'partner_id': rec.partner_id.id if rec.partner_id else False,
                'address': rec.delivery_location_id.name if rec.delivery_location_id else '',
                'inv_date': rec.invoice_date,
            }
            insurance_id = self.env['account.insurance'].create(vals)
            print('insurance >>>>>>>>>>>>>>>>', insurance_id)
            self.show_insurance_button = True

        return {
            'type': 'ir.actions.act_window',
            'name': 'Insurance',
            'res_model': 'account.insurance',
            'view_mode': 'form',
            'res_id': insurance_id.id,
            'target': 'current',
        }

    def action_open_insurance(self):
        insurance_id = self.env['account.insurance'].search([('move_id', '=', self.id)])
        print('insurance from smart >>', insurance_id)
        if insurance_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Insurance',
                'domain': [('id', '=', insurance_id.id)],
                'res_model': 'account.insurance',
                'view_mode': 'tree,form',
                # 'res_id': insurance_id,
                'target': 'current',
            }
