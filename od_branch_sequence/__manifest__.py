# -*- coding: utf-8 -*-
{
    'name': "od_branch_sequence",

    'summary': """
         Manage Sequence For Branch """,

    'description': """
        Manage Sequence For Branch In Move 
    """,
    'license': 'LGPL-3',

    'author': "CTIT-ENG.Mohsen",
    'website': "http://www.yourcompany.com",


    'category': 'branch',
    'version': '17.0',

     'depends': ['base' ,'branch', 'sale','purchase' ,'sales_quotations_sequences'],

     'data': [
        'security/ir.model.access.csv',
        'views/branch.xml',
     ],

}
