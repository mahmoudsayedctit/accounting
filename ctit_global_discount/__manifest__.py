# -*- coding: utf-8 -*-
{
    'name': "ctit_global_discount",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "My Company",
    'license': 'LGPL-3',
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','product','sale','purchase','fixed_discount_po_so_inv'],
    'assets': {
        'web.assets_frontend': ['ctit_global_discount/static/css/ks_stylesheet.css'],
    },

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'data/discount_product.xml',
        'reports/sale_order_report.xml',
        'views/sale_order.xml',
        'views/purchase_order.xml',
        'views/account_move.xml',
        'views/views.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
