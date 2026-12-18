from odoo import http
from odoo.http import request


class ReviveChatbot(http.Controller):
    """Routes appelées par les outils du chatbot n8n (tâche 27).

    Publiques mais sans risque : les méthodes appelées ne renvoient que les points
    du client qui prouve son identité (e-mail + référence) et la partie publique
    d'un passeport. n8n choisit la base avec l'en-tête X-Odoo-Database, sans clé API.
    """

    def _read_args(self):
        try:
            data = request.get_json_data()
        except ValueError:
            data = {}
        return data if isinstance(data, dict) else {}

    @http.route("/revive/chatbot/points", type="http", auth="public",
                methods=["POST"], csrf=False)
    def chatbot_points(self, **kw):
        args = self._read_args()
        result = request.env["revive.loyalty.account"].chatbot_points(
            str(args.get("email") or ""), str(args.get("reference") or ""))
        return request.make_json_response(result)

    @http.route("/revive/chatbot/passport", type="http", auth="public",
                methods=["POST"], csrf=False)
    def chatbot_passport(self, **kw):
        args = self._read_args()
        result = request.env["revive.passport"].chatbot_passport(str(args.get("serial") or ""))
        return request.make_json_response(result)
