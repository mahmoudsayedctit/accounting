from odoo import models, _


# =========================
# Payable / Receivable thin wrappers
# =========================
class AgedPayableCustomHandler(models.AbstractModel):
    _name = 'account.aged.payable.report.handler'
    _inherit = 'account.aged.partner.balance.report.handler'
    _description = 'Aged Payable Custom Handler (Clean)'

    def open_journal_items(self, options, params):
        # Ensure payable account type is pre-filtered (standard UX)
        t = {'id': 'trade_payable', 'name': _("Payable"), 'selected': True}
        options['account_type'] = [*options.get('account_type', []), t]
        return super().open_journal_items(options, params)

    def action_audit_cell(self, options, params):
        return super().action_audit_cell(options, params)