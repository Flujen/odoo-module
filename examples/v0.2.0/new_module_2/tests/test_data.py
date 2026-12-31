from odoo.tests.common import TransactionCase


class TestData(TransactionCase):
    def test_parameter(self):
        parameter = self.env.ref("new_module_2.example_parameter")
        self.assertEqual(parameter.key, "new_module_2.example")
