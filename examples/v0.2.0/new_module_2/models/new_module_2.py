from odoo import fields, models


class NewModule2(models.Model):
    _name = "new.module.2"
    _description = "New module 2"

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
