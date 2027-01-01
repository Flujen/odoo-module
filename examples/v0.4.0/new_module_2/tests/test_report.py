from odoo.tests.common import TransactionCase


class TestReport(TransactionCase):
    def test_render(self) -> None:
        record = self.env["new.module.2"].create({"name": "Test record"})
        content = self.env["ir.actions.report"]._render_qweb_html(
            "new_module_2.new_module_2_report", record.ids
        )[0]
        self.assertIn("Test record", content.decode())
