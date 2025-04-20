# -*- coding: utf-8 -*-
{
    'name': "general_ledger_header_footer",

    'summary': """
         Manage Sequence For Branch """,

    'description': """
        Manage Sequence For Branch In Move 
    """,

    'author': "CTIT-al daifii",
    'website': "http://www.yourcompany.com",

    'license': 'LGPL-3',
    'category': 'branch',
    'version': '17.0',

     'depends': ['web','account_reports' ,],

     'data': [
        # 'security/ir.model.access.csv',
        'views/custom_header_footer.xml',
        'views/general_ledger.xml',
        'views/partner_ledger.xml',
     ],

}
