# -*- coding: utf-8 -*-

from odoo import models, fields, api
try:
    from translate import Translator
except:
    pass



class AccountMove(models.Model):
    _inherit = 'account.move'

    delivery_location_id = fields.Many2one('delivery.location',string='Delivery Location',domain="[('partner_id','=',partner_id)]")

    @api.onchange('partner_id')
    def _onchange_delivery_location_id(self):
        for rec in self:
            rec.delivery_location_id = False

    def translate_to_arabic(self, string):
        translator = Translator(to_lang='ar')
        try:
            translation = translator.translate(string)
        except Exception as e:
            translation = string
        return translation


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    delivery_location_id = fields.Many2one('delivery.location',string='Delivery Location',domain="[('partner_id','=',partner_id)]")

    def _prepare_invoice(self):
        res = super(SaleOrder, self)._prepare_invoice()
        res.update({
            'delivery_location_id': self.delivery_location_id.id,
        })
        return res

    @api.onchange('partner_id')
    def _onchange_delivery_location_id(self):
        for rec in self:
            rec.delivery_location_id = False


    def translate_to_arabic(self, amount):
        currency = self.env.company.currency_id
        translator = Translator(to_lang='ar')
        try:
            amount_total_en_words = currency.amount_to_text(amount).replace(',', '')
            amount_total_ar_words = translator.translate(amount_total_en_words)
        except Exception as e:
            amount_total_ar_words = amount
        return amount_total_ar_words


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    delivery_location_id = fields.Many2one('delivery.location',string='Delivery Location',domain="[('partner_id','=',partner_id)]")


    @api.onchange('partner_id')
    def _onchange_delivery_location_id(self):
        for rec in self:
            rec.delivery_location_id = False


    def _prepare_invoice(self):
        res = super(PurchaseOrder, self)._prepare_invoice()
        res.update({
            'delivery_location_id': self.delivery_location_id.id,
        })
        return res

    def translate_to_arabic(self, amount):
        currency = self.env.company.currency_id
        translator = Translator(to_lang='ar')
        try:
            amount_total_en_words = currency.amount_to_text(amount).replace(',', '')
            amount_total_ar_words = translator.translate(amount_total_en_words)
        except Exception as e:
            amount_total_ar_words = amount
        return amount_total_ar_words


class Company(models.Model):
    _inherit = 'res.company'

    ar_name = fields.Char(string='Arabic Name')
    en_name = fields.Char(string='English Name')
    ar_address = fields.Text('Arabic Address')
    en_address = fields.Text('English Address')
    ar_bank_account = fields.Char(string='Arabic Bank Account')
    en_bank_account = fields.Char(string='English Bank Account')


class DeliveryLocation(models.Model):
    _name = 'delivery.location'

    name = fields.Char('Name',required=True)
    partner_id = fields.Many2one('res.partner',string='Partner')
    insurance_count = fields.Integer(string="Insurance Count", compute="_compute_insurance_count")
    invoices_count = fields.Integer(string="Invoices Count", compute='_compute_invoices_count')

    def _compute_invoices_count(self):
        for rec in self:
            rec.invoices_count = self.env['account.move'].search_count(
                [('delivery_location_id', '=', self.id)])

    def _compute_insurance_count(self):
        for record in self:
            record.insurance_count = self.env['account.insurance'].search_count([('delivery_location_id', '=', record.id)])

    def action_open_insurance(self):
        insurance_id = self.env['account.insurance'].search([('delivery_location_id', '=', self.id)])
        print('insurance from smart >>', insurance_id)
        if insurance_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Insurance',
                'domain': [('delivery_location_id', '=', self.id)],
                'res_model': 'account.insurance',
                'view_mode': 'tree,form',
                'target': 'current',
            }
        return None

    def action_open_invoices(self):
        invoices_id = self.env['account.move'].search([('delivery_location_id', '=', self.id)])
        print('insurance from smart >>', invoices_id)
        if invoices_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Invoices',
                'domain': [('delivery_location_id', '=', self.id)],
                'res_model': 'account.move',
                'view_mode': 'tree,form',
                'target': 'current',
            }
        return None

