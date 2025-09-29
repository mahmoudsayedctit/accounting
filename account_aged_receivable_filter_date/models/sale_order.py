from odoo import models, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'


    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if "user_id" in fields_list:
            res["user_id"] = False
        if "team_id" in fields_list:
            res["team_id"] = False
        return res

    @api.onchange("partner_id")
    def _onchange_partner_id_keep_empty(self):
        super()._onchange_partner_id()

        if self.partner_id:
            self.user_id = self.partner_id.user_id or False

            self.team_id = getattr(self.partner_id, "team_id", False) or False
        else:
            self.user_id = False
            self.team_id = False