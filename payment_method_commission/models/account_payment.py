from odoo import fields, models, api


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    def action_post(self):
        res = super(AccountPayment, self).action_post()
        for rec in self:
            if rec.payment_method_line_id.create_record:
                name = rec.ref
                partner_id = rec.partner_id.id
                payment_ref = rec.name
                payment_amount = rec.amount
                payment_method_id = rec.payment_method_line_id.payment_method_id
                payment_type = rec.payment_type
                commission_percent = payment_method_id.commission_percent
                amount = (commission_percent / 100) * rec.amount
                vals = {
                    'name' : name,
                    'partner_id' : partner_id,
                    'payment_ref' : payment_ref,
                    'payment_method_id' : payment_method_id.id,
                    'payment_type' : payment_type,
                    'payment_amount' : payment_amount,
                    'commission_percent' : commission_percent,
                    'amount' : amount,
                }
                self.env['payment.commission'].create(vals)
        return res

