# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import RedirectWarning, UserError, ValidationError, AccessError


class ResBranch(models.Model):
    _inherit = "res.branch"
    short_name = fields.Char(string='Short Name', required=True)
    branch_sequence_ids = fields.One2many(comodel_name='branch.sequence', inverse_name='branch_id', string='Branch Sequence', )


    def _get_general_sequence(self):
        seq = self.branch_sequence_ids.filtered(lambda line: line.type == 'general')
        if seq:
            return seq[0].sequence_id
        raise UserError(
            _('Please define a sequence on your branch.' + str(self.short_name if self.short_name else self.name)))


class BranchSequence(models.Model):
    _name = 'branch.sequence'
    type = fields.Selection(string='', selection=[
        ('payment', 'Payment Request'),
        ('pro_forma_invoice', 'Pro-Forma Invoice'),
        ('quotation', 'Quotation'),
        ('sale_order', 'Sale Order'),
        ('purchase_order', 'Purchase Order'),
        ('general', 'General'),
    ], required=1)
    sequence_id = fields.Many2one('ir.sequence', string='Branch Sequence',
                                  help="This field contains the information related to the numbering of the"
                                       " Branch  .",
                                  copy=False)
    branch_id = fields.Many2one(
        comodel_name='res.branch',
        string='Branch',
        required=False)

    def create_sequence(self):
        prefix = self._get_sequence_prefix()
        if self.branch_id.short_name:
            prefix = self.branch_id.short_name + '/' + self._get_sequence_prefix()
        elif self.branch_id.name:
            prefix = self.branch_id.name + '/' + self._get_sequence_prefix()
        seq = {
            'name': _('%s Sequence') % prefix,
            'implementation': 'no_gap',
            'prefix': prefix ,
            'padding': 4,
            'number_increment': 1,
            'use_date_range': True,
        }
        seq = self.env['ir.sequence'].create(seq)
        return seq

    def create_branch_sequence(self):
        if not self.sequence_id:
            seq = self.create_sequence()
            self.sequence_id = seq.id

    @api.model
    def _get_sequence_prefix(self):
        prefix = 'Gen'

        if self.type == 'sale_order':
            prefix = 'SO'
        elif self.type=='quotation':
            prefix='Q'
        elif self.type == 'purchase_order':
            prefix = 'PO'
        elif self.type == 'payment':
            prefix = 'PR'
        elif self.type == 'pro_forma_invoice':
            prefix = 'PFI'


        return prefix
