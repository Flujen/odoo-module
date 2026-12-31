from odoo.tests.common import TransactionCase


class TestNewModule(TransactionCase):
    def test_create(self):
        record = self.env["new.module"].create({"name": "Test"})
        self.assertTrue(record.active)
