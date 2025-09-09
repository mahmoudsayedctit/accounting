# -*- coding: utf-8 -*-
{
    'name': "account_insurance",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "CTIT, M7HAM6D",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','mail','account','contacts','custom_reports'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'data/insurance_seq.xml',
        'data/visit_type_data.xml',
        'views/res_partner.xml',
        'views/actions_view.xml',
        'views/menus_view.xml',
        'views/account_insurance.xml',
        'views/account_move.xml',
        'views/sale_order.xml',
        'views/account_insurance_journal.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

