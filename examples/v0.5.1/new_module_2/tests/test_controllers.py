from odoo.tests.common import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestControllers(HttpCase):
    def test_ping(self) -> None:
        self.authenticate("admin", "admin")
        response = self.url_open("/new_module_2/ping")
        self.assertEqual(response.json(), {"status": "ok"})
