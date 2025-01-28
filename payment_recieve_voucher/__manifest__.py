# -*- coding: utf-8 -*-
{
    'name': "payment_recieve_voucher",

    'summary': """
         Payment Recieve Vouchers """,

    'description': """
        Long description of module's purpose
    """,

    'author': "My Company",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','company_arabic_info'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',

        'views/payment_recieve_report_temp.xml',

    ],

}
