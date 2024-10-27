from odoo import fields, models, api
from translate import Translator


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

    @api.depends('restrict_mode_hash_table', 'state')
    def _compute_show_reset_to_draft_button(self):
        for move in self:
            user = self.env.user
            show_set_draft = False
            if (move.move_type in ('out_invoice', 'out_refund') and user.has_group(
                    'invoices_report_custom.group_show_button_set_to_draft')) or move.move_type not in ('out_invoice', 'out_refund'):
                show_set_draft = True
            move.show_reset_to_draft_button = (not move.restrict_mode_hash_table and (move.state == 'cancel' or (
                        move.state == 'posted' and not move.need_cancel_request)) and show_set_draft)

    @api.depends('invoice_origin')
    def get_original_inv_numbers(self):
        self = self.sudo()
        for rec in self:
            original_inv_numbers = []
            invoice_origin = rec.invoice_origin
            if invoice_origin:
                invoice_origin = invoice_origin.replace(', ', ',').split(',')
                print('invoice_origin', invoice_origin)
                sale_order = self.env['sale.order'].search([('name', 'in', invoice_origin)])
                print('sale_order', sale_order.name)
                if sale_order:
                    for so in sale_order:
                        invoice_ids = so.invoice_ids
                        if len(invoice_ids) > 1:
                            for invoice in invoice_ids:
                                if invoice.move_type == 'out_invoice':
                                    original_inv_numbers.append(invoice.name)
                rec.original_inv_numbers = ', '.join(original_inv_numbers)

    def translate_to_arabic(self, string):
        translator = Translator(to_lang='ar')
        try:
            translation = translator.translate(string)
        except Exception as e:
            translation = string
        return translation
