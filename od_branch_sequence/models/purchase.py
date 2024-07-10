# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import RedirectWarning, UserError, ValidationError, AccessError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'
    name = fields.Char('Order Reference', required=True, index=True, copy=False, tracking=True, default='New')
    order_reference = fields.Char(string='Order Reference', required=False, copy=False)

    @api.model
    def create(self, values):
        res = super(PurchaseOrder, self).create(values)
        if res.branch_id.id:
            seq = res.branch_id.branch_sequence_ids.filtered(lambda line: line.type == 'purchase_order')
            if not seq:
                raise UserError(_('Please define a sequence on your branch.' + res.branch_id.short_name))
            print(seq)
            res.order_reference = res.name
            res.name = seq[0].sequence_id.with_context(ir_sequence_date=res.create_date).next_by_id()
        return res

    def _get_sequence(self):
        self.ensure_one()
        branch = self.branch_id
        if branch.branch_sequence_ids:
            seq = branch.branch_sequence_ids.filtered(lambda line: line.type == 'purchase_order')
            if seq:
                return seq[0].sequence_id
            else:
                return branch._get_general_sequence()
        else:
            return branch._get_general_sequence()

    # def button_confirm(self):
    #     for purchase in self:
    #             sequence = purchase._get_sequence()
    #             if not sequence:
    #                 raise UserError(_('Please define a sequence on your branch.' + self.branch_id.short_name))
    #             purchase.order_reference=  purchase.name
    #             purchase.name = sequence.with_context(ir_sequence_date=purchase.create_date).next_by_id()
    #     res = super(PurchaseOrder, self).button_confirm()
    #     return res
