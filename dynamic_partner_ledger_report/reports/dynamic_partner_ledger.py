from odoo import fields, models, api
from translate import Translator

try:
    import convertdate
except:
    pass

class DynamicPartnerLedger(models.Model):
    _name = 'dynamic.partner.ledger'
    _description = 'Dynamic Partner Ledger'

    name = fields.Char(related='partner_id.name')
    partner_id = fields.Many2one('res.partner',string='Partner')
    ref = fields.Char(string='Account Number',related='partner_id.ref')
    note = fields.Char(string='Note')
    branch = fields.Char(string='Branch',)
    phone = fields.Char(string='Phone',)
    fax = fields.Char(string='Fax',)
    cr = fields.Char(string='CR.',)
    important_note = fields.Char(string='Important Note')
    date_from = fields.Date(string="Date From")
    date_to = fields.Date(string="Date To")
    date = fields.Date(string="Date")
    hijri_date = fields.Char(string="Hijri Date", compute="_compute_hijri_birth_date")
    is_initial = fields.Boolean(string='Include Initial Balance',)
    initial_debit = fields.Float('Initial Debit')
    initial_credit = fields.Float('Initial Credit')
    initial_balance = fields.Float('Initial Balance')
    tot_debit = fields.Float('Total Debit')
    tot_credit = fields.Float('Total Credit')
    tot_balance = fields.Float('Total Balance')
    amount_total_en_words = fields.Char('Total Amount En Words',compute='amount_in_words')
    amount_total_ar_words = fields.Char('Total Amount Ar Words',compute='amount_in_words')
    days_30 = fields.Float('30 Days')
    days_60 = fields.Float('60 Days')
    days_90 = fields.Float('90 Days')
    over_120_days = fields.Float('Over 120 Days')
    over_180_days = fields.Float('Over 180 Days')
    line_ids = fields.One2many(
        comodel_name='dynamic.partner.ledger.line',
        inverse_name='dynamic_report_id',
        string='Dynamic Report Lines',
        required=False)


    @api.depends('date')
    def _compute_hijri_birth_date(self):
        for record in self:
            if record.date:
                date = fields.Date.from_string(record.date)
                hijri_date = convertdate.islamic.from_gregorian(date.year, date.month, date.day)
                record.hijri_date = f"{hijri_date[0]}/{hijri_date[1]}/{hijri_date[2]}"
            else:
                record.hijri_date = ''

    @api.depends('tot_balance')
    def amount_in_words(self):
        currency = self.env.company.currency_id
        translator = Translator(to_lang='ar')
        for rec in self:
            try:
                print('currency',currency.name)
                amount_total_en_words = currency.amount_to_text(rec.tot_balance).replace(',', '')
                print('amount_total_en_words',amount_total_en_words)
                amount_total_ar_words = translator.translate(amount_total_en_words)
                rec.amount_total_en_words = amount_total_en_words
                rec.amount_total_ar_words = amount_total_ar_words
            except Exception as e:
                rec.amount_total_en_words = str(rec.tot_balance)
                rec.amount_total_ar_words = str(rec.tot_balance)


    @api.model
    def default_get(self, fields):
        result = super(DynamicPartnerLedger, self).default_get(fields)
        result['note'] = "تحية:وبعد فيما يلي كشف بحسابكم في دفاترنا نرجو التكرم بمراجعته وتسديده لنا في اقرب فرصة ممكنة."
        result['important_note'] = "ملاحظة هامة: إذا لم يصلنا منكم أعتراض علي ما جاء بالكشف أعلاه خلال خمسة عشر يوماً من تاريخه فإننا نعتبر ذلك موافقة منكم علي ما جاء فيه."
        result['branch'] = self.env.company.name
        result['phone'] = self.env.company.phone
        result['fax'] = self.env.company.mobile
        result['cr'] = self.env.company.company_registry
        return result


    def action_delete_records(self):
        partner_records = self.env['dynamic.partner.ledger'].sudo().search([])
        if partner_records:
            partner_records.sudo().unlink()


class DynamicPartnerLedgerLine(models.Model):
    _name = 'dynamic.partner.ledger.line'
    _description = 'Dynamic Partner Ledger Line'

    date = fields.Date('Date')
    journal = fields.Char('JRNL')
    move = fields.Char('Move')
    description = fields.Char('Description')
    debit = fields.Float('debit')
    credit = fields.Float('Credit')
    balance = fields.Float('Balance')
    dynamic_report_id = fields.Many2one('dynamic.partner.ledger', string='Dynamic partner Ledger')
