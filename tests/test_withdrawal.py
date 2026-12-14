"""Tests for Withdrawal. Owner: Task 4."""
import unittest
from decimal import Decimal

from csbank.accounts import new_store
from csbank.errors import InsufficientFundsError, InvalidAmountError
from csbank.withdrawal import withdraw
from tests.helpers import make_account


class TestWithdraw(unittest.TestCase):
    def setUp(self):
        self.store = new_store()
        self.acc = make_account(self.store, "Aminata Sesay", "100")

    def test_withdraw_reduces_balance(self):
        self.assertEqual(withdraw(self.store, "CSB1000001", "40.25"), Decimal("59.75"))
        self.assertEqual(self.acc["transactions"][-1]["type"], "WITHDRAWAL")

    def test_withdraw_exact_balance_allowed(self):
        self.assertEqual(withdraw(self.store, "CSB1000001", "100"), Decimal("0.00"))

    def test_one_cent_too_much_rejected(self):
        with self.assertRaises(InsufficientFundsError):
            withdraw(self.store, "CSB1000001", "100.01")
        self.assertEqual(self.acc["balance"], Decimal("100.00"))

    def test_invalid_amounts_rejected(self):
        for bad in ["0", "-5", "ten", ""]:
            with self.subTest(bad=bad), self.assertRaises(InvalidAmountError):
                withdraw(self.store, "CSB1000001", bad)
        self.assertEqual(len(self.acc["transactions"]), 1)


if __name__ == "__main__":
    unittest.main()
