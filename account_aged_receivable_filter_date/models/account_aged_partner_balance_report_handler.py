# -*- coding: utf-8 -*-
# Copyright (C) CTIT
# Clean Aged Partner Balance handler with selectable aging basis (due_date / invoice_date)

from itertools import chain
import datetime

from dateutil.relativedelta import relativedelta
from odoo import models, fields, _


# =========================
# Base Custom Handler
# =========================
class AgedPartnerBalanceCustomHandler(models.AbstractModel):
    _name = 'account.aged.partner.balance.report.handler'
    _inherit = 'account.report.custom.handler'
    _description = 'Aged Partner Balance Custom Handler (Clean)'

    # -------- Options ----------
    def _custom_options_initializer(self, report, options, previous_options=None):
        """
        Adds tiny, explicit options:
          - multi_currency columns kept like standard
          - stable default order (by invoice_date asc)
          - ar_date_filter_type: 'due_date' (default) or 'invoice_date'
        """
        super()._custom_options_initializer(report, options, previous_options=previous_options)

        # Respect multi-currency columns like standard
        if not report.user_has_groups('base.group_multi_currency'):
            options['columns'] = [
                c for c in options['columns']
                if c.get('expression_label') not in {'amount_currency', 'currency'}
            ]

        options['order_column'] = (previous_options or {}).get('order_column') or {
            'expression_label': 'invoice_date',
            'direction': 'ASC',
        }

        # Our tiny toggle
        options['has_ar_date_basis'] = True
        options['ar_date_filter_type'] = (previous_options or {}).get(
            'ar_date_filter_type',
            options.get('ar_date_filter_type', 'due_date')
        )
        print("Initialized AR options with filter_type=%s", options["ar_date_filter_type"])

    # -------- Tiny helpers ----------
    def _get_aging_base_date_expr(self, options):
        """
        Returns the SQL expression of the base date used for aging bucket allocation.
        - invoice_date basis: COALESCE(move.invoice_date, aml.date)
        - due_date  basis: COALESCE(aml.date_maturity, aml.date)
        """
        if options.get('has_ar_date_basis') and options.get('ar_date_filter_type') == 'invoice_date':
            return "COALESCE(move.invoice_date, account_move_line.date)"
        return "COALESCE(account_move_line.date_maturity, account_move_line.date)"

    def _get_period_domain_field(self, options):
        """
        Field used in domain when drilling-down a bucket (audit click).
        """
        return 'move_id.invoice_date' if (
            options.get('has_ar_date_basis') and options.get('ar_date_filter_type') == 'invoice_date'
        ) else 'date_maturity'

    # -------- Engines (AR/AP) ----------
    def _report_custom_engine_aged_receivable(self, expressions, options, date_scope, current_groupby, next_groupby,
                                              offset=0, limit=None, warnings=None):
        return self._aged_partner_report_custom_engine_common(
            options, internal_type='asset_receivable',
            current_groupby=current_groupby, next_groupby=next_groupby,
            offset=offset, limit=limit
        )

    def _report_custom_engine_aged_payable(self, expressions, options, date_scope, current_groupby, next_groupby,
                                           offset=0, limit=None, warnings=None):
        return self._aged_partner_report_custom_engine_common(
            options, internal_type='liability_payable',
            current_groupby=current_groupby, next_groupby=next_groupby,
            offset=offset, limit=limit
        )

    # -------- Core SQL (minimal & clear) ----------
    def _aged_partner_report_custom_engine_common(self, options, internal_type, current_groupby, next_groupby,
                                                  offset=0, limit=None):
        """
        Single compact SQL that:
          - builds classic 6 periods table
          - uses base_date_expr (due_date OR invoice_date)
          - returns totals or (group_key, totals) pairs depending on current_groupby
        """
        report = self.env['account.report'].browse(options['report_id'])
        # Ensure groupby fields are valid
        report._check_groupby_fields(
            (next_groupby.split(',') if next_groupby else []) +
            ([current_groupby] if current_groupby else [])
        )

        def minus_days(date_obj, days):
            return fields.Date.to_string(date_obj - relativedelta(days=days))

        # Standard aging layout (rightmost 1-30 … leftmost older)
        date_to = fields.Date.from_string(options['date']['date_to'])
        periods = [
            (False, fields.Date.to_string(date_to)),            # 1-30
            (minus_days(date_to, 1), minus_days(date_to, 30)),  # 31-60
            (minus_days(date_to, 31), minus_days(date_to, 60)), # 61-90
            (minus_days(date_to, 61), minus_days(date_to, 90)), # 91-120
            (minus_days(date_to, 91), minus_days(date_to, 120)),# 121-150 (older+)
            (minus_days(date_to, 121), False),
        ]

        # Build period temp table
        period_table_sql = '(VALUES %s)' % ','.join('(%s, %s, %s)' for _ in periods)
        params = list(chain.from_iterable((p[0] or None, p[1] or None, i) for i, p in enumerate(periods)))
        period_table = self.env.cr.mogrify(period_table_sql, params).decode(self.env.cr.connection.encoding)

        # Query skeleton from standard report engine
        tables, where_clause, where_params = report._query_get(
            options, 'strict_range', domain=[('account_id.account_type', '=', internal_type)]
        )
        currency_table = report._get_query_currency_table(options)
        always_groupby = "period_table.period_index, currency_table.rate, currency_table.precision"

        if current_groupby:
            select_group = f"account_move_line.{current_groupby} AS grouping_key,"
            groupby_clause = f"account_move_line.{current_groupby}, {always_groupby}"
        else:
            select_group = ""
            groupby_clause = always_groupby

        # Build period columns
        select_periods = ','.join(
            f"""
            CASE WHEN period_table.period_index = {i}
                 THEN %s * (
                     SUM(ROUND(account_move_line.balance * currency_table.rate, currency_table.precision))
                   - COALESCE(SUM(ROUND(part_debit.amount * currency_table.rate, currency_table.precision)), 0)
                   + COALESCE(SUM(ROUND(part_credit.amount * currency_table.rate, currency_table.precision)), 0)
                 )
                 ELSE 0
            END AS period{i}
            """
            for i in range(len(periods))
        )

        base_date_expr = self._get_aging_base_date_expr(options)
        tail_query, tail_params = report._get_engine_query_tail(offset, limit)

        # ====== Branches of branches (selective) ======
        has_branch_field = 'branch_id' in self.env['account.move.line']._fields

        select_branch = "ARRAY_AGG(DISTINCT branch.name) AS branch_name," if has_branch_field else "ARRAY[]::varchar[] AS branch_name,"
        join_branch = "LEFT JOIN res_branch AS branch ON branch.id = account_move_line.branch_id" if has_branch_field else ""

        query = f"""
            WITH period_table(date_start, date_stop, period_index) AS ({period_table})
            SELECT
                {select_group}
                %s * (
                    SUM(account_move_line.amount_currency)
                  - COALESCE(SUM(part_debit.debit_amount_currency), 0)
                  + COALESCE(SUM(part_credit.credit_amount_currency), 0)
                ) AS amount_currency,

                ARRAY_AGG(DISTINCT account_move_line.partner_id) AS partner_id,
                ARRAY_AGG(account_move_line.payment_id) AS payment_id,

                ARRAY_AGG(DISTINCT move.invoice_date) AS invoice_date,
                ARRAY_AGG(DISTINCT {base_date_expr}) AS report_date,

                ARRAY_AGG(DISTINCT account_move_line.expected_pay_date) AS expected_date,
                ARRAY_AGG(DISTINCT account.code) AS account_name,
                {select_branch}
                ARRAY_AGG(DISTINCT COALESCE(account_move_line.date_maturity, account_move_line.date)) AS due_date,

                ARRAY_AGG(DISTINCT account_move_line.currency_id) AS currency_id,
                COUNT(account_move_line.id) AS aml_count,
                ARRAY_AGG(account.code) AS account_code,

                {select_periods}

            FROM {tables}
            JOIN account_journal journal ON journal.id = account_move_line.journal_id
            JOIN account_account account ON account.id = account_move_line.account_id
            JOIN account_move move ON move.id = account_move_line.move_id
            {join_branch}
            JOIN {currency_table} ON currency_table.company_id = account_move_line.company_id

            LEFT JOIN LATERAL (
                SELECT SUM(part.amount) AS amount,
                       SUM(part.debit_amount_currency) AS debit_amount_currency,
                       part.debit_move_id
                FROM account_partial_reconcile part
                WHERE part.max_date <= %s
                GROUP BY part.debit_move_id
            ) part_debit ON part_debit.debit_move_id = account_move_line.id

            LEFT JOIN LATERAL (
                SELECT SUM(part.amount) AS amount,
                       SUM(part.credit_amount_currency) AS credit_amount_currency,
                       part.credit_move_id
                FROM account_partial_reconcile part
                WHERE part.max_date <= %s
                GROUP BY part.credit_move_id
            ) part_credit ON part_credit.credit_move_id = account_move_line.id

            JOIN period_table ON
                (
                    period_table.date_start IS NULL
                    OR {base_date_expr} <= DATE(period_table.date_start)
                )
                AND
                (
                    period_table.date_stop IS NULL
                    OR {base_date_expr} >= DATE(period_table.date_stop)
                )

            WHERE {where_clause}
            GROUP BY {groupby_clause}
            HAVING
                (
                    SUM(ROUND(account_move_line.debit * currency_table.rate, currency_table.precision))
                  - COALESCE(SUM(ROUND(part_debit.amount * currency_table.rate, currency_table.precision)), 0)
                ) != 0
                OR
                (
                    SUM(ROUND(account_move_line.credit * currency_table.rate, currency_table.precision))
                  - COALESCE(SUM(ROUND(part_credit.amount * currency_table.rate, currency_table.precision)), 0)
                ) != 0
            {tail_query}
        """

        multiplicator = -1 if internal_type == 'liability_payable' else 1
        params = [
            multiplicator,
            *([multiplicator] * len(periods)),
            date_to,  # part_debit cutoff
            date_to,  # part_credit cutoff
            *where_params,
            *tail_params,
        ]
        self._cr.execute(query, params)
        rows = self._cr.dictfetchall()

        # Fold totals or per-group tuples, keeping code tiny & clear
        def build_total_dict(chunk):
            # sum period0..period5
            result = {f'period{i}': 0 for i in range(len(periods))}
            for r in chunk:
                for i in range(len(periods)):
                    result[f'period{i}'] += r[f'period{i}']
            # enrich like standard when grouping by id; else compute total
            if current_groupby == 'id':
                r0 = chunk[0]
                currency = self.env['res.currency'].browse(r0['currency_id'][0]) if len(r0['currency_id']) == 1 else None
                expected = (len(r0['expected_date']) == 1 and r0['expected_date'][0]) or (len(r0['due_date']) == 1 and r0['due_date'][0])
                branch_arr = r0.get('branch_name') or []
                result.update({
                    'invoice_date': r0['invoice_date'][0] if len(r0['invoice_date']) == 1 else None,
                    'due_date': r0['due_date'][0] if len(r0['due_date']) == 1 else None,
                    'amount_currency': r0['amount_currency'],
                    'currency_id': r0['currency_id'][0] if len(r0['currency_id']) == 1 else None,
                    'currency': currency.display_name if currency else None,
                    'account_name': r0['account_name'][0] if len(r0['account_name']) == 1 else None,
                    'branch_name': (branch_arr[0] if len(branch_arr) == 1 else None),
                    'expected_date': expected or None,
                    'total': None,
                    'has_sublines': r0['aml_count'] > 0,
                    'partner_id': r0['partner_id'][0] if r0['partner_id'] else None,
                })
            else:
                result.update({
                    'invoice_date': None,
                    'due_date': None,
                    'amount_currency': None,
                    'currency_id': None,
                    'currency': None,
                    'account_name': None,
                    'branch_name': None,
                    'expected_date': None,
                    'total': sum(result[f'period{i}'] for i in range(len(periods))),
                    'has_sublines': False,
                })
            return result

        if not current_groupby:
            return build_total_dict(rows)

        out = []
        by_key = {}
        for r in rows:
            by_key.setdefault(r['grouping_key'], []).append(r)
        for k, chunk in by_key.items():
            out.append((k, build_total_dict(chunk)))
        return out

    # -------- Drilldown (open cell) ----------
    def open_journal_items(self, options, params):
        """
        Keep standard behavior but force date_from=None for audit,
        and group by partner (like aged reports usually do).
        """
        params['view_ref'] = 'account.view_move_line_tree_grouped_partner'
        report = self.env['account.report'].browse(options['report_id'])
        # audit uses full up-to-date balances
        options_for_audit = {**options, 'date': {**options['date'], 'date_from': None}}
        action = report.open_journal_items(options=options_for_audit, params=params)
        action.get('context', {}).update({'search_default_group_by_account': 0, 'search_default_group_by_partner': 1})
        return action

    def _build_domain_from_period(self, options, period):
        """
        Build domain for the clicked bucket using the same base field used in aging.
        """
        fld = self._get_period_domain_field(options)
        if period != "total" and period[-1].isdigit():
            n = int(period[-1])
            if n == 0:
                return [(fld, '>=', options['date']['date_to'])]
            to = datetime.datetime.strptime(options['date']['date_to'], '%Y-%m-%d')
            end = (to - datetime.timedelta(30 * (n - 1) + 1)).date()
            start = (to - datetime.timedelta(30 * n)).date()
            return [(fld, '>=', start), (fld, '<=', end)]
        return []




