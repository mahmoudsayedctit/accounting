from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import qrcode
from io import BytesIO
from num2words import num2words
import binascii
import base64
from odoo.tools import float_repr
import ast


class ProjectName(models.Model):
    _name = 'project.name'
    _description = 'Project Name'

    name = fields.Char('Project Name')


class AccountMove(models.Model):
    _inherit = 'account.move'

    so_number = fields.Char('SO Number', compute='get_so_number', store=True)
    po_number = fields.Char('PO Number', compute='get_so_number', store=True)
    qr_code = fields.Binary(string="QR Code", attachment=True, store=True)
    delivery_number = fields.Char('Delivery Number', compute='get_so_number', store=True)
    project_name_id = fields.Many2one('project.name', string='Project Name')
    vendor_bill_number = fields.Char(string='Vendor Bill Number')
    customer_po_no = fields.Char(
        string='Customer PO No',
        readonly=False)

    star_dat = fields.Date('Start Date')
    en_dat = fields.Date('End Date')
    proforma_no = fields.Char(
        string='Pro-Forma Number', compute='_get_proforma_no')

    l10n_sa_qr_code_str = fields.Char(string='Zatka QR Code', compute='_compute_qr_code_str')
    l10n_sa_confirmation_datetime = fields.Datetime(string='Confirmation Date', readonly=True, copy=False)
    l10n_qr_code = fields.Binary(string="L10n QR Code", )
    einv_amount_sale_total = fields.Monetary(string="Amount sale total", compute="_compute_total", store='True',
                                             help="")
    einv_amount_discount_total = fields.Monetary(string="Amount discount total", compute="_compute_total", store='True',
                                                 help="")
    einv_amount_tax_total = fields.Monetary(string="Amount tax total", compute="_compute_total", store='True', help="")


    @api.depends('invoice_line_ids', 'amount_total')
    def _compute_total(self):
        for r in self:
            r.einv_amount_sale_total = r.amount_untaxed + r.amount_discount
            r.einv_amount_discount_total = r.amount_discount
            r.einv_amount_tax_total = sum(line.einv_amount_tax for line in r.invoice_line_ids)


    def _get_proforma_no(self):
        for r in self:
            r.proforma_no = 'Pro-Forma / ' + str(r.id)

    def update_e_invoice_state_qr_code(self):
        for move in self:
            if move.e_invoice_state == 'sent':
                move.check_edi_state(validation_error=False)

    @api.onchange('l10n_sa_qr_code_str')
    def generate_l10n_qr_code(self):
        if self.l10n_sa_qr_code_str:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(self.l10n_sa_qr_code_str)
            qr.make(fit=True)
            img = qr.make_image()
            temp = BytesIO()
            img.save(temp, format="PNG")
            qr_image = base64.b64encode(temp.getvalue())
            self.l10n_qr_code = qr_image

    @api.depends('amount_total_signed', 'amount_tax_signed', 'l10n_sa_confirmation_datetime', 'company_id',
                 'company_id.vat')
    def _compute_qr_code_str(self):
        """ Generate the qr code for Saudi e-invoicing. Specs are available at the following link at page 23
        https://zatca.gov.sa/ar/E-Invoicing/SystemsDevelopers/Documents/20210528_ZATCA_Electronic_Invoice_Security_Features_Implementation_Standards_vShared.pdf
        """

        def get_qr_encoding(tag, field):
            company_name_byte_array = field.encode()
            company_name_tag_encoding = tag.to_bytes(length=1, byteorder='big')
            company_name_length_encoding = len(company_name_byte_array).to_bytes(length=1, byteorder='big')
            return company_name_tag_encoding + company_name_length_encoding + company_name_byte_array

        for record in self:
            qr_code_str = ''
            if record.l10n_sa_confirmation_datetime and record.company_id.vat:
                seller_name_enc = get_qr_encoding(1, record.company_id.display_name)
                company_vat_enc = get_qr_encoding(2, record.company_id.vat)
                time_sa = fields.Datetime.context_timestamp(self.with_context(tz='Asia/Riyadh'),
                                                            record.l10n_sa_confirmation_datetime)
                timestamp_enc = get_qr_encoding(3, time_sa.isoformat())
                invoice_total_enc = get_qr_encoding(4, float_repr(abs(record.amount_total_signed), 2))
                total_vat_enc = get_qr_encoding(5, float_repr(abs(record.amount_tax_signed), 2))

                str_to_encode = seller_name_enc + company_vat_enc + timestamp_enc + invoice_total_enc + total_vat_enc
                qr_code_str = base64.b64encode(str_to_encode).decode()
            record.l10n_sa_qr_code_str = qr_code_str

    def _post(self, soft=True):
        res = super()._post(soft)
        for record in self:
            if record.country_code == 'SA' and record.move_type in ('out_invoice', 'out_refund'):
                self.write({
                    'l10n_sa_confirmation_datetime': fields.Datetime.now()
                })
        return res

    @api.constrains('vendor_bill_number', 'partner_id')
    def _check_vendor_bill_number_unique(self):
        for invoice in self:
            if invoice.vendor_bill_number and invoice.partner_id:
                existing_invoices = self.search([
                    ('id', '!=', invoice.id),
                    ('vendor_bill_number', '=', invoice.vendor_bill_number),
                    ('partner_id', '=', invoice.partner_id.id),
                ])
                if existing_invoices:
                    raise ValidationError(_('Vendor Bill Number must be unique per vendor.'))

    @api.depends('invoice_origin')
    def get_so_number(self):
        self = self.sudo()
        for rec in self:
            rec.so_number = False
            rec.po_number = False
            delivery_numbers = []
            invoice_origin = rec.invoice_origin
            if invoice_origin:
                invoice_origin = invoice_origin.replace(', ', ',').split(',')
                print('invoice_origin', invoice_origin)
                sale_order = self.env['sale.order'].search([('name', 'in', invoice_origin)])
                purchase_order = self.env['purchase.order'].search([('name', 'in', invoice_origin)])
                print('sale_order', sale_order)
                if sale_order:
                    rec.so_number = ', '.join(sale_order.mapped('name'))
                    for so in sale_order:
                        picking_ids = so.picking_ids
                        if len(picking_ids) == 1:
                            delivery_numbers.append(picking_ids.name)
                        else:
                            for picking in picking_ids:
                                if picking.state == 'done':
                                    delivery_numbers.append(picking.name)
                                    break
                if purchase_order:
                    rec.po_number = ', '.join(purchase_order.mapped('name'))
                    for po in purchase_order:
                        picking_ids = po.picking_ids
                        if len(picking_ids) == 1:
                            delivery_numbers.append(picking_ids.name)
                        else:
                            for picking in picking_ids:
                                if picking.state == 'done':
                                    delivery_numbers.append(picking.name)
                                    break
                rec.delivery_number = ', '.join(delivery_numbers)


    def _string_to_hex(self, value):
        if value:
            string = str(value)
            string_bytes = string.encode("UTF-8")
            encoded_hex_value = binascii.hexlify(string_bytes)
            hex_value = encoded_hex_value.decode("UTF-8")
            # print("This : "+value +"is Hex: "+ hex_value)
            return hex_value


    def _get_hex(self, tag, length, value):
        if tag and length and value:
            # str(hex(length))
            hex_string = self._string_to_hex(value)
            length = int(len(hex_string) / 2)
            # print("LEN", length, " ", "LEN Hex", hex(length))
            conversion_table = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f']
            hexadecimal = ''
            while (length > 0):
                remainder = length % 16
                hexadecimal = conversion_table[remainder] + hexadecimal
                length = length // 16
            # print(hexadecimal)
            if len(hexadecimal) == 1:
                hexadecimal = "0" + hexadecimal
            return tag + hexadecimal + hex_string


    def get_qr_code_data(self):
        if self.move_type in ('out_invoice', 'out_refund'):
            sellername = str(self.company_id.name)
            seller_vat_no = self.company_id.vat or ''
            if self.partner_id.company_type == 'company':
                customer_name = self.partner_id.name
                customer_vat = self.partner_id.vat
        else:
            sellername = str(self.partner_id.name)
            seller_vat_no = self.partner_id.vat
        seller_hex = self._get_hex("01", "0c", sellername)
        vat_hex = self._get_hex("02", "0f", seller_vat_no) or ""
        time_stamp = str(self.create_date)
        date_hex = self._get_hex("03", "14", time_stamp)
        total_with_vat_hex = self._get_hex("04", "0a", str(round(self.amount_total, 2))) or 0
        total_vat_hex = self._get_hex("05", "09", str(round(self.amount_tax, 2))) or 0
        print(vat_hex)
        qr_hex = seller_hex + vat_hex + date_hex + total_with_vat_hex + total_vat_hex
        encoded_base64_bytes = base64.b64encode(bytes.fromhex(qr_hex)).decode()
        return encoded_base64_bytes


    @api.onchange('invoice_line_ids.product_id')
    def generate_qr_code(self):
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(self.get_qr_code_data())
        qr.make(fit=True)
        img = qr.make_image()
        temp = BytesIO()
        img.save(temp, format="PNG")
        qr_image = base64.b64encode(temp.getvalue())
        self.qr_code = qr_image


    def get_ar_word(self, amount, lang):
        return num2words(amount, lang=lang)


    def amount_to_text(self, amount):
        self.ensure_one()

        def _num2words(number, lang):
            try:
                return num2words(number, lang='ar').title()
            except NotImplementedError:
                return num2words(number, lang='ar').title()

        if num2words is None:
            logging.getLogger(__name__).warning("The library 'num2words' is missing, cannot render textual amounts.")
            return ""

        formatted = "%.{0}f".format(self.currency_id.decimal_places) % amount
        parts = formatted.partition('.')
        integer_value = int(parts[0])
        fractional_value = int(parts[2] or 0)

        lang = tools.get_lang(self.env)
        amount_words = tools.ustr('{amt_value} {amt_word}').format(
            amt_value=_num2words(integer_value, lang=lang.iso_code),
            amt_word=self.currency_id.currency_unit_label,
        )
        if not self.currency_id.is_zero(amount - integer_value):
            amount_words += ' ' + _('و') + tools.ustr(' {amt_value} {amt_word}').format(
                amt_value=_num2words(fractional_value, lang=lang.iso_code),
                amt_word=self.currency_id.currency_subunit_label,
            )
        return amount_words


class account_move_line(models.Model):
    _inherit = 'account.move.line'

    einv_amount_discount = fields.Monetary(string="Amount discount", compute="_compute_amount_discount", store='True',
                                           help="")
    einv_amount_tax = fields.Monetary(string="Amount tax", compute="_compute_amount_tax", store='True', help="")


    @api.depends('discount', 'quantity', 'price_unit')
    def _compute_amount_discount(self):
        for r in self:
            r.einv_amount_discount = r.quantity * r.price_unit * (r.discount / 100)

    @api.depends('tax_ids', 'discount', 'quantity', 'price_unit')
    def _compute_amount_tax(self):
        for r in self:
            r.einv_amount_tax = sum(r.price_subtotal * (tax.amount / 100) for tax in r.tax_ids)
