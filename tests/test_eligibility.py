import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from api.server import Handler
from lending.eligibility import is_eligible, foir

class TestEligibility(unittest.TestCase):
    def test_foir(self):
        self.assertAlmostEqual(foir(100_000, 20_000, 25_000), 0.45)

    def test_home_loan_cap_is_55_percent(self):
        self.assertTrue(is_eligible("HL-RETAIL-IN", 100_000, 30_000, 25_000)["eligible"])

    def test_personal_loan_above_cap(self):
        self.assertFalse(is_eligible("PL-SALARIED-IN", 48_000, 21_500, 12_000)["eligible"])

    def test_unknown_product(self):
        with self.assertRaises(ValueError):
            is_eligible("XX", 1, 0, 0)

    def test_los_1452_rejects_negative_existing_emi(self):
        with self.assertRaises(ValueError) as ctx:
            foir(48_000, -21_500, 9_000)
        self.assertIn("emi", str(ctx.exception).lower())

        with self.assertRaises(ValueError) as ctx:
            is_eligible("PL-SALARIED-IN", 48_000, -21_500, 9_000)
        self.assertIn("emi", str(ctx.exception).lower())

    def test_los_1452_rejects_negative_proposed_emi(self):
        with self.assertRaises(ValueError) as ctx:
            foir(48_000, 0, -9_000)
        self.assertIn("emi", str(ctx.exception).lower())

    def test_los_1452_zero_existing_emis_valid(self):
        self.assertAlmostEqual(foir(48_000, 0, 9_000), 0.1875)
        self.assertTrue(is_eligible("PL-SALARIED-IN", 48_000, 0, 9_000)["eligible"])
        self.assertFalse(is_eligible("PL-SALARIED-IN", 48_000, 21_500, 9_000)["eligible"])

    def test_los_1452_http_eligibility_returns_400_for_negative_emi(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.shutdown)
        self.addCleanup(server.server_close)
        port = server.server_address[1]

        with patch.object(Handler, "log_message"):
            for query in (
                "product=PL-SALARIED-IN&income=48000&existing_emis=-21500&proposed_emi=9000",
                "product=PL-SALARIED-IN&income=48000&existing_emis=0&proposed_emi=-9000",
            ):
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                try:
                    conn.request("GET", f"/v1/eligibility?{query}")
                    resp = conn.getresponse()
                    payload = json.loads(resp.read().decode())
                finally:
                    conn.close()
                self.assertEqual(resp.status, 400)
                self.assertIn("emi", payload["error"].lower())
