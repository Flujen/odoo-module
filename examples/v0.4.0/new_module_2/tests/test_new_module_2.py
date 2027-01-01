from odoo.tests.common import TransactionCase


class TestNewModule2(TransactionCase):
    def test_create(self) -> None:
        record = self.env["new.module.2"].create({"name": "Test"})
        self.assertTrue(record.active)

    def test_inherited_field(self) -> None:
        model = self.env["new.module.2"]
        record = model.create({"name": "Test", "note": "Note"})
        self.assertEqual(record.note, "Note")
        view = self.env.ref("new_module_2.new_module_2_view_form")
        self.assertIn('name="note"', model.get_view(view.id, "form")["arch"])
