from odoo.tests.common import TransactionCase


class TestNewModule(TransactionCase):
    def test_create(self) -> None:
        record = self.env["new.module"].create({"name": "Test"})
        self.assertTrue(record.active)

    def test_inherited_field(self) -> None:
        model = self.env["new.module"]
        record = model.create({"name": "Test", "note": "Note"})
        self.assertEqual(record.note, "Note")
        view = self.env.ref("new_module.new_module_view_form")
        self.assertIn('name="note"', model.get_view(view.id, "form")["arch"])
