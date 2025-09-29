# -*- coding: utf-8 -*-
{
    'name': "Account Aged Receivable Filter Date",

    'summary': "Add a flexible date filter (Due Date / Invoice Date) to Aged Receivable report",

    'description': """
Account Aged Receivable Filter Date
===================================
This module extends the standard Aged Receivable report in Odoo by introducing
a new date filter option. Users can now switch between two different bases
for aging analysis:

- **Due Date (default)**: Use the maturity date of receivables to calculate aging.
- **Invoice Date**: Use the invoice issue date (with fallback to accounting date).

Benefits:
---------
- Provides more flexibility for financial analysis.
- Helps accountants and managers view receivables aging from different perspectives.
- Avoids the need to duplicate or customize multiple reports.
- Clean implementation using report options and domains without overriding core logic.

Developed by CTIT (M7HAM6D).
    """,

    'author': "CTIT, M7HAM6D",
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'account', 'account_reports','branch_accounting_report','sale'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        # 'views/templates.xml',
    ],
    'assets': {
        'web.assets_backend': [
            "account_aged_receivable_filter_date/static/src/xml/filters_inherit.xml",
        ],
    },
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
