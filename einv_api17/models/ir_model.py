# Part of odoo. See LICENSE file for full copyright and licensing details.
from odoo import api, models, fields,SUPERUSER_ID

from odoo import api, fields, models



class FetchData(models.Model):
    _name = 'fetch.data'
    _rec_name="model_id"

    model_id = fields.Many2one(
        comodel_name='ir.model',
        string='Model',
        ondelete='cascade',
        required=True,
        domain=[('transient', '=', False)],
    )
    field_ids= fields.Many2many(comodel_name='ir.model.fields',required=True, string='Fields', domain="[('model_id','=',model_id)]")



class Partner(models.Model):
    _inherit = "res.partner"

    last_db_id = fields.Char(string='Last ID',copy=False)


    def create_partner(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).create(vals)
            return res

    def update_partner(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).write(vals)
            return res



class AccountMove(models.Model):
    _inherit = 'account.move'
    last_db_id = fields.Char(string='Last ID',copy=False)

    # invoice.action_post()
    # invoice.button_process_edi_web_services()

    def get_details(self):
        with self.pool.cursor() as cr:
            record = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).browse(self.ids)

            return {
                'e_invoice_id': record.id,
                'e_invoice_seq': record.name,
                'edi_web_services_to_process': record.edi_web_services_to_process,
                'e_invoice_amount_untaxed': record.amount_untaxed,
                'e_invoice_amount_tax': record.amount_tax,
                'e_invoice_state': record.edi_state,
                'e_inv_partner_name': record.partner_id.name,
                'edi_error_message': record.edi_error_message,
                'l10n_sa_qr_code_str': record.l10n_sa_qr_code_str,
                'tax_totals': record.tax_totals,
            }

    def action_invoice_post(self):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).action_post()
            return res

    def button_process_edi_web_services_invoice(self):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).button_process_edi_web_services()
            return res

    def create_invoice(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).create(vals)
            return res

    def update_invoice(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).write(vals)
            return res





class ProductProduct(models.Model):
    _inherit = "product.product"

    last_db_id = fields.Char(string='Last ID',copy=False)


    def create_product(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).create(vals)
            return res

    def update_product(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).write(vals)
            return res



class Country(models.Model):
    _inherit = "res.country"


    def create_country(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).create(vals)
            return res

    def update_country(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).write(vals)
            return res

class State(models.Model):
    _inherit = "res.country.state"


    def create_state(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).create(vals)
            cr.commit()
            return res

    def update_state(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).write(vals)
            return res





class accountTax(models.Model):
    _inherit = "account.tax"

    last_db_id = fields.Char(string='Last ID',copy=False)


    def create_tax(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).create(vals)
            return res

    def update_tax(self, vals):
        with self.pool.cursor() as cr:
            res = self.with_env(self.env(cr=cr, user=SUPERUSER_ID)).write(vals)
            return res
