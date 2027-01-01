from odoo.tests.common import TransactionCase


class TestNewModule2(TransactionCase):
    def test_create(self) -> None:
        record = self.env["new.module.2"].create({"name": "Test"})
        self.assertTrue(record.active)

    def test_inherited_field(self) -> None:
        record = self.env["new.module.2"].create({"name": "Test", "note": "Note"})
        self.assertEqual(record.note, "Note")

    def test_inherited_view(self) -> None:
        view = self.env.ref("new_module_2.new_module_2_view_form")
        arch = self.env["new.module.2"].get_view(view.id, "form")["arch"]
        self.assertIn('name="note"', arch)
