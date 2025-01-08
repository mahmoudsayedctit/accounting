import ast
import functools
import json
import logging
import re
import time
from datetime import datetime

import werkzeug
from odoo import http
from odoo.addons.einv_api17.common import extract_arguments, invalid_response, valid_response
from odoo.exceptions import AccessError
from odoo.http import request

_logger = logging.getLogger(__name__)


def validate_token(func):
    """."""


    @functools.wraps(func)
    def wrap(self, *args, **kwargs):
        """."""
        access_token = request.httprequest.headers.get("access_token")
        if not access_token:
            return invalid_response("access_token_not_found", "missing access token in request header", 401)
        access_token_data = (
            request.env["api.access_token"].sudo().search([("token", "=", access_token)], order="id DESC", limit=1)
        )

        if access_token_data.find_one_or_create_token(user_id=access_token_data.user_id.id) != access_token:
            return invalid_response("access_token", "token seems to have expired or invalid", 401)

        # request.session.uid = access_token_data.user_id.id
        request.session.update({
            'uid': access_token_data.user_id.id,
        })

        uid = int(access_token_data.user_id.id)  # 0 is a default value if 'id' is not present
        request.update_env(uid)
        # request.uid = access_token_data.user_id.id
        return func(self, *args, **kwargs)

    return wrap

_routes = ["/<model>", "/<model>/<id>", "/<model>/<id>/<action>"]




class APIController(http.Controller):
    """."""
    def get_allowed_fields(self,fetch_id):

        return [rec.name for rec in fetch_id.field_ids]


    def __init__(self):
        self._model = "ir.model"



    @validate_token
    @http.route("/general", methods=["GET"], type="http", auth="none", csrf=False)
    def get(self,):
        model = request.httprequest.headers.get("model")
        domain_fields_dict = request.httprequest.headers.get("domain")
        fetch_id = request.env['fetch.data'].search([("model_id.model", "=", model)], limit=1)

        if not fetch_id:
            return invalid_response(
                "invalid object model", "The model %s is not available in the registry." % model,
            )
        domain = []

        if domain_fields_dict:
            domain_fields_dict = ast.literal_eval(domain_fields_dict)
            domain_fields_keys = list(domain_fields_dict.keys())
            for rec in range(0, len(domain_fields_keys) - 1):
                domain += ['&']
            for key in domain_fields_keys:
                if type(domain_fields_dict.get(key)) is list:
                    domain += [(key, 'in', domain_fields_dict.get(key))]

                elif isinstance(domain_fields_dict.get(key), int):
                    domain += [(key, '=', domain_fields_dict.get(key))]

                else:
                    domain += [(key, 'ilike', domain_fields_dict.get(key))]

        try:
            ioc_name = model
            model = request.env[self._model].search([("model", "=", model)], limit=1, order='id desc')
            if model:
                print(domain)

                # domain, fields, offset, limit, order = extract_arguments(**payload)
                data = request.env[model.model].search_read(
                    domain=domain, fields=self.get_allowed_fields(fetch_id), order='id desc'
                )

                if data:
                    return valid_response(data)
                else:
                    return valid_response(data)
            return invalid_response(
                "invalid object model", "The model %s is not available in the registry." % ioc_name,
            )
        except AccessError as e:

            return invalid_response("Access error", "Error: %s" % e)



    @validate_token
    @http.route('/Einv/create_invoice', methods=["post"], type="json", auth="none", csrf=False)
    def create_invoice(self, **kwargs):
        data = json.loads(request.httprequest.data)
        
        partner_data = data.get('partner_data')
        company_type = partner_data.get('company_type')

        # Extract partner data using get method directly on the dictionary
        vat = partner_data.get('vat')
        last_db_id = partner_data.get('last_db_id')
        name = partner_data.get('name')
        street = partner_data.get('street')
        street2 = partner_data.get('street2')  # Street2 = Neighborhood
        city = partner_data.get('city')
        zip_code = partner_data.get('zip')
        mobile = partner_data.get('mobile')
        email = partner_data.get('email')
        state_data = partner_data.get('state_data')
        country_data = partner_data.get('country_data')
        building_number = partner_data.get('building_number')
        plot = partner_data.get('plot')
        if company_type == 'person':
            required_fields = ['country_data', 'name']
        else:
            required_fields = ['country_data', 'vat', 'name']

        # Validate if any required fields are empty
        # required_fields = ['building_number', 'country_data', 'state_data', 'zip', 'vat', 'name', 'street2']
        for field in required_fields:
            if not partner_data.get(field):
                return {'success': False, 'error_message': f"Field '{field}' is empty."}

        # Create or update country and state
        country_id = self._create_or_update_country(country_data)
        state_id = self._create_or_update_state(state_data, country_id)

        # Search for the partner based on last_db_id
        partner_id = self._find_or_create_partner(last_db_id, vat, name, street, street2, city, zip_code, mobile, email,company_type,
                                                  building_number, plot, country_id, state_id)

        # Create or update product and invoice
        invoice_id=self._create_or_update_invoice(data, partner_id)

        return {'success': True, 'e-inv_id': invoice_id.id, 'e-inv-details': invoice_id.get_details()}

    @validate_token
    @http.route('/Einv/retry_edi_error', methods=["post"], type="json", auth="none", csrf=False)
    def retry_edi_error(self, **kwargs):
        data = json.loads(request.httprequest.data)
        if not int(data.get('invoice_id')):
            return {'success': False, 'error_message': f" Invoice Not Prepared Yet."}
        invoice = request.env['account.move'].browse(int(data.get('invoice_id')))
        if invoice.state=='posted':
            invoice.action_retry_edi_documents_error()

        return {'success': True, 'e-inv_id': invoice.id, 'e-inv-details': invoice.get_details()}

    @validate_token
    @http.route('/Einv/get_invoice_details', methods=["get"], type="json", auth="none", csrf=False)
    def get_invoice_details(self, **kwargs):
        data = json.loads(request.httprequest.data)
        if not int(data.get('invoice_id')):
            return {'success': False, 'error_message': f" Invoice Not Prepared Yet."}
        invoice = request.env['account.move'].search([('last_db_id','=',int(data.get('invoice_id')))])

        return {'success': True,  'e-inv-details': invoice.get_details()}

    @validate_token
    @http.route('/Einv/send_e_invoice', methods=["post"], type="json", auth="none", csrf=False)
    def send_e_invoice(self, **kwargs):
        data = json.loads(request.httprequest.data)
        if not int(data.get('invoice_id')):
            return {'success': False, 'error_message': f" Invoice Not Prepared Yet."}


        invoice = request.env['account.move'].browse(int(data.get('invoice_id')))
        if invoice.state=='draft':
            invoice.action_invoice_post()
            invoice.button_process_edi_web_services_invoice()
        else:
            invoice.button_process_edi_web_services_invoice()


        return {'success': True, 'e-inv_id': invoice.id, 'e-inv-details': invoice.get_details()}


    @validate_token
    @http.route('/Einv/create_update_customer', methods=["post"], type="json", auth="none", csrf=False)
    def create_update_customer(self, **kwargs):
        data = json.loads(request.httprequest.data)
        partner_data = data.get('partner_data')
        # Extract partner data using get method directly on the dictionary
        company_type = partner_data.get('company_type')
        vat = partner_data.get('vat')
        last_db_id = partner_data.get('last_db_id')
        name = partner_data.get('name')
        street = partner_data.get('street')
        street2 = partner_data.get('street2')  # Street2 = Neighborhood
        city = partner_data.get('city')
        zip_code = partner_data.get('zip')
        mobile = partner_data.get('mobile')
        email = partner_data.get('email')
        state_data = partner_data.get('state_data')
        country_data = partner_data.get('country_data')
        building_number = partner_data.get('building_number')
        plot = partner_data.get('plot')

        if company_type=='person':
            required_fields = [  'country_data',  'name' ]
        else:
            required_fields = [  'country_data', 'vat', 'name' ]

        # Validate if any required fields are empty
        for field in required_fields:
            if not partner_data.get(field):
                return {'success': False, 'error_message': f"Field '{field}' is empty."}

        # Create or update country and state
        country_id = self._create_or_update_country(country_data)
        state_id = self._create_or_update_state(state_data, country_id)

        # Search for the partner based on last_db_id
        self._find_or_create_partner(last_db_id, vat, name, street, street2, city, zip_code, mobile, email,company_type,
                                                  building_number, plot, country_id, state_id)



        return {'success': True,  'mgs':"Contact Endpoint Successfuly Completed " }

    @validate_token
    @http.route('/Einv/create_update_products', methods=["post"], type="json", auth="none", csrf=False)
    def create_update_products(self, **kwargs):
        data = json.loads(request.httprequest.data)
        invoice_lines = data.get('lines')
        lines = []

        for line in invoice_lines:
            for product in line.get('product_data'):
                product_id = self._create_or_update_product(product)

                lines.append(
                    (0, 0, {
                        'product_id': product_id.id,
                        'quantity': line.get('quantity'),
                        'price_unit': line.get('price_unit'),
                        'discount': line.get('discount'),

                     })
                )
        return {'success': True,  'mgs':"Product Endpoint Successfuly Completed " }


    def _create_or_update_country(self, country_data):
        # Check if country exists
        country_id = request.env['res.country'].search([('code', '=', country_data.get('code'))])
        if not country_id:
            country_id = request.env['res.country'].search([('name', '=', country_data.get('name'))])
        if not country_id:
            country_id = request.env['res.country'].create_country({
                "name": country_data.get('name'),
                "code": country_data.get('code'),
            })
        print("Country Created:", country_id)
        return country_id

    def _create_or_update_state(self, state_data, country_id):
        print(state_data)
        if   state_data.get('name')==False:
            return False


        state_id = request.env['res.country.state'].search([
            ('country_id', '=', country_id.id),
            ('code', '=', state_data.get('code'))
        ])


        if not state_id:
            state_id = request.env['res.country.state'].search([
                ('country_id', '=', country_id.id),
                ('name', '=', state_data.get('name'))
            ])

        if not state_id:
            state_id = request.env['res.country.state'].create_state({
                "name": state_data.get('name'),
                "code": state_data.get('code'),
                "country_id": country_id.id,
            })

        return state_id

    def _find_or_create_partner(self, last_db_id, vat, name, street, street2, city, zip_code, mobile, email,company_type,
                                building_number, plot, country_id, state_id):
        # Search for the partner based on last_db_id
        partner_id = request.env['res.partner'].search([('last_db_id', '=', last_db_id)])
        print(partner_id.name)

        if partner_id:
            # Update the existing partner with the new data
            partner_id.write({
                "vat": vat,
                "name": name,
                "street": street,
                "street2": street2,
                "company_type": company_type,
                "city": city,
                "zip": zip_code,
                "mobile": mobile,
                "email": email,
                "l10n_sa_edi_building_number": building_number,
                "l10n_sa_edi_plot_identification": plot,
                "country_id": country_id.id,
                "state_id": state_id.id if state_id else None,
            })

            print("Partner Updated:", partner_id.company_type)

        else:
            # partner_id = request.env['res.partner'].search([('vat', '=', vat)])
            if not partner_id:
                partner_id = request.env['res.partner'].search([('name', '=', name)])

            if not partner_id:
                request.env.cr.commit()
                # Create a new partner if not found
                partner_id = request.env['res.partner'].create_partner({
                    "last_db_id": last_db_id,
                    "company_type": company_type,
                    "vat": vat,
                    "name": name,
                    "street": street,
                    "street2": street2,
                    "city": city,
                    "zip": zip_code,
                    "mobile": mobile,
                    "email": email,
                    "l10n_sa_edi_building_number": building_number,
                    "l10n_sa_edi_plot_identification": plot,
                    "country_id": country_id.id,
                    "state_id": state_id.id if state_id else None,
                })

                print("DDDDDDDDDDDDDdd")

                print("Partner Created:", partner_id)
                print("CCCCCCCCCCCCCCCCCCCCCCC")
        return partner_id

    def create_or_update_taxes(self, tax_data_list):
        created_or_updated_tax_ids = []

        Tax = request.env['account.tax']

        for tax_data in tax_data_list:
            # Check if the tax already exists based on the provided information
            existing_tax = Tax.search([
                ('name', '=', tax_data['name']),
                ('amount_type', '=', tax_data['amount_type']),
                ('type_tax_use', '=', tax_data['type_tax_use']),
                ('amount', '=', tax_data['amount']),
                ('price_include', '=', tax_data['price_include']),
                ('include_base_amount', '=', tax_data['include_base_amount']),
            ],limit=1)

            if existing_tax:

                created_or_updated_tax_ids.append(existing_tax.id)
            else:
                # Create a new tax
                new_tax = Tax.create_tax(tax_data)
                created_or_updated_tax_ids.append(new_tax.id)

        return created_or_updated_tax_ids
    def _create_or_update_invoice(self, data, partner_id):
        invoice_lines = data.get('invoice_lines')
        lines = []
        for line in invoice_lines:
            tax_ids = self.create_or_update_taxes(  line.get('tax_data'))
            for product in line.get('product_data'):
                product_id = self._create_or_update_product(product)

                lines.append(
                    (0, 0, {
                        'product_id': product_id.id,
                        'quantity': line.get('quantity'),
                        'price_unit': line.get('price_unit'),
                        'discount': line.get('discount'),
                        'tax_ids': tax_ids,

                        # Add other relevant fields
                    })
                )

        # Create or update the invoice
        invoice = request.env['account.move'].search([('last_db_id', '=', data.get('last_db_id'))])

        if invoice:
            invoice.invoice_line_ids=None
            invoice.update({
                'partner_id': partner_id.id,
                'name': data.get('name'),
                'invoice_date': data.get('date'),
                'invoice_line_ids': lines,
                'reversed_entry_id': data.get('reversed_entry_id'),
                'ref': data.get('ref'),
            })

        else:
            invoice = request.env['account.move'].create_invoice({
                'partner_id': partner_id.id,
                'name': data.get('name'),
                'invoice_date': data.get('date'),
                'last_db_id': data.get('last_db_id'),
                'move_type': data.get('type'),
                'reversed_entry_id': data.get('reversed_entry_id'),
                'ref': data.get('ref'),

                'invoice_line_ids': lines,
            })


        print("Invoice Created:", invoice)

        return invoice

    def _create_or_update_product(self, product_data):
        product_name = product_data.get('name')
        product_last_db_id = product_data.get('last_db_id')
        product_type = product_data.get('type')
        product_default_code = product_data.get('default_code')
        product_barcode = product_data.get('barcode')
        product_lst_price = product_data.get('lst_price')

        # Search for the product based on last_db_id
        product_id = request.env['product.product'].search([('last_db_id', '=', product_last_db_id)])

        if not product_id:
            product_id = request.env['product.product'].search([('barcode', '=', product_barcode)])

        if not product_id:
            product_id = request.env['product.product'].search([('default_code', '=', product_default_code)])

        if not product_id:
            product_id = request.env['product.product'].search([('name', '=', product_name)])

        # If the product does not exist, create a new one
        if not product_id:
            request.env.cr.commit()

            product_id = request.env['product.product'].create({
                "name": product_name,
                "last_db_id": product_last_db_id,
                "detailed_type": product_type,
                "default_code": product_default_code,
                "barcode": product_barcode,
                "lst_price": product_lst_price
            })

        print("Product ID:", product_id)
        return product_id


