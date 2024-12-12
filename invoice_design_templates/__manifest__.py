# -*- coding: utf-8 -*-
{
    'name': "invoice_design_templates",

    'summary': "Invoice Templates Design ",

    'description': """
            Long description of module's purpose
    """,
    'license': 'LGPL-3',

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    'category': 'account',
    'version': '17.1.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','partner_arabic','report_qweb_element_page_visibility','ctit_company_v17'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'reports/tax_invoice_1.xml',
        'reports/pro_forma_inoice.xml',
        'reports/tax_invoice_3.xml',
        'reports/tax_invoice_2.xml',
        'views/account_move.xml',
        'views/views.xml',
        'views/templates.xml',
    ],

}

