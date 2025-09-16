from odoo import models

class AccountReport(models.Model):
    _inherit = "account.report"

    def _get_options_date_domain(self, options, date_scope):
        """ Build date domain based on due_date or invoice_date """
        if options.get("has_ar_date_basis"):
            date_from, date_to, allow_include_initial_balance = self._get_date_bounds_info(options, date_scope)
            basis = options.get("ar_date_filter_type", "due_date")

            def _invoice_date_fallback(op, value):
                """ Use invoice_date if set, else fallback to aml.date """
                return ['|', ('invoice_date', op, value), '&', ('invoice_date', '=', False), ('date', op, value)]

            scope_domain = []
            if basis == "due_date":
                field_name = "date_maturity"
                scope_domain.append((field_name, "<=", date_to))
                if date_from:
                    if allow_include_initial_balance:
                        scope_domain += ['|', (field_name, '>=', date_from), ('account_id.include_initial_balance', '=', True)]
                    else:
                        scope_domain.append((field_name, '>=', date_from))
            else:
                scope_domain += _invoice_date_fallback('<=', date_to)
                if date_from:
                    from_domain = _invoice_date_fallback('>=', date_from)
                    if allow_include_initial_balance:
                        scope_domain += ['|'] + from_domain + [('account_id.include_initial_balance', '=', True)]
                    else:
                        scope_domain += from_domain

            return scope_domain

        return super()._get_options_date_domain(options, date_scope)
