from odoo.tests.common import TransactionCase


class TestWizard(TransactionCase):
    def test_archive(self):
        record = self.env["new.module.2"].create({"name": "Test"})
        wizard = self.env["new.module.2.wizard"].with_context(active_ids=record.ids)
        wizard.create({}).action_archive_records()
        self.assertFalse(record.active)
