from odoo import fields, models, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    user_branch_id = fields.Many2one('res.branch', compute='compute_user_branch_id')
    branch_id = fields.Many2one('res.branch', string="Branch",domain="[('id','=',user_branch_id)]")
    # journal_id = fields.Many2one(
    #     'account.journal',
    #     string='Journal',
    #     compute='_compute_journal_id', inverse='_inverse_journal_id', store=True, readonly=False, precompute=True,
    #     required=True,
    #     check_company=True,
    #     domain="['|',('id', 'in', suitable_journal_ids),('branch_id', '=',False),('branch_id', '=',user_branch_id),]",
    # )


    @api.depends('branch_id')
    def compute_user_branch_id(self):
        user = self.env.user
        for rec in self:
            rec.user_branch_id = False
            if user.branch_id:
                rec.user_branch_id = user.branch_id.id

    @api.depends('company_id', 'invoice_filter_type_domain')
    def _compute_suitable_journal_ids(self):
        for m in self:
            journal_type = m.invoice_filter_type_domain or 'general'
            user_branch_id = m.user_branch_id or self.env.user.branch_id
            allw_journal_ids = self.env['account.journal'].search([
                '|',('branch_id', '=', user_branch_id.id),('branch_id', '=',False)
            ])
            company = m.company_id or self.env.company
            m.suitable_journal_ids = self.env['account.journal'].search([
                *self.env['account.journal']._check_company_domain(company),
                ('type', '=', journal_type),('id', 'in',allw_journal_ids.ids)
            ])

    @api.model
    def default_get(self, fields):
        rec = super(AccountMove, self).default_get(fields)
        suitable_journal_ids = self.suitable_journal_ids
        if suitable_journal_ids:
            rec['journal_id'] = suitable_journal_ids[0].id
        return rec

    @api.onchange('branch_id')
    def _onchange_journal_branch_id(self):
        for m in self:
            journal_type = m.invoice_filter_type_domain or 'general'
            user_branch_id = m.user_branch_id or self.env.user.branch_id
            allw_journal_ids = self.env['account.journal'].search([
                '|',('branch_id', '=', user_branch_id.id),('branch_id', '=',False)
            ])
            company = m.company_id or self.env.company
            suitable_journal_ids = self.env['account.journal'].search([
                *self.env['account.journal']._check_company_domain(company),
                ('type', '=', journal_type),('id', 'in',allw_journal_ids.ids)
            ])
            if suitable_journal_ids:
                print('suitable_journalllll_ids',suitable_journal_ids)
                m.journal_id = suitable_journal_ids[0].id


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    user_branch_id = fields.Many2one('res.branch', compute='compute_user_branch_id')
    branch_id = fields.Many2one('res.branch', string="Branch",domain="[('id','=',user_branch_id)]")



    @api.depends('branch_id')
    def compute_user_branch_id(self):
        user = self.env.user
        for rec in self:
            rec.user_branch_id = False
            if user.branch_id:
                rec.user_branch_id = user.branch_id.id

    @api.depends('payment_type')
    def _compute_available_journal_ids(self):
        """
        Get all journals having at least one payment method for inbound/outbound depending on the payment_type.
        """
        user_branch_id = self.user_branch_id or self.env.user.branch_id
        allw_journal_ids = self.env['account.journal'].search([
            ('branch_id', 'in', [user_branch_id.id,False]),('show_in_payment', '=', True)
        ])

        journals = self.env['account.journal'].search([
            *self.env['account.journal']._check_company_domain(self.company_id),
            ('type', 'in', ('bank', 'cash')),('id', 'in',allw_journal_ids.ids)
        ])
        for pay in self:
            if pay.payment_type == 'inbound':
                pay.available_journal_ids = journals.filtered(
                    lambda j: j.company_id == pay.company_id and j.inbound_payment_method_line_ids.ids != []
                )
            else:
                pay.available_journal_ids = journals.filtered(
                    lambda j: j.company_id == pay.company_id and j.outbound_payment_method_line_ids.ids != []
                )


    @api.model
    def default_get(self, fields):
        rec = super(AccountPayment, self).default_get(fields)
        invoice_defaults = self.reconciled_invoice_ids
        branch_id = self._context.get('default_branch_id')
        if branch_id:
            rec['branch_id'] = branch_id
        elif invoice_defaults and len(invoice_defaults) == 1:
            invoice = invoice_defaults[0]
            rec['branch_id'] = invoice.branch_id.id
        return rec


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    show_in_payment = fields.Boolean('Show In Payment')