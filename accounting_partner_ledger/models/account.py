from odoo import fields, api, models,_
import ast
from odoo.exceptions import RedirectWarning, UserError, ValidationError


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    filter_create_date = fields.Date('Filter Create Date')

    @api.autovacuum
    def _get_filter_create_date(self):
        records = self.env['account.move.line'].search([('filter_create_date', '=', False)])
        if records:
            for rec in records:
                rec.filter_create_date = rec.create_date.date()

    @api.model
    def create(self, values):
        res = super(AccountMoveLine, self).create(values)
        res.filter_create_date = fields.Date.today()
        return res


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

    def _get_options_date_domain(self, options, date_scope):
        date_from, date_to, allow_include_initial_balance = self._get_date_bounds_info(options, date_scope)
        date_filter_type = options.get('date_filter_type',False)
        if date_filter_type:
            if date_filter_type == 'create_date':
                field_name = 'filter_create_date'
            else:
                field_name = 'date'
        else:
            field_name = 'date'


        scope_domain = [(field_name, '<=', date_to)]

        if date_from:
            if allow_include_initial_balance:
                scope_domain += [
                    '|',
                    (field_name, '>=', date_from),
                    ('account_id.include_initial_balance', '=', True),
                ]
            else:
                scope_domain += [(field_name, '>=', date_from)]

        print('scope_domain', scope_domain)
        return scope_domain