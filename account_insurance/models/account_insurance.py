from odoo import api, fields, models
from datetime import date


class AccountInsurance(models.Model):
    _name = 'account.insurance'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Account Insurance'

    name = fields.Char(string="Name" , readonly=True)
    partner_id = fields.Many2one(comodel_name='res.partner', string='Customer', required=True)
    delivery_location_id = fields.Many2one('delivery.location', string='Delivery Location', domain="[('partner_id','=',partner_id)]")
    start_date = fields.Date(string="Start Date", tracking=True,oldname="inv_date")
    inv_expiry_date = fields.Date(string="Expiry Date", tracking=True)
    move_id = fields.Many2one('account.move', string='Related Invoice')
    status = fields.Selection(
        string='State',
        selection=[
            ('running', 'Running'),
            ('expired', 'Expired'),
        ],
        default='running',
        compute='_compute_insurance_status'
    )
    account_insurance_journal_ids = fields.One2many(
        comodel_name='account.insurance.journal',
        inverse_name='insurance_id',
        string='Visits',
        required=False)

    # account_journal_ids = fields.One2many(
    #     comodel_name='account.journal',
    #     inverse_name='insurance_id',
    #     string='Journals',
    #     required=False)
    address = fields.Char(string="Address", tracking=True)
    inv_date = fields.Date(string="Invoice Date", tracking=True,oldname="inv_date")

    def migrate_start_date(self):
        inv_dates = self.env['account.insurance'].search([('inv_date','!=',False),('start_date','=',False)])
        for rec in inv_dates:
            if rec.inv_date:
                rec.start_date = rec.inv_date




    @api.model
    def create(self, vals):
        if not vals.get('name'):
            vals['name'] = self.env['ir.sequence'].next_by_code('ins_seq')
        res = super().create(vals)
        return res

    @api.depends('inv_expiry_date')
    def _compute_insurance_status(self):
        today = date.today()
        for rec in self:
            if not rec.inv_expiry_date or rec.inv_expiry_date >= today:
                rec.status = 'running'
            else:
                rec.status = 'expired'


class AccountInsuranceJournal(models.Model):
    _name = 'account.insurance.journal'
    _description = 'Account Insurance Journal'

    name = fields.Char('Visit')
    insurance_id = fields.Many2one('account.insurance')
    journal_date = fields.Date(string="Date")
    note = fields.Html(string="Notes", help='Add any notes', translate=True)
    attachment_ids = fields.Many2many('ir.attachment', string='Attachments')

    employee_ids = fields.One2many(
        comodel_name='account.insurance.journal.employee.line',
        inverse_name='insurance_journal_id',
        string='Employee',
        required=False)

    product_ids = fields.One2many(
        comodel_name='account.insurance.journal.line',
        inverse_name='insurance_journal_id',
        string='Product',
        required=False)

    # product_ids = fields.One2many(
    #     comodel_name='product.product',
    #     inverse_name='insurance_journal_id',
    #     string='Product',
    #     required=False)

class AccountInsuranceJournalLine(models.Model):
    _name = 'account.insurance.journal.line'
    _description = 'Insurance Journal Product Line'

    insurance_journal_id = fields.Many2one('account.insurance.journal')
    product_id = fields.Many2one('product.product', string="Product", required=True)
    quantity = fields.Float(string="Quantity", default=1.0, required=True)


class AccountInsuranceJournalEmployeeLine(models.Model):
    _name = 'account.insurance.journal.employee.line'
    _description = 'Insurance Journal Employee Line'

    insurance_journal_id = fields.Many2one('account.insurance.journal')
    employee_id = fields.Many2one('hr.employee', string="Employee", required=True)
    hours = fields.Float('Hours',default=1.0)





# class AccountJournal(models.Model):
#     _inherit = 'account.journal'
#
#     insurance_id = fields.Many2one('account.insurance')
#     journal_date = fields.Date(string="Date")
