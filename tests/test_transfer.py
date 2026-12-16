"""Tests for Transfer. Owner: Task 6."""
import unittest
from decimal import Decimal
from unittest.mock import patch

from csbank.accounts import new_store
from csbank.errors import AccountNotFoundError, InsufficientFundsError, InvalidAmountError, InvalidTransferError
from csbank.history import record_transaction
from csbank.transfer import transfer
from tests.helpers import make_account


class TestTransfer(unittest.TestCase):
    def setUp(self):
        self.store = new_store()
        self.a = make_account(self.store, "Ann Lee", "1000")
        self.b = make_account(self.store, "Bob Kay", "200")

    def test_successful_transfer(self):
        self.assertEqual(transfer(self.store, "CSB1000001", "CSB1000002", "300"),
                         (Decimal("700.00"), Decimal("500.00")))
        self.assertEqual(self.a["transactions"][-1]["type"], "TRANSFER_OUT")
        self.assertEqual(self.b["transactions"][-1]["type"], "TRANSFER_IN")

    def test_total_money_is_conserved(self):
        transfer(self.store, "CSB1000001", "CSB1000002", "123.45")
        self.assertEqual(self.a["balance"] + self.b["balance"], Decimal("1200.00"))

    def test_insufficient_funds_changes_nothing(self):
        with self.assertRaises(InsufficientFundsError):
            transfer(self.store, "CSB1000002", "CSB1000001", "200.01")
        self.assertEqual((self.a["balance"], self.b["balance"]), (Decimal("1000.00"), Decimal("200.00")))

    def test_same_account_rejected(self):
        with self.assertRaises(InvalidTransferError):
            transfer(self.store, "CSB1000001", "csb1000001", "10")

    def test_unknown_destination_changes_nothing(self):
        with self.assertRaises(AccountNotFoundError):
            transfer(self.store, "CSB1000001", "CSB9", "10")
        self.assertEqual(self.a["balance"], Decimal("1000.00"))

    def test_invalid_amount(self):
        with self.assertRaises(InvalidAmountError):
            transfer(self.store, "CSB1000001", "CSB1000002", "-5")

    def test_atomic_rollback_when_recording_fails(self):
        calls = {"n": 0}

        def flaky(*args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 2:
                raise RuntimeError("simulated crash")
            return record_transaction(*args, **kwargs)

        with patch("csbank.transfer.record_transaction", side_effect=flaky):
            with self.assertRaises(RuntimeError):
                transfer(self.store, "CSB1000001", "CSB1000002", "100")
        self.assertEqual((self.a["balance"], self.b["balance"]), (Decimal("1000.00"), Decimal("200.00")))
        self.assertEqual((len(self.a["transactions"]), len(self.b["transactions"])), (1, 1))


if __name__ == "__main__":
    unittest.main()
