from odoo import models, fields, api


class AccountInsuranceJournal(models.Model):
    _name = 'account.insurance.journal'
    _description = 'Account Insurance Journal'

    name = fields.Char('Visit')
    insurance_id = fields.Many2one('account.insurance')
    journal_date = fields.Date(string="Date")
    note = fields.Html(string="Notes", help='Add any notes', translate=True)
    attachment_ids = fields.Many2many('ir.attachment', string='Attachments')
    visit_type_id = fields.Many2one(
        'visit.type',
        string='Visit Type',
        required=True,
    )
    parent_selected_visit_types = fields.Many2many(
        related='insurance_id.all_selected_visit_types',
        string="Parent Selected Visit Types",
        readonly=True,
    )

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



class VisitType(models.Model):
    _name = 'visit.type'
    _description = 'Visit Type'

    name = fields.Char(required=True)
    code = fields.Char()