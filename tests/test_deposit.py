"""Tests for Deposit. Owner: Task 3."""
import unittest
from decimal import Decimal

from csbank.accounts import new_store
from csbank.deposit import deposit
from csbank.errors import AccountNotFoundError, InvalidAmountError
from tests.helpers import make_account


class TestDeposit(unittest.TestCase):
    def setUp(self):
        self.store = new_store()
        self.acc = make_account(self.store, "Aminata Sesay", "100")

    def test_deposit_increases_balance(self):
        self.assertEqual(deposit(self.store, "CSB1000001", "250.50"), Decimal("350.50"))

    def test_deposit_recorded(self):
        deposit(self.store, "CSB1000001", "50")
        last = self.acc["transactions"][-1]
        self.assertEqual((last["type"], last["amount"]), ("DEPOSIT", Decimal("50.00")))

    def test_invalid_amounts_rejected_and_balance_unchanged(self):
        for bad in ["0", "-1", "abc", "", "1.234"]:
            with self.subTest(bad=bad), self.assertRaises(InvalidAmountError):
                deposit(self.store, "CSB1000001", bad)
        self.assertEqual(self.acc["balance"], Decimal("100.00"))

    def test_unknown_account(self):
        with self.assertRaises(AccountNotFoundError):
            deposit(self.store, "CSB0", "10")


if __name__ == "__main__":
    unittest.main()
