"""Console interface. Owner: Task 1 (Project Lead)."""
from csbank import theme
from csbank.accounts import account_summary, create_account, list_accounts
from csbank.balance import balance_statement
from csbank.deposit import deposit
from csbank.errors import CSBankError, StorageError
from csbank.paths import passport_dir_for
from csbank.history import format_history, get_history
from csbank.storage import backup_accounts, load_accounts, save_accounts
from csbank.transfer import transfer
from csbank.validation import format_money
from csbank.withdrawal import withdraw

MENU = """
=== CSBank Menu ===
1. Create account
2. Deposit
3. Withdraw
4. Balance inquiry
5. Transfer
6. Transaction history
7. Backup data (JSON copy)
8. List accounts
0. Exit"""


def _create(store, data_path=None):
    print("Fields marked * are required.")
    first = input("* First name: ")
    last = input("* Last name: ")
    sex = input("* Sex (Male/Female): ")
    address = input("* Address: ")
    phone = input("* Phone number: ")
    email = input("  Email (optional, press Enter to skip): ")
    nin = input("* NIN (9 letters/digits): ")
    acc_type = input("* Account type (Savings/Current/Fixed Deposit): ")
    photo = input("* Passport photo - path of the JPG/PNG image file: ").strip()
    opening = input("  Opening balance (Enter for 0): ").strip() or "0"
    acc = create_account(store, first, last, sex, address, phone, photo, nin, acc_type,
                         email=email, opening_balance=opening,
                         passport_dir=passport_dir_for(data_path))
    print("Account created successfully:")
    print(account_summary(acc))
    return True


def _deposit(store):
    number = input("Account number: ")
    new = deposit(store, number, input("Amount to deposit: "))
    print(f"Deposit successful. New balance: {format_money(new)}")
    return True


def _withdraw(store):
    number = input("Account number: ")
    new = withdraw(store, number, input("Amount to withdraw: "))
    print(f"Withdrawal successful. New balance: {format_money(new)}")
    return True


def _balance(store):
    print(balance_statement(store, input("Account number: ")))
    return False


def _transfer(store):
    src = input("From account number: ")
    dst = input("To account number: ")
    s_bal, d_bal = transfer(store, src, dst, input("Amount to transfer: "))
    print(f"Transfer successful. Source balance: {format_money(s_bal)} | "
          f"Destination balance: {format_money(d_bal)}")
    return True


def _history(store):
    print(format_history(get_history(store, input("Account number: "))))
    return False


def _list(store):
    accounts = list_accounts(store)
    if not accounts:
        print("No accounts yet.")
    for acc in accounts:
        print(f"{acc['account_number']}  {acc['holder_name']:<25} {format_money(acc['balance']):>18}")
    return False


def run(data_path=None):
    """Run the interactive console application."""
    try:
        store = load_accounts(data_path)
    except StorageError as exc:
        print(f"Warning: {exc} Starting with an empty bank.")
        store = {}
    print(f"Welcome to {theme.BANK_NAME} - {theme.BANK_FULL_NAME}")
    handlers = {"1": lambda st: _create(st, data_path), "2": _deposit, "3": _withdraw, "4": _balance,
                "5": _transfer, "6": _history, "8": _list}
    while True:
        print(MENU)
        try:
            choice = input("Choose an option: ").strip()
            if choice == "0":
                break
            if choice == "7":
                print(f"Backup saved: {backup_accounts(store, data_path)}")
            elif choice in handlers:
                if handlers[choice](store):
                    save_accounts(store, data_path)
            else:
                print("Invalid option. Please choose from the menu.")
        except CSBankError as exc:
            print(f"Error: {exc}")
        except (EOFError, KeyboardInterrupt):
            print()
            break
    print(f"Thank you for banking with {theme.BANK_NAME}. Goodbye!")
