from odoo import models

class AgedReceivableHandler(models.AbstractModel):
    _name = "account.aged.receivable.report.handler"
    _inherit = "account.aged.receivable.report.handler"

    def _custom_options_initializer(self, report, options, previous_options=None):
        """ Initialize custom options for Aged Receivable report """
        super()._custom_options_initializer(report, options, previous_options=previous_options)
        options["has_ar_date_basis"] = True
        if previous_options and "ar_date_filter_type" in previous_options:
            options["ar_date_filter_type"] = previous_options["ar_date_filter_type"]
        elif "ar_date_filter_type" not in options:
            options["ar_date_filter_type"] = "due_date"
        print("Initialized AR options with filter_type=%s", options["ar_date_filter_type"])