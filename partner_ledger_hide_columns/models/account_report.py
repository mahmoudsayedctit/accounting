from odoo import fields, models, api


class AccountReportColumn(models.Model):
    _inherit = 'account.report.column'

    hide_column = fields.Boolean(string="Hide Column")


class AccountReport(models.Model):
    _inherit = 'account.report'

    def _build_columns_from_column_group_vals(self, options, all_column_group_vals_in_order):
        self = self.sudo()
        columns, column_groups = super(AccountReport,self)._build_columns_from_column_group_vals(options=options,all_column_group_vals_in_order=all_column_group_vals_in_order)
        hide_columns = self.column_ids.filtered(lambda l:l.hide_column).mapped('expression_label')
        columns = [d for d in columns if d['expression_label'] not in hide_columns]
        return columns, column_groups