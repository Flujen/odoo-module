from odoo import fields, models


# Example of extending a model: with "_inherit" and no "_name", the field is added to
# "new.module.2" itself. To extend a model of Odoo, name it here (for example
# "sale.order") and add its module to "depends".
class NewModule2Inherit(models.Model):
    _inherit = "new.module.2"

    note = fields.Char()
