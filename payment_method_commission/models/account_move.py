from odoo import fields, models, api,_
from odoo.exceptions import UserError, ValidationError


class AccountMove(models.Model):
    _inherit = 'account.move'

    payment_journal_id = fields.Many2one('account.journal', string='Payment Journal',readonly=True, copy=False)
    commission_lines = fields.One2many(
        comodel_name='payment.commission',
        inverse_name='bill_id',
        string='Commission Lines',
        readonly=True,
        copy=False)



class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'


    @api.depends('available_journal_ids')
    def _compute_journal_id(self):
        res = super(AccountPaymentRegister, self)._compute_journal_id()
        active_id = self._context.get('active_id')
        move_id = self.env['account.move'].browse(active_id)
        payment_journal = move_id.payment_journal_id
        if payment_journal:
            self.journal_id = payment_journal.id
        else:
            return res

    def action_create_payments(self):
        active_id = self._context.get('active_id')
        move_id = self.env['account.move'].browse(active_id)
        payment_journal = move_id.payment_journal_id
        if payment_journal:
            if self.journal_id.id != payment_journal.id:
                raise ValidationError(_(f"Please Select The Journal Of ({payment_journal.name}) To Register Payment."))
        res = super(AccountPaymentRegister,self).action_create_payments()
        return res
