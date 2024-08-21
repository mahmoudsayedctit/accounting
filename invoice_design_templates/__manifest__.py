# -*- coding: utf-8 -*-
{
    'name': "invoice_design_templates",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','partner_arabic','report_qweb_element_page_visibility','ctit_company_v17'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'reports/tax_invoice_1.xml',
        'reports/pro_forma_inoice.xml',
        'reports/invoice.xml',
        'reports/tax_invoice_2.xml',
        'views/account_move.xml',
        'views/views.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

