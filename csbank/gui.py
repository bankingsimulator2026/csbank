"""Graphical interface (Tkinter, standard library). Owner: Task 9."""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from csbank import theme as T
from csbank.accounts import create_account, list_accounts
from csbank.balance import get_balance
from csbank.branding import find_logo_file
from csbank.deposit import deposit
from csbank.customer import ACCOUNT_TYPES, SEXES
from csbank.errors import CSBankError, StorageError
from csbank.history import get_history
from csbank.paths import passport_dir_for
from csbank.storage import backup_accounts, load_accounts, save_accounts
from csbank.transfer import transfer
from csbank.validation import format_money
from csbank.withdrawal import withdraw

FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 18, "bold")


class CSBankApp(tk.Tk):
    PAGES = ["Create Account", "Deposit", "Withdraw", "Balance", "Transfer", "History", "Backup"]

    def __init__(self, data_path=None):
        super().__init__()
        self.data_path = data_path
        self.title(f"{T.BANK_NAME} - {T.BANK_FULL_NAME}")
        self.geometry("1040x720")
        self.minsize(900, 680)
        self.configure(bg=T.BACKGROUND)
        try:
            self.store = load_accounts(data_path)
        except StorageError as exc:
            self.store = {}
            messagebox.showwarning(T.BANK_NAME, f"{exc}\nStarting with an empty bank.")
        self._build_layout()
        self.show_page("Create Account")

    # ---------- layout ----------
    def _build_layout(self):
        side = tk.Frame(self, bg=T.SURFACE, width=220, highlightbackground=T.BORDER, highlightthickness=1)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.logo_image = self._load_logo()
        if self.logo_image:
            tk.Label(side, image=self.logo_image, bg=T.SURFACE).pack(pady=(20, 4))
        else:
            tk.Label(side, text=T.BANK_NAME, bg=T.SURFACE, fg=T.PRIMARY, font=("Segoe UI", 22, "bold")).pack(pady=(24, 0))
        tk.Label(side, text=T.BANK_FULL_NAME, bg=T.SURFACE, fg=T.TEXT, font=FONT).pack(pady=(0, 20))
        self.nav = {}
        for name in self.PAGES:
            btn = tk.Button(side, text=name, anchor="w", padx=20, pady=10, relief="flat", bd=0,
                            font=FONT_BOLD, cursor="hand2", command=lambda n=name: self.show_page(n))
            btn.pack(fill="x", padx=12, pady=2)
            self.nav[name] = btn
        self.content = tk.Frame(self, bg=T.BACKGROUND)
        self.content.pack(side="left", fill="both", expand=True, padx=24, pady=24)

    def _load_logo(self):
        """Load assets/logo/logo.png (or .gif), shrunk to fit the sidebar. None if missing."""
        path = find_logo_file()
        if not path:
            return None
        try:
            full = tk.PhotoImage(file=str(path))
            try:
                self.iconphoto(True, full)
            except tk.TclError:
                pass
            factor = max(1, -(-full.width() // 150), -(-full.height() // 90))
            return full.subsample(factor, factor) if factor > 1 else full
        except tk.TclError:
            return None

    def show_page(self, name):
        for child in self.content.winfo_children():
            child.destroy()
        for n, btn in self.nav.items():
            active = n == name
            btn.config(bg=T.PRIMARY if active else T.SURFACE, fg="white" if active else T.TEXT,
                       activebackground=T.PRIMARY, activeforeground="white")
        getattr(self, "_page_" + name.lower().replace(" ", "_"))()

    # ---------- widgets ----------
    def _card(self, title, subtitle=""):
        card = tk.Frame(self.content, bg=T.SURFACE, highlightbackground=T.BORDER, highlightthickness=1)
        card.pack(fill="both", expand=True)
        inner = tk.Frame(card, bg=T.SURFACE)
        inner.pack(fill="both", expand=True, padx=28, pady=24)
        tk.Label(inner, text=title, bg=T.SURFACE, fg=T.TEXT, font=FONT_TITLE).pack(anchor="w")
        if subtitle:
            tk.Label(inner, text=subtitle, bg=T.SURFACE, fg=T.TEXT, font=FONT).pack(anchor="w", pady=(0, 14))
        return inner

    def _entry(self, parent, label):
        tk.Label(parent, text=label, bg=T.SURFACE, fg=T.TEXT, font=FONT_BOLD).pack(anchor="w", pady=(8, 2))
        entry = tk.Entry(parent, font=FONT, fg=T.TEXT, relief="solid", bd=1, width=40)
        entry.pack(anchor="w", ipady=5)
        return entry

    def _button(self, parent, text, command):
        btn = tk.Button(parent, text=text, command=command, bg=T.PRIMARY, fg="white", font=FONT_BOLD,
                        activebackground=T.PRIMARY, activeforeground="white", relief="flat",
                        padx=22, pady=8, cursor="hand2")
        btn.pack(anchor="w", pady=(16, 8))
        return btn

    def _status(self, parent):
        label = tk.Label(parent, text="", bg=T.SURFACE, font=FONT_BOLD, wraplength=560, justify="left")
        label.pack(anchor="w", pady=4)
        return label

    def _form_page(self, title, subtitle, fields, button_text, action, save=True):
        card = self._card(title, subtitle)
        entries = [self._entry(card, label) for label in fields]
        status = self._status(card)

        def submit(_event=None):
            try:
                message = action(*[e.get() for e in entries])
                if save:
                    save_accounts(self.store, self.data_path)
                status.config(text=message, fg=T.ACCENT)
                for e in entries:
                    e.delete(0, "end")
            except CSBankError as exc:
                status.config(text=str(exc), fg=T.DANGER)

        for e in entries:
            e.bind("<Return>", submit)
        self._button(card, button_text, submit)

    # ---------- pages ----------
    def _page_create_account(self):
        card = self._card("Create Account", "All fields are required except Email.")
        grid = tk.Frame(card, bg=T.SURFACE)
        grid.pack(anchor="w", fill="x")
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        def field(row, col, label, make, span=1):
            box = tk.Frame(grid, bg=T.SURFACE)
            box.grid(row=row, column=col, columnspan=span, sticky="we", padx=(0, 16), pady=(6, 0))
            tk.Label(box, text=label, bg=T.SURFACE, fg=T.TEXT, font=FONT_BOLD).pack(anchor="w")
            widget = make(box)
            widget.pack(anchor="w", fill="x", ipady=3)
            return widget

        def entry(box):
            return tk.Entry(box, font=FONT, fg=T.TEXT, relief="solid", bd=1)

        def combo(values):
            return lambda box: ttk.Combobox(box, values=values, state="readonly", font=FONT)

        first = field(0, 0, "First name *", entry)
        last = field(0, 1, "Last name *", entry)
        sex = field(1, 0, "Sex *", combo(SEXES))
        acc_type = field(1, 1, "Account type *", combo(ACCOUNT_TYPES))
        phone = field(2, 0, "Phone number *", entry)
        email = field(2, 1, "Email (optional)", entry)
        address = field(3, 0, "Address *", entry, span=2)
        nin = field(4, 0, "NIN * (9 letters/digits)", entry)
        opening = field(4, 1, "Opening balance (Le)", entry)

        # Passport photo: upload from a file
        photo_path = tk.StringVar(value="")
        photo_box = tk.Frame(grid, bg=T.SURFACE)
        photo_box.grid(row=5, column=0, columnspan=2, sticky="we", pady=(10, 0))
        tk.Label(photo_box, text="Passport photo *", bg=T.SURFACE, fg=T.TEXT, font=FONT_BOLD).pack(anchor="w")
        row = tk.Frame(photo_box, bg=T.SURFACE)
        row.pack(anchor="w", pady=(2, 0))
        chosen = tk.Label(row, text="No photo selected", bg=T.SURFACE, fg=T.TEXT, font=FONT)

        def set_photo(path):
            photo_path.set(str(path))
            chosen.config(text=f"Selected: {Path(path).name}", fg=T.ACCENT)

        def upload():
            chosen_file = filedialog.askopenfilename(
                title="Choose passport photo", filetypes=[("Images", "*.jpg *.jpeg *.png")])
            if chosen_file:
                set_photo(chosen_file)

        def outline_button(text, command):
            return tk.Button(row, text=text, command=command, bg=T.SURFACE, fg=T.PRIMARY, font=FONT_BOLD,
                             relief="solid", bd=1, padx=14, pady=5, cursor="hand2")

        outline_button("Upload image", upload).pack(side="left", padx=(0, 12))
        chosen.pack(side="left")

        status = tk.Label(card, text="", bg=T.SURFACE, font=FONT_BOLD, wraplength=640, justify="left")

        def submit():
            try:
                acc = create_account(
                    self.store, first.get(), last.get(), sex.get(), address.get(), phone.get(),
                    photo_path.get(), nin.get(), acc_type.get(), email=email.get(),
                    opening_balance=opening.get().strip() or "0",
                    passport_dir=passport_dir_for(self.data_path))
                save_accounts(self.store, self.data_path)
            except CSBankError as exc:
                status.config(text=str(exc), fg=T.DANGER)
                return
            status.config(text=f"Account {acc['account_number']} ({acc['account_type']}) created for "
                               f"{acc['holder_name']}.", fg=T.ACCENT)
            for w in (first, last, phone, email, address, nin, opening):
                w.delete(0, "end")
            sex.set("")
            acc_type.set("")
            photo_path.set("")
            chosen.config(text="No photo selected", fg=T.TEXT)

        self._button(card, "Create account", submit)
        status.pack(anchor="w", pady=4)

    def _page_deposit(self):
        def action(number, amount):
            new = deposit(self.store, number, amount)
            return f"Deposit successful. New balance: {format_money(new)}"
        self._form_page("Deposit", "Add money to an account.",
                        ["Account number", "Amount (Le)"], "Deposit", action)

    def _page_withdraw(self):
        def action(number, amount):
            new = withdraw(self.store, number, amount)
            return f"Withdrawal successful. New balance: {format_money(new)}"
        self._form_page("Withdraw", "Take money out of an account.",
                        ["Account number", "Amount (Le)"], "Withdraw", action)

    def _page_balance(self):
        def action(number):
            return f"Current balance: {format_money(get_balance(self.store, number))}"
        self._form_page("Balance Inquiry", "Check an account balance.",
                        ["Account number"], "Check balance", action, save=False)

    def _page_transfer(self):
        def action(src, dst, amount):
            s_bal, d_bal = transfer(self.store, src, dst, amount)
            return (f"Transfer successful. Source balance: {format_money(s_bal)} | "
                    f"Destination balance: {format_money(d_bal)}")
        self._form_page("Transfer", "Move money between two accounts.",
                        ["From account number", "To account number", "Amount (Le)"], "Transfer", action)

    def _page_history(self):
        card = self._card("Transaction History", "Dated record of every transaction.")
        entry = self._entry(card, "Account number")
        status = self._status(card)
        cols = ("Date/Time", "Type", "Amount", "Balance after", "Note")
        table = ttk.Treeview(card, columns=cols, show="headings", height=10)
        for col, width in zip(cols, (150, 110, 120, 130, 200)):
            table.heading(col, text=col)
            table.column(col, width=width, anchor="w")
        table.tag_configure("in", foreground=T.ACCENT)
        table.tag_configure("out", foreground=T.DANGER)

        def show(_event=None):
            table.delete(*table.get_children())
            try:
                entries = get_history(self.store, entry.get())
            except CSBankError as exc:
                status.config(text=str(exc), fg=T.DANGER)
                return
            status.config(text=f"{len(entries)} transaction(s).", fg=T.TEXT)
            for e in entries:
                tag = "out" if e["type"] in ("WITHDRAWAL", "TRANSFER_OUT") else "in"
                table.insert("", "end", tags=(tag,), values=(
                    e["timestamp"], e["type"], format_money(e["amount"]),
                    format_money(e["balance_after"]), e["note"]))

        entry.bind("<Return>", show)
        self._button(card, "Show history", show)
        table.pack(fill="both", expand=True)

    def _page_backup(self):
        card = self._card("Backup", "Save all accounts to JSON.")
        status = self._status(card)

        def do_save():
            try:
                status.config(text=f"Saved to {save_accounts(self.store, self.data_path)}", fg=T.ACCENT)
            except CSBankError as exc:
                status.config(text=str(exc), fg=T.DANGER)

        def do_backup():
            try:
                status.config(text=f"Backup created: {backup_accounts(self.store, self.data_path)}", fg=T.ACCENT)
            except CSBankError as exc:
                status.config(text=str(exc), fg=T.DANGER)

        self._button(card, "Save now", do_save)
        self._button(card, "Create timestamped backup", do_backup)
        accounts = list_accounts(self.store)
        tk.Label(card, text=f"Accounts on file: {len(accounts)}", bg=T.SURFACE, fg=T.TEXT, font=FONT_BOLD).pack(anchor="w")


def launch(data_path=None):
    CSBankApp(data_path).mainloop()
