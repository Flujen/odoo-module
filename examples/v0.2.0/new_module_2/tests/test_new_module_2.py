from odoo.tests.common import TransactionCase


class TestNewModule2(TransactionCase):
    def test_create(self):
        record = self.env["new.module.2"].create({"name": "Test"})
        self.assertTrue(record.active)
