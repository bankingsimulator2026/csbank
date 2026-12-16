"""Tests for File Backup (JSON). Owner: Task 8."""
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from csbank.accounts import new_store
from csbank.deposit import deposit
from csbank.errors import StorageError
from csbank.storage import backup_accounts, load_accounts, save_accounts
from tests.helpers import make_account


class TestStorage(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = Path(self._tmp.name) / "accounts.json"
        self.store = new_store()
        make_account(self.store, "Aminata Sesay", "100.10")
        deposit(self.store, "CSB1000001", "0.20")

    def test_round_trip_keeps_exact_decimals_and_history(self):
        save_accounts(self.store, self.path)
        loaded = load_accounts(self.path)
        self.assertEqual(loaded, self.store)
        self.assertEqual(loaded["CSB1000001"]["balance"], Decimal("100.30"))

    def test_file_is_valid_json(self):
        save_accounts(self.store, self.path)
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(data["accounts"][0]["account_number"], "CSB1000001")

    def test_missing_file_gives_empty_store(self):
        self.assertEqual(load_accounts(self.path), {})

    def test_corrupted_file_raises_storage_error(self):
        self.path.write_text("{ not json", encoding="utf-8")
        with self.assertRaises(StorageError):
            load_accounts(self.path)

    def test_wrong_structure_raises_storage_error(self):
        self.path.write_text('{"accounts": [{"account_number": "X"}]}', encoding="utf-8")
        with self.assertRaises(StorageError):
            load_accounts(self.path)

    def test_backup_creates_timestamped_copy(self):
        copy = backup_accounts(self.store, self.path)
        self.assertEqual(copy.parent.name, "backups")
        self.assertEqual(load_accounts(copy), self.store)


if __name__ == "__main__":
    unittest.main()
