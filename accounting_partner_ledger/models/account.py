from odoo import api, models
import ast


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    def action_open_partner_ledger(self):
        # action = self.env['ir.actions.act_window']._for_xml_id('account_reports.action_account_report_partner_ledger')
        # return action
        pass


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def action_standard_partner_ledger(self):
        action = self.env.ref('account_reports.action_account_report_partner_ledger').read()[0]
        print('action!!!!!!!!!!!!', action)
        # action = self.env['ir.actions.act_window']._for_xml_id('account_reports.action_account_report_partner_ledger')
        ctx = action['context'] or {}
        if isinstance(ctx, str):
            ctx = ast.literal_eval(ctx)
        ctx.update({
            'open_partner_ids': self.ids,
        })
        action['context'] = ctx

        return action


class AccountReport(models.Model):
    _inherit = 'account.report'

    def get_options(self, previous_options=None):
        res = super().get_options(previous_options=previous_options)
        if self._context.get('open_partner_ids',False):
            res.update({
                'partner_ids':self._context.get('open_partner_ids')
            })
        return res