"""Slow, noisy integration test (prints a lot, then fails). Used in the context-headroom lab.
Skipped unless RUN_INTEGRATION=1."""
import os, unittest

@unittest.skipUnless(os.getenv("RUN_INTEGRATION") == "1", "set RUN_INTEGRATION=1 to run")
class TestLedger(unittest.TestCase):
    def test_disbursement_ledger_reconciles(self):
        for i in range(400):
            print(f"[recon] batch=2026-12-{(i % 28) + 1:02d} posting={i:05d} dr=GL-110200 cr=GL-210400 amt=12500.00 status=OK")
        self.assertEqual(1_250_000.00, 1_249_999.63, "ledger imbalance: disbursement GL off by 0.37")
