from odoo import fields, models, api, _
from translate import Translator
from lxml import etree
import ast


class Sales(models.Model):
    _inherit = 'sale.order'

    po_no = fields.Char('PO No')

    def _prepare_invoice(self):
        res = super(Sales, self)._prepare_invoice()
        res.update({
            'quotation_type': self.quotation_type,
            'warehouse_id': self.warehouse_id.id,
            'po_no': self.po_no,
        })
        return res


class AccountMove(models.Model):
    _inherit = 'account.move'

    quotation_type = fields.Selection(
        string='Inv type',
        selection=[('cash', 'Cash'),
                   ('credit', 'Credit'), ],
        required=False, )
    warehouse_id = fields.Many2one('stock.warehouse', string='Warehouse', domain="[('branch_id', '=',branch_id)]", )
    po_no = fields.Char('PO No')
    original_inv_numbers = fields.Char('Invoice Number', compute='get_original_inv_numbers', store=True)
    total_inv_lines_qty = fields.Integer(string="Total Quantity", compute="compute_total_qty", readonly=True)
    credit_note_count = fields.Integer(
        compute='_compute_credit_note_count',
        string='Credit Notes Count'
    )

    @api.depends('reversal_move_id', 'reversed_entry_id')
    def _compute_credit_note_count(self):
        for move in self:
            if move.move_type in ('out_invoice', 'in_invoice'):
                move.credit_note_count = self.search_count([
                    ('reversed_entry_id', '=', move.id),
                    ('move_type', 'in', ('out_refund', 'in_refund')),
                    ('state', '!=', 'cancel')
                ])
            else:
                move.credit_note_count = 0

    def action_view_credit_notes(self):
        self.ensure_one()
        action = {
            'name': _('Credit Notes'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'context': {'create': False},
        }
        credit_notes = self.search([
            ('reversed_entry_id', '=', self.id),
            ('move_type', 'in', ('out_refund', 'in_refund')),
            ('state', '!=', 'cancel')
        ])

        if len(credit_notes) == 1:
            action.update({
                'view_mode': 'form',
                'res_id': credit_notes.id,
            })
        else:
            action.update({
                'view_mode': 'tree,form',
                'domain': [('id', 'in', credit_notes.ids)],
            })
        return action

    @api.depends('invoice_line_ids.quantity')
    def compute_total_qty(self):
        for rec in self:
            rec.total_inv_lines_qty = sum(line.quantity for line in rec.invoice_line_ids if line.quantity)


    @api.depends('restrict_mode_hash_table', 'state')
    def _compute_show_reset_to_draft_button(self):
        for move in self:
            user = self.env.user
            show_set_draft = False
            if (move.move_type in ('out_invoice', 'out_refund') and user.has_group(
                    'invoices_report_custom.group_show_button_set_to_draft')) or move.move_type not in (
            'out_invoice', 'out_refund'):
                show_set_draft = True
            move.show_reset_to_draft_button = (not move.restrict_mode_hash_table and (move.state == 'cancel' or (
                    move.state == 'posted' and not move.need_cancel_request)) and show_set_draft)

    @api.depends('invoice_origin')
    def get_original_inv_numbers(self):
        self = self.sudo()
        for rec in self:
            rec.original_inv_numbers = ''
            original_inv_numbers = []
            invoice_origin = rec.invoice_origin
            if invoice_origin and rec.move_type in ('out_refund','in_refund'):
                invoice_origin = invoice_origin.replace(', ', ',').split(',')
                sale_order = self.env['sale.order'].search([('name', 'in', invoice_origin)])
                if sale_order:
                    for so in sale_order:
                        invoice_ids = so.invoice_ids
                        if len(invoice_ids) > 1:
                            for invoice in invoice_ids:
                                if invoice.move_type == 'out_invoice':
                                    original_inv_numbers.append(invoice.name)
                rec.original_inv_numbers = ', '.join(original_inv_numbers)
                print('original_inv_numbers',rec.original_inv_numbers)

    def translate_to_arabic(self, string):
        translator = Translator(to_lang='ar')
        try:
            translation = translator.translate(string)
        except Exception as e:
            translation = string
        return translation

    @api.model
    def get_view(self, view_id=None, view_type='form', **options):
        res = super().get_view(view_id=view_id, view_type=view_type, **options)
        arch = etree.XML(res['arch'])
        if self._name == 'account.move':
            action_id = self.env['ir.actions.act_window'].browse(options.get('action_id'))
            context = action_id.context
            context = context and ast.literal_eval(context)
            default_move_type = context and context.get('default_move_type', False)
            if default_move_type in ('out_invoice', 'in_invoice'):
                if self.env.user.id != self.env.ref('base.user_admin').id:
                    elements = arch.xpath(f"//{view_type}")
                    for element in elements:
                        element.set('create', '0')
        res['arch'] = etree.tostring(arch)
        return res
