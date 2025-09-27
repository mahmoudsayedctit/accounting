from odoo import models, _

# =========================
# Receivable thin wrappers
# =========================
class AgedReceivableCustomHandler(models.AbstractModel):
    _name = 'account.aged.receivable.report.handler'
    _inherit = 'account.aged.partner.balance.report.handler'
    _description = 'Aged Receivable Custom Handler (Clean)'

    def open_journal_items(self, options, params):
        # Ensure receivable account type is pre-filtered (standard UX)
        t = {'id': 'trade_receivable', 'name': _("Receivable"), 'selected': True}
        options['account_type'] = [*options.get('account_type', []), t]
        return super().open_journal_items(options, params)

    def action_audit_cell(self, options, params):
        return super().action_audit_cell(options, params)