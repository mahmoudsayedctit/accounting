# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

import time
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from odoo import api, models,fields, _
from odoo.tools import float_is_zero, DEFAULT_SERVER_DATE_FORMAT, float_repr


class AgedPartnerBalance(models.AbstractModel):
    _name = 'partner.aged.mixin'
    _description="Report Aged Partner Balance"

    def _get_partner_move_lines(self, partner):
        self = self.sudo()
        if not partner:
            return [], [], {}

        periods = {}
        date_from = self.start_date
        start = self.start_date
        period_names = ["0-30", "31-60", "61-90", "91-120", "+120", "+180"]
        period_days = [30, 60, 90, 120, 180]

        date_field = "l.date" if self.due_amount_by == 'invoice_date' else "COALESCE(l.date_maturity, l.date)"

        for i, days in enumerate(period_days):
            stop = start - relativedelta(days=days)
            periods[str(i)] = {
                'name': period_names[i],
                'stop': (start - relativedelta(days=1)).strftime('%Y-%m-%d'),
                'start': stop.strftime('%Y-%m-%d'),
            }
            start = stop

        res = []
        total = [0] * len(period_days)
        cr = self.env.cr
        company_ids = self.env.context.get('company_ids', (self.env.user.company_id.id,))
        move_state = ['draft', 'posted'] if self.target_move != 'posted' else ['posted']
        if self.result_selection == 'customer':
            account_type = ['asset_receivable']
        elif self.result_selection == 'supplier':
            account_type = ['liability_payable']
        else:
            account_type = ['liability_payable', 'asset_receivable']


        arg_list = (tuple(move_state), tuple(account_type), partner.id, date_from, tuple(company_ids))

        cr.execute("""
             SELECT column_name
             FROM information_schema.columns
             WHERE table_name = 'account_move' AND column_name = 'quotation_type'
         """)
        quotation_type_exists = cr.fetchone() is not None

        quotation_condition = "AND am.quotation_type = 'credit'" if quotation_type_exists else ""
        print('quotation_type_exists',quotation_type_exists)

        query = f'''
             SELECT l.id
             FROM account_move_line AS l
             JOIN account_account ON l.account_id = account_account.id
             JOIN account_move am ON l.move_id = am.id
             WHERE am.state IN %s
                 {quotation_condition}
                 AND account_account.account_type IN %s
                 AND l.partner_id = %s
                 AND {date_field} <= %s
                 AND l.company_id IN %s
         '''
        cr.execute(query, arg_list)
        aml_ids = [x[0] for x in cr.fetchall()]

        lines = {partner.id: []}
        undue_amounts = {partner.id: 0.0}

        for line in self.env['account.move.line'].browse(aml_ids):
            line_amount = line.balance
            if line.balance == 0:
                continue

            for partial_line in line.matched_debit_ids:
                if partial_line.max_date <= date_from:
                    line_amount += partial_line.amount

            for partial_line in line.matched_credit_ids:
                line_amount -= partial_line.amount

            if not self.env.user.company_id.currency_id.is_zero(line_amount):
                for i, period in enumerate(periods.values()):
                    if period['start'] <= line.date.strftime('%Y-%m-%d') <= period['stop']:
                        lines[partner.id].append({
                            'line': line,
                            'amount': line_amount,
                            'period': i,
                        })
                        total[i] += line_amount
                        break

        values = {
            'partner_id': partner.id,
            'name': partner.name,
            'trust': partner.trust,
            'total': sum(total),
        }

        for i in range(len(period_days)):
            values[str(i)] = total[i]

        res.append(values)

        return res, total, lines