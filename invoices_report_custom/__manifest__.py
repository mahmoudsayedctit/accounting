# -*- coding: utf-8 -*-
{
    'name': "invoices_report_custom",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,
    'license': 'LGPL-3',

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','l10n_gcc_invoice','branch','dynamic_qrcode_dimensions',],

    # always loaded
    'data': [
        'views/security.xml',
        'views/branch.xml',
        'views/custom_header_footer.xml',
        'views/report_invoice.xml',
        'views/report_sale_order.xml',
        'views/vendor_payment_receipt.xml',
        'views/payment.xml',
        'views/sale_order.xml',
        'views/account_move.xml',
    ],

}

