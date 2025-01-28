# -*- coding: utf-8 -*-

from odoo import models, fields, api,_


class AccountMove(models.Model):

    _inherit = 'account.move'

    show_view_reversal = fields.Boolean(compute='_compute_show_view_reversal')
    show_view_reversal_entry = fields.Boolean(compute='_compute_show_view_reversal')

    @api.depends('move_type', 'reversal_move_id')
    def _compute_show_view_reversal(self):
        for record in self:
            record.show_view_reversal = record.move_type in ['out_invoice', 'in_invoice'] and bool(record.reversal_move_id)
            record.show_view_reversal_entry = record.move_type in ['out_refund', 'in_refund'] and bool(record.reversed_entry_id)


    def action_view_reversal_entry(self):
        if self.move_type == 'in_refund':
            action = self.env.ref("account.action_move_in_refund_type")
        else:
            action = self.env.ref("account.action_move_out_refund_type")
        result = action.read()[0]


        res = self.env.ref("account.view_move_form", False)
        result["views"] = [(res and res.id or False, "form")]
        result["res_id"] = self.reversed_entry_id.id  or False

        return result

    def action_view_reversal(self):
        if self.move_type =='out_invoice':
            action = self.env.ref("account.action_move_out_refund_type")
        else:
            action = self.env.ref("account.action_move_in_refund_type")
        result = action.read()[0]

        if len(self.reversal_move_id) != 1:
            result["domain"] = "[('id', 'in', " + str(self.reversal_move_id.ids) + ")]"
        else:
            res = self.env.ref("account.view_move_form", False)
            result["views"] = [(res and res.id or False, "form")]
            result["res_id"] = self.reversal_move_id.ids and self.reversal_move_id.ids[0] or False

        return result
