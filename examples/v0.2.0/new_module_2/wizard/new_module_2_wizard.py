from odoo import fields, models


class NewModule2Wizard(models.TransientModel):
    _name = "new.module.2.wizard"
    _description = "Archive New module 2"

    record_ids = fields.Many2many(
        "new.module.2",
        default=lambda self: self.env.context.get("active_ids"),
    )

    def action_archive_records(self):
        self.record_ids.action_archive()
        return {"type": "ir.actions.act_window_close"}
