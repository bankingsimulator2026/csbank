"""Tests for Transaction History. Owner: Task 7."""
import re
import unittest
from decimal import Decimal

from csbank.accounts import new_store
from csbank.deposit import deposit
from csbank.errors import AccountNotFoundError
from csbank.history import format_history, get_history
from csbank.withdrawal import withdraw
from tests.helpers import make_account


class TestHistory(unittest.TestCase):
    def setUp(self):
        self.store = new_store()
        make_account(self.store, "Aminata Sesay", "100")
        deposit(self.store, "CSB1000001", "50")
        withdraw(self.store, "CSB1000001", "30")

    def test_newest_first(self):
        types = [e["type"] for e in get_history(self.store, "CSB1000001")]
        self.assertEqual(types, ["WITHDRAWAL", "DEPOSIT", "OPENING"])

    def test_limit(self):
        self.assertEqual(len(get_history(self.store, "CSB1000001", limit=2)), 2)

    def test_entries_are_dated_and_track_balance(self):
        entries = get_history(self.store, "CSB1000001")
        self.assertRegex(entries[0]["timestamp"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
        self.assertEqual(entries[0]["balance_after"], Decimal("120.00"))

    def test_format_history(self):
        text = format_history(get_history(self.store, "CSB1000001"))
        self.assertIn("DEPOSIT", text)
        self.assertTrue(re.search(r"Le 120\.00", text))
        self.assertEqual(format_history([]), "No transactions found.")

    def test_unknown_account(self):
        with self.assertRaises(AccountNotFoundError):
            get_history(self.store, "CSB404")


if __name__ == "__main__":
    unittest.main()
