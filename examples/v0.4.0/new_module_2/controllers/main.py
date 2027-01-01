from odoo import http
from odoo.http import Response, request


class NewModule2Controller(http.Controller):
    @http.route("/new_module_2/ping", type="http", auth="user", methods=["GET"])
    def ping(self) -> Response:
        return request.make_json_response({"status": "ok"})
