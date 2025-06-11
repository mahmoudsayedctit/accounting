# -*- coding: utf-8 -*-
{
    'name': "alsaiaf_reports",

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
    'depends': ['base','account','purchase','sale'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'reports/purchase_order.xml',
        'reports/request_for_quotation_.xml',
        'reports/sale_order.xml',
        'reports/sale_order_report2.xml',
        'reports/tax_invoice.xml',
        'reports/hr_expense_report.xml',
        'views/sale_order.xml',
        # 'views/purchase_order.xml',
        'views/account_move.xml',
        'views/views.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

