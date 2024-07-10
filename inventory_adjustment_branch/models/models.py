# -*- coding: utf-8 -*-

from odoo import _, api, fields, models, SUPERUSER_ID


class StockQuant(models.Model):
    _inherit = 'stock.quant'

    def _get_inventory_move_values(self, qty, location_id, location_dest_id, package_id=False, package_dest_id=False):
        self = self.sudo()
        res = super(StockQuant, self)._get_inventory_move_values(qty=qty, location_id=location_id,
                                                                 location_dest_id=location_dest_id,
                                                                 package_id=package_id, package_dest_id=package_dest_id)
        location_branch = self.location_id.branch_id
        warehouse_branch = self.env['stock.warehouse'].search([('lot_stock_id', '=', self.location_id.id)],
                                                              limit=1).branch_id
        user_branch = self.env.user.branch_id
        res.update({'branch_id': location_branch.id or warehouse_branch.id or user_branch.id or False,
                    'move_line_ids': [(0, 0, {
                        'product_id': self.product_id.id,
                        'product_uom_id': self.product_uom_id.id,
                        'quantity': qty,
                        'location_id': location_id.id,
                        'location_dest_id': location_dest_id.id,
                        'company_id': self.company_id.id or self.env.company.id,
                        'branch_id': location_branch.id or warehouse_branch.id or user_branch.id or False,
                        'lot_id': self.lot_id.id,
                        'package_id': package_id.id if package_id else False,
                        'result_package_id': package_dest_id.id if package_dest_id else False,
                        'owner_id': self.owner_id.id,
                    })]
                    })
        return res


class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.model
    def create(self, values):
        res = super(AccountMove, self).create(values)
        if 'stock_move_id' in values:
            stock_move_id = self.env['stock.move'].browse(values.get('stock_move_id'))
            if stock_move_id:
                move_branch = stock_move_id.branch_id
                user_branch = self.env.user.branch_id
                res.update({'branch_id':move_branch.id or user_branch.id or False})
                print('stock_move_id',stock_move_id)
        return res
