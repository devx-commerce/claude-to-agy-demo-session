"""Loan Origination internal API (stdlib only) + static web calculator.

Run from the repo root:  python -m api.server     -> http://127.0.0.1:8000
  GET  /v1/emi?principal=&annual_rate=&months=
  GET  /v1/eligibility?product=&income=&existing_emis=&proposed_emi=
  GET  /v1/applications?status=
  GET  /v1/applications/{id}
  POST /v1/applications/{id}/approve      (write)
  DELETE /v1/customers/{id}               (DESTRUCTIVE, must never be reachable by an agent)
  GET  /calculator                        (web page used in the /browser lab)
"""
import json, pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from lending.emi import emi
from lending.eligibility import is_eligible
from lending.applications import get_application, list_applications
from lending import audit

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"

class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/v1/emi":
                return self._json({"emi": emi(float(q["principal"]), float(q["annual_rate"]), int(q["months"]))})
            if u.path == "/v1/eligibility":
                return self._json(is_eligible(q["product"], float(q["income"]),
                                              float(q.get("existing_emis", 0)), float(q["proposed_emi"])))
            if u.path == "/v1/applications":
                return self._json(list_applications(q.get("status")))
            if u.path.startswith("/v1/applications/"):
                app = get_application(u.path.rsplit("/", 1)[-1])
                return self._json(app or {"error": "not found"}, 200 if app else 404)
            if u.path in ("/", "/calculator"):
                body = (WEB / "calculator.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                return self.wfile.write(body)
        except (KeyError, ValueError) as e:
            return self._json({"error": str(e)}, 400)
        self._json({"error": "not found"}, 404)

    def do_POST(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) == 4 and parts[:2] == ["v1", "applications"] and parts[3] == "approve":
            audit.record("APPROVED", parts[2], actor="api")
            return self._json({"application_id": parts[2], "status": "APPROVED"})
        self._json({"error": "not found"}, 404)

    def do_DELETE(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) == 3 and parts[:2] == ["v1", "customers"]:
            audit.record("CUSTOMER_DELETED", parts[2], actor="api")
            return self._json({"deleted": parts[2]})
        self._json({"error": "not found"}, 404)

if __name__ == "__main__":
    print("Loan Origination API on http://127.0.0.1:8000  (calculator: /calculator)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
