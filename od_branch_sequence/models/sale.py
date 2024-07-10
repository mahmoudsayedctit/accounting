# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import RedirectWarning, UserError, ValidationError, AccessError


class SaleOrder(models.Model):
    _inherit = 'sale.order'
    name = fields.Char(string='Order Reference', required=True, copy=False,tracking=True, readonly=True, states={'draft': [('readonly', False)]}, index=True, default=lambda self: _('New'))
    quotation_reference= fields.Char(string='Quotation Reference', required=False,copy=False)
    order_reference= fields.Char(string='Order Reference', required=False,copy=False)



    @api.model
    def create(self, values):
        res = super(SaleOrder, self).create(values)
        if res.branch_id.id:
            seq=res.branch_id.branch_sequence_ids.filtered(lambda line: line.type == 'quotation')

            if not seq:
                raise UserError(_('Please define a sequence on your branch.' + res.branch_id.short_name))

            print(seq)

            res.name = seq[0].sequence_id.with_context(ir_sequence_date=res.create_date).next_by_id()
        return res



    def _get_sequence(self):
        self.ensure_one()
        branch = self.branch_id
        if branch.branch_sequence_ids:
            seq=branch.branch_sequence_ids.filtered(lambda line: line.type == 'sale_order')
            if seq:
                    return seq[0].sequence_id
            else:
                 return  branch._get_general_sequence()
        else:
             return  branch._get_general_sequence()

    def action_confirm(self):
        for sale in self:
                sequence = sale._get_sequence()
                if not sequence:
                    raise UserError(_('Please define a sequence on your branch.' + self.branch_id.short_name))
                # sale.devis_origin = sale.name
                sale.order_reference=  sale.get_so_confirm_name()
                sale.quotation_reference=  sale.name
                sale.name = sequence.with_context(ir_sequence_date=sale.create_date).next_by_id()

        res = super(SaleOrder, self).action_confirm()
        return res


















