from odoo import api, fields, models
from datetime import date


class AccountInsurance(models.Model):
    _name = 'account.insurance'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Account Insurance'

    name = fields.Char(string="Name" , readonly=True)
    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string='Customer',
        required=True)
    delivery_location_id = fields.Many2one(
        'delivery.location',
        string='Delivery Location',
        domain="[('partner_id','=',partner_id)]")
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
    start_date = fields.Date(string="Start Date", tracking=True)
    inv_expiry_date = fields.Date(string="Expiry Date", tracking=True)
    move_id = fields.Many2one(
        'account.move',
        domain="[('move_type','=','out_invoice')]",
        string='Related Invoice'
    )

    address = fields.Char(string="Address", tracking=True)
    inv_date = fields.Date(string="Invoice Date", tracking=True)
    invoices_count = fields.Integer(string="Invoices Count", compute='_compute_invoices_count')

    def _compute_invoices_count(self):
        for rec in self:
            if rec.delivery_location_id:
              rec.invoices_count = rec.move_id.search_count([('id', '=', self.move_id.id)])
            else:
                rec.invoices_count = 0




    @api.model
    def create(self, vals):
        if not vals.get('name'):
            vals['name'] = self.env['ir.sequence'].next_by_code('ins_seq')
        res = super().create(vals)
        return res

    def action_set_insurance(self):
        for rec in self:
            rec.insurance_stage = 'insurance'

    def action_set_draft(self):
        for rec in self:
            rec.insurance_stage = 'draft'

    @api.onchange('move_id')
    def _onchange_move_id_fill_from_invoice(self):
        for rec in self:
            if rec.move_id:
                rec.partner_id = rec.move_id.partner_id
                rec.delivery_location_id = rec.move_id.delivery_location_id

    @api.onchange('partner_id', 'delivery_location_id')
    def _onchange_partner_or_location_pick_latest_invoice(self):
        for rec in self:
            rec.move_id = False
            if rec.partner_id and rec.delivery_location_id:
                move = self.env['account.move'].search([
                    ('partner_id', '=', rec.partner_id.id),
                    ('delivery_location_id', '=', rec.delivery_location_id.id),
                    ('move_type', '=', 'out_invoice'),
                    ('state', 'in', ['posted', 'draft']),
                ], order='invoice_date desc, id desc', limit=1)
                rec.move_id = move.id

    def action_open_invoices(self):
        invoices_id = self.env['account.move'].search([('id', '=', self.move_id.id)])
        print('insurance from smart >>', invoices_id)
        if invoices_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Invoices',
                'domain': [('id', '=', self.move_id.id)],
                'res_model': 'account.move',
                'view_mode': 'tree,form',
                'target': 'current',
            }
        return None


    @api.depends('inv_expiry_date')
    def _compute_insurance_status(self):
        today = date.today()
        for rec in self:
            if not rec.inv_expiry_date or rec.inv_expiry_date >= today:
                rec.status = 'running'
            else:
                rec.status = 'expired'

    all_selected_visit_types = fields.Many2many(
        comodel_name='visit.type',
        string="All Selected Visit Types",
        compute='_compute_all_selected_visit_types',
    )

    @api.depends('account_insurance_journal_ids.visit_type_id')
    def _compute_all_selected_visit_types(self):
        """
        Calculates all visit types selected on the insurance journal lines.
        """
        for record in self:
            record.all_selected_visit_types = record.account_insurance_journal_ids.mapped('visit_type_id')




