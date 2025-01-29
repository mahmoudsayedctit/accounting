# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Dynamic Partner Ledger Report',
    'version': '17.0',
    'summary': 'Apps for partner accounting pdf partner accounting excel report Partner Accounting Reports Partner Ledger report Aged Partner Report Aged Partner balance Reports Financial partner excel report Aged partner excel report financial ledger excel report',
    'author': 'BrowseInfo',
    'website': 'https://www.ctit.com.sa',
    'category': 'Accounting',
    'description': """
	partner ledger report in pdf
    """,
    'license':'OPL-1',
    'depends': ['account'],
    'data': [
        'security/ir.model.access.csv',
        'reports/reports.xml',
        'reports/report_partnerledger.xml',
        'reports/report_aged_partner.xml',
        'wizard/partner_ledger.xml',
        'wizard/excel_report.xml',
        'wizard/account_aged_partner_balance.xml',
        'reports/dynamic_report.xml',

    ],
    'installable': True,
    'auto_install': False,
}


