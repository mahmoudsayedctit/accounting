import ast
import copy
import datetime
from datetime import datetime as dt
import io
import json
import logging
import markupsafe
from collections import defaultdict
from math import copysign, inf

import lxml.html
from babel.dates import get_quarter_names
from dateutil.relativedelta import relativedelta
from markupsafe import Markup

from odoo import models, fields, api, _
from odoo.addons.web.controllers.main import clean_action
from odoo.exceptions import RedirectWarning
from odoo.osv import expression
from odoo.tools import config, date_utils, get_lang
from odoo.tools.misc import formatLang, format_date
from odoo.tools.misc import xlsxwriter



quarters_info_dict = {
    '1_q':(1, 3, 31),
    '2_q':(4, 6, 30),
    '3_q':(7, 9, 30),
    '4_q':(10, 12, 31),
}


class AccountReport(models.AbstractModel):
    _inherit = 'account.report'
    
    
    
    
    def get_options(self, previous_options=None):
        print('444444444444444444444444')
        print('self._context2',self._context)
        options = super(AccountReport,self).get_options(previous_options)
        if bool(options):
            dat_opt = options.get('date',False)
            print('options',options)
            print('dat_opt',dat_opt)
            ctx = dict(self._context,trr='kkkkkjj')
            if dat_opt:
                if isinstance(dat_opt,dict):
                    date_filter = dat_opt.get('filter',False)
                    if date_filter:
                        ctx = dict(ctx,d_f=date_filter)
            self = self.with_context(ctx)
        return options


    # def get_report_information(self, options):
    #     print('444444444444444444444444')
    #     print('self._context2',self._context)
    #
    #     if bool(options):
    #         dat_opt = options.get('date',False)
    #         print('options',options)
    #         print('dat_opt',dat_opt)
    #         ctx = dict(self._context,trr='kkkkkjj')
    #         if dat_opt:
    #             if isinstance(dat_opt,dict):
    #                 date_filter = dat_opt.get('filter',False)
    #                 if date_filter:
    #                     ctx = dict(ctx,d_f=date_filter)
    #         self = self.with_context(ctx)
    #     return super(AccountReport,self).get_report_information(options)




    @api.model
    def _get_dates_period(self, date_from, date_to, mode, period_type=None):
        d_f = self._context.get('d_f',False)
        print('d_f',d_f)
        print('self._context',self._context)
        ctx = dict(self._context, trr2='kkkkkjj')
        self = self.with_context(ctx)
        if d_f:
            print('d_f',d_f)
            q = d_f[-3:]
            print('qqqqqqq',q)
            d_f_quarter_info = quarters_info_dict.get(q,False)
            if d_f_quarter_info:
                this_year = d_f.replace(f"_{q}",'')
                this_year = int(this_year)
                print('this_year',this_year)
                date_from = dt(day=1,month=d_f_quarter_info[0],year=this_year)
                date_to = dt(day=d_f_quarter_info[2],month=d_f_quarter_info[1],year=this_year)
                period_type = 'quarter'
        res = super()._get_dates_period(date_from, date_to, mode, period_type=period_type)
        return res





