# CSBank - Computer Science Bank (Bank Account Simulator)

Python Programming I (CS3122) - Assignment 6 - Group Six - University of Makeni, Yoni Campus.

CSBank is a Python 3 bank account simulator with a Tkinter graphical interface and a console interface.
It uses only the Python standard library - nothing to install.

## Requirements
- Python 3.9 or newer (Tkinter is included with the Windows/macOS installers from python.org).
  On Ubuntu/Debian: `sudo apt install python3-tk`

## Run
```bash
python main.py          # graphical app
python main.py --cli    # console app
python main.py --data path/to/file.json   # use another data file
```
Data is saved automatically to `data/accounts.json` after every change.

## Test
```bash
python -m unittest discover -v
```

## Modules (assignment requirement -> file)
| Module | File | Function(s) |
|---|---|---|
| Account Creation | `csbank/accounts.py`, `csbank/customer.py` | `create_account`, `account_summary`, `validate_nin`, `validate_passport_image` ... |
| Deposit | `csbank/deposit.py` | `deposit` |
| Withdrawal | `csbank/withdrawal.py` | `withdraw` |
| Balance Inquiry | `csbank/balance.py` | `get_balance`, `balance_statement` |
| Transfer | `csbank/transfer.py` | `transfer` (atomic, with rollback) |
| Transaction History | `csbank/history.py` | `record_transaction`, `get_history`, `format_history` |
| File Backup | `csbank/storage.py` | `save_accounts`, `load_accounts`, `backup_accounts` |

Shared: `errors.py`, `validation.py`, `paths.py`, `theme.py`. Interfaces: `cli.py`, `gui.py`, `main.py`. Extras: `branding.py` (logo).

## Account opening fields
| Field | Required | Rule |
|---|---|---|
| First name, Last name | Yes | 2-30 letters (spaces, hyphens, apostrophes, dots allowed) |
| Sex | Yes | Male or Female |
| Address | Yes | 5-120 characters |
| Email | **No** | Valid format if given |
| Phone number | Yes | 7-15 digits, optional leading + |
| Passport photo | Yes | Uploaded JPG/PNG image file; max 5 MB; copied to `data/passports/` |
| NIN | Yes | Exactly 9 letters/digits (stored in upper case); one person cannot open two accounts of the same type |
| Account type | Yes | Savings, Current or Fixed Deposit |

## Changing the logo
Put your image in `assets/logo/` as `logo.png` (or `logo.gif`) and restart the app. See `assets/logo/README.txt`.

## Privacy
Passport photos, NINs and `data/accounts.json` are personal data. They are in `.gitignore` and must never be pushed or submitted. Use dummy data (for example `docs/sample_passport.png`) for demos.

## Design notes
- Money uses `decimal.Decimal` (never float) and is stored in JSON as text, so cents are exact.
- Account numbers look like `CSB1000001` and are unique and sequential.
- Every error is a subclass of `CSBankError`, so the interfaces show friendly messages instead of crashing.
- Sample session: `docs/sample_input.txt` -> `docs/sample_output.txt`. Test run: `docs/test_evidence.txt`.
- Requirement-to-code table: `docs/traceability.md`. Team workflow: `docs/TEAM_GUIDE.md`.

## Team
| Task | Member | GitHub |
|---|---|---|
| 1 Project Lead | | |
| 2 Account Creation | | |
| 3 Deposit | | |
| 4 Withdrawal | | |
| 5 Balance Inquiry | | |
| 6 Transfer | | |
| 7 Transaction History | | |
| 8 File Backup | | |
| 9 GUI and Evidence | | |

Lecturer: Engr. Abdulai Brato Kamara
