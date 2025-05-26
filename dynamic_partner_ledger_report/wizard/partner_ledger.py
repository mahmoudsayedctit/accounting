# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

import base64
import io
from datetime import datetime
from email.policy import default

import xlwt
from odoo import api, fields, models
import time
from translate import Translator


class Accounting_reportPartner_ledger(models.TransientModel):
    _name = "accounting_report.partner_ledger"
    _inherit = "partner.aged.mixin"
    _description="Accounting Report Partner Ledger"

    company_id = fields.Many2one('res.company', string='Company', readonly=True,
                                 default=lambda self: self.env.user.company_id)
    journal_ids = fields.Many2many('account.journal', string='Journals', required=True,
                                   default=lambda self: self.env['account.journal'].search([]))
    partner_ids = fields.Many2many('res.partner', string='Partners',)
    # branch_ids = fields.Many2many('res.branch', string='Branch',default=lambda self: self.env['res.branch'].search([]))
    start_date = fields.Date(string='Overdue Start Date',default=fields.Date.today())
    date_from = fields.Date(string='Start Date',default=fields.Date.today().replace(day=1,month=1))
    date_to = fields.Date(string='End Date',default=fields.Date.today())
    target_move = fields.Selection([('posted', 'All Posted Entries'),
                                    ('all', 'All Entries'),
                                    ], string='Target Moves', required=True, default='posted')
    # branch = fields.Selection([('all', 'All Branches'),
    #                                 ('select', 'Select branch'),
    #                                 ], string='Branch', required=True, default='all')
    journals = fields.Selection([('all', 'All Journals'),
                                    ('select', 'Select Journals'),
                                    ], string='Journals', required=True, default='all')
    due_amount_by = fields.Selection([('invoice_date', 'Invoice Date'),
                                    ('due_date', 'Due Date'),
                                    ], string='Overdue By', required=True, default='invoice_date')
    inv_type = fields.Selection([('cash', 'Cash'),
                                    ('credit', 'Credit'),
                                    ('all', 'Cash/Credit'),
                                    ], string='Invoice Type', required=True, default='all')
    amount_currency = fields.Boolean("With Currency",
                                     help="It adds the currency column on report if the currency differs from the company currency.")
    reconciled = fields.Boolean('Reconciled Entries')
    result_selection = fields.Selection([('customer', 'Receivable Accounts'),
                                         ('supplier', 'Payable Accounts'),
                                         ('customer_supplier', 'Receivable and Payable Accounts')
                                         ], string="Partner's", required=True, default='customer_supplier')
    initial_balance = fields.Boolean(string='Include Initial Balance', default=True,
                                     help='If you selected date, this field allow you to add a row to display the amount of debit/credit/balance that precedes the filter you\'ve set.')
    report_id = fields.Many2one('ir.actions.report',string='Print Report',domain="[('model','=','dynamic.partner.ledger')]")
    server_id = fields.Many2one('ir.actions.server',string='Print Dotmatrix',domain="[('model_id.model','=','dynamic.partner.ledger'),('dynamic_report_dotmatrix_id','!=', False)]")

    @api.onchange('server_id')
    def _onchange_server_id(self):
        for rec in self:
            if rec.server_id:
                rec.report_id = False

    @api.onchange('report_id')
    def _onchange_report_id(self):
        for rec in self:
            if rec.report_id:
                rec.server_id = False
    @api.model
    def default_get(self, fields):
        result = super(Accounting_reportPartner_ledger, self).default_get(fields)
        result['report_id'] = self.env['ir.actions.report'].search([('model_id.model','=','dynamic.partner.ledger')],limit=1).id
        return result

    def _lines(self, data, partner):
        full_account = []
        currency = self.env['res.currency']
        ctx = self.env.context
        if ctx.get('used_context'):
            from_date = ctx.get('used_context').get('date_from')
            to_date = ctx.get('used_context').get('date_to')
        else:
            from_date = ctx.get('date_from')
            to_date = ctx.get('date_to')
        domain = [('company_id', '=', self.env.company.id)]
        if from_date:
            domain.append(('date', '>=', from_date))
        if to_date:
            domain.append(('date', '<=', to_date))
        cr = self.env.cr
        date_from = from_date or fields.Date.today()
        if self.inv_type == 'cash':
            inv_type = ['cash',None]
        elif self.inv_type == 'credit':
            inv_type = ['credit',None]
        else:
            inv_type = ['cash', 'credit',None]
        cr.execute("""
             SELECT column_name
             FROM information_schema.columns
             WHERE table_name = 'account_move' AND column_name = 'quotation_type'
         """)
        quotation_type_exists = cr.fetchone() is not None
        inv_type = tuple(inv_type)
        quotation_condition = f"AND m.quotation_type IN %s" if not quotation_type_exists else ""


        if self._context.get('used_context'):
            query_get_data = self.env['account.move.line'].with_context(self._context.get('used_context'))._where_calc(
                domain).get_sql()
        else:
            query_get_data = self.env['account.move.line']._where_calc(domain).get_sql()

        params = [partner.id, tuple(data['computed']['move_state']), tuple(data['computed']['account_ids'])] + \
                 query_get_data[2]
        if not quotation_type_exists:
            params.append(inv_type)
        initial_params = [partner.id, date_from, tuple(data['computed']['move_state']), tuple(data['computed']['account_ids'])]
        if not quotation_type_exists:
            initial_params.append(inv_type)

        initial_sql = ("""SELECT 'Initial Balance' AS lname,l.partner_id AS partner_id,
                COALESCE(SUM(l.debit), 0.0) AS debit,
                COALESCE(SUM(l.credit), 0.0) AS credit,
                COALESCE(SUM(l.debit - l.credit), 0.0) AS initial_balance
        FROM account_move_line l,account_move AS m
        WHERE l.partner_id = %s
            AND m.id = l.move_id
            AND m.date < %s
            AND m.state IN %s 
            AND l.account_id IN %s
            """ + quotation_condition + """
            GROUP BY l.partner_id""")

        self.env.cr.execute(initial_sql, initial_params)
        final_row = self.env.cr.dictfetchall()
        query = """
            SELECT "account_move_line".id, "account_move_line".date, j.code, acc.code as a_code, acc.name as a_name, "account_move_line".ref, m.name as move_name, "account_move_line".name, "account_move_line".debit, "account_move_line".credit, "account_move_line".amount_currency,"account_move_line".currency_id, c.symbol AS currency_code
            FROM """ + query_get_data[0] + """
            LEFT JOIN account_journal j ON ("account_move_line".journal_id = j.id)
            LEFT JOIN account_account acc ON ("account_move_line".account_id = acc.id)
            LEFT JOIN res_currency c ON ("account_move_line".currency_id=c.id)
            LEFT JOIN account_move m ON (m.id="account_move_line".move_id)
            WHERE "account_move_line".partner_id = %s
                AND m.state IN %s """ + quotation_condition + """
                AND "account_move_line".account_id IN %s AND """ + query_get_data[1] + """
                ORDER BY "account_move_line".date"""
        self.env.cr.execute(query, tuple(params))
        res = self.env.cr.dictfetchall()
        sum = final_row and final_row[0]['initial_balance'] or 0
        lang_code = self.env.context.get('lang') or 'en_US'
        lang = self.env['res.lang']
        lang_id = lang._lang_get(lang_code)
        date_format = lang_id.date_format
        res = sorted(res, key=lambda k: k['id'] if k['id'] else '')
        for r in res:
            r['date'] = r['date']
            r['displayed_name'] = '-'.join(
                r[field_name] for field_name in ('move_name', 'ref', 'name')
                if r[field_name] not in (None, '', '/')
            )
            print('summm',sum)
            sum += r['debit'] - r['credit']
            r['progress'] = sum
            r['currency_id'] = currency.browse(r.get('currency_id'))
            full_account.append(r)
        return full_account

    def amount_in_words(self, amount):
        currency = self.env.company.currency_id
        translator = Translator(to_lang='ar')
        try:
            amount_total_en_words = currency.amount_to_text(amount).replace(',', '')
            amount_total_ar_words = translator.translate(amount_total_en_words)

        except Exception as e:
            amount_total_en_words = amount
            amount_total_ar_words = amount
        return amount_total_en_words, amount_total_ar_words

    def _sum_partner(self, data, partner, field):
        if field not in ['debit', 'credit', 'debit - credit']:
            return
        result = 0.0
        ctx = self.env.context
        if ctx.get('used_context'):
            from_date = ctx.get('used_context').get('date_from')
            to_date = ctx.get('used_context').get('date_to')
        else:
            from_date = ctx.get('date_from')
            to_date = ctx.get('date_to')
        domain = [('company_id', '=', self.env.company.id)]
        if to_date:
            domain.append(('date', '<=', to_date))
        if self._context.get('used_context'):
            query_get_data = self.env['account.move.line'].with_context(self._context.get('used_context'))._where_calc(
                domain).get_sql()
        else:
            query_get_data = self.env['account.move.line']._where_calc(domain).get_sql()
        cr = self.env.cr

        if self.inv_type == 'cash':
            inv_type = ['cash',None]
        elif self.inv_type == 'credit':
            inv_type = ['credit',None]
        else:
            inv_type = ['cash', 'credit',None]
        cr.execute("""
             SELECT column_name
             FROM information_schema.columns
             WHERE table_name = 'account_move' AND column_name = 'quotation_type'
         """)
        quotation_type_exists = cr.fetchone() is not None
        inv_type = tuple(inv_type)
        quotation_condition = f"AND m.quotation_type IN %s" if not quotation_type_exists else ""

        params = [partner.id, tuple(data['computed']['move_state']), tuple(data['computed']['account_ids'])] + \
                 query_get_data[2]
        if not quotation_type_exists:
            params.append(inv_type)

        query = """SELECT sum(""" + field + """)
                FROM """ + query_get_data[0] + """, account_move AS m
                WHERE "account_move_line".partner_id = %s
                    AND m.id = "account_move_line".move_id
                    AND m.state IN %s 
                    AND account_id IN %s
                    """ + quotation_condition + """
                    AND """ + query_get_data[1]
        self.env.cr.execute(query, tuple(params))

        contemp = self.env.cr.fetchone()
        if contemp is not None:
            result = contemp[0] or 0.0
        print('result',result)
        return result

    def _calculate_initial_balancne(self, data, partner):
        domain = []
        ctx = self.env.context
        if ctx.get('used_context'):
            date_from = ctx.get('used_context').get('date_from')
            target_move = ctx.get('used_context').get('state')
        else:
            date_from = ctx.get('date_from') or fields.Date.today()
            target_move = ctx.get('state')

        if date_from:
            domain += [('date', '<', date_from)]

        if target_move == 'posted':
            domain += [('move_id.state', '=', 'posted')]

        else:
            domain += [('move_id.state', 'in', ['draft', 'posted'])]
        date_from = date_from or fields.Date.today()
        domain += [('company_id', '=', self.env.company.id)]
        cr = self.env.cr
        if self.inv_type == 'cash':
            inv_type = ['cash',None]
        elif self.inv_type == 'credit':
            inv_type = ['credit',None]
        else:
            inv_type = ['cash', 'credit',None]
        cr.execute("""
             SELECT column_name
             FROM information_schema.columns
             WHERE table_name = 'account_move' AND column_name = 'quotation_type'
         """)
        quotation_type_exists = cr.fetchone() is not None
        inv_type = tuple(inv_type)
        quotation_condition = f"AND m.quotation_type IN %s" if not quotation_type_exists else ""

        if self._context.get('used_context'):
            query_get_data = self.env['account.move.line'].with_context(self._context.get('used_context'))._where_calc(
                domain).get_sql()
        else:
            query_get_data = self.env['account.move.line']._where_calc(domain).get_sql()
        params = [partner.id, date_from, tuple(data['computed']['move_state']), tuple(data['computed']['account_ids'])]
        if not quotation_type_exists:
            params.append(inv_type)

        sql = ("""SELECT 'Initial Balance' AS lname,l.partner_id AS partner_id,
                COALESCE(SUM(l.debit), 0.0) AS debit,
                COALESCE(SUM(l.credit), 0.0) AS credit,
                COALESCE(SUM(l.debit - l.credit), 0.0) AS initial_balance
        FROM account_move_line l,account_move AS m
        WHERE l.partner_id = %s
            AND m.id = l.move_id
            AND m.date < %s
            AND m.state IN %s 
            AND l.account_id IN %s
            """ + quotation_condition + """
            GROUP BY l.partner_id""")

        self.env.cr.execute(sql, params)
        final_row = self.env.cr.dictfetchall()
        return final_row

    def print_partner_ledger(self):
        self = self.sudo()
        data = {}
        data['computed'] = {}
        from_date = self.date_from
        to_date = self.date_to
        init_balance = self.initial_balance
        domain = [('company_id', '=', self.env.company.id)]
        if from_date:
            domain.append(('date','>=',from_date))
        if to_date:
            domain.append(('date','<=',to_date))
        obj_partner = self.env['res.partner']
        used_context = {'lang': 'en_US', 'strict_range': True, 'date_from': self.date_from,
                        'journal_ids': [a.id for a in self.journal_ids], 'date_to': self.date_to,
                        'state': self.target_move, 'reconciled': self.reconciled,'initial_balance':self.initial_balance}
        if 'branch_id' in self.env.user:
            used_context.update({'branch_id': self.env.user.branch_id.id})
        query_get_data = self.env['account.move.line'].with_context(used_context)._where_calc(domain).get_sql()
        data['computed']['move_state'] = ['draft', 'posted']
        if self.target_move == 'posted':
            data['computed']['move_state'] = ['posted']
        result_selection = self.result_selection
        if result_selection == 'supplier':
            data['computed']['ACCOUNT_TYPE'] = ['liability_payable']
        elif result_selection == 'customer':
            data['computed']['ACCOUNT_TYPE'] = ['asset_receivable']
        else:
            data['computed']['ACCOUNT_TYPE'] = ['liability_payable', 'asset_receivable']
        cr = self.env.cr

        if self.inv_type == 'cash':
            inv_type = ['cash',None]
        elif self.inv_type == 'credit':
            inv_type = ['credit',None]
        else:
            inv_type = ['cash', 'credit',None]
        cr.execute("""
             SELECT column_name
             FROM information_schema.columns
             WHERE table_name = 'account_move' AND column_name = 'quotation_type'
         """)
        quotation_type_exists = cr.fetchone() is not None
        inv_type = tuple(inv_type)
        quotation_condition = f"AND am.quotation_type IN %s" if not quotation_type_exists else ""

        self.env.cr.execute("""
                    SELECT a.id
                    FROM account_account a
                    WHERE a.account_type IN %s
                    AND NOT a.deprecated""", (tuple(data['computed']['ACCOUNT_TYPE']),))
        data['computed']['account_ids'] = [a for (a,) in self.env.cr.fetchall()]
        params = [tuple(data['computed']['move_state']), tuple(data['computed']['account_ids'])] + query_get_data[2]
        if not quotation_type_exists:
            params.append(inv_type)
        query = """
                    SELECT DISTINCT "account_move_line".partner_id
                    FROM """ + query_get_data[0] + """, account_account AS account, account_move AS am
                    WHERE "account_move_line".partner_id IS NOT NULL
                        AND "account_move_line".account_id = account.id
                        AND am.id = "account_move_line".move_id
                        AND am.state IN %s
                        AND "account_move_line".account_id IN %s
                        AND NOT account.deprecated
                        """ + quotation_condition + """
                        AND """ + query_get_data[1]
        self.env.cr.execute(query, tuple(params))
        partner_ids = [res['partner_id'] for res in self.env.cr.dictfetchall()]
        partners = obj_partner.browse(partner_ids)
        partners = sorted(partners, key=lambda x: (x.ref or '', x.name or ''))
        if self.partner_ids:
            partner_ids = self.partner_ids.ids
            partners = self.partner_ids
        for partner_id in partner_ids:
            domain = [('partner_id', '=', partner_id), ('company_id', '=', self.env.company.id)]

            if from_date:
                domain.append(('date', '>=', from_date))
            if to_date:
                domain.append(('date', '<=', to_date))

            account_move_lines = self.env['account.move.line'].search(domain)

            initial_debit = sum(line.debit for line in account_move_lines)
            initial_credit = sum(line.credit for line in account_move_lines)
            initial_balance = initial_debit - initial_credit

            partner_name = account_move_lines and account_move_lines[0].partner_id.name or ''
        vals = []
        for partner in partners:
            res , total, movelines = self._get_partner_move_lines(partner=partner)
            partner_id = partner.id
            date_from = self.date_from
            date_to = self.date_to
            date = fields.Date.today()
            initial_vals = self.with_context(used_context)._calculate_initial_balancne(data=data,partner=partner)
            initial_vals = initial_vals and initial_vals[0]
            initial_debit = initial_vals and initial_vals['debit']
            initial_credit = initial_vals and initial_vals['credit']
            initial_balance = initial_vals and initial_vals['initial_balance']
            tot_debit = self.with_context(used_context)._sum_partner(data, partner, 'debit')
            tot_credit = self.with_context(used_context)._sum_partner(data, partner, 'credit')
            tot_balance = self.with_context(used_context)._sum_partner(data, partner, 'debit - credit')
            days_30 = total and total[0]
            days_60 = total and total[1]
            days_90 = total and total[2]
            over_120_days = total and total[3]
            over_180_days = total and total[4]

            lines = self.with_context(used_context)._lines(data,partner)
            vals.append({
                'partner_id':partner_id,
                'date_from':date_from,
                'date_to':date_to,
                'date':date,
                'is_initial':self.initial_balance,
                'initial_debit':initial_debit,
                'initial_credit':initial_credit,
                'initial_balance':initial_balance,
                'tot_debit':tot_debit,
                'tot_credit':tot_credit,
                'tot_balance':tot_balance,
                'days_30':days_30,
                'days_60':days_60,
                'days_90':days_90,
                'over_120_days':over_120_days,
                'over_180_days':over_180_days,
                'line_ids':[(0,0,{
                    'date':line['date'],
                    'journal':line['code'],
                    'move':line['move_name'],
                    'description':line['displayed_name'],
                    'debit':line['debit'],
                    'credit':line['credit'],
                    'balance':line['progress'],
                }) for  line in lines],
            })
        dynamic_report_ids = self.env['dynamic.partner.ledger'].create(vals)
        if dynamic_report_ids:
            if self.report_id:
                return self.sudo().report_id.report_action(dynamic_report_ids.ids)
            elif self.server_id:
                for rec in dynamic_report_ids:
                    context = dict(self.env.context)
                    context.update({
                        'active_ids': rec.ids,
                        'active_id': rec.id,
                        'active_model': 'dynamic.partner.ledger'
                    })
                    return self.sudo().with_context(context).server_id.run()
