from odoo import fields, models, api,_
from odoo.exceptions import UserError, ValidationError

import json


class AccountMove(models.Model):
    _inherit = 'account.move'

    # def action_post(self):
    #     res = super(AccountMove, self).action_post()
    #     for move in self:
    #         move = move.sudo()
    #         if move.quotation_type == 'cash':
    #             if move.move_type in ['out_refund', 'out_invoice']:
    #                 if move.amount_residual > 0:
    #                     account_register_obj = self.env['account.payment.register'].sudo()
    #                     payment_register = account_register_obj.with_context(
    #                         active_model='account.move',
    #                         active_id=move.id,
    #                         active_ids=move.ids
    #                     ).create({
    #                         # 'amount' : move.amount_residual,
    #                         # 'journal_id':move.journal_id.id ,
    #                         # 'branch_id':move.branch_id.id
    #                     })
    #                     payment_register.action_create_payments()
    #
    #         elif move.quotation_type == 'credit':
    #             sale_id = self.env['sale.order'].sudo().search([('invoice_ids', 'in', move.ids)], limit=1)
    #             order_credit_notes = sale_id.invoice_ids.filtered(lambda i: i.move_type == 'out_refund').sorted(
    #                 lambda l: l.id, reverse=True)
    #             credit_note = order_credit_notes[0] if order_credit_notes.ids else False
    #             original_move = sale_id.invoice_ids.filtered(lambda l: l.move_type == 'out_invoice').sorted(
    #                 lambda i: i.id)
    #             original_move = original_move[0] if original_move.ids else False
    #             if credit_note and original_move:
    #                 lines_list = []
    #                 pay_dic = original_move.invoice_outstanding_credits_debits_widget
    #                 if pay_dic:
    #                     js_dic = pay_dic
    #                     pay_content = js_dic.get('content', False)
    #                     next_pay_content = pay_content[-1]
    #                     next_line_id = next_pay_content.get('id', False)
    #                     next_line_id = int(next_line_id)
    #                     next_line_move_id = next_pay_content.get('move_id', False)
    #                     print('>>>>>>>>>>>>next_line_id', next_line_id)
    #                     if original_move.payment_state == 'paid':
    #                         print('ddddddddddddddddddddddddd')
    #                         credit_note.js_assign_outstanding_line(next_line_id)
    #                     else:
    #                         for content in pay_content:
    #                             if content:
    #                                 print('cccccccccccccccccccccccc', content)
    #                                 line_move_id = content.get('move_id', False)
    #                                 if line_move_id == credit_note.id:
    #                                     line_id = content.get('id', False)
    #                                     if line_id:
    #                                         line_id = int(line_id)
    #                                         lines_list.append(line_id)
    #                         for line_id in lines_list:
    #                             original_move.js_assign_outstanding_line(line_id)
    #
    #     return res


    def action_post(self):
        res = super(AccountMove, self).action_post()
        for move in self:
            payments = self.env['account.payment'].search([('invoice_id', '=', move.id)])
            move = move.sudo()
            user_branch = move.branch_id
            journal = self.env['account.journal'].sudo().search([
                ('branch_id', '=', user_branch.id),
                ('type', 'in', ('bank','cash')),
            ], limit=1)
            # journal = move.journal_id

            if move.quotation_type == 'cash':
                if not payments:
                    print('journal -->', journal.name)
                    print('user_branch -->', user_branch.name)
                    if move.move_type in ['out_refund', 'out_invoice']:
                        if move.amount_residual > 0:
                            account_register_obj = self.env['account.payment.register'].sudo()
                            payment_register = account_register_obj.with_context(
                                active_model='account.move',
                                active_id=move.id,
                                active_ids=move.ids,
                                default_journal_id=journal.id,
                                # default_payment_method_line_id= payment_method_line_id
                            ).create({})
                            # if not payment_register.payment_method_line_id:
                            #     payment_method = self.env['account.payment.method'].search(
                            #         [('payment_type', '=', 'outbound')], limit=1)
                            #     if payment_method:
                            #         payment_register.payment_method_line_id = payment_method.id
                            #     else:
                            #         raise ValidationError(_("Please define a payment method line on your payment."))
                            # old_payment_method = payment_register.payment_method_line_id
                            # payment_register.journal_id=journal.id
                            # payment_register.payment_method_line_id = old_payment_method.id
                            payment_register.action_create_payments()
                            print(payment_register.journal_id.name,'222222222222222222222222')

            elif move.quotation_type == 'credit':
                print('journal credit -->', journal.name)
                print('user_branch credit -->', user_branch.name)
                sale_id = self.env['sale.order'].sudo().search([('invoice_ids', 'in', move.ids)], limit=1)
                order_credit_notes = sale_id.invoice_ids.filtered(lambda i: i.move_type == 'out_refund').sorted(
                    lambda l: l.id, reverse=True)
                credit_note = order_credit_notes[0] if order_credit_notes else False
                original_move = sale_id.invoice_ids.filtered(lambda l: l.move_type == 'out_invoice').sorted(
                    lambda i: i.id)
                original_move = original_move[0] if original_move else False

                if credit_note and original_move:
                    if original_move.payment_state == 'paid':
                        refund_list = []
                        refund_dic = credit_note.invoice_outstanding_credits_debits_widget
                        if refund_dic:
                            refund_content = refund_dic.get('content', False)
                            last_refund_line = refund_content[-1] if refund_content else False
                            if last_refund_line:
                                refund_line_id = last_refund_line.get('id', False)
                                refund_move_id = last_refund_line.get('move_id', False)
                                if refund_line_id:
                                    refund_line_id = int(refund_line_id)
                                    refund_list.append(refund_line_id)

                            for refund_line in refund_list:
                                credit_note.js_assign_outstanding_line(refund_line)

                            if credit_note.amount_residual > 0:
                                if not payments:
                                    account_register_obj = self.env['account.payment.register'].sudo()
                                    payment_register = account_register_obj.with_context(
                                        active_model='account.move',
                                        active_id=credit_note.id,
                                        active_ids=credit_note.ids,
                                        default_journal_id=journal.id

                                    ).create({})
                                    print('22111111111',payment_register.journal_id.name)
                                    payment_register.action_create_payments()
                                    print('////////////// credit ///////////////',)

                    else:
                        lines_list = []
                        pay_dic = original_move.invoice_outstanding_credits_debits_widget
                        if pay_dic:
                            pay_content = pay_dic.get('content', False)
                            for content in pay_content:
                                if content:
                                    line_move_id = content.get('move_id', False)
                                    if line_move_id == credit_note.id:
                                        line_id = content.get('id', False)
                                        if line_id:
                                            line_id = int(line_id)
                                            lines_list.append(line_id)

                            for line_id in lines_list:
                                original_move.js_assign_outstanding_line(line_id)

        return res

class AccountPayment(models.Model):
    _inherit = 'account.payment'

    invoice_id = fields.Many2one('account.move',string='Invoice No.',store=True, compute='_get_invoice_id')

    @api.depends('reconciled_invoice_ids','reconciled_bill_ids')
    def _get_invoice_id(self):
        for rec in self:
            if rec.reconciled_invoice_ids:
                rec.invoice_id = rec.reconciled_invoice_ids[0].id
            elif rec.reconciled_bill_ids:
                rec.invoice_id = rec.reconciled_bill_ids[0].id
            elif rec.ref:
                invoice_id = self.env['account.move'].search([('payment_reference','=',rec.ref)], limit=1)
                rec.invoice_id = invoice_id and invoice_id.id
            else:
                rec.invoice_id = False


# class AccountPaymentRegister(models.TransientModel):
#         _inherit = 'account.payment.register'

        # def action_create_payments(self):
        #     user_branch = self.env.user.branch_id
        #
        #     journal = self.env['account.journal'].sudo().search([
        #         ('branch_id', '=', user_branch.id),
        #          ('type', '=', 'bank'),
        #     ], limit=1)
        #     if not journal:
        #         raise UserError("لم يتم العثور على جورنال للفرع الخاص بك.")
        #     self = self.with_context(default_journal_id=journal.id)
        #
        #     res = super(AccountPaymentRegister,self).action_create_payments()
        #     return res

        # def write(self, values):
        #     print('self.context >>>',self._context)
        #     return super(AccountPaymentRegister, self).write(values)
        #
        # @api.model
        # def create(self, values):
        #     print('self.context >>>', self._context)
        #     return super(AccountPaymentRegister, self).create(values)