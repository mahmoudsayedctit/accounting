from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.tools.misc import get_lang


class PartnerLedgerExtendedHandler(models.AbstractModel):
    _name = 'account.partner.ledger.report.handler'
    _inherit = 'account.partner.ledger.report.handler'

    def _custom_options_initializer(self, report, options, previous_options=None):
        super()._custom_options_initializer(report, options, previous_options=previous_options)

        if previous_options and 'date_filter_type' in previous_options:
            options['date_filter_type'] = previous_options['date_filter_type']
        elif 'date_filter_type' not in options:
            options['date_filter_type'] = 'invoice_date'  # القيمة الافتراضية

        # التحقق من الأعمدة وإزالة التكرار
        self._remove_duplicate_columns(options)

    def _remove_duplicate_columns(self, options):
        """إزالة الأعمدة المكررة من الخيارات"""
        seen_columns = set()
        unique_columns = []

        for column in options.get('columns', []):
            col_id = column.get('expression_label')
            if col_id not in seen_columns:
                seen_columns.add(col_id)
                unique_columns.append(column)

        options['columns'] = unique_columns

    def _get_date_field(self, options):
        """الحصول على حقل التاريخ المناسب بناءً على نوع التصفية"""
        date_filter_type = options.get('date_filter_type', 'invoice_date')
        if date_filter_type == 'create_date':
            return 'account_move_line.create_date'
        else:
            return 'COALESCE(account_move_line.invoice_date, account_move_line.date)'

    def _get_date_condition(self, options, field_name):
        """بناء شرط التاريخ بناءً على الخيارات"""
        date_condition = ""
        date_params = []
        date_from = options.get('date', {}).get('date_from')
        date_to = options.get('date', {}).get('date_to')

        if date_from and date_to:
            date_condition = f" AND {field_name} BETWEEN %s AND %s"
            date_params = [date_from, date_to]
        elif date_from:
            date_condition = f" AND {field_name} >= %s"
            date_params = [date_from]
        elif date_to:
            date_condition = f" AND {field_name} <= %s"
            date_params = [date_to]

        return date_condition, date_params

    def _get_query_sums(self, options):
        """تعديل الاستعلام ليدعم كلا نوعي التصفية"""
        params = []
        queries = []
        report = self.env.ref('account_reports.partner_ledger_report')

        # تحديد حقل التاريخ المناسب
        date_field = self._get_date_field(options)
        date_condition, date_params = self._get_date_condition(options, date_field)

        # Create the currency table.
        ct_query = report._get_query_currency_table(options)
        for column_group_key, column_group_options in report._split_options_per_column_group(options).items():
            tables, where_clause, where_params = report._query_get(column_group_options, 'normal')

            # إزالة شرط التاريخ الافتراضي من where_clause لأننا سنستخدم شرطنا الخاص
            where_clause = where_clause.replace("AND account_move_line.date >= %s", "")
            where_clause = where_clause.replace("AND account_move_line.date <= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) >= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) <= %s", "")

            params.append(column_group_key)
            params += where_params
            params += date_params  # إضافة معاملات التاريخ

            queries.append(f"""
                SELECT
                    account_move_line.partner_id                                                          AS groupby,
                    %s                                                                                    AS column_group_key,
                    SUM(ROUND(account_move_line.debit * currency_table.rate, currency_table.precision))   AS debit,
                    SUM(ROUND(account_move_line.credit * currency_table.rate, currency_table.precision))  AS credit,
                    SUM(ROUND(account_move_line.balance * currency_table.rate, currency_table.precision)) AS balance
                FROM {tables}
                LEFT JOIN {ct_query} ON currency_table.company_id = account_move_line.company_id
                WHERE {where_clause} {date_condition}
                GROUP BY account_move_line.partner_id
            """)

        return ' UNION ALL '.join(queries), params

    def _get_initial_balance_values(self, partner_ids, options):
        queries = []
        params = []
        report = self.env.ref('account_reports.partner_ledger_report')
        ct_query = report._get_query_currency_table(options)

        # تحديد حقل التاريخ المناسب
        date_field = self._get_date_field(options)
        date_condition, date_params = self._get_date_condition(options, date_field)

        for column_group_key, column_group_options in report._split_options_per_column_group(options).items():
            # Get sums for the initial balance.
            new_options = self._get_options_initial_balance(column_group_options)
            tables, where_clause, where_params = report._query_get(new_options, 'normal',
                                                                   domain=[('partner_id', 'in', partner_ids)])

            # إزالة شرط التاريخ الافتراضي
            where_clause = where_clause.replace("AND account_move_line.date >= %s", "")
            where_clause = where_clause.replace("AND account_move_line.date <= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) >= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) <= %s", "")

            params.append(column_group_key)
            params += where_params
            params += date_params  # إضافة معاملات التاريخ

            queries.append(f"""
                SELECT
                    account_move_line.partner_id,
                    %s                                                                                    AS column_group_key,
                    SUM(ROUND(account_move_line.debit * currency_table.rate, currency_table.precision))   AS debit,
                    SUM(ROUND(account_move_line.credit * currency_table.rate, currency_table.precision))  AS credit,
                    SUM(ROUND(account_move_line.balance * currency_table.rate, currency_table.precision)) AS balance
                FROM {tables}
                LEFT JOIN {ct_query} ON currency_table.company_id = account_move_line.company_id
                WHERE {where_clause} {date_condition}
                GROUP BY account_move_line.partner_id
            """)

        self._cr.execute(" UNION ALL ".join(queries), params)

        init_balance_by_col_group = {
            partner_id: {column_group_key: {} for column_group_key in options['column_groups']}
            for partner_id in partner_ids
        }
        for result in self._cr.dictfetchall():
            init_balance_by_col_group[result['partner_id']][result['column_group_key']] = result

        return init_balance_by_col_group

    def _get_sums_without_partner(self, options):
        """تعديل الاستعلام ليدعم كلا نوعي التصفية"""
        queries = []
        params = []
        report = self.env.ref('account_reports.partner_ledger_report')
        ct_query = report._get_query_currency_table(options)

        # تحديد حقل التاريخ المناسب
        date_field = self._get_date_field(options)
        date_condition, date_params = self._get_date_condition(options, date_field)

        for column_group_key, column_group_options in report._split_options_per_column_group(options).items():
            tables, where_clause, where_params = report._query_get(column_group_options, 'normal')

            # إزالة شرط التاريخ الافتراضي
            where_clause = where_clause.replace("AND account_move_line.date >= %s", "")
            where_clause = where_clause.replace("AND account_move_line.date <= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) >= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) <= %s", "")

            params += [
                column_group_key,
                column_group_options['date']['date_to'],
                *where_params,
                *date_params,  # إضافة معاملات التاريخ
            ]

            queries.append(f"""
                SELECT
                    %s                                                                                                    AS column_group_key,
                    aml_with_partner.partner_id                                                                           AS groupby,
                    COALESCE(SUM(CASE WHEN aml_with_partner.balance > 0 THEN 0 ELSE ROUND(
                            partial.amount * currency_table.rate, currency_table.precision) END), 0)                      AS debit,
                    COALESCE(SUM(CASE WHEN aml_with_partner.balance < 0 THEN 0 ELSE ROUND(
                            partial.amount * currency_table.rate, currency_table.precision) END), 0)                      AS credit,
                    COALESCE(SUM(- sign(aml_with_partner.balance) * ROUND(
                            partial.amount * currency_table.rate, currency_table.precision)), 0)                          AS balance
                FROM {tables}
                JOIN account_partial_reconcile partial
                    ON account_move_line.id = partial.debit_move_id OR account_move_line.id = partial.credit_move_id
                JOIN account_move_line aml_with_partner ON
                    (aml_with_partner.id = partial.debit_move_id OR aml_with_partner.id = partial.credit_move_id)
                    AND aml_with_partner.partner_id IS NOT NULL
                LEFT JOIN {ct_query} ON currency_table.company_id = account_move_line.company_id
                WHERE partial.max_date <= %s AND {where_clause} {date_condition}
                    AND account_move_line.partner_id IS NULL
                GROUP BY aml_with_partner.partner_id
            """)

        return " UNION ALL ".join(queries), params

    def _get_aml_values(self, options, partner_ids, offset=0, limit=None):
        rslt = {partner_id: [] for partner_id in partner_ids}

        partner_ids_wo_none = [x for x in partner_ids if x]
        directly_linked_aml_partner_clauses = []
        directly_linked_aml_partner_params = []
        indirectly_linked_aml_partner_params = []
        indirectly_linked_aml_partner_clause = 'aml_with_partner.partner_id IS NOT NULL'

        if None in partner_ids:
            directly_linked_aml_partner_clauses.append('account_move_line.partner_id IS NULL')
        if partner_ids_wo_none:
            directly_linked_aml_partner_clauses.append('account_move_line.partner_id IN %s')
            directly_linked_aml_partner_params.append(tuple(partner_ids_wo_none))
            indirectly_linked_aml_partner_clause = 'aml_with_partner.partner_id IN %s'
            indirectly_linked_aml_partner_params.append(tuple(partner_ids_wo_none))

        directly_linked_aml_partner_clause = '(' + ' OR '.join(directly_linked_aml_partner_clauses) + ')'

        ct_query = self.env['account.report']._get_query_currency_table(options)
        queries = []
        all_params = []
        lang = self.env.lang or get_lang(self.env).code
        journal_name = f"COALESCE(journal.name->>'{lang}', journal.name->>'en_US')" if \
            self.pool['account.journal'].name.translate else 'journal.name'
        account_name = f"COALESCE(account.name->>'{lang}', account.name->>'en_US')" if \
            self.pool['account.account'].name.translate else 'account.name'

        report = self.env.ref('account_reports.partner_ledger_report')

        # تحديد حقل التاريخ المناسب
        date_field = self._get_date_field(options)
        date_condition, date_params = self._get_date_condition(options, date_field)

        for column_group_key, group_options in report._split_options_per_column_group(options).items():
            tables, where_clause, where_params = report._query_get(group_options, 'strict_range')

            # إزالة شرط التاريخ الافتراضي
            where_clause = where_clause.replace("AND account_move_line.date >= %s", "")
            where_clause = where_clause.replace("AND account_move_line.date <= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) >= %s", "")
            where_clause = where_clause.replace(
                "AND COALESCE(account_move_line.invoice_date, account_move_line.date) <= %s", "")

            # إضافة معاملات التاريخ
            all_params += [
                column_group_key,
                *where_params,
                *directly_linked_aml_partner_params,
                *date_params,
            ]

            queries.append(f'''
                SELECT
                    account_move_line.id,
                    account_move_line.date_maturity,
                    account_move_line.name,
                    account_move_line.ref,
                    account_move_line.company_id,
                    account_move_line.account_id,
                    account_move_line.payment_id,
                    account_move_line.partner_id,
                    account_move_line.currency_id,
                    account_move_line.amount_currency,
                    account_move_line.matching_number,
                    account_move_line.move_id,
                    COALESCE(account_move_line.invoice_date, account_move_line.date) AS invoice_date,
                    account_move_line.create_date AS create_date,
                    ROUND(account_move_line.debit * currency_table.rate, currency_table.precision) AS debit,
                    ROUND(account_move_line.credit * currency_table.rate, currency_table.precision) AS credit,
                    ROUND(account_move_line.balance * currency_table.rate, currency_table.precision) AS balance,
                    account_move.name AS move_name,
                    account_move.move_type AS move_type,
                    account.code AS account_code,
                    {account_name} AS account_name,
                    journal.code AS journal_code,
                    {journal_name} AS journal_name,
                    %s AS column_group_key,
                    'directly_linked_aml' AS key
                FROM {tables}
                JOIN account_move ON account_move.id = account_move_line.move_id
                LEFT JOIN {ct_query} ON currency_table.company_id = account_move_line.company_id
                LEFT JOIN res_company company ON company.id = account_move_line.company_id
                LEFT JOIN res_partner partner ON partner.id = account_move_line.partner_id
                LEFT JOIN account_account account ON account.id = account_move_line.account_id
                LEFT JOIN account_journal journal ON journal.id = account_move_line.journal_id
                WHERE {where_clause} AND {directly_linked_aml_partner_clause}
                {date_condition}
                ORDER BY {date_field}, account_move_line.id
            ''')

            # الاستعلام للحركات المربوطة غير مباشرة
            all_params += [
                column_group_key,
                *indirectly_linked_aml_partner_params,
                *where_params,
                *date_params,
                group_options['date']['date_from'],
                group_options['date']['date_to'],
            ]

            queries.append(f'''
                SELECT
                    account_move_line.id,
                    account_move_line.date_maturity,
                    account_move_line.name,
                    account_move_line.ref,
                    account_move_line.company_id,
                    account_move_line.account_id,
                    account_move_line.payment_id,
                    aml_with_partner.partner_id,
                    account_move_line.currency_id,
                    account_move_line.amount_currency,
                    account_move_line.matching_number,
                    account_move_line.move_id,
                    COALESCE(account_move_line.invoice_date, account_move_line.date) AS invoice_date,
                    account_move_line.create_date AS create_date,
                    CASE WHEN aml_with_partner.balance > 0 THEN 0 ELSE ROUND(
                        partial.amount * currency_table.rate, currency_table.precision
                    ) END AS debit,
                    CASE WHEN aml_with_partner.balance < 0 THEN 0 ELSE ROUND(
                        partial.amount * currency_table.rate, currency_table.precision
                    ) END AS credit,
                    - sign(aml_with_partner.balance) * ROUND(
                        partial.amount * currency_table.rate, currency_table.precision
                    ) AS balance,
                    account_move.name AS move_name,
                    account_move.move_type AS move_type,
                    account.code AS account_code,
                    {account_name} AS account_name,
                    journal.code AS journal_code,
                    {journal_name} AS journal_name,
                    %s AS column_group_key,
                    'indirectly_linked_aml' AS key
                FROM {tables}
                LEFT JOIN {ct_query} ON currency_table.company_id = account_move_line.company_id
                JOIN account_partial_reconcile partial ON (account_move_line.id = partial.debit_move_id OR account_move_line.id = partial.credit_move_id)
                JOIN account_move ON account_move.id = account_move_line.move_id
                JOIN account_move_line aml_with_partner ON (aml_with_partner.id = partial.debit_move_id OR aml_with_partner.id = partial.credit_move_id)
                JOIN account_journal journal ON journal.id = account_move_line.journal_id
                JOIN account_account account ON account.id = account_move_line.account_id
                WHERE
                    account_move_line.partner_id IS NULL
                    AND {indirectly_linked_aml_partner_clause}
                    AND {where_clause}
                    {date_condition}
                    AND partial.max_date BETWEEN %s AND %s
                ORDER BY {date_field}, account_move_line.id
            ''')

        query = '(' + ') UNION ALL ('.join(queries) + ')'

        if offset:
            query += ' OFFSET %s '
            all_params.append(offset)

        if limit:
            query += ' LIMIT %s '
            all_params.append(limit)

        self._cr.execute(query, all_params)

        for aml_result in self._cr.dictfetchall():
            if aml_result['key'] == 'indirectly_linked_aml':
                if aml_result['partner_id'] in rslt:
                    rslt[aml_result['partner_id']].append(aml_result)
                if None in rslt:
                    rslt[None].append({
                        **aml_result,
                        'debit': aml_result['credit'],
                        'credit': aml_result['debit'],
                        'balance': -aml_result['balance'],
                    })
            else:
                rslt[aml_result['partner_id']].append(aml_result)

        return rslt

