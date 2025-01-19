from odoo import fields, models, api
import ast


class ReturnPicking(models.TransientModel):
    _inherit = 'stock.return.picking'

    return_global_discount = fields.Boolean(
        string='Return Global Discount',
        required=False)

    def _create_returns(self):
        new_picking_id, pick_type_id = super(ReturnPicking, self)._create_returns()
        for rec in self:
            if new_picking_id:
                new_picking = self.env['stock.picking'].browse(new_picking_id)
                new_picking.return_global_discount = rec.return_global_discount
                print('new_picking.sale_id', new_picking.sale_id)
                sale_id = new_picking.sale_id
                purchase_id = new_picking.purchase_id
                if sale_id:
                    return_global_discount_dict = ast.literal_eval(sale_id.return_global_discount_dict)
                    print('return_global_discount_dict11', return_global_discount_dict)
                    return_global_discount_dict = isinstance(return_global_discount_dict,
                                                             dict) and return_global_discount_dict or {}
                    return_global_discount_dict.update(
                        {f"{len(return_global_discount_dict) + 1}_{new_picking_id}": rec.return_global_discount})
                    print('return_global_discount_dict22', return_global_discount_dict)
                    new_picking.sale_id.return_global_discount_dict = return_global_discount_dict
                elif purchase_id:
                    return_global_discount_dict = ast.literal_eval(purchase_id.return_global_discount_dict)
                    print('return_global_discount_dict11', return_global_discount_dict)
                    return_global_discount_dict = isinstance(return_global_discount_dict,
                                                             dict) and return_global_discount_dict or {}
                    return_global_discount_dict.update(
                        {f"{len(return_global_discount_dict) + 1}_{new_picking_id}": rec.return_global_discount})
                    print('return_global_discount_dict22', return_global_discount_dict)
                    new_picking.purchase_id.return_global_discount_dict = return_global_discount_dict
                    

        return new_picking_id, pick_type_id


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    return_global_discount = fields.Boolean(
        string='Return Global Discount',
        required=False)

    def button_validate(self):
        self = self.with_context(dict(self._context, return_global_discount=self.return_global_discount))
        res = super(StockPicking, self).button_validate()
