from odoo import api, fields, models
from datetime import date


class AccountInsurance(models.Model):
    _name = 'account.insurance'
    _inherit = ['mail.thread']
    _description = 'Account Insurance'

    name = fields.Char(string="Name")
    partner_id = fields.Many2one(comodel_name='res.partner', string='Customer')
    address = fields.Char(string="Address")
    inv_date = fields.Date(string="Invoice Date")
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
    account_journal_ids = fields.One2many(
        comodel_name='account.journal',
        inverse_name='insurance_id',
        string='Journals',
        required=False)

    @api.depends('inv_expiry_date')
    def _compute_insurance_status(self):
        today = date.today()
        for rec in self:
            if rec.inv_expiry_date and rec.inv_expiry_date >= today:
                rec.status = 'running'
            else:
                rec.status = 'expired'


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    insurance_id = fields.Many2one('account.insurance')
    journal_date = fields.Date(string="Date")

