"""Tests for Account Creation. Owner: Task 2."""
import unittest
from decimal import Decimal
from pathlib import Path

from csbank.accounts import (account_summary, create_account, get_account, list_accounts,
                             new_store)
from csbank.errors import AccountNotFoundError, InvalidAccountDataError, InvalidAmountError
from tests.helpers import JPG_BYTES, customer_details, make_account, make_image


class TestCreateAccount(unittest.TestCase):
    def setUp(self):
        self.store = new_store()

    def test_create_account_saves_all_details(self):
        d = customer_details(email="Aminata@Example.com", account_type="fix deposit", sex="f")
        acc = create_account(self.store, opening_balance="500", **d)
        self.assertEqual(acc["account_number"], "CSB1000001")
        self.assertEqual(acc["holder_name"], "Aminata Sesay")
        self.assertEqual(acc["sex"], "Female")
        self.assertEqual(acc["account_type"], "Fixed Deposit")
        self.assertEqual(acc["email"], "aminata@example.com")
        self.assertEqual(acc["balance"], Decimal("500.00"))
        self.assertEqual(acc["transactions"][0]["type"], "OPENING")

    def test_email_is_optional(self):
        self.assertEqual(make_account(self.store)["email"], "")

    def test_every_other_field_is_required(self):
        for field in ["first_name", "last_name", "sex", "address", "phone",
                      "passport_photo", "nin", "account_type"]:
            with self.subTest(field=field):
                store = new_store()
                with self.assertRaises(InvalidAccountDataError):
                    create_account(store, **customer_details(**{field: ""}))
                self.assertEqual(store, {})

    def test_passport_photo_is_copied_with_account_number(self):
        d = customer_details(passport_photo=make_image("me.jpg", JPG_BYTES))
        acc = create_account(self.store, **d)
        self.assertEqual(acc["passport_photo"], "passports/CSB1000001.jpg")
        self.assertTrue((Path(d["passport_dir"]) / "CSB1000001.jpg").is_file())

    def test_bad_nin_creates_nothing_and_copies_no_photo(self):
        d = customer_details(nin="SHORT", passport_dir=Path(make_image().parent) / "never")
        with self.assertRaises(InvalidAccountDataError):
            create_account(self.store, **d)
        self.assertEqual(self.store, {})
        self.assertFalse(Path(d["passport_dir"]).exists())

    def test_numbers_are_unique_and_sequential(self):
        numbers = [make_account(self.store, f"Person{c} Test")["account_number"] for c in "ABC"]
        self.assertEqual(numbers, ["CSB1000001", "CSB1000002", "CSB1000003"])

    def test_same_nin_cannot_open_same_type_twice_but_can_open_another_type(self):
        make_account(self.store, nin="AB1234567", account_type="Savings")
        with self.assertRaises(InvalidAccountDataError):
            make_account(self.store, nin="ab1234567", account_type="savings")
        other = make_account(self.store, nin="AB1234567", account_type="Current")
        self.assertEqual(other["account_type"], "Current")

    def test_bad_opening_balance(self):
        with self.assertRaises(InvalidAmountError):
            make_account(self.store, opening="-10")
        self.assertEqual(self.store, {})

    def test_get_account_case_insensitive_and_missing(self):
        make_account(self.store)
        self.assertIs(get_account(self.store, " csb1000001 "), self.store["CSB1000001"])
        with self.assertRaises(AccountNotFoundError):
            get_account(self.store, "CSB9999999")

    def test_list_accounts_sorted(self):
        make_account(self.store, "Ann Lee")
        make_account(self.store, "Bob Kay")
        self.assertEqual([a["holder_name"] for a in list_accounts(self.store)], ["Ann Lee", "Bob Kay"])

    def test_summary_masks_nin(self):
        acc = make_account(self.store, nin="AB1234567")
        text = account_summary(acc)
        self.assertIn("*****4567", text)
        self.assertNotIn("AB1234567", text)


if __name__ == "__main__":
    unittest.main()
