import ast
import copy
import datetime
import io
import json
import logging

import base64
import os
import lxml.html

from odoo import models, fields, api, _
from odoo.osv import expression


class PartnerLedgerEmail(models.TransientModel):
    _name = 'partner.ledger.send.email'

    def export_report(self):
        self.ensure_one()
        created_attachments = self.env['ir.attachment']
        for vals in self._get_attachments_to_save():
            created_attachments |= self.env['ir.attachment'].create(vals)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Generated Documents'),
            'view_mode': 'kanban,form',
            'res_model': 'ir.attachment',
            'domain': [('id', 'in', created_attachments.ids)],
        }


class AccountReport(models.AbstractModel):
    _inherit = 'account.report'

    def _init_options_buttons(self, options, previous_options=None):
        res = super(AccountReport, self)._init_options_buttons(options=options)
        options['buttons'].append(
            {'name': _('Send By Email'),
             'sequence': 20,
             'action': 'action_partner_ledger_send_email'},

        )
        return res

    def action_partner_ledger_send_email(self, options):
        # pdf = self.get_pdf(options)
        pdf = self.export_to_pdf(options)
        print('pdf  >>>>>>>>>>>>>>>', pdf)
        pdf_content = pdf.get('file_content')
        # pdf result is a list
        b64_pdf_content = base64.b64encode(pdf_content)
        print('b64_pdf_content  >>>>>>>>>>>>>>>', b64_pdf_content)


        # save pdf as attachment
        ATTACHMENT_NAME = "Partner_Ledger.pdf"
        att = self.env['ir.attachment'].create({
            'name': ATTACHMENT_NAME,
            'type': 'binary',
            'datas': b64_pdf_content,
            'store_fname': ATTACHMENT_NAME,
            'res_model': self._name,
            'mimetype': 'application/x-pdf'
        })

        template_id = self.env['ir.model.data']._xmlid_to_res_id('partner_ledger_email.email_template_partner_ledger',
                                                                 raise_if_not_found=False)
        template = self.env['mail.template'].browse(template_id)
        print('template>>>>>>>>>>>', template.read())

        base_wizard = self.env['mail.compose.message'].create({
            'partner_ids': self._context.get('active_ids'),
            'body': template[0].body_html,
            'subject': template[0].subject,
            'attachment_ids': att.ids,
            'template_id': template[0].id,
            'email_from': template[0].email_from,

        })
        print('base_wizard>>>>>>>>>>>', base_wizard)

        # lang = self.env.context.get('lang')
        # if template.lang:
        #     lang = template._render_lang(self.ids)[self.id]
        ctx = {
            'default_model': 'res.partner',
            'default_partner_ids': self._context.get('active_ids'),
            'default_use_template': bool(template_id),
            'default_template_id': template_id,
            'default_composition_mode': 'comment',
            'mark_so_as_sent': True,
            'custom_layout': "partner_ledger_email.force_email_layout_id",
            'force_email': True,

        }
        mail = {
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'mail.compose.message',
            'views': [(self.env.ref('mail.email_compose_message_wizard_form').id, 'form')],
            'res_id': base_wizard.id,
            'target': 'new',
            'context': ctx,
        }
        return mail

    def print_partner_pdf(self, options):
        result = {
            'type': 'ir_actions_account_report_download',
            'data': {'model': self.env.context.get('model'),
                     'options': json.dumps(options),
                     'output_format': 'pdf',
                     'financial_id': self.env.context.get('active_id'),
                     'allowed_company_ids': self.env.context.get('allowed_company_ids'),
                     }
        }
        return result

    def _get_vat_report_attachments(self, report, options):
        # Fetch pdf
        pdf_data = report.export_to_pdf(options)
        print('pdf_data 22222 >>>>>>>>>>>>>>>', pdf_data)
        return [(pdf_data['file_name'], pdf_data['file_content'])]

    # def get_vat_report_attachments(self, options):
    #     # Fetch pdf
    #     pdf = self.export_to_pdf(options)
    #     print('pdf>>>>>>>>>>>>>>>', pdf)
    #     return [('vat_report.pdf', pdf)]
