# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': "accounting_partner_ledger",
    'version': '0.1',
    'category': 'Accounting/Accounting',
    'depends': ['base','account','account_reports'],
    'description': """
edit accounting_partner_ledger
===============================================


    """,
    'data': [
        'views/view.xml',
        'data/partner_ledger_views.xml',
    ],

    'assets': {
        'web.assets_backend': [
            'accounting_partner_ledger/static/src/xml/partner_ledger_filters.xml',
        ],
    },
    'installable': True,
    'auto_install': True,

}
