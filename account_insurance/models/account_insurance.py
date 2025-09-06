from odoo import api, fields, models
from datetime import date


class AccountInsurance(models.Model):
    _name = 'account.insurance'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Account Insurance'

    name = fields.Char(string="Name" , readonly=True)
    partner_id = fields.Many2one(comodel_name='res.partner', string='Customer', required=True)
    delivery_location_id = fields.Many2one('delivery.location', string='Delivery Location', domain="[('partner_id','=',partner_id)]")
    start_date = fields.Date(string="Start Date", tracking=True)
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
    period = fields.Selection(
        string='Period',
        selection=[
            ('1_year', '1 Year'),
            ('2_year', '2 Year'),
        ],
        default='1_year',
        required=True
    )
    insurance_stage = fields.Selection(
        string='Stage',
        selection=[
            ('draft', 'Draft'),
            ('insurance', 'Insurance'),
            ],
        default='draft',
        required=True
    )

    # account_journal_ids = fields.One2many(
    #     comodel_name='account.journal',
    #     inverse_name='insurance_id',
    #     string='Journals',
    #     required=False)
    address = fields.Char(string="Address", tracking=True)
    inv_date = fields.Date(string="Invoice Date", tracking=True)
    invoices_count = fields.Integer(string="Invoices Count", compute='_compute_invoices_count')

    def _compute_invoices_count(self):
        for rec in self:
            if rec.delivery_location_id:
              rec.invoices_count = rec.move_id.search_count([('delivery_location_id', '=', self.delivery_location_id.id)])
            else:
                rec.invoices_count = 0




    @api.model
    def create(self, vals):
        if not vals.get('name'):
            vals['name'] = self.env['ir.sequence'].next_by_code('ins_seq')
        res = super().create(vals)
        return res

    def action_open_invoices(self):
        invoices_id = self.env['account.move'].search([('delivery_location_id', '=', self.delivery_location_id.id)])
        print('insurance from smart >>', invoices_id)
        if invoices_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Invoices',
                'domain': [('delivery_location_id', '=', self.delivery_location_id.id)],
                'res_model': 'account.move',
                'view_mode': 'tree,form',
                'target': 'current',
            }
        return None

    def action_set_insurance(self):
        for rec in self:
            rec.insurance_stage = 'insurance'

    def action_set_draft(self):
        for rec in self:
            rec.insurance_stage = 'draft'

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
    visit_type = fields.Selection(
        string='Visit Type',
        selection=[
            ('maintenance', 'Maintenance'),
            ('installation', 'Installation'),
        ],
        default='maintenance',
        required=True
    )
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
